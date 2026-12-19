"""Cross-post module: GP flip ✅ → FB (png) + IG (JPEG) — เรียกจาก pipeline_bridge.py"""
import json, os, re, io, time, uuid, urllib.request, urllib.parse
from PIL import Image

V = "v23.0"
CROSSPOST_STATE = "/home/lifetofree/.hermes/cache/pipeline-bridge-cp.json"

# module-level flags (bridge อ่านเพื่อกันแถวที่ leg ปิดกินงบยิง)
FB_ENABLED = True   # ✅ 18 ธ.ค.: พิสูจน์แล้ว — Page token ไม่มีวันหมดอายุ + โพสต์ dev mode = สาธารณะ (พรยืนยันจาก incognito)
IG_ENABLED = False  # เปิดทีหลัง
STORY_ENABLED = True  # ✅ 19 ธ.ค. (owner อนุมัติ): โพสต์ FB story ใช้ปกเดิมทันทีหลัง feed post ok — photo story ไม่รับ text (title/excerpt อยู่กับ feed post)
AUTH_STATE = "/home/lifetofree/.hermes/cache/crosspost-state.json"


def _page_id():
    auth = json.load(open(AUTH_STATE))
    return next(iter(auth.get("pages", {}).keys()))


def _fb_upload(pid, token, img_bytes, filename, caption=None, alt=None, published=True):
    b = uuid.uuid4().hex
    body = b""
    fields = {"access_token": token, "published": "true" if published else "false"}
    if caption:
        fields["caption"] = caption
    if alt:
        fields["alt"] = alt
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode() + img_bytes + f'\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request(f"https://graph.facebook.com/{V}/{pid}/photos", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={b}"}, method="POST")
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:
        return {"_err": e.code, "_b": e.read().decode()[:200]}


def _adump(path, obj):
    """เขียนไฟล์ state แบบ atomic — กัน reader คนอื่นเห็นไฟล์ครึ่ง ๆ (อาการ 'list' object ใน load_cp)"""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _to_jpeg(raw):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    out = io.BytesIO()
    im.save(out, "JPEG", quality=92)
    return out.getvalue()


def _to_png(raw):
    """แปลงอะไรก็ได้ (webp/jpg) → PNG สำหรับ FB (webp จากพร = ไฟล์เล็ก, FB ไม่รับ webp)"""
    im = Image.open(io.BytesIO(raw))
    if im.format == "PNG":
        return raw  # เป็น png อยู่แล้ว ส่งตรง
    im = im.convert("RGB") if im.mode not in ("RGB", "RGBA") else im
    out = io.BytesIO()
    im.save(out, "PNG")
    return out.getvalue()


def _notion_headers(tok):
    return {"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}


def fetch_gp_material(page_id, nt_token):
    """คืน (headline, alt, slug, text, img_urls[], divider, category, excerpt)"""
    H = _notion_headers(nt_token)
    page = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://api.notion.com/v1/pages/{page_id}", headers=H), timeout=30).read())
    pr = page["properties"]
    def txt(name):
        prx = pr.get(name, {})
        for t in ("title", "rich_text"):
            if prx.get(t):
                return "".join(x.get("plain_text", "") for x in prx[t]).strip()
        return ""
    headline, alt, slug = txt("Headline"), txt("AltText"), txt("Slug")
    excerpt = txt("Excerpt")
    catx = pr.get("Site Category", {}).get("select") or {}
    category = catx.get("name") or ""
    blocks, cursor = [], None
    while True:
        params = {"page_size": 100}
        if cursor:
            params["start_cursor"] = cursor
        u = f"https://api.notion.com/v1/blocks/{page_id}/children?" + urllib.parse.urlencode(params)
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30).read())
        blocks += d.get("results", [])
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    divider, text_parts, img_urls = False, [], []
    for b in blocks:
        if b.get("type") == "paragraph":
            t = "".join(x.get("plain_text", "") for x in b["paragraph"].get("rich_text", []))
            if re.fullmatch(r"=+\s*", t or "") and len(t.strip()) >= 8:
                divider = True
                continue
            if not divider and t.strip():
                text_parts.append(t)
        elif b.get("type") == "image" and divider:
            src = (b["image"].get("file") or b["image"].get("external") or {}).get("url")
            if src:
                img_urls.append(src)
    return headline, alt, slug, "\n\n".join(text_parts), img_urls, divider, category, excerpt


def _wp_categories():
    """{name_lower: id} ของหมวดใน WP"""
    try:
        auth, UA = _wp_state_auth()
        d = json.loads(urllib.request.urlopen(urllib.request.Request(
            "https://gap-programmer.com/wp-json/wp/v2/categories?per_page=50&_fields=id,name",
            headers={"Authorization": auth, "User-Agent": UA}), timeout=30).read())
        return {c["name"].lower(): c["id"] for c in d}
    except Exception:
        return {}


def _wp_create_post(headline, body_text, slug, category, excerpt):
    """สร้างโพสต์ WP จากของใน GP (publish ทันที = วันที่ถูกต้องโดยอัตโนมัติ) — คืนลิงก์"""
    auth, UA = _wp_state_auth()
    paras = [p.strip() for p in body_text.split("\n\n") if p.strip() and p.strip() not in (".",)]
    content = "\n".join(f"<p>{p}</p>" for p in paras)
    cats = _wp_categories()
    cat_id = None
    want = (category or "").lower()
    for name, cid in cats.items():
        if want and (want in name or name in want):
            cat_id = cid
            break
    payload = {"title": headline, "content": content, "slug": slug, "status": "draft"}
    if cat_id:
        payload["categories"] = [cat_id]
    if excerpt:
        payload["excerpt"] = excerpt
    d = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://gap-programmer.com/wp-json/wp/v2/posts",
        data=json.dumps(payload).encode(),
        headers={"Authorization": auth, "User-Agent": UA, "Content-Type": "application/json"},
        method="POST"), timeout=60).read())
    post_id = d.get("id")
    # 🆕 19 ธ.ค. (owner อนุมัติ): สร้างเป็น draft แล้ว publish ต่อทันที — ให้เกิด transition draft→publish
    # ซึ่ง Jetpack Social ใช้ยิง IG auto-share (insert ตรง publish = ไม่มี transition → Jetpack ไม่ share)
    pub = {"status": "publish"}
    if cat_id:
        pub["categories"] = [cat_id]
    d2 = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://gap-programmer.com/wp-json/wp/v2/posts/{post_id}",
        data=json.dumps(pub).encode(),
        headers={"Authorization": auth, "User-Agent": UA, "Content-Type": "application/json"},
        method="POST"), timeout=60).read())
    return d2.get("link")


def _wp_link_by_slug(slug):
    """ค้นหาโพสต์ด้วย slug — ต้อง auth + cache-buster เสมอ (public query โดน cache คืนของเก่า = สร้างซ้ำทั้งคืน!)"""
    try:
        import time as _t
        auth, UA = _wp_state_auth()
        u = (f"https://gap-programmer.com/wp-json/wp/v2/posts?slug={urllib.parse.quote(slug)}"
             f"&_fields=id,link&_t={int(_t.time() * 1000)}")
        req = urllib.request.Request(u, headers={"Authorization": auth, "User-Agent": UA})
        d = json.loads(urllib.request.urlopen(req, timeout=30).read())
        if d:
            return d[0].get("link")
    except Exception:
        pass
    return None


def _to_webp(raw):
    """รูปอะไรก็ได้ → webp สำหรับ WP (ตามสเปกพร: WP = webp)"""
    im = Image.open(io.BytesIO(raw))
    if im.format == "WEBP":
        return raw
    out = io.BytesIO()
    im.convert("RGB").save(out, "WEBP", quality=90)
    return out.getvalue()


def _wp_state_auth():
    import base64, os as _os
    sf = _os.path.expanduser("~/.hermes/cache/crosspost-state.json")
    stx = json.load(open(sf))
    return "Basic " + base64.b64encode(f"lifetofree:{stx['wp_app_password']}".encode()).decode(), \
        "Mozilla/5.0 (Windows NT 10.0) Chrome/126"


def _wp_featured_upload(wl, img_bytes, title, alt_text, caption, description):
    """ถ้าโพสต์ยังไม่มี featured → อัปรูป + set featured; คืน (media_id, featured_id) หรือ None"""
    auth, UA = _wp_state_auth()
    slug = wl.rstrip("/").split("/")[-1]
    d = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://gap-programmer.com/wp-json/wp/v2/posts?slug={urllib.parse.quote(slug)}&_fields=id,featured_media",
        headers={"Authorization": auth, "User-Agent": UA}), timeout=30).read())
    if not d:
        return None
    pid, fmid = d[0]["id"], d[0].get("featured_media") or 0
    if fmid:
        return ("exists", fmid)  # มีปกอยู่แล้ว — ไม่ยิงซ้ำ
    b = "----wpu"
    mp = b""
    mp += f"--{b}\r\nContent-Disposition: form-data; name=\"title\"\r\n\r\n{title}\r\n".encode()
    mp += f"--{b}\r\nContent-Disposition: form-data; name=\"alt_text\"\r\n\r\n{alt_text}\r\n".encode()
    mp += f"--{b}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode()
    mp += f"--{b}\r\nContent-Disposition: form-data; name=\"description\"\r\n\r\n{description}\r\n".encode()
    mp += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"cover.webp\"\r\nContent-Type: image/webp\r\n\r\n".encode() + img_bytes + f"\r\n--{b}--\r\n".encode()
    med = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://gap-programmer.com/wp-json/wp/v2/media", data=mp,
        headers={"Authorization": auth, "User-Agent": UA, "Content-Type": f"multipart/form-data; boundary={b}"},
        method="POST"), timeout=120).read())
    mid = med.get("id")
    urllib.request.urlopen(urllib.request.Request(
        f"https://gap-programmer.com/wp-json/wp/v2/posts/{pid}",
        data=json.dumps({"featured_media": mid}).encode(),
        headers={"Authorization": auth, "User-Agent": UA, "Content-Type": "application/json"},
        method="PATCH"), timeout=30)
    return (mid, pid)


def _wp_set_date(wl, date_str):
    """แก้ publish date ของโพสต์ WP ให้ = วันที่ยิงจริง (โพสต์ที่ draft ค้างนานจะได้วันใหม่)"""
    import base64, os as _os
    slug = wl.rstrip("/").split("/")[-1]
    sf = _os.path.expanduser("~/.hermes/cache/crosspost-state.json")
    stx = json.load(open(sf))
    auth = "Basic " + base64.b64encode(f"lifetofree:{stx['wp_app_password']}".encode()).decode()
    UA = "Mozilla/5.0 (Windows NT 10.0) Chrome/126"
    d = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://gap-programmer.com/wp-json/wp/v2/posts?slug={urllib.parse.quote(slug)}&_fields=id",
        headers={"Authorization": auth, "User-Agent": UA}), timeout=30).read())
    if not d:
        return
    urllib.request.urlopen(urllib.request.Request(
        f"https://gap-programmer.com/wp-json/wp/v2/posts/{d[0]['id']}",
        data=json.dumps({"date": date_str}).encode(),
        headers={"Authorization": auth, "User-Agent": UA, "Content-Type": "application/json"},
        method="PATCH"), timeout=30)


def run_crosspost(page_id, name, st, log, sys_token, nt_token, edited=None, allow_create=False):
    """ทำ cross-post 1 แถว; gate: divider+รูป; จำ edited เพื่อ re-check เมื่อพรแก้แถว; allow_create = gate 7 วันฝั่งสร้างโพสต์"""
    cp = st.setdefault("crosspost", {}).setdefault(page_id, {})
    if edited and cp.get("edited") == edited and cp.get("attempted") and (not FB_ENABLED or cp.get("fb") == "ok"):
        return "skip(unchanged)"  # skip เมื่อจบครบทุกขาเปิดไว้เท่านั้น — FB ยังไม่ ok = ต้องได้ retry (⚠️ ห้ามคิด story ใน gate นี้ — แถวเก่า fb ok แต่ไม่มี story จะโดน re-process + story ทวีป + Publish Date บวม — จบด้วยบั๊ก 19 ธ.ค. 12:02 Lyria 4)
    try:
        headline, alt, slug, text, img_urls, divider, category, excerpt = fetch_gp_material(page_id, nt_token)
    except urllib.error.HTTPError as e:
        body = ""
        try: body = e.read().decode()[:200]
        except Exception: pass
        log(f"CP {name[:30]}: fetch HTTP {e.code} pid={page_id!r} {body}")
        return f"fetch-err:{e.code}"
    except Exception as e:
        log(f"CP {name[:30]}: fetch ERR {str(e)[:80]}")
        return "fetch-err"
    # --- WordPress leg (ทำก่อน gate — ไม่ผูกกับ divider/รูป) — ทำครั้งเดียวต่อแถว (site_url_seen) ---
    wp_status = ""
    if slug and not cp.get("site_url_seen"):
        wl = _wp_link_by_slug(slug)
        if not wl:
            # ยังไม่มีโพสต์ → สร้างจากของใน GP โดยตรง (flip ✅ = พร้อมเผยแพร่แล้ว)
            # allow_create = gate 7 วัน: บทเก่าไม่มีโพสต์ = ไม่สร้างย้อนหลัง (แค่ skip)
            if not allow_create:
                log(f"CP {name[:30]}: บทเก่า>7วัน ไม่มีโพสต์บน WP — ข้าม ไม่สร้างย้อนหลัง")
                cp["attempted"] = True
                cp["edited"] = edited or ""
                return f"wp-skip(no-post, old)"
            try:
                wl = _wp_create_post(headline, text, slug, category, excerpt)
                log(f"CP {name[:30]}: WP สร้างโพสต์ใหม่ ✓ {wl[:60] if wl else 'ล้มเหลว'}")
            except Exception as e:
                log(f"CP {name[:30]}: WP create ERR {str(e)[:80]}")
        if wl:
            # featured image: ถ้าโพสต์ยังไม่มีปก + GP มีรูปใต้ divider → อัปเป็น featured (webp) อัตโนมัติ
            if img_urls:
                try:
                    raw0 = urllib.request.urlopen(img_urls[0], timeout=60).read()
                    webp = _to_webp(raw0)
                    # meta ของรูป: title จาก Headline, alt จาก AltText, caption/description จาก Note ถ้ามี
                    fu = _wp_featured_upload(wl, webp, headline, alt, "", "")
                    if fu and fu[0] not in ("exists", None):
                        log(f"CP {name[:30]}: WP featured ✓ media {fu[0]}")
                    elif fu:
                        log(f"CP {name[:30]}: WP featured มีอยู่แล้ว ({fu[1]})")
                except Exception as e:
                    log(f"CP {name[:30]}: WP featured ERR {str(e)[:60]}")
            from datetime import datetime as _dt2, timezone as _tz, timedelta as _td
            wp_ts = _dt2.now(_tz(_td(hours=7))).strftime("%Y-%m-%dT%H:%M:%S+07:00")  # เวลาไทย GMT+7 ตรง ๆ (ไม่ต้องบวกเอง)
            # แก้ publish date = วันที่ยิงจริง (ครั้งเดียวต่อแถว — กันวันเด้งทุกรอบ)
            # ⚠️ WP_DATE_ENABLED=False ชั่วคราว (18 ธ.ค.): flag ไม่ persist แน่ ๆ ทำวันที่บทเก่าโดนดัน — ปิดจนกว่าจะทดสอบจริงจัง
            WP_DATE_ENABLED = False
            date_str = None
            if WP_DATE_ENABLED and not cp.get("wp_date_patched"):
                from datetime import datetime as _dt
                date_str = _dt.now().strftime("%Y-%m-%dT%H:%M:%S")
                cp["wp_date_patched"] = True
            patch = {"Site URL": {"url": wl}}  # ขา WP เขียนเอง (site_url_seen กันสร้างซ้ำ) — Publish Date เขียนที่ write-back ท้ายฟังก์ชัน
            H = _notion_headers(nt_token)
            try:
                urllib.request.urlopen(urllib.request.Request(
                    f"https://api.notion.com/v1/pages/{page_id}",
                    data=json.dumps({"properties": patch}).encode(), headers=H, method="PATCH"), timeout=30)
                cp["site_url_seen"] = True  # ผูกสำเร็จ = จบ WP leg ของแถวนี้ตลอด (กัน cache-lookup พลาดสร้างซ้ำ)
                wp_status = f"SiteURL ✓ {wl[:60]}" + (" +date" if date_str else "")
                log(f"CP {name[:30]}: WP {wp_status}")
                # แก้วันที่ฝั่ง WP ด้วย (โพสต์ที่ draft ค้างไว้นานจะได้วัน = วันยิงจริง)
                if date_str:
                    try:
                        _wp_set_date(wl, date_str)
                    except Exception as e:
                        log(f"CP {name[:30]}: WP date ERR {str(e)[:60]}")
            except Exception as e:
                wp_status = f"SiteURL ERR {str(e)[:50]}"
                log(f"CP {name[:30]}: WP {wp_status}")
        else:
            wp_status = "WP: ไม่เจอ post จาก slug"
            log(f"CP {name[:30]}: {wp_status}")
    if not divider or not img_urls:
        cp["status"] = "wait"; cp["edited"] = edited or ""
        log(f"CP {name[:30]}: ยังไม่มี divider/รูป — WP เสร็จแล้ว รอ FB/IG (จับซ้ำเมื่อแถวถูกแก้)")
        cp["attempted"] = True
        return f"wp-done({wp_status})"
    caption = f"{headline}\n.\n{text}"
    png_bytes = b""
    try:
        raw = urllib.request.urlopen(img_urls[0], timeout=60).read()
        png_bytes = _to_png(raw)  # พรส่ง webp → แปลง png สำหรับ FB (ไม่เสียคุณภาพ)
    except Exception as e:
        log(f"CP {name[:30]}: โหลดรูป ERR {str(e)[:60]} (URL อาจหมดอายุ — ข้าม FB/IG, WP ไม่กระทบ)")
    pid = _page_id()
    results = {}
    # --- FB (png ตรง) ---
    if FB_ENABLED and png_bytes and cp.get("fb") != "ok":
        fbd = _fb_upload(pid, sys_token, png_bytes, "cover.png", caption=caption, alt=alt, published=True)
        if fbd.get("_err"):
            log(f"CP {name[:30]}: FB ERR {fbd['_err']} {fbd.get('_b','')[:100]}")
            results["fb"] = f"fail:{fbd['_err']}"
        else:
            post_id = fbd.get("post_id") or fbd.get("id")
            results["fb"] = "ok"; results["fb_post_id"] = post_id
            log(f"CP {name[:30]}: FB OK {post_id}")
    else:
        results["fb"], results["fb_post_id"] = "ok", cp.get("fb_post_id")
    # --- FB Story (19 ธ.ค. — owner อนุมัติ): ปกเดิมโพสต์เป็น story หลัง feed post ok; photo story ไม่รับ text ---
    if STORY_ENABLED and png_bytes and cp.get("story") != "ok" and results.get("fb") == "ok":
        try:
            up = _fb_upload(pid, sys_token, png_bytes, "story.png", published=False)
            if up.get("_err"):
                raise RuntimeError(f"upload: {up['_err']} {up.get('_b','')[:80]}")
            photo_id = up.get("id")
            if not photo_id:
                raise RuntimeError("ไม่ได้ photo_id จาก unpublished upload")
            sbody = urllib.parse.urlencode({"access_token": sys_token, "photo_id": photo_id}).encode()
            sd = json.loads(urllib.request.urlopen(urllib.request.Request(
                f"https://graph.facebook.com/{V}/{pid}/photo_stories", data=sbody, method="POST"), timeout=60).read())
            results["story"] = "ok"; results["story_id"] = sd.get("id") or photo_id
            log(f"CP {name[:30]}: Story OK {results['story_id']}")
        except Exception as e:
            n = (cp.get("story_attempts") or 0) + 1
            results["story"] = f"fail:{n}"; results["story_attempts"] = n
            log(f"CP {name[:30]}: Story ERR ({n}) {str(e)[:100]}")
    # --- IG (JPEG จากรูปเดียวกัน) — พรสั่งไว้ก่อน: เปิดเมื่อ FB เสถียร + propagate ครบ ---
    IG_ENABLED = False
    if IG_ENABLED and cp.get("ig") != "ok" and results.get("fb") == "ok":
        try:
            jpg = _to_jpeg(png_bytes)
            # อัป jpg แบบ unpublished ไว้ที่ FB CDN เพื่อให้ IG ดึง URL สาธารณะ
            up = _fb_upload(pid, sys_token, jpg, "cover.jpg", published=False)
            ig_url = None
            if up.get("id"):
                ph = json.loads(urllib.request.urlopen(urllib.request.Request(
                    f"https://graph.facebook.com/{V}/{up['id']}?fields=images&access_token={sys_token}"), timeout=30).read())
                ig_url = (ph.get("images") or [{}])[0].get("source")
            if not ig_url:
                raise RuntimeError("ไม่ได้ public URL สำหรับ IG")
            igid = st.get("ig_id")
            if not igid:
                raise RuntimeError("ig_id ยังไม่พร้อม (รอ propagate)")
            body = urllib.parse.urlencode({"access_token": sys_token, "image_url": ig_url, "caption": caption}).encode()
            d1 = json.loads(urllib.request.urlopen(urllib.request.Request(
                f"https://graph.facebook.com/{V}/{igid}/media", data=body, method="POST"), timeout=60).read())
            cid = d1.get("id")
            time.sleep(12)
            body2 = urllib.parse.urlencode({"access_token": sys_token, "creation_id": cid}).encode()
            d2 = json.loads(urllib.request.urlopen(urllib.request.Request(
                f"https://graph.facebook.com/{V}/{igid}/media_publish", data=body2, method="POST"), timeout=60).read())
            results["ig"] = "ok"; results["ig_id_pub"] = d2.get("id")
            log(f"CP {name[:30]}: IG OK {d2.get('id')}")
        except Exception as e:
            n = (cp.get("ig_attempts") or 0) + 1
            results["ig"] = f"fail:{n}"
            results["ig_attempts"] = n
            log(f"CP {name[:30]}: IG ERR ({n}) {str(e)[:100]}")
    # --- เขียนกลับ GP: Site URL (WP) + Facebook URL ---
    patch = {}
    if slug:
        wl = _wp_link_by_slug(slug)
        if wl:
            patch["Site URL"] = {"url": wl}
    if results.get("fb_post_id"):
        patch["Facebook URL"] = {"url": f"https://www.facebook.com/{results['fb_post_id']}"}
    try:
        patch["Publish Date"] = {"date": {"start": wp_ts}}  # จากขา WP (วันที่ flip) — wp_ts ตั้งเมื่อ WP สำเร็จเท่านั้น
    except NameError:
        pass
    if patch:
        H = _notion_headers(nt_token)
        try:
            urllib.request.urlopen(urllib.request.Request(
                f"https://api.notion.com/v1/pages/{page_id}",
                data=json.dumps({"properties": patch}).encode(), headers=H, method="PATCH"), timeout=30)
            log(f"CP {name[:30]}: เขียนกลับ GP → {list(patch.keys())}")
        except Exception as e:
            log(f"CP {name[:30]}: เขียนกลับ GP ERR {str(e)[:60]}")
    cp.update(results)
    cp["status"] = "done" if results.get("fb") == "ok" else "attempted"
    cp["edited"] = edited or ""
    cp["attempted"] = True
    return "done" if cp["status"] == "done" else "partial"
