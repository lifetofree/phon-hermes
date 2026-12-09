---
title: Rakazo × Google MCP — เชื่อม Gmail/Drive/Calendar/BigQuery ผ่าน MCP: server ทางการตัวไหนมีจริง, วิธีเชื่อม, ข้อควรระวัง
status: active
category: tech
tags: reference, ai, agents, rakazo, mcp
source: https://developers.google.com/workspace/guides/configure-mcp-servers
created: 2026-11-22
updated: 2026-12-09
---

# Rakazo × Google MCP — เชื่อม Gmail/Drive/Calendar/BigQuery ผ่าน MCP: server ทางการตัวไหนมีจริง, วิธีเชื่อม, ข้อควรระวัง

Google มี MCP server ทางการ 2 ตระกูล — Workspace (Gmail/Drive/Docs/Sheets/Slides/Calendar/Chat/People/Classroom + Universal Search ที่ workspacemcp.googleapis.com) และ Google Cloud (BigQuery, Cloud Run, Cloud Storage ฯลฯ ที่ endpoint *.googleapis.com/mcp) — แต่ฝั่ง Workspace ยังอยู่ Developer Preview ต้องเป็นสมาชิกโปรแกรมก่อน — Rakazo เชื่อมได้ทั้ง remote MCP (Streamable HTTP/SSE + OAuth auto-register หรือใส่ client ID/secret เองที่ Advanced, redirect URI <origin>/mcp/oauth/callback) และ stdio MCP (ต้องเปิด MCP_STDIO_ENABLED + allowlist คำสั่ง + admin-only; ฝั่ง Google ต้องใส่ issuer accounts.google.com + access_type=offline&prompt=consent ไม่งั้นโดนถาม sign-in ทุกชั่วโมง) — ข้อควรระวังหลัก: MCP ซ้ำซ้อนกับ app connector ที่มีอยู่ (Gmail/Notion ฯลฯ 1,400+), token cost จาก tool จำนวนมาก (Rakazo ค้น tool เมื่อเกิน 20), scope ต้องเล็กที่สุด, gateway ที่มองเห็น data in-transit, stdio server รันด้วยสิทธิ์ API/worker — ทีมเราใช้ประโยชน์ตรง: Google Search/Docs วิจัย, AW ดึง Drive — ตรวจสด 22 พ.ย. 2026 ทุกแหล่ง · อัปเดต 23 พ.ย. 2026: อ่านหน้าเต็มครบทั้ง 14 แหล่งแล้ว (ยกระดับ S2/S5/S6/S7/S8/S12/S13/S14 จาก snippet เป็น fact-check จริง) · community google-workspace-mcp ถูก archive แล้วจึงไม่แนะนำ · issue #5391 ยัง open

- หมวด: tech
- แท็ก: reference, ai, agents, rakazo, mcp
- แหล่งที่มา: https://developers.google.com/workspace/guides/configure-mcp-servers
- สถานะ: active
