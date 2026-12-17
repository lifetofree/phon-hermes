# SYSTEM RECOVERY — ไฟล์ตั้งค่าจำเป็นของ PHON-SERVER
> จุดประสงค์: เครื่องพัง/ย้ายเครื่อง → restore ต่อได้จากไฟล์ชุดนี้ (update ล่าสุด 17 ธ.ค. 2026)

## ไฟล์ในชุดนี้
| ไฟล์ | ติดตั้งไปที่ | หน้าที่ |
|---|---|---|
| `systemd/unsloth-studio.service` | `~/.config/systemd/user/` | เสิร์ฟ Qwen4-35B ผ่าน Unsloth Studio :8081 (bind 0.0.0.0, GPU0 เท่านั้น) |
| `systemd/vision-proxy.service` | `~/.config/systemd/user/` | proxy :8082 — แปลง file:// รูปเป็น base64 + ฉีด key → studio |
| `systemd/unsloth-qwen4-load.service` | `~/.config/systemd/user/` | oneshot — โหลด Qwen4 เข้า studio หลังบูทอัตโนมัติ |
| `systemd/llama-server.service` | `~/.config/systemd/user/` | gemma-12B :8080 (**ปิดอยู่/disabled** — เปิดคืนเมื่อต้องการ) |
| `openbot/compose.yaml` + `seccomp.json` | `~/openbot-real/` | OpenBot container (มี HF_HUB_OFFLINE=1 กันโหลดโมเดลเอง) |
| `scripts/quota_watch.py` | `~/.hermes/scripts/` | cron 08:10 — รายงาน quota รายวัน (job eaf4dca698bb) |
| `scripts/session_rotator.py` + `_daily.sh` | `~/.hermes/scripts/` | reset session ตามสถานะ 🏁/📥/🟦 + fallback 03:00 (jobs edd32cea9061 / 060d8f6ea583) |
| `scripts/vision_proxy.py` | `~/.hermes/scripts/` | ตัวจริงที่ vision-proxy.service เรียก (อ่าน key จาก ~/.unsloth/studio/auth/) |
| `scripts/unsloth-qwen4-load.sh` | `~/.hermes/scripts/` | สั่ง studio โหลดโมเดล (ctx 117248) |
| `scripts/wait-for-cuda.sh` | `~/.hermes/scripts/` | รอ GPU พร้อมก่อนเริ่ม LLM units |

## ลำดับ restore เครื่องใหม่
1. NVIDIA driver + modules ตรง kernel (ดู skill `phon-server-ops`) — ไม่มี module = GPU มืดทั้งระบบ
2. เช็ค ufw + tailscale: `sudo ufw allow in on tailscale0` + `sudo systemctl restart tailscaled` (เคสจริงต้องทำทั้งสอง)
3. `docker compose up -d` ที่ `~/openbot-real/` (OpenBot + HF_HUB_OFFLINE)
4. ติดตั้ง Unsloth Studio: `curl -fsSL https://unsloth.ai/install.sh | sh` (เก็บ venv ที่ ~/.unsloth/studio) → เอา unit `unsloth-studio` + `unsloth-qwen4-load` ไป `~/.config/systemd/user/` → daemon-reload → enable --now (Qwen4 โหลดเอง, ctx 117248)
5. unit `vision-proxy` → enable --now
6. models: Qwen4 = `~/models/qwen4-35b/UD-Q3_K_XL/` (30GB) · อ้างจาก studio API key `~/.unsloth/studio/auth/hermes_api_key`
7. cron ใน Hermes: quota-watch (08:10) · session-rotator watch (*/10) + daily (03:00) · เตือน OpenRouter (6/8 ม.ค. — ถ้ายังไม่ยกเลิก OpenCode)

## ข้อจำกัดที่ระบบนี้ยอมรับไว้
- Qwen4 บน llama.cpp ปกติ = พัง (บั๊ก Qwen4 support) — ต้องใช้ unsloth build เท่านั้น
- OpenBot ส่งรูปเป็น file:// เสมอ — ต้องมี vision-proxy ไม่งั้นโมเดลอ่านรูปไม่ได้
- provider secret ใน openbot-custom-providers-v1.json = เข้ารหัส แก้มือไม่ได้ ต้องผ่าน UI
- กฎ identity ปก: แว่นดำกลม + หมวกแดงกลับหลัง ทุกปก (AW-BRIEF + IG-BRIEF บังคับแล้ว)
