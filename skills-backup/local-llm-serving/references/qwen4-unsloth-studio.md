# Qwen4-35B + Unsloth Studio (บทเรียน 2026-12-16)

## llama.cpp ห้ามใช้กับ Qwen4 (ยืนยัน 2 ครั้ง)
- v1.1.1-dev b13362 และ v1.2.0-dev b13368: prompt ยาว 25-37K tok crash `CUDA error: invalid argument` ใน 2-3 วิ + vision crash ทุกทาง (mmproj F16/Q8, GPU/CPU)
- ไม่ใช่เรื่อง slot/context/quant — สรุป = bug ฝั่ง Qwen4 support ของ llama.cpp ทางการ รอ upstream fix ก่อนลองซ้ำ

## Unsloth Studio = runtime ปัจจุบัน
- ติดตั้งผ่าน install script ทางการของ unsloth.ai (ดู docs; ขั้นตอนรันโดยพรเท่านั้น) — engine เป็น build ของ unslothai เอง รองรับ UD quant + n-gram engram ตั้งแต่เกิด
- unit `unsloth-studio` port 8081 — **ต้องจำกัด CUDA ที่ GPU0 เดียว** (ปล่อยเห็น 2 GPU มันยึด GPU1 ~15GB แทบ OOM ComfyUI) + unit `unsloth-qwen4-load` (oneshot ยิงโหลดโมเดลหลังบูท)
- โหลดโมเดล: POST /api/inference/load พร้อม model_path ชี้โฟลเดอร์ UD-Q3_K_XL + **max_seq_length 117248** (ยกจาก 65536 เพราะ session สะสมของ agent ยิง prompt 65-75K ล้นจริง; VRAM ยังจุ ~15GB บน GPU0 เพราะ gemma ปิดแล้ว) · ผลจริง: ผ่าน prompt ยาว 37K / vision ปกจริง 1.1MB / gen ~50-105 tok/s (สั้น↔context ยาว) / prefill ~3.5K tok/s / vision 14-31 วิ/ภาพ · auto-load script (unsloth-qwen4-load.sh) ใช้ค่า 117248 ให้ตรงกัน
- auth headless: bootstrap password ปริ้นครั้งเดียวตอน install (หาย = ใช้ subcommand reset-password — CLI gen รหัสใหม่ให้ + revoke session/key เก่า) · จากนั้น login ด้วย username `unsloth` → สร้าง API key → ใช้ Bearer กับ /v1/* (OpenAI-compatible)
- key ของระบบเราเก็บที่ ~/.unsloth/studio/auth/hermes_api_key

## Runtime architecture: studio เป็นเจ้าของ process server (อ่านตรงนี้ก่อนแก้ flag)
- **studio เป็น parent ของ llama-server ตัวจริง** — flag ของ server ไม่อยู่ใน unit file และไม่อยู่ในโน้ต: แหล่งความจริงเดียวคือ cmdline ของ process ที่ serve จริง → `pgrep -a llama-server` แล้วอ่าน `/proc/<pid>/cmdline` (แยกด้วย `tr '\0' '\n'`) ก่อนสรุปค่า parallel/-c ทุกครั้ง (unit description ของ server ตัวเก่าเคยทำให้เข้าใจผิดว่า parallel=1 ทั้งที่ stack นี้รัน `--parallel 2` มาตลอด)
- llama-server ตัวจริงฟัง **port แบบ dynamic** (`--port 43841`-class เปลี่ยนทุกครั้งที่โหลดใหม่) — client ทุกตัวยิงเข้า studio :8081 เสมอ (key: ~/.unsloth/studio/auth/hermes_api_key; OpenBot ยิงผ่าน vision-proxy :8082 เพราะต้องแปลง file:/// เป็น base64) — **ห้าม hardcode port ตัวจริงในสคริปต์/health check**: derive จาก live cmdline ทุกครั้ง ไม่งั้นพังทุกครั้งที่โหลดโมเดลใหม่
- `--spec-type draft-mtp` (speculative decoding) เป็นส่วนหนึ่งของ speed ที่วัดได้ — ห้ามถอดเพื่อลด memory
- ตัวเลข capacity ปัจจุบัน (พื้นฐานตัดสินใจขยาย pool): GPU0 15.0/16.3GB (llama-server ถือ ~14.8GB), GPU1 ว่าง ~16GB, RAM 61GB (available ~27GB), RSS ของ llama-server ~29GB (MoE experts อยู่ RAM)

## KV pool semantics: `--kv-unified` = pool รวม ไม่ใช่ต่อ slot
- stack นี้รัน `--kv-unified` + `-c/--fit-ctx 117248` → 117K คือ **pool KV ก้อนเดียวที่ทุก slot แช่ร่วมกัน** (ไม่ใช่ 117K ต่อ slot) — session ที่วิ่งพร้อมกันจึงแย่ง "กำลัง pool" ไม่ใช่แย่ง slot: ตัวที่ call ทีหลังต้องรอจน pool ว่าง → ช้าขึ้นแบบวัดได้ (step ของ agent งานสั้น: 0.2-0.8 นาทีเมื่อวิ่งคนเดียว แต่หลายนาทีเมื่อ agent เขียนยาวถือ pool อยู่) — **การแชร์ resource ก้อนเดียวทำให้ทั้งคู่ช้าลงพร้อมกัน ไม่ใช่ตัวหนึ่งเร็วขึ้นอีกตัวช้าลง**
- สรุป: ถ้าเจออาการ "call ที่สองช้าผิดปกติเมื่อ call แรกกำลังวิ่ง" บน stack นี้ — ทางแก้คือ**ขยาย pool** ไม่ใช่ขยับ `--parallel`
- recipe ขยาย pool บนเครื่องนี้: ขยับ `-c/--fit-ctx` (117248 → ~240000) **คู่กับ `--cache-ram`** (8192 → 16384) ให้ KV ล้นไป RAM แทน GPU — GPU0 คงเดิม ~14.8GB ไม่ต้อง tensor-split · **ค่า pool อยู่ 2 ที่**: flag ของ server และ `max_seq_length` ใน auto-load script (unsloth-qwen4-load.sh) — แก้ไม่ครบคู่ = session misfit · apply ผ่าน studio แล้ว restart unit ช่วงไม่มี image-gen (ComfyUI ใช้ GPU ระเบิดช่วง gen)

## Slot/pool lifecycle watcher (ให้ pool ไม่อุดตัน)
- `llama-clear-slots-watch.timer` (ทุก 1 นาที) รัน `~/scripts/llama-clear-slots.sh --if-over 65` — เช็ด idle slot context ทิ้งเมื่อ pool ใช้เกิน 65% (slot-save-path เก็บสำรองไว้ก่อนเช็ด)
- ถ้า watcher ตาย (loop `slots parse error: Expecting value`) = idle KV ไม่เคยถูกปลดปล่อย → pool ติดเต็ม → การชนคิวยิ่งรุนแรงขึ้น — สาเหตุที่พบบ่อย: สคริปต์ยิง query ไป port เก่า/hardcode ที่ไม่ตอบ JSON แล้ว (port dynamic) → แก้โดย derive port จาก live cmdline ไม่ใช่ literal

## บทเรียนติดตั้ง/auth เพิ่มเติม (รอบรีบูต kernel-48)
- ตัวติดตั้งแบบ piped (`UNSLOTH_INSTALL_SYSTEMD=true ... | sh`) **ไม่ได้สร้าง systemd unit ให้** แม้ตั้ง env แล้ว — ต้องเขียน unit เอง (`unsloth-studio` + oneshot `unsloth-qwen4-load` ยิง POST /api/inference/load หลังบูท — ยืนยันแล้วว่าบูทจริงแล้วโหลดเองได้)
- **ห้าม pipe output ตัวติดตั้งผ่าน `tail`** — bootstrap password ปริ้นกลาง stream แล้วหายทันที; ไฟล์ ~/.unsloth/studio/auth/.bootstrap_password เป็น binary ไม่ใช่รหัสจริง (ห้ามลองใช้) — ทางแก้ = `unsloth studio reset-password` (run แบบ pty, CLI gen รหัสใหม่และ echo ใน log)
- login admin ใช้ **POST /api/auth/login {username:'unsloth', password}** — ไม่ใช่ /api/auth/desktop-login (401 เสมอ ตัวนั้นสำหรับ desktop secret); ข้อความ 401 ของ /api/auth/login เองบอกคำสั่ง reset อยู่แล้ว อ่านก่อนเดา
- สร้าง API key: POST /api/auth/api-keys (Bearer access_token) — **full secret โชว์เฉพาะใน response การสร้าง** (field `key`) — list เห็นแค่ prefix; parse response ผิด = key สร้างแล้วแต่เก็บไม่ได้ ต้องสร้างใหม่
- **bind ต้อง 0.0.0.0** — `-H 127.0.0.1` ทำให้ container ยิงผ่าน 172.17.0.1:8081 Connection refused (llama.cpp เดิม bind 0.0.0.0 ไงเลยไม่เคยเจอ); /v1/* ยังต้อง Bearer key ทุก call จึงรับความเสี่ยง LAN บ้านได้
- **restart unit = โมเดลหายทุกครั้ง** — ต้อง POST /api/inference/load ใหม่ (oneshot loader ยิงเฉพาะตอนบูท); โหลดซ้ำเร็วมาก (~RAM cache — ready 100 ภายใน poll แรก)
- provider ฝั่ง OpenBot: **ห้ามแก้ `secret` ใน openbot-custom-providers-v1.json ด้วยมือ** — safeStorage ถือว่าค่าที่เขียนลงได้ (plaintext) เป็น blob เข้ารหัส ถอดแล้วได้ key เสีย → ปลายทาง 401 `Invalid token payload` ทันที; key ต้องวางผ่าน UI (Settings → Custom Providers) เท่านั้น ส่วน baseUrl/models แก้ในไฟล์ได้ปลอดภัย · owner สร้าง provider **`local-unsloth`** ผ่าน UI แล้ว — baseUrl ชี้ **vision-proxy :8082** (http://172.17.0.1:8082/v1) ไม่ใช่ 8081 ตรง เพราะ OpenBot ส่งรูปเป็น file:///data/outbox/... ซึ่ง llama-server ดึงเองไม่ได้ — proxy (unit `vision-proxy`, script ~/.hermes/scripts/vision_proxy.py) แปลงเป็น base64 + ฉีด key แล้ว forward เข้า studio; ลบ `local-qwen` ตัวเก่า (secret พัง) ทิ้งกันหยิบผิด
- ผล production แรก (ยืนยันแล้ว): QC Vision อ่านรูปปกจริง output 1,018 tok (ฟรี) · AW เขียนบทเต็ม 48.2K tok (ฟรี) และบทผ่าน Critic (deepseek) ขึ้น 🏁 พร้อมโพสต์ตรงโดยไม่ถูกส่งกลับ · gemma/llama-server disabled — unsloth เป็น local server หลักของเครื่อง

## Ubuntu HWE gotcha: kernel ใหม่ = GPU มืดทั้งเครื่อง
- driver NVIDIA ติดตั้งแบบ per-kernel package (linux-modules-nvidia-595-open-<kver>) — รีบูตเข้า kernel ที่ยังไม่มี package นี้ → nvidia-smi ล่มทั้งระบบ
- unattended-upgrades มัก **kept back** ไม่ติดตั้งให้เอง — ต้องติดตั้ง package ชัด ๆ ด้วย apt (สิทธิ์ root — พรรัน) แล้วรีบูตซ้ำ
- agent รันโหนดนี้ไม่ได้: ไม่มี sudo และคำสั่งปิด/รีสตาร์ทเครื่องถูก blocklist ถาวร — เตรียมคำสั่งให้พร + เฝ้าตรวจหลังบูทแทน
