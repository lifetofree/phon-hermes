#!/usr/bin/env python3
"""fill-board-from-drafts.py — เติมช่องบนบอร์ด production ของพรจาก Content Drafts ที่ 🟦 Ready
สิทธิ์: ผม (KhaoKlong) คนเดียว — whitelist: ContentID, Slug, FileName, Excerpt, Hashtag, AltText, Draft Link
ห้ามเด็ดขาด: Headline และ Content = พรลงเองเสมอ (ไม่แตะทั้งการเขียนและการสร้างแถว)
กติกา: เติมเฉพาะช่องว่าง (ห้ามทับของพร) | ไม่สร้างแถวเอง (รอแถวที่พรสร้าง) | log ทุกจุด"""
import json, os, urllib.request, urllib.error, re, time
from datetime import datetime

TOK = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
PHON_BOARD = "303df8d88d8c8013baa1c2fd25e7c9a5"
DRAFTS = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
LOG = "/home/lifetofree/hermes-agent/books-batches/.phons-board-sync.log"
STATE = "/home/lifetofree/hermes-agent/books-batches/.board-fill-done.json"

def api(path, method='GET', data=None):
    r=urllib.request.Request("https://api.notion.com/v1/"+path, method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Authorization":"Bearer "+TOK,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
    for a in range(3):
        try: return json.load(urllib.request.urlopen(r))
        except urllib.error.HTTPError as e:
            b=e.read().decode()[:200]
            if e.code in (429,500,502,503) and a<2: time.sleep(4); continue
            raise RuntimeError(f"{e.code} {b}")

def log(m):
    line=f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] [fill] {m}"
    print(line)
    with open(LOG,'a') as f: f.write(line+"\n")

def norm(s):
    s=s.lower().strip()
    s=re.sub(r'[:：\-–—·."\'()\[\],!?]+',' ',s)
    return re.sub(r'\s+',' ',s).strip()

def txt(p,k): return ''.join(x['plain_text'] for x in p['properties'].get(k,{}).get('title' if k=='Name' else 'rich_text',[]))
def cur(p,k):
    v=p['properties'].get(k,{})
    if v.get('type')=='rich_text': return ''.join(x['plain_text'] for x in v['rich_text'])
    if v.get('type')=='url': return v.get('url')
    if v.get('type')=='select': return (v.get('select') or {}).get('name')
    if v.get('type')=='multi_select': return [m['name'] for m in v.get('multi_select',[])]
    return None

# ---- PART 5 metadata จาก body ของ draft ----
def meta_from_blocks(pid):
    blocks=api(f"blocks/{pid}/children?page_size=100")
    items=[(b.get('type',''), b.get(b.get('type',''),{}).get('rich_text',[])) for b in blocks.get('results',[])]
    text=[(''.join(x['plain_text'] for x in rt), t) for t,rt in items]
    out={}
    for i,(s,t) in enumerate(text):
        sl=s.strip()
        if sl.lower().startswith('slug'):
            nxt=text[i+1][0] if i+1<len(text) else ''
            out['slug']=nxt.strip() or sl.split(':',1)[-1].strip()
        if 'alt text' in sl.lower():
            for tt in (sl.split(':',1)[-1].strip(), text[i+1][0].strip() if i+1<len(text) else ''):
                if len(tt)>20 and not tt.lower().startswith('alt'):
                    out.setdefault('alt',tt); break
    blob=' '.join(s for s,_ in text)
    tags=sorted(set(re.findall(r'#\w+', blob)))
    if tags: out['tags']=tags
    m=re.search(r'(?:Meta Description \(TH\)|Meta Description)[:\s]*\n?([^\n]{40,200})', blob)
    if m: out['meta_th']=m.group(1).strip()
    return out

# 1) drafts ที่ 🟦 Ready (สลับ page_size กัน Notion query cache ส่ง snapshot เก่า)
ps=50 - (int(datetime.now().strftime('%M')) % 3)
ready=api(f"databases/{DRAFTS}/query",'POST',{"page_size":ps,"filter":{"property":"Status","select":{"equals":"🟦 Ready"}}}).get('results',[])
board=api(f"databases/{PHON_BOARD}/query",'POST',{"page_size":ps if ps!=50 else 49}).get('results',[])
done=set(json.load(open(STATE))) if os.path.exists(STATE) else set()
changed=[]
for d in ready:
    if d.get('archived'): continue
    if d['id'] in done: continue
    name=txt(d,'Name').strip()
    nd=norm(name)
    # 2) หาแถวบนบอร์ด (Draft Link ตรง ก่อน แล้วค่อยชื่อ normalized)
    row=None
    for p in board:
        if p.get('archived'): continue
        if cur(p,'Draft Link')==f"https://www.notion.so/{d['id'].replace('-','')}": row=p; break
    if not row:
        hits=[p for p in board if not p.get('archived') and norm(txt(p,'Headline'))==nd]
        if len(hits)==1: row=hits[0]
    if not row:
        continue  # พรยังไม่สร้างแถว — รอรอบหน้า
    # 3) เติมเฉพาะช่องว่าง
    m=meta_from_blocks(d['id'])
    slug=re.sub(r'^\d{8}-CNT-','',m.get('slug','').strip().upper())
    dt=d.get('last_edited_time','')[:10].replace('-','')
    cid=(f"{dt}-CNT-{slug}"[:60]) if slug else ''
    patch={}
    def put(k,val):
        if val and not cur(row,k): patch[k]={"rich_text":[{"text":{"content":str(val)}}]}
    put('Slug', slug)  # Slug = ContentID ตัด วันที่-CNT- ออก (กติกาพร)
    put('ContentID', cid)
    put('FileName', cid)
    put('Excerpt', m.get('meta_th'))
    put('AltText', m.get('alt'))
    if m.get('tags') and not cur(row,'Hashtag'):
        patch['Hashtag']={"rich_text":[{"text":{"content":" ".join(m['tags'])}}]}
    patch['Draft Link']={"url":f"https://www.notion.so/{d['id'].replace('-','')}"}
    if len(patch)>1 or patch.get('Slug') or patch.get('ContentID'):
        api("pages/"+row['id'],'PATCH',{"properties":patch})
        miss=[k for k in ('Site Category','Law / Category') if not cur(row,k)]
        log(f"✓ เติมบอร์ดพร: {name[:50]} → {', '.join(list(patch.keys()))}" + (f" | รอพรเลือก: {', '.join(miss)}" if miss else ""))
        changed.append(name)
    done.add(d['id'])
json.dump(sorted(done), open(STATE,'w'))
if not changed: log("· ไม่มีบท Ready ที่ต้องเติมรอบนี้")
