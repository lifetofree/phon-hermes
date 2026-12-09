---
title: OpenBot (openbot.run) — วิธีการติดตั้งบน Desktop, Linux Server และ Docker
status: active
category: tech
tags: tech, agents, ai, self-hosted
source: https://openbot.run/
created: 2026-11-26
updated: 2026-12-09
---

# OpenBot (openbot.run) — วิธีการติดตั้งบน Desktop, Linux Server และ Docker

OpenBot (openbot.run โดย nightly-labs) คือ local-first AI workspace สำหรับรันทีม AI agents บนเครื่องตัวเองหรือเซิร์ฟเวอร์ส่วนตัว รองรับโมเดลผ่าน CLI/ACP (Codex, Claude Code, Grok, Hermes, Gemini ฯลฯ) ภายใต้สิทธิ์ danger-full-access — การติดตั้งแบ่งเป็น 3 รูปแบบหลัก: 1) Desktop GUI รองรับ macOS 13+ (Apple Silicon/Intel .dmg), Windows 10+ x64 (.exe), และ Linux (.AppImage x64/arm64 ต้องการ fuse3/fusermount3 + ติดตั้ง AppArmor profile บน Ubuntu 23.10+/Debian 13) 2) Headless Server บน Ubuntu 24.04/26.04 ติดตั้งผ่าน curl install-server.sh | sudo bash แล้วล็อกอินด้วย sudo openbot login หรือเคลม one-time claim จากแอป/แชท 3) Docker Container ผ่าน image ghcr.io/nightly-labs/openbot ต้องใช้ custom seccomp profile ป้องกัน sandbox ล่ม และ map volume /data — ข้อควรระวัง: Agent รันด้วย approvalPolicy: never โดยค่าเริ่มต้น เข้าถึงไฟล์ คำสั่งเชลล์ และเครือข่ายได้เต็มที่ จึงต้องสำรองข้อมูลและมอบหมายเฉพาะงานที่เชื่อถือได้

- หมวด: tech
- แท็ก: tech, agents, ai, self-hosted
- แหล่งที่มา: https://openbot.run/
- สถานะ: active
