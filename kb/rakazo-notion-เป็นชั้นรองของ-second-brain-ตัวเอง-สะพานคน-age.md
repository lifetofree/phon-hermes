---
title: Rakazo + Notion เป็นชั้นรองของ Second Brain ตัวเอง — สะพานคน↔agent + 5 ทางที่ agent ดึงข้อมูลกลับมาได้จริง
status: active
category: tech
tags: reference, ai, agents, rakazo, notion
source: https://rakazo.com/docs/routines.md
created: 2026-11-20
updated: 2026-12-09
---

# Rakazo + Notion เป็นชั้นรองของ Second Brain ตัวเอง — สะพานคน↔agent + 5 ทางที่ agent ดึงข้อมูลกลับมาได้จริง

Second Brain ของตัวเองไม่ได้เกิดจากที่เก็บข้อมูลเยอะ แต่เกิดจาก 3 ชั้น: โครงสร้าง (Evergreen Notes: atomic, concept-oriented, densely linked — Andy Matuschak), มีคนใช้จริง (Forte: “You Only Know What You Make”) และมี loop ที่ดึงข้อมูลกลับมา (Forte CODE: Capture → Organize → Distill → Express) — ในวงนี้ Rakazo คือ “สะพาน”: บอทต่อ Notion ได้ 3 ทาง (app ใน catalog / MCP server / OpenAPI-GraphQL) และสร้าง loop ได้ด้วย routine ที่ trigger เป็น schedule, “เมื่อมีอะไรเปลี่ยน” (ไฟล์ในคอม, output ของคำสั่ง, หรือ tool ของแอปที่ต่อไว้), webhook, Git event, อีเมล และ Slack — Notion เป็นได้แค่ไหน: เป็น capture/organize + ที่แชร์กับคนหลายคน + ผิวให้ agent อ่าน/เขียนเป็น Markdown ผ่าน POST/GET/PATCH /v1/pages…/markdown (เอกสารเขียนตรง ๆ ว่าเหมาะกับ “agentic systems”) แต่มีข้อจำกัดที่วัดได้: 180 req/นาทีต่อ connection (600 บน Business/Enterprise), ~3 req/วินาทีสำหรับ query data source, โควตาร่วมทั้ง workspace, Free multi-member มี 1,000 lifetime blocks (ลบไม่คืนโควตา → เขียนที่ผิดแบบได้ 403), relation เป็น one-way โดย default, search API ค้นด้วยชื่ออย่างเดียว (เอกสารเตือนอย่าใช้ผลเป็น inventory), export เป็น snapshot ทางเดียว (หน้า non-database → .md, full-page database → CSV + .md ต่อ subpage, callout → HTML) → จุดตัดสินใจคือ Notion = point รอง (คนหลายคนเห็นของเดียวกัน + agent เขียนกลับได้ + สิทธิ์ราย user + version history) ส่วน point หลักควรเป็นไฟล์ plain text ที่เราคุมเอง (Obsidian: “notes as Markdown-formatted plain text files in a vault… a folder on your local file system”) เพราะ grep/diff/ย้ายเครื่องได้ ไม่มีโควตา API และไม่มี lock-in — และเส้นทางที่ agent ดึงข้อมูลกลับมาใช้ได้จริงมี 5 ทางพร้อมตัวอย่างจริง: Notion API/MCP, Obsidian Local REST API (MCP ในตัว, patch เฉพาะส่วน, ค้น JsonLogic, event stream SSE), Logseq ผ่าน local HTTP API (เขียนแยก namespace byAgent/, audit trail ลง journal, verified queries เป็น tool), Logseq DB version อ่านตรงจาก db.sqlite (read-only by construction, ใช้ได้แม้ Logseq ปิด, แนบรูปให้ agent เห็น แต่ format ไม่มีสเปก → ล้มแบบเงียบ) และ filesystem+git — loop ที่มีหลักฐานว่าใช้ได้จริงคือ nightly agent อ่านลิงก์ใน reading list แล้วเขียน structured summary ลงหน้านั้น + ทุกการเขียนมี audit line ใน journal ให้คนรีวิวตอนเช้า

- หมวด: tech
- แท็ก: reference, ai, agents, rakazo, notion
- แหล่งที่มา: https://rakazo.com/docs/routines.md
- สถานะ: active
