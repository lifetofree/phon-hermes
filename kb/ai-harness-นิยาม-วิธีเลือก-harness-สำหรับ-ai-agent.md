---
title: AI Harness — นิยาม + วิธีเลือก harness สำหรับ AI agent
status: active
category: tech
tags: ai, agents, llm, reference, harness
source: https://www.langchain.com/blog/the-anatomy-of-an-agent-harness
created: 2026-11-03
updated: 2026-12-09
---

# AI Harness — นิยาม + วิธีเลือก harness สำหรับ AI agent

AI harness (agent scaffolding) = infrastructure รอบ LLM ที่เปลี่ยน model ให้เป็น agent — 'Agent = Model + Harness'. รวม system prompt, tools/skills/MCP, filesystem/sandbox, orchestration (subagents, routing), hooks/middleware. วิธีเลือก: score 6 criteria (task fit, model coupling, non-interactive mode, permission/sandbox defaults, cost observability, team familiarity) และเลือก per workflow ไม่ใช่ per org เพราะ performance = f(harness x model)

- หมวด: tech
- แท็ก: ai, agents, llm, reference, harness
- แหล่งที่มา: https://www.langchain.com/blog/the-anatomy-of-an-agent-harness
- สถานะ: active
