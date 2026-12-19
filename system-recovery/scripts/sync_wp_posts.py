#!/usr/bin/env python3
"""Sync gap-programmer.com posts into the content-study archive.

- Fetches all posts via WP REST API (paginated).
- Compares slugs against content-study/index.json.
- For each missing post: saves clean markdown to content-study/web-archive/<slug>.md
  and appends an entry to index.json (link = live URL, words = token count).
- Commits + pushes the repo if anything changed.
- Prints a one-line summary; prints nothing if there were no new posts (watchdog mode).
"""
import json
import re
import html
import subprocess
import sys
import urllib.request
import urllib.error

BASE = "https://gap-programmer.com"
REPO = "/home/lifetofree/hermes-agent"
INDEX = f"{REPO}/content-study/index.json"
ARCHIVE_DIR = f"{REPO}/content-study/web-archive"
UA = {"User-Agent": "Mozilla/5.0 (Hermes sync script)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def get_all_posts():
    posts = []
    page = 1
    while True:
        try:
            d = fetch_json(f"{BASE}/wp-json/wp/v2/posts?per_page=100&page={page}")
        except urllib.error.HTTPError as e:
            # WP ตอบ 400 rest_post_invalid_page_number เมื่อถามเกินหน้าสุดท้าย = จบลูปตามปกติ
            if e.code == 400:
                break
            raise
        posts.extend(d)
        if len(d) < 100:
            break
        page += 1
    return posts


def strip_html(s):
    s = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", s)
    s = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", s)
    s = s.replace("<br />", "\n").replace("<br/>", "\n")
    s = re.sub(r"(?i)</(p|div|h1|h2|h3|h4|li|blockquote|tr)>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", "", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n\s*\n+", "\n\n", s)
    return s.strip()


def main():
    posts = get_all_posts()
    idx = json.load(open(INDEX))
    known = {p["slug"] for p in idx}
    new = [p for p in posts if p["slug"] not in known]
    if not new:
        return  # silent watchdog: nothing new

    import os
    os.makedirs(ARCHIVE_DIR, exist_ok=True)

    added = 0
    for p in sorted(new, key=lambda x: x["date"]):
        text = strip_html(p["content"]["rendered"])
        title = html.unescape(p["title"]["rendered"])
        slug = p["slug"]
        words = len(text.split())
        path = f"{ARCHIVE_DIR}/{slug}.md"
        header = (
            f"<!-- Archived from {BASE}/{slug}/ on {p['date'][:10]} by sync_wp_posts.py -->\n"
            f"Title: {title}\n"
            f"Date: {p['date']}\n"
            f"Link: {BASE}/{slug}/\n-->\n\n"
        )
        with open(path, "w") as f:
            f.write(header + title + "\n\n" + text + "\n")
        idx.append({
            "slug": slug,
            "title": title,
            "date": p["date"],
            "link": f"{BASE}/{slug}/",
            "words": words,
            "file": path,
        })
        added += 1

    with open(INDEX, "w") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)

    subprocess.run(["git", "add", "-A"], cwd=REPO, check=True)
    subprocess.run(["git", "commit", "-m",
                    f"archive: sync {added} new post(s) from gap-programmer.com"],
                   cwd=REPO, check=True, capture_output=True)
    subprocess.run(["git", "push", "-q", "origin", "main"], cwd=REPO, check=True,
                   capture_output=True)

    # SIGNAL (consumed by the weekly-wp-archive-sync agent): one slug per line,
    # each prefixed with its archive path. Empty output = silent watchdog.
    print("NEW_POSTS:")
    for p in sorted(new, key=lambda x: x["date"]):
        print(f"{ARCHIVE_DIR}/{p['slug']}.md\t{p['date'][:10]}\t{p['slug']}\t{p['title']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"sync_wp_posts FAILED: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)
