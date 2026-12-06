---
name: image-to-clip
description: "Turn an image into a short MP4 — 3D turntable or zoompan."
version: 1.0.0
author: KhaoKlong (Hermes)
license: internal
metadata:
  hermes:
    tags: [3d, triposr, blender, ffmpeg, video]
    related_skills: [rakazo-ops]
---

# Image → short clip (คลิปสั้นจากรูปนิ่ง)

## When to Use
Owner ส่งรูปนิ่งมาพร้อมคำว่า ทำคลิป/คลิปสั้น — เลือกท่อก่อนลงมือ:
- วัตถุเดี่ยวพื้นเรียบ (มาสคอตยืนโชว์, สินค้า) → **ท่อ 3D**: TripoSR → Blender turntable
- ฉากเต็ม / ภาพประกอบหลายวัตถุ / มาสคอตในห้อง → **ท่อ 2.5D zoompan** — TripoSR กับฉากเต็มให้ mesh บิดเบี้ยวไม่รู้จริง (ยืนยันแล้วด้วยตา)
- parallax จริง (หน้าลอยหลังถอย) ต้องมี depth model — ยังไม่ติดตั้ง ถ้า owner สั่งให้ติดตั้ง depth-anything ผ่าน transformers ก่อน

## Setup (ครั้งเดียว อยู่ ~/tools3d — user-land ทั้งหมด ไม่มี sudo)
1. venv ต้อง python **3.11**: `uv venv venv3d --python 3.11` — python 3.14 ของระบบ build AI wheels ไม่ผ่าน
2. TripoSR: `git clone https://github.com/VAST-AI-Research/TripoSR` → `uv pip install torch` ก่อน → `uv pip install -r requirements.txt --no-build-isolation` โดย**ตัดบรรทัด torchmcubes ออกก่อน** (PyPI sdist build ไม่ผ่าน — ต้องการ torch ใน build env)
3. torchmcubes ใช้ fallback แทน: patch `tsr/models/isosurface.py` — import ครอบ try/except ImportError แล้วใช้ `skimage.measure.marching_cubes` (คุณภาพ mesh เท่ากัน ปลอด build)
4. `uv pip install onnxruntime "rembg[cpu]" scikit-image huggingface_hub` (rembg ตัวใหม่แยก onnxruntime เป็น extra — import แล้ว fail ถ้าไม่เพิ่ม)
5. Blender = tarball ทางการ `blender-4.2.3-linux-x64/` (apt ติด sudo password ให้เลี่ยง) — Cycles GPU headless วิ่งได้
6. โมเดล: `hf_hub_download('stabilityai/TripoSR','model.ckpt')` (~2GB)
7. torchmcubes เจอ error ต่อเนื่อง 3 ชั้น (torch ต้องมาก่อน → scikit-build-core → pybind11 CMake path) — fallback skimage ข้ามทั้งหมด

## ท่อ 3D — วัตถุเดี่ยว
- mesh: `CUDA_VISIBLE_DEVICES=1 ./venv3d/bin/python TripoSR/run.py IMG --output-dir OUT --model-save-format glb` (~2 นาที; mesh extract <1s) — run.py **ไม่มี** flag `--no-remove-background` (เวอร์ชันนี้)
- คลิป: `CUDA_VISIBLE_DEVICES=1 ./blender-4.2.3-linux-x64/blender -b --python scripts/render_turntable.py -- mesh.glb out.mp4 96` — 96 เฟรม = 4 วิ @24fps, 1080², Cycles GPU 48 samples denoised, พื้นหลัง teal ตรงแบรนด์

## ท่อ 2.5D — ฉาก/ภาพประกอบ (เร็ว, คงภาพต้นฉบับ)
ffmpeg -y -i IMG -vf "scale=2700:-2,zoompan=z='1+0.12*on/120':x='iw/2-(iw/zoom/2)+40*on/120':y='ih/2-(ih/zoom/2)':d=120:s=1080x1080:fps=24,format=yuv420p" -c:v libx264 -preset slow -crf 18 OUT.mp4

## QC ก่อนส่งทุกครั้ง (ห้ามข้าม)
ffmpeg ดึงเฟรมกลางมาดูด้วยตา: `ffmpeg -i OUT.mp4 -vf "select=eq(n\,48)" -vframes 1 f.png` — รอบแรก mesh เป็ดออกมาเป็นก้อนขาวบิด ๆ จับได้เพราะ QC นี้ ถ้าเป็นก้อน = สลับไปท่อ 2.5D ทันที อย่าส่งของเสียให้ owner เลือก

## GPU discipline
GPU0 = llama-server ตันตลอด; ใช้ **GPU1** เท่านั้น (`CUDA_VISIBLE_DEVICES=1`) — GPU1 แชร์กับ ComfyUI อย่ารันชนกับ gen ภาพหนัก
