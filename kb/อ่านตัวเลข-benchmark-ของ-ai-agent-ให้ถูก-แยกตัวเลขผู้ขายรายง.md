---
title: อ่านตัวเลข benchmark ของ AI agent ให้ถูก: แยกตัวเลขผู้ขายรายงานเองออกจากดัชนีอิสระ และดู harness/วันที่วัด
status: active
category: tech
tags: Benchmark, ai, agents, reference
source: https://artificialanalysis.ai/articles/perplexity-cli-ties-github-copilot-fusion-to-lead-the-artificial-analysis-coding-agent-index-at-60 ; https://labs.scale.com/psi-bench ; https://www.perplexity.ai/help-center/en/articles/10352986-enterprise-pricing-and-billing-frequently-asked-questions ; https://hermesagent.com/ ; https://apps.apple.com/th/app/id6807440627
created: 2026-12-18
updated: 2026-12-20
---

# อ่านตัวเลข benchmark ของ AI agent ให้ถูก: แยกตัวเลขผู้ขายรายงานเองออกจากดัชนีอิสระ และดู harness/วันที่วัด

ตัวเลข benchmark ของ AI agent เอามาเทียบข้ามผลิตภัณฑ์ตรง ๆ ไม่ได้ ถ้าไม่รู้ว่าใครวัด ใน harness อะไร วันที่ไหน — หลักที่ใช้ซ้ำได้: (1) ตัวเลขที่ผู้ขายโฆษณาเอง (เช่น Perplexity อ้างว่า Perplexity for Engineering ใช้ API ถูกกว่า Codex 21% และ Claude Code 28% บน Terminal-Bench 4.1) ต้องติดป้ายว่า 'ผู้ขายรายงานเอง' และหาตัวเลขผู้วัดอิสระมาคู่กัน — Artificial Analysis Coding Agent Index v2.1 (17 ธ.ค. 2026) ให้ Perplexity CLI ราว 60 คะแนน เทียบเท่า GitHub Copilot Fusion แต่ต้นทุน $10.92/งาน แพงกว่าราว 2.6 เท่า ($4.13/งาน) และ Terminal-Bench 4.1 ได้ 68% (ตัวเลข AA) ไม่ใช่ตัวเลขต้นทุนของผู้ขาย; (2) คะแนนเดียวกันต่างกันที่ทศนิยม (60 vs 60.2) มักมาจากความละเอียดการปัดเศษ/เวลาที่ดึงข้อมูล ไม่ใช่ของปลอม แต่ต้องบอกว่าใครรายงานตัวเลขไหน; (3) benchmark ที่ผู้พัฒนาสร้างเองในโลกจำลอง เช่น PSI Bench ของ Scale Labs (private eval, 9 universe, 85 งาน, คะแนนเฉลี่ย 3 รอบ + pass^3, ผู้ใช้จำลองและกรรมการเป็น AI) ต้องเขียนกำกับว่าเป็น 'benchmark ของผู้พัฒนาเองในโลกจำลอง' พร้อมข้อจำกัด (ยังไม่ open source, ยังไม่รวม harness คู่แข่ง, คะแนน satisfaction เป็นการให้คะแนนย้อนหลัง); (4) ราคาแอปต้องเช็กจากหน้าร้านจริงรายประเทศ เช่น Hermes บน App Store ไทย Plus ฿999/เดือน vs เว็บ $20/เดือน ห้ามเหมารวมจากราคาเว็บหรืออัตราแลกเปลี่ยน; (5) ตัวเลขที่ไม่มีแหล่งยืนยัน ให้เขียน 'ยังไม่ fact-check' ห้ามเดา

- หมวด: tech
- แท็ก: Benchmark, ai, agents, reference
- แหล่งที่มา: https://artificialanalysis.ai/articles/perplexity-cli-ties-github-copilot-fusion-to-lead-the-artificial-analysis-coding-agent-index-at-60 ; https://labs.scale.com/psi-bench ; https://www.perplexity.ai/help-center/en/articles/10352986-enterprise-pricing-and-billing-frequently-asked-questions ; https://hermesagent.com/ ; https://apps.apple.com/th/app/id6807440627
- สถานะ: active
