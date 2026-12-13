---
name: gap-programmer-content
version: 1.0.0
author: KhaoKlong (Hermes)
license: internal
metadata:
  hermes:
    tags: [gap-programmer, notion, content-draft, benz]
    related_skills: [content-notion-ops, content-pipeline, content-critique-cycle]
description: "Use when writing or fixing Gap Programmer content drafts."
---

# Gap Programmer content drafts — house format + Benz verdict fixes

## When to Use

Creating a new Gap Programmer Content Drafts page, or applying a Benz DNA verdict (round 2+) to an existing one — house tail format, Benz Title, mode declaration, and verdict-fix rewrites.

Covers creating and fixing Gap Programmer Content Drafts pages (house tail format, Benz Title, verdict-fix rewrites). Notion transport details live in `content-notion-ops` (other store); OpenBot pipeline ops live in `openbot-selfhost`.

## House tail format (owner decree — every Content Draft)

1. Body order: hook → source/method note → `##` sections → `#สรุปแบบวิศวกรเป็ด` → `[1] [สาระ]…` / `[2] [เงื่อนไข]…` / `[3] [มุมสังเกต]…` → hashtag line → `===========` separator → Sources bullets.
2. **Separator = exactly 11 `=` chars** (`===========`). NEVER 12 — a Critic that demands 12 counted the article's own wrong separator; fix the rule (Critic task + BENZ-PLAYBOOK carry it), not the draft.
3. Sources = bullets: full issue/article title WITH a rich_text link, then `(ผู้เผยแพร่, วันที่ ไทย)` — e.g. `GitHub issue #28606 (nightly-labs/openbot, 11 ธ.ค. 2026)`.
4. Prose carries ZERO em dashes (cut or use periods) and spells 'เช็ก'.
5. Hashtag line ALWAYS precedes the separator — a rebuild that forgets it gets flagged in the verdict ('แฮชแท็กหายจากท้ายบท').
6. Every fact checked against an external source must state the REAL outcome — e.g. issues closed by the github-actions bot as `not planned` with an `invalid` tag (never submitted via form, no maintainer reply) — write that, never 'ทีมผู้พัฒนาตัดสินใจ'.

## Benz Title property (required per draft)

- Multi-line, separate rich_text objects with literal `\n` continuations (PATCH the page — POST with an id = invalid_request_url):
  - `บน:` hook line (top of cover)
  - `ล่าง:` punchline/twist
  - `เน้นคำ (เหลือง):` a SHORT phrase appearing verbatim inside บน or ล่าง (house style spotlights one existing phrase — an analytical sentence absent from both gets bounced)

## Mode declaration & verdict landing (owner-bypassed drafts)

- A draft the owner picks and flips to 🧬 DNA review is OUTSIDE the auto pipeline. Write the owner-decreed length mode into `Review Note` ('[โหมดที่ owner กำหนด …] MEDIUM (800-1,200 คำ)') BEFORE review — without it the Critic defaults to SHORT and bounces a compliant MEDIUM draft as 'ยาวเกินโหมด'.
- The AI verdict lands in `Benz Verdict` labeled `(รอบ N) AI วิจารณ์ ไม่ใช่เบนซ์เอง`, status STAYS 🧬 DNA review while Hermes rewrites the body per the verdict (exception to content-pipeline rule (552)).
- Rewrites per verdict: apply every 'ต้องแก้ก่อนโพสต์' item; adopt 'ควรปรับ' suggestions that improve reader experience (explainer sentence after hook, scene with time+person, reader-facing closing question, checklist asset, real counts over 'หลายสิบ'); leave the separator at 11 even if the verdict says 12; keep AltText empty until a cover exists.
- Numbers: only cite usage figures verifiable from OpenBot's own records (agent_usage_records) and label projections as 'คาดการณ์' — a projection stated as measured gets flagged again.

## Creation checklist (one shot)

- Properties: Name, Status (🔍 Benz review default / 🧬 DNA review when owner-bypassed), Content ID `YYYYMMDD-CNT-SLUG` (uppercase), Hashtag, Filename `YYYYMMDD-cnt-slug` (lowercase), Date `{"date":{"start":"YYYY-MM-DD"}}`, Slug, Topic, Excerpt, Source (all links, ` · `-separated), Benz Title, Review Note (mode).
- Facts: verify external claims (issue status, pricing, dates) via web/GitHub before publishing them in the draft — a Critic pass checks sources against the live pages and bounces mismatches.
- Word count: space-separated tokens is the Critic's method ('นับช่วงว่าง') — Thai text counts LOW there; don't expand a real-event story toward the numeric target on that basis alone (owner has accepted short counts for real-event drafts).
