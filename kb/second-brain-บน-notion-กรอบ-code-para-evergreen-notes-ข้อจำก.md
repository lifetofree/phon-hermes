---
title: Second Brain บน Notion — กรอบ CODE/PARA/Evergreen Notes + ข้อจำกัด API ของ Notion + AI agent ที่ใช้ฐานความรู้
status: active
category: tech
tags: reference, agents, ai, rakazo, notion
source: https://fortelabs.com/blog/basboverview/
created: 2026-11-20
updated: 2026-12-09
---

# Second Brain บน Notion — กรอบ CODE/PARA/Evergreen Notes + ข้อจำกัด API ของ Notion + AI agent ที่ใช้ฐานความรู้

Second brain ที่ใช้ได้จริงไม่ได้เกิดจากมีข้อมูลเยอะ แต่เกิดจาก 3 ชั้น: โครงสร้าง (PARA ของ Tiago Forte + Evergreen Notes ของ Andy Matuschak), มีคนใช้จริง (หลักการ You Only Know What You Make), และมี loop ที่ดึงข้อมูลกลับมา (CODE: Capture → Organize → Distill → Express) — ส่วน Notion เป็นได้แค่ไหน: เป็น capture/organize layer ที่ดี และเป็นที่ที่ agent เข้าถึงได้ผ่าน MCP (Remote Notion MCP มี semantic search + อ่าน/แก้ page เป็น Markdown + OAuth + เคารพสิทธิ์ราย user) แต่มีข้อจำกัดที่วัดได้จากเอกสารทางการ: rate limit ต่อ connection 180 req/นาที (Business/Enterprise 600), query data source มีลิมิตแยก ~3 req/วินาที, และมี per-workspace limit ที่ทุก connection ใช้ร่วมกัน — Free workspace ที่มีสมาชิกมากกว่า 1 คน มีโควตา 1,000 lifetime blocks และการลบบล็อกไม่คืนโควตา (เขียนที่ผิดแบบได้ HTTP 403) — relation เป็น one-way โดย default และ search API ค้นด้วยชื่ออย่างเดียว (เอกสารเตือน: ดู search limitations ก่อนใช้ผลลัพธ์เป็น inventory) — ข้อสรุปเชิงตีความ: คุณไม่จำเป็นต้องมี Notion แต่ต้องมีโครงสร้างที่บังคับให้ capture เป็น atomic note, ต้องมีคน distill และ express เป็นงานจริง, และต้องมี agent/automation ที่ดึงข้อมูลกลับเข้าระบบ

- หมวด: tech
- แท็ก: reference, agents, ai, rakazo, notion
- แหล่งที่มา: https://fortelabs.com/blog/basboverview/
- สถานะ: active
