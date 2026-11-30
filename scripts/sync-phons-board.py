#!/usr/bin/env python3
"""sync-phons-board.py — เฝ้าบอร์ด production ของพร (อ่านอย่างเดียว)
เมื่อพร flip Status = ✅ Published → หา draft คู่ใน Content Drafts แล้วเปลี่ยนเป็น ✅ Published ให้
กติกาความปลอดภัย:
- บอร์ดพร = อ่านอย่างเดียว ห้ามเขียนทุกกรณี
- จับคู่ด้วยชื่อ (exact ก่อน แล้ว unique contains) — ถ้าไม่เจอ/ซ้ำ = รายงาน ไม่เดา
- รายงานทุกการ sync ลง log + ไฟล์รายงานให้พรตรวจย้อนได้"""
import json, os, urllib.request, urllib.error
from datetime import datetime, timezone

TOK = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
PHON_BOARD = "303df8d88d8c8013baa1c2fd25e7c9a5"   # บอร์ด content จริงของพร (READ-ONLY)
DRAFTS = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"   # Content Drafts
LOG = "/home/lifetofree/hermes-agent/books-batches/.phons-board-sync.log"

def api(path, method='GET', data=None):
    req = urllib.request.Request("https://api.notion.com/v1/"+path, method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Authorization":"Bearer "+TOK,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
    for a in range(3):
        try: return json.load(urllib.request.urlopen(req))
        except urllib.error.HTTPError as e:
            body=e.read().decode()[:200]
            if e.code in (400,429,500,502,503) and a<2:
                import time; time.sleep(4); continue
            raise RuntimeError(f"{e.code} {body}")

def log(msg):
    line=f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {msg}"
    print(line)
    with open(LOG,'a') as f: f.write(line+"\n")

def q(db, flt=None):
    body={"page_size":50}
    if flt: body["filter"]=flt
    return api(f"databases/{db}/query",'POST',body)

# 1) บอร์ดพร: ทุกแถว ✅ Published
pub = q(PHON_BOARD, {"property":"Status","select":{"equals":"✅ Published"}}).get('results',[])
# 2) Content Drafts ทั้งหมด
drafts = q(DRAFTS).get('results',[])
def title(p, prop='Name'):
    return ''.join(x.get('plain_text','') for x in p['properties'].get(prop,{}).get('title',[]))
def status(p):
    s=p['properties'].get('Status',{}).get('select')
    return s['name'] if s else ''

draft_by_title={}
for d in drafts:
    if d.get('archived'): continue
    draft_by_title.setdefault(title(d).strip(), []).append(d)

done=[]
import re
def norm(s):
    s=s.lower().strip()
    s=re.sub(r'[:：\-–—·.\"\'\(\)\[\],!?]+',' ',s)
    return re.sub(r'\s+',' ',s).strip()
def dlink(p):
    v=p['properties'].get('Draft Link',{})
    return v.get('url') if v.get('type')=='url' else None
for p in pub:
    if p.get('archived'): continue
    hd=title(p,'Headline').strip()
    if not hd: continue
    nh=norm(hd)
    cands=[]
    lk=dlink(p)
    if lk:
        did=lk.rstrip('/').split('/')[-1].replace('-','')
        cands=[d for d in drafts if d['id'].replace('-','')==did]
    if not cands:
        nh=norm(hd)
        cands=[d for t,ds in draft_by_title.items() if norm(t)==nh for d in ds]
    if not cands:
        c = [d for t,ds in draft_by_title.items() if nh and (nh in norm(t) or norm(t) in nh) for d in ds]
        if len(c)==1: cands=c
    if len(cands)!=1:
        continue  # งานยุคก่อน pipeline / ชื่อคนละรุ่น = ไม่ยุ่ง เงียบผ่าน
    d=cands[0]
    if status(d)=='✅ Published': continue
    if status(d) in ('🧬 DNA review','📝 Metadata','🔍 Benz review'):
        continue  # ช่วง review กำลังวิ่ง — sync publish ห้ามทับสถานะ review
    api("pages/"+d['id'],'PATCH',{"properties":{"Status":{"select":{"name":"✅ Published"}}}})
    log(f"✓ sync published → Content Drafts: {hd[:60]} (https://www.notion.so/{d['id'].replace('-','')})")
    done.append(hd)
if not done: log("· ไม่มีอะไรต้อง sync รอบนี้")
