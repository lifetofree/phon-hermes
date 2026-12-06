#!/usr/bin/env python3
"""Render ปก 3 บทด้วย Z-Image Turbo template ถูก spec (owner สั่ง 5 ธ.ค. เช้า)
ใช้: แก้ JOBS (slug + scene prompt) แล้วรัน — เสร็จ = ไฟล์ 606x370 jpeg ใน rakazo/shared/generated/
"""
import json, random, time, urllib.request, os, subprocess

BASE = "http://127.0.0.1:8190"
TPL_PATH = "/home/lifetofree/hermes-agent/rakazo/shared/comfyui/z-image-template-cover-server.json"
OUTDIR = "/home/lifetofree/hermes-agent/rakazo/shared/generated"
MASCOT = "a white duck mascot with a mischievous face, wearing a red backwards cap and black glasses, chibi 3D render, fluffy feathers, big head"
NOTXT = "no text, no letters, no words in image"
JOBS = [
    # (slug, scene) — แก้ per บท
    ("20261204-cnt-loss-framed-hook-thai",
     f"{MASCOT}, standing beside a glowing holographic screen showing two video hook frames side by side, one dark loss-framed hook and one bright gain-framed hook, analytics charts background, dark tech studio"),
    ("20261204-cnt-one-receipt-per-claim",
     f"{MASCOT}, holding a long paper receipt with green checkmarks, stamping an evidence seal on floating social media post cards, audit desk background, cool blue light"),
    ("20261204-cnt-single-keyword-cta",
     f"{MASCOT}, pointing at one giant glowing golden comment bubble with a single keyword inside, minimal dark background with soft spotlight"),
]

def api(path, payload=None, timeout=20):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode() if payload else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

for slug, pos in JOBS:
    wf = dict(TPL)
    wf["3"]["inputs"]["prompt"] = pos + ", " + NOTXT
    wf["6"]["inputs"]["width"], wf["6"]["inputs"]["height"] = 608, 376
    wf["7"]["inputs"]["seed"] = random.randint(1, 2**31)
    wf["9"]["inputs"]["filename_prefix"] = "imagegen/" + slug
    pid = api("/prompt", {"prompt": wf}).get("prompt_id")
    print(f"[{slug}] render…", flush=True)
    out = None
    for _ in range(60):
        time.sleep(5)
        h = api(f"/history/{pid}")
        if pid in h and h[pid].get("outputs"):
            for node in h[pid]["outputs"].values():
                for im in node.get("images", []):
                    out = f"/home/lifetofree/ComfyUI-Shared/output/{im.get('subfolder','')}/{im.get('filename')}".replace("//", "/")
            break
    if not out:
        print(f"[{slug}] ❌ TIMEOUT"); continue
    dest = os.path.join(OUTDIR, f"{slug}-cover-606x370.jpeg")
    subprocess.run(["ffmpeg", "-y", "-i", out, "-vf", "scale=606:370", "-q:v", "2", dest], capture_output=True)
    print(f"[{slug}] ✓ {dest} ({os.path.getsize(dest)//1024} KB)", flush=True)
