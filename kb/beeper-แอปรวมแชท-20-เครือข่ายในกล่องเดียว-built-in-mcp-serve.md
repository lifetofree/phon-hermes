---
title: Beeper — แอปรวมแชท 20+ เครือข่ายในกล่องเดียว + built-in MCP server ให้ AI agent อ่าน/ส่งแชทบนเครื่อง
status: active
category: tech
tags: ai, agents, mcp, self-hosted, reference, tech
source: https://developers.beeper.com/desktop-api/mcp
created: 2026-12-17
updated: 2026-12-20
---

# Beeper — แอปรวมแชท 20+ เครือข่ายในกล่องเดียว + built-in MCP server ให้ AI agent อ่าน/ส่งแชทบนเครื่อง

Beeper คือแอปรวมแชท (unified inbox) จาก Automattic ที่รวม WhatsApp, Telegram, Signal, Instagram, Messenger, Discord, Slack, LINE, WeChat, Threads, X, Reddit, Snapchat, Google Messages, iMessage (macOS) ฯลฯ มากกว่า 20 เครือข่ายไว้ในแอปเดียว ใช้ได้บน macOS, iOS, Android, Windows, Linux, ChromeOS — เชื่อมได้ 2 แบบ: On-device (ต่อตรงจากเครื่อง ข้อมูลแชทไม่เก็บบน server ของ Beeper) หรือ Beeper Cloud (ต่อผ่าน server ของ Beeper แชทขึ้นครบทุกอุปกรณ์) — แผนฟรี = 1 บัญชีต่อเครือข่าย สูงสุด 5 บัญชี, Beeper Plus $9.99/เดือน (10 บัญชี, 3 บัญชี/เครือข่าย, Merged Chats, Send Later, Incognito, AI in Chats) และ Plus Plus $49.99/เดือน (ไม่จำกัด) — จุดสำคัญสำหรับสาย AI agent: Beeper Desktop มี Desktop API + built-in MCP server ในตัวที่ http://localhost:23373/v0/mcp (เปิดให้ทุกคนใช้บน stable ตั้งแต่ v4.1.169 ก.ย. 2025 และเพิ่ม tools ใน v4.3.326 พ.ย. 2026) ยืนยันตัวตนด้วย OAuth หรือ Bearer token แยก read-only กับ write และมีวิธีต่อให้ Claude Code, Claude Desktop, Cursor, VS Code, Codex — ข้อจำกัดหลัก: server รันอยู่บนเครื่องและเปิดเฉพาะตอน Beeper Desktop ทำงาน, agent ที่อยู่ cloud ต้องเปิด Remote Access + Cloudflare Tunnel ซึ่งเสี่ยงเปิดประวัติแชทออก internet, token แบบ write ทำแทนเราได้ทุกอย่าง และข้อความในแชทเป็นข้อความจากคนอื่นจึงเสี่ยง prompt injection ถ้าไม่เปิด approval prompt — เจาะลึก 18 ธ.ค. 2026: built-in MCP เป็น Streamable HTTP เท่านั้น (SSE เลิกแล้วตาม breaking change), search เป็น keyword literal ไม่ใช่ semantic, ผล message search cap 20 ต่อหน้า, แยก read-only/write token, ช่องทางทางเลือกเพิ่ม @beeper/desktop-mcp (Code Mode open-source รัน TypeScript ใน sandbox) และ @beeper/mcp-remote (stdio proxy) — รวมถึง Beeper CLI 'beeper' ตัวใหม่ (github beeper/cli, ม.ค. 2026, agent-shaped: --json/read-only/rpc/webhooks, self-host Beeper Server ได้)

- หมวด: tech
- แท็ก: ai, agents, mcp, self-hosted, reference, tech
- แหล่งที่มา: https://developers.beeper.com/desktop-api/mcp
- สถานะ: active
