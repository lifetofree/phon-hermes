#!/usr/bin/env python3
"""ล้าง Core Message แบบ template มั่ว (pattern 'แก่นของบทนี้คือ') + 3 Laws ที่เดาจากชื่อบท
   และเก็บรายการเล่ม (page id + child db id + ชื่อ) ลง batches เตรียมสำหรับการ refill ภายหลัง"""
import json, os, re, urllib.request, time
import socket

# DNS บนเครื่องแกว่ง IPv4/IPv6 — บังคับ IPv4 + retry เมื่อ resolve พัง
_orig_getaddrinfo = socket.getaddrinfo
def _ga(host, port, *a, **k):
    for attempt in range(4):
        try:
            res = _orig_getaddrinfo(host, port, *a, **k)
            v4 = [x for x in res if x[0] == socket.AF_INET]
            if v4: return v4
            return res
        except OSError:
            time.sleep(5 * (attempt + 1))
    raise OSError(f"DNS fail: {host}")
socket.getaddrinfo = _ga

tok = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
BOOKS = "426df8d8-8d8c-8123-92a9-f642e45693b9"
OUT = "/home/lifetofree/hermes-agent/books-batches"
os.makedirs(OUT, exist_ok=True)

def notion(path, method='GET', data=None):
    req = urllib.request.Request("https://api.notion.com/v1/"+path, method=method,
        data=json.dumps(data).encode() if data else None,
        headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
    import urllib.error
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(req))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 30
                try: wait = int(e.headers.get('Retry-After') or 30)
                except Exception: pass
                print(f"    429 — รอ {wait}s แล้วยิงใหม่ (ครั้งที่ {attempt+1})")
                time.sleep(wait)
                req = urllib.request.Request("https://api.notion.com/v1/"+path, method=method,
                    data=json.dumps(data).encode() if data else None,
                    headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
            else:
                raise
    raise RuntimeError(f"429 ซ้ำเกิน: {path}")

TEMPLATE_MARK = "แก่นของบทนี้คือ"
cleared_cm = cleared_law = 0
books = []
cursor = None
while True:
    body = {"page_size": 50}
    if cursor: body["start_cursor"] = cursor
    d = notion(f"databases/{BOOKS}/query", 'POST', body)
    for p in d.get('results', []):
        if p.get('archived'): continue
        title = ''.join(x.get('plain_text','') for x in p['properties'].get('Title',{}).get('title',[]))
        kids = notion(f"blocks/{p['id']}/children")
        cdb = next((b['id'] for b in kids.get('results',[]) if b.get('type')=='child_database'), None)
        if cdb: books.append({"page_id": p['id'], "child_db": cdb, "title": title})
        time.sleep(0.25)
    if d.get('has_more'): cursor = d.get('next_cursor')
    else: break

print("เล่มทั้งหมด:", len(books))
json.dump(books, open(f"{OUT}/books-all.json","w"), ensure_ascii=False, indent=1)

for i, bk in enumerate(books):
    rows = notion(f"databases/{bk['child_db']}/query", 'POST', {"page_size":100})
    for r in rows.get('results', []):
        props = r['properties']
        cm = ' '.join(x.get('plain_text','') for x in props.get('Core Message (ฉบับ PHON)',{}).get('rich_text',[]))
        if TEMPLATE_MARK in cm:
            notion(f"pages/{r['id']}", 'PATCH', {"properties":{"Core Message (ฉบับ PHON)":{"rich_text":[]}}})
            cleared_cm += 1
        law = ' '.join(x.get('plain_text','') for x in props.get('ผ่านฟิลเตอร์ 3 Laws ของ OPB',{}).get('rich_text',[]))
        if law in ("1 Serve the Wider System","2 Action Over Motivation","3 Protect the System"):
            notion(f"pages/{r['id']}", 'PATCH', {"properties":{"ผ่านฟิลเตอร์ 3 Laws ของ OPB":{"rich_text":[]}}})
            cleared_law += 1
        time.sleep(0.25)
    if (i+1) % 25 == 0:
        print(f"... {i+1}/{len(books)} เล่ม | ล้าง CM {cleared_cm} แถว | ล้าง Laws {cleared_law} แถว")

print(f"จบ: ล้าง Core Message template {cleared_cm} แถว, ล้าง 3 Laws เดา {cleared_law} แถว")
print(f"รายการเล่มเก็บที่: {OUT}/books-all.json")
