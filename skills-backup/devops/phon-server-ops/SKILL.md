---
name: phon-server-ops
description: "Boot ops: nvidia kernel modules, ufw+tailscale, LLM units"
---
# PHON-SERVER ops (บทเรียนจริง 16 ธ.ค. 2026)

## หลัง apt อัปเดต kernel + รีบูต
- เช็ค `uname -r` เทียบ `dpkg -l | grep linux-modules-nvidia` — ถ้า kernel ใหม่ไม่มี module → GPU มืดทั้งเครื่อง (nvidia-smi fail, unsloth-studio ค้างที่ wait-for-cuda ตลอด)
- แก้: `sudo apt install linux-modules-nvidia-595-open-<kver>-generic linux-modules-nvidia-595-open-generic-hwe-26.04 && sudo reboot`
- unattended-upgrades มัก "kept back" ไม่ติดตั้งให้เอง — รอไม่ได้ ต้องรันเอง
- agent ห้ามสั่ง reboot/shutdown (hard blocklist) — ให้ owner รันเองเสมอ

## SSH ผ่าน Tailscale timeout หลังรีบูต (ufw กั้น tailscale0)
- ตรวจแยก interface: `bash -c 'echo > /dev/tcp/100.73.21.109/22'` — localhost/LAN ✅ แต่ tailscale-IP ❌ = firewall กั้นเฉพาะ tailscale0
- แก้: `sudo ufw allow in on tailscale0` **และ** `sudo systemctl restart tailscaled` — เคสจริงต้องทำทั้งสองข้อถึงหาย
- workaround ชั่วคราว: SSH ผ่าน LAN IP ตรง (server = 192.168.1.148, Mac = 192.168.1.63 วิฟิเดียวกัน)
- server MagicDNS: phon-server.scorpion-tint.ts.net (100.73.21.109) — อย่าสับสนกับ 100.107.249.87 ซึ่งเป็น IP ของ MacBook

## Service layout
- unsloth-studio (user unit) :8081 — ต้อง bind 0.0.0.0 ไม่งั้น container (172.17.0.1) ยิงไม่ถึง; GPU0 เท่านั้น (CUDA_VISIBLE_DEVICES=0) ถ้าปล่อยทั้งสองการ์ดมันยึด GPU1 ~14 GB จน ComfyUI แทบ OOM; ctx โหลดที่ 117248 (เพดาน VRAM ปัจจุบัน — native โมเดลถึง 1M ถ้าวันหน้าเพิ่ม RAM/GPU) — อัปเดตค่า ctx ใน unsloth-qwen4-load.sh ให้ตรง unit ทุกครั้งที่เปลี่ยน
- vision-proxy (user unit) :8082 — ยืนอยู่หน้า studio: แปลง `file:///data/outbox/...` ใน image_url เป็น base64 + ฉีด Authorization จริง แล้ว forward ไป 8081; OpenBot (pi) ส่งรูปเป็น file:// เสมอ และ llama-server ดึง file:// เองไม่ได้ — ไม่มี proxy = รูปหลุด โมเดลตอบว่าอ่านรูปไม่ได้ (ตอบถูกตามที่เห็น ไม่ใช่โมเดลพัง)
- unsloth-qwen4-load (oneshot) — โหลด Qwen4 ให้ studio หลังบูทอัตโนมัติ
- llama-server (gemma) — ปิด + disabled (unit ยังเก็บ config ไว้เปิดคืนได้)
- GPU1 = ComfyUI (Z-Image Turbo) เฉพาะที่ — ห้าม service LLM อื่นยึด
- gen speed ปัจจุบัน: gen ~50-105 tok/s (สั้น→ยาว) · prefill 10K ≈ 3 วิ · vision รูปเต็ม 1.6MB ≈ 15-30 วิ

## Qwen4 runtime facts
- Qwen4-35B รันได้เฉพาะ Unsloth Studio (unslothai build ของ llama.cpp) — llama.cpp ปกติ crash กับ Qwen4 ทั้ง text ยาวและ vision ทุกทางที่ลอง; อย่าเสียเวลา debug llama.cpp ปกติอีก
- VLM เสริมของ pi runtime (vision-describe tool) พยายามโหลด Qwen2.5-VL-3B จาก HF เองลง /tmp ของ container — กันด้วย `HF_HUB_OFFLINE=1` ใน compose ของ OpenBot แล้ว; อย่าลบ env นี้ถ้าไม่ได้ตั้งใจให้ VLM ตัวนี้กลับมา
- recovery ทั้งชุด (units + compose + scripts + ลำดับ restore) อยู่ที่ `~/hermes-agent/system-recovery/` (git-backed) — เครื่องพัง/ย้ายเครื่องอ่าน README.md ในนั้นก่อน

## OpenBot custom provider secret
- OpenBot เข้ารหัส secret ที่ rest — แก้ `secret` ใน openbot-custom-providers-v1.json ด้วย plaintext จะยิง key เสียออกไป → 401 ทันทีจาก provider ปลายทาง (เคสจริง: studio 8081)
- วิธีถูก: วาง key ผ่าน UI (Settings → Custom Providers) — baseUrl แก้ในไฟล์ได้ ปลอดภัย