#!/usr/bin/env python3
"""Render ปกบทความบน ComfyUI ตรง (ไม่ผ่าน fleet — ใช้เมื่อ IG bot สมอง = fleet สั่น) [owner อนุมัติ policy 4 ธ.ค.]
แก้ JOBS = (name, width, height, positive_prompt) ต่อบท · identity formula + กับดัก prompt ดู references/comfyui-and-fleet-health.md
"""
import json, random, time, urllib.request

BASE = "http://127.0.0.1:8190"   # port เช็คจาก pgrep -fa ComfyUI
CKPT = "sd_xl_base_1.0.safetensors"
IDENT = "a cute white duck mascot wearing a red backwards baseball cap on head and round black sunglasses over its eyes"
NEG = "blue cap, navy hat, red glasses, pink glasses, jacket, clothes, blurry, low quality, deformed, extra limbs, watermark, signature, text errors, cropped, worst quality, nsfw"

JOBS = [
 ("cover_example", 1152, 704,
  f"{IDENT}, pointing at a large glowing holographic screen, dark tech background, clean digital illustration"),
]

def api(path, payload=None, timeout=15):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode() if payload is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def render(name, w, h, pos):
    wf = {
      "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
      "2": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["1", 1]}},
      "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["1", 1]}},
      "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
      "5": {"class_type": "KSampler", "inputs": {"seed": random.randint(1, 2**31), "steps": 25, "cfg": 6.5,
            "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0,
            "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
      "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
      "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": name}},
    }
    pid = api("/prompt", {"prompt": wf}).get("prompt_id")
    for _ in range(120):
        time.sleep(5)
        h2 = api(f"/history/{pid}")
        if pid in h2 and h2[pid].get("outputs"):
            for node in h2[pid]["outputs"].values():
                for im in node.get("images", []):
                    return f"/home/lifetofree/ComfyUI-Shared/output/{im.get('subfolder','')}/{im.get('filename')}".replace("//", "/")
    return None

if __name__ == "__main__":
    for name, w, h, pos in JOBS:
        print(name, "→", render(name, w, h, pos) or "TIMEOUT")
