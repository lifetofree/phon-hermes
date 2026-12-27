# OpenCode Go setup (host PHON-SERVER, verified 2026-12-24)

## Working config
- CLI: `~/.opencode/bin/opencode` (v1.19.6)
- Config: `~/.config/opencode/opencode.jsonc` → `"model": "opencode-go/claude-haiku-5-5"` + agent build/plan ชี้ model เดียวกัน (agent override ทับ model หลักถ้าไม่ตั้ง)
- Auth: `~/.local/share/opencode/auth.json` ต้องมี **2 entries: `opencode` และ `opencode-go`** (type=api, key เดียวกัน)
- Key: JWT จาก OpenBot custom-provider "Kilo" (`/data/.config/OpenBot/provider-state/openbot-pi-endpoints-*/endpoints.json` field `apiKey` ใน container openbot-real-openbot-1) — ใช้สลับกันได้ ไม่ต้องสร้าง key ใหม่

## Gotchas (แต่ละอันทำให้เสียเวลาหลายรอบ)
1. **Prefix `opencode/...` = balance billing (ว่าง → error)** — ต้อง `opencode-go/...` จึงใช้โควตา Go Plus ($40)
2. `gemini-*-flash` สาย `opencode/` ทั้งหมดคิด balance ไม่ใช่ Go แม้จะเห็นใน `opencode models`
3. `claude-haiku-4-5` เคยถูกปิด model access ใน workspace — เปิดที่ https://opencode.ai/console/.../models (ฝั่ง owner)
4. Error "Unexpected server error" ของ `opencode run` มักหมายถึง model/billing เดิมพัง — log: `~/.local/share/opencode/log/opencode.log` (เช็คบรรทัด `stream providerID=... modelID=...`)
5. Go models ต้องมี session ID — `opencode run` ส่งให้เอง ใช้ได้ปกติ

## Go Go Plus model IDs ที่ใช้ได้ (สาย opencode-go/)
claude-haiku-5-5 ($15 limit, ถูกสุดของสาย Claude) · glm-5.3-flash · deepseek-v4.1-flash · qwen3.8-flash · กลุ่ม contributor ฟรี

## ทดสอบ connect
`opencode run "ทดสอบ ตอบสั้นๆ ว่าพร้อมทำงาน"` → ต้องได้ข้อความตอบกลับ ไม่มี UnknownError