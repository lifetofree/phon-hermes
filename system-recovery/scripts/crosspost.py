"""Cross-post module: GP flip ✅ → FB (png) + IG (JPEG) — เรียกจาก pipeline_bridge.py"""
import json, os, re, io, time, uuid, urllib.request, urllib.parse
from PIL import Image

V = "v23.0"
CROSSPOST_STATE = "/home/lifetofree/.hermes/cache/pipeline-bridge-cp.json"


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


def _to_jpeg(raw):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    out = io.BytesIO()
    im.save(out, "JPEG", quality=92)
    return out.getvalue()


def _notion_headers(tok):
    return {"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}


def fetch_gp_material(page_id, nt_token):
    """คืน (headline, alt, text, img_urls[], divider_found)"""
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
    headline, alt = txt("Headline"), txt("AltText")
    blocks, cursor = [], None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        d = json.loads(urllib.request.urlopen(urllib.request.Request(
            f"https://api.notion.com/v1/blocks/{page_id}/children",
            data=json.dumps(body).encode(), headers=H, method="POST"), timeout=30).read())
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
    return headline, alt, "\n\n".join(text_parts), img_urls, divider


def run_crosspost(page_id, name, st, log, sys_token, nt_token):
    """ทำ cross-post 1 แถว; คืนสถานะ string — retry IG รอบถ่ายถ้า FB ผ่านแล้ว"""
    cp = st.get("crosspost", {}).get(page_id, {})
    headline, alt, text, img_urls, divider = fetch_gp_material(page_id, nt_token)
    if not divider or not img_urls:
        log(f"CP {name[:30]}: ยังไม่มี divider/รูป — รอ (ไม่นับ attempt)")
        return "wait"
    caption = f"{headline}\n.\n{text}"
    raw = urllib.request.urlopen(img_urls[0], timeout=60).read()
    pid = next(iter(st["pages"].keys()))
    results = {}
    # --- FB (png ตรง) ---
    if cp.get("fb") != "ok":
        fbd = _fb_upload(pid, sys_token, raw, "cover.png", caption=caption, alt=alt, published=True)
        if fbd.get("_err"):
            log(f"CP {name[:30]}: FB ERR {fbd['_err']} {fbd.get('_b','')[:100]}")
            results["fb"] = f"fail:{fbd['_err']}"
        else:
            post_id = fbd.get("post_id") or fbd.get("id")
            results["fb"] = "ok"; results["fb_post_id"] = post_id
            log(f"CP {name[:30]}: FB OK {post_id}")
    else:
        results["fb"], results["fb_post_id"] = "ok", cp.get("fb_post_id")
    # --- IG (JPEG จากรูปเดียวกัน) ---
    if cp.get("ig") != "ok":
        try:
            jpg = _to_jpeg(raw)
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
    # --- เขียนลิงก์กลับ GP ---
    fb_link = f"https://www.facebook.com/{results.get('fb_post_id')}" if results.get("fb_post_id") else None
    if fb_link:
        H = _notion_headers(nt_token)
        body = {"properties": {"Facebook URL": {"url": fb_link}}}
        try:
            urllib.request.urlopen(urllib.request.Request(
                f"https://api.notion.com/v1/pages/{page_id}",
                data=json.dumps(body).encode(), headers=H, method="PATCH"), timeout=30)
        except Exception as e:
            log(f"CP {name[:30]}: เขียน Facebook URL ERR {str(e)[:60]}")
    cp.update(results)
    st.setdefault("crosspost", {})[page_id] = cp
    return "done"
