---
name: gap-programmer-content
version: 1.1.0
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

## Pipeline automation & state

Hermes runs an hourly sweeper that owns drop cascade (CD→GP), publish-sync (CD flip when GP publishes), and Research Topics `ตัด`→archive — status maps, CD↔GP join keys, and Notion API pitfalls live in `references/pipeline-automation.md` (read it before diagnosing 'stuck' 📥 rows or touching CD/GP/Research Topics state programmatically).

## House tail format (owner decree — every Content Draft)

1. Body order: hook → source/method note → `##` sections → `#สรุปแบบวิศวกรเป็ด` → `[1] [สาระ]…` / `[2] [เงื่อนไข]…` / `[3] [มุมสังเกต]…` → hashtag line → `===========` separator → Sources bullets.
2. **Separator = exactly 11 `=` chars** (`===========`). NEVER 12 — a Critic that demands 12 counted the article's own wrong separator; fix the rule (Critic task + BENZ-PLAYBOOK carry it), not the draft.
3. Sources = bullets: `• ` + full issue/article title + `(ผู้เผยแพร่, วันที่ ไทย)` with ONE rich_text link covering the ENTIRE citation — title AND parenthetical together (a link that wraps only the title gets bounced). e.g. `GitHub issue #28606 (nightly-labs/openbot, 11 ธ.ค. 2026)` all inside one linked run. Linked rich_text objects need an explicit `"type":"text"` or the PATCH 400s.
4. Prose carries ZERO em dashes (cut or use periods) and spells 'เช็ก'.
5. Hashtag line ALWAYS precedes the separator — a rebuild that forgets it gets flagged in the verdict ('แฮชแท็กหายจากท้ายบท').
6. Every fact checked against an external source must state the REAL outcome — e.g. issues closed by the github-actions bot as `not planned` with an `invalid` tag (never submitted via form, no maintainer reply) — write that, never 'ทีมผู้พัฒนาตัดสินใจ'.
7. **No tables anywhere in the body** (owner decree — drafts must paste cleanly into Facebook): comparisons use parallel `• ` bullets, one per dimension. Plain bullet-char paragraphs survive a FB paste; tables and list blocks do not.
8. **No floating `.` separator paragraphs anywhere** — a lone `.` line before any heading (or before the hashtag line) is bounced by Benz as 'ย่อหน้า "." ลอย' and must be deleted, not reformatted. Headings structure the body on their own; do not pre-pad them with separator lines (an AI writer keeps regressing to this — delete on sight when fixing a draft).

## Benz Title property (required per draft)

- Multi-line, separate rich_text objects with literal `\n` continuations (PATCH the page — POST with an id = invalid_request_url):
  - `บน:` hook line (top of cover)
  - `ล่าง:` punchline/twist
  - `เน้นคำ (เหลือง):` a SHORT phrase appearing verbatim inside บน or ล่าง (house style spotlights one existing phrase — an analytical sentence absent from both gets bounced)

## Mode declaration & verdict landing (owner-bypassed drafts)

- A draft the owner picks and flips to 🧬 DNA review is OUTSIDE the auto pipeline. Write the owner-decreed length mode into `Review Note` ('[โหมดที่ owner กำหนด …] MEDIUM (800-1,200 คำ)') BEFORE review — without it the Critic defaults to SHORT and bounces a compliant MEDIUM draft as 'ยาวเกินโหมด'.
- Owner-DIRECT drafts (owner orders an article outright, no Research Topics row behind it) need the same treatment phrased for the Critic's Form lookup: state in `Review Note` that the mode comes FROM the Review Note ('บทนี้คำสั่งตรงของ owner ไม่มีแถวคู่ใน Research Topics ให้ใช้โหมดจาก Review Note นี้แทน') and give the length BOTH ways — the space-separated token count AND a Thai dictionary-segmentation estimate — because 'นับคำทั้งบท' on continuous Thai text is ambiguous and a bare whitespace count reads far below the band.
- The AI verdict lands in `Benz Verdict` labeled `(รอบ N) AI วิจารณ์ ไม่ใช่เบนซ์เอง`, status STAYS 🧬 DNA review while Hermes rewrites the body per the verdict (exception to content-pipeline rule (552)).
- Rewrites per verdict: apply every 'ต้องแก้ก่อนโพสต์' item; adopt 'ควรปรับ' suggestions that improve reader experience (explainer sentence after hook, scene with time+person, reader-facing closing question, checklist asset, real counts over 'หลายสิบ'); leave the separator at 11 even if the verdict says 12; keep AltText empty until a cover exists.
- Numbers: only cite usage figures verifiable from OpenBot's own records (agent_usage_records) and label projections as 'คาดการณ์' — a projection stated as measured gets flagged again. Re-fetch the records before EVERY verdict rewrite: a cited day's total keeps growing between rounds (a day quoted at 2.35M re-measured 2.63M once late records landed), and keep the สรุป claim consistent with the body math (31M of a 38M ceiling ≈ 82%, never 'หนึ่งในสาม').
- Projection math: a monthly projection = days already spent + remaining days × the latest measured daily rate — never latest-rate × 30 (that dropped the spend already incurred and under-shot a ceiling the run was about to hit); still label 'คาดการณ์'.
- The hook may cite only events the body actually narrates — a dramatic claim absent from the body ('ระบบสำรองตายตอนวิกฤต' with no such scene) gets cut, not sourced.
- Lessons that mix done-vs-planned ('we cut X and will move to Y') get flagged: separate what WAS done (with its measured result) from what is PLANNED (with its trigger, e.g. an 80% alert).
- Keep ONE narrative voice (เรา) across hook, scene and lessons — verdicts flag ทีม/พร/เรา mixing as tone drift.
- Checklists land as reusable yes/no questions (a reader can re-run them on their own system), citing the real count of past review rounds, never 'หลายสิบ'.

## Benz recurring checks (each bounced a real draft — pre-clear before submitting)

- **Image Brief must open with the brand identity block**: `a white duck mascot wearing big round black sunglasses and a red backwards cap, chibi 3D render` + scene/tone from the article — a brief that describes a different duck (e.g. 'white duck reader', no gear) produces a gear-less cover and QC Vision bounces it (the identity spec used to live only in IG-BRIEF while AW wrote briefs freely; AW-BRIEF's Image Brief section + IG-BRIEF's formula + QC-BRIEF.md now all pin it — QC-BRIEF.md is QC Vision's own brief, created last because it was the only bot without one).

- **Headline scope = narrowest verified evidence**: one storefront showing out-of-stock is 'หน้าร้าน <brand> สหรัฐฯ ขึ้นหมดสต็อก', never '<brand> ร้านสหรัฐฯ ขึ้นหมดสต็อก'; prices carry the market qualifier (ราคาสหรัฐฯ, ไม่ใช่ราคาไทย); contradicting availability (e.g. a retailer still stocking it) gets one sentence in the body with its report date.
- **Excerpt**: split `;`-joined text into short sentences, never end on a period after a date, and do not repeat the headline's headline stat a third time.
- **One stat per draft, not four**: a number repeated in hook + heading + summary + Excerpt gets flagged as over-persuasion — keep it in the heading and the matching สรุป line, phrase the other spots without the number.
- **No hotlinked images from press sites in the body** — they break or get blocked on WordPress; delete the `<image>` block and rely on Cover Image File (note the deletion in Review Note).
- **Source-opening sentences read as a notes file** ('หน้าร้าน ระบุ…', 'Engadget อธิบาย…' stacked back-to-back): lead with the reader's situation/scene, move the source name to the end of the sentence, and add one concrete reader scene.
- **Soften review tone to the source's actual words**: 'มีโทนหม่นและรายละเอียดจำกัด' → 'บางครั้งดูเทาและหม่น… แต่ผู้ทดลองยังบอกว่ารูปดูใช้ได้' — stronger than the reviewer's own hedge gets bounced.
- **When a verdict says 'I could not verify X on the live page — owner must check': fetch the live page yourself via a fresh web search BEFORE assigning homework.** A fresh crawl snippet often carries the page's footnotes verbatim (e.g. a store footnote specifying refresh start ~3 s / refresh ~30 s, or battery test conditions) — confirm the claim, cite the footnote number in the body ('เชิงอรรถข้อ 7 ของหน้าร้าน'), and keep the sentence instead of cutting it. Only genuinely unverifiable claims stay cut or owner-flagged.

## Creation checklist (one shot)

- Properties: Name, Status (🔍 Benz review default / 🧬 DNA review when owner-bypassed), Content ID `YYYYMMDD-CNT-SLUG` (uppercase), Hashtag, Filename `YYYYMMDD-cnt-slug` (lowercase), Date `{"date":{"start":"YYYY-MM-DD"}}`, Slug, Topic, Excerpt, Source (all links, ` · `-separated), Benz Title, Review Note (mode), Energy Level (select G.1–Boss — the CD schema has no `Form` column; article mode lives only in Research Topics `Form`), Platform (WP FB IG TH).
- Facts: verify external claims (issue status, pricing, dates) via web/GitHub before publishing them in the draft — a Critic pass checks sources against the live pages and bounces mismatches. HTTP-check every Sources URL (`curl -s -o /dev/null -w '%{http_code}' -L <url>`) and cite only 200s — a bot-walled 403 page gets dropped from Sources, not cited.
- Word count: space-separated tokens is the Critic's method ('นับช่วงว่าง') — Thai text counts LOW there; don't expand a real-event story toward the numeric target on that basis alone (owner has accepted short counts for real-event drafts).
