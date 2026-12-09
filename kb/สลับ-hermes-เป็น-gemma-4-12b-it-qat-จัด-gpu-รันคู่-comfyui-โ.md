---
title: สลับ Hermes เป็น Gemma-4-12B-it-qat + จัด GPU — รันคู่ ComfyUI โดยไม่แย่ง VRAM
status: active
category: tech
tags: llm, llama-cpp, gemma, comfyui, gpu, vram, hermes
source: local: STATE.md 2026-08-28/30
created: 2026-08-30
updated: 2026-12-09
---

# สลับ Hermes เป็น Gemma-4-12B-it-qat + จัด GPU — รันคู่ ComfyUI โดยไม่แย่ง VRAM

Recipe เปลี่ยน Hermes จาก Qwen3.8-27B (split 2 GPU) เป็น Gemma-4-12B-it-qat บน GPU 1 ตัวเดียว พร้อมล็อก ComfyUI + Unsloth Studio ให้ GPU 0 — เครื่องนี้ (2x RTX 5060 Ti 16GB) รัน LLM agent คู่ image generation ได้โดยไม่แย่ง VRAM กัน

- หมวด: tech
- แท็ก: llm, llama-cpp, gemma, comfyui, gpu, vram, hermes
- แหล่งที่มา: local: STATE.md 2026-08-28/30
- สถานะ: active
