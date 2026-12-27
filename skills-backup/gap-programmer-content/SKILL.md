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

1. Body order: hook → source/method note → `##` sections → `#สรุปแบบวิศวกรเป็ด` (summary block — layers flexible per context, see Voice & structure below — NEVER numbered labels) → hashtag line → `===========` separator → Sources bullets.
2. **Separator = exactly 11 `=` chars** (`===========`). NEVER 12 — a Critic that demands 12 counted the article's own wrong separator; fix the rule (Critic task + BENZ-PLAYBOOK carry it), not the draft.
3. Sources = bullets: `• ` + full issue/article title + `(ผู้เผยแพร่, วันที่ ไทย)` with ONE rich_text link covering the ENTIRE citation — title AND parenthetical together (a link that wraps only the title gets bounced). e.g. `GitHub issue #28606 (nightly-labs/openbot, 11 ธ.ค. 2026)` all inside one linked run. Linked rich_text objects need an explicit `"type":"text"` or the PATCH 400s.
4. Prose carries ZERO em dashes (cut or use periods) and spells 'เช็ก'.
5. Hashtag line ALWAYS precedes the separator — a rebuild that forgets it gets flagged in the verdict ('แฮชแท็กหายจากท้ายบท').
6. Every fact checked against an external source must state the REAL outcome — e.g. issues closed by the github-actions bot as `not planned` with an `invalid` tag (never submitted via form, no maintainer reply) — write that, never 'ทีมผู้พัฒนาตัดสินใจ'.
7. **No tables anywhere in the body** (owner decree — drafts must paste cleanly into Facebook): comparisons use parallel `• ` bullets, one per dimension. Plain bullet-char paragraphs survive a FB paste; tables and list blocks do not.
8. **No floating `.` separator paragraphs anywhere** — a lone `.` line before any heading (or before the hashtag line) is bounced by Benz as 'ย่อหน้า "." ลอย' and must be deleted, not reformatted. Headings structure the body on their own; do not pre-pad them with separator lines (an AI writer keeps regressing to this — delete on sight when fixing a draft).

## Voice & structure evolution (owner decree 22 Dec — overrides the fixed 3-layer tail)

- The `#สรุปแบบวิศวกรเป็ด` header stays on EVERY article, but the block inside is context-dependent: (a) one clear summary paragraph with no labels, (b) three labeled layers `[สาระ] [จุดจริง] [มุมสังเกต]`, or (c) one flowing paragraph mixing substance + points closing with `[มุมสังเกต]`. NEVER number them — no `[1][2][3]` labels and no `1./2./3.` lists anywhere in the summary or section tails (ten consecutive articles with identical numbered endings read as AI-written, not Phon-written).
- Before writing, read the last 1-2 drafts in `/data/outbox/drafts/` and pick a structure that does NOT repeat their skeleton — the closing shape must vary.
- `[มุมสังเกต]` = spoken-voice commentary ending with exactly one reader question (the standing CTA rule).
- The live voice standard = think and decide like the owner: never trust announcements (verify a number's source before citing), separate facts from interpretation on every claim, state plainly when data is missing, use real counts over vague quantities. The voice REFERENCE = the latest owner-approved draft (currently `/data/outbox/drafts/20261222-cnt-kimi-k3-2-flash.md`) — it EVOLVES with each approved article; never lock one article as a permanent template.
- Enforcement lives in the container files the agents read at step start: `AW-BRIEF.md` (voice-reference section), `BENZ-PLAYBOOK.md` rule 23, `AGENT_LESSONS.md` rules 87-88 (all in `/data/outbox/` — update all three together when the owner adjusts the voice, then re-sync `scripts/outbox-templates/` in the repo).
- Standards distilled from the owner-edited exemplar (the highest voice bar) and from real Benz DNA verdicts: philosophy one-liner hook; everyday-life analogy; a human-stories section explicitly more readable than the numbers; each headline number followed immediately by its weakness in the same paragraph; the subject's own words used as a mirror of its own contradiction; a summary stating what the writer remembers MORE than the headline number, closing with a mirror back at the reader. Verdict-derived catches (a draft failing these = rewrite, not patch): AI-drafted closing thoughts need the owner's read-aloud confirmation; page Name = hook, never a long news headline; any detail unfindable in the sources is cut; off-topic deep-dives shrink to 2-3 sentences; a real experience of the owner beats a fabricated analogy; every number inside an AI-written example is re-checked against the source. Full patterns live in `/data/outbox/AW-BRIEF.md` ('Pattern จาก Benz ตัวจริง' + 'กฎ 7 ข้อจาก Benz DNA verdict จริง') and AGENT_LESSONS rules 90-91.

## Body must use real heading blocks (23 Dec — copy stage strips `##` text lines)

AW writes section headers as **Notion `heading_2` blocks**, never `## text` inside a plain paragraph — the copy stage DROPS `##` text lines when moving body to WordPress, so a paragraph-`##` body publishes as a heading-less wall (29 published posts hit before this; WP-side `<h2>` restored by a splice script per CD headings). The Copy node task now carries per-platform rules: WP = heading_2 → `<h2>` (also converts `##` paragraphs); FB/IG = plain text as before. If taking over a CD body whose headings are `##` paragraphs, convert them to `heading_2` blocks first — the Notion block type is IMMUTABLE (PATCH to another type 400s 'Block type mismatch'); the only way is DELETE each block (DELETE with no request body — a body on DELETE 400s) and re-append with `after:` positioning, or rebuild the whole body. Single rich_text objects cap at 2,000 chars — batch body appends exceed it; append per paragraph instead.

## Experience pieces (case-study articles from our own incidents)

- **When running it through the real pipeline (AW → Critic), write an INTERNAL FACT-PACK into the CD body first** — verified live end-to-end 22-23 Dec. Pack contents, all hard rules for AW: single THESIS stated up front (an extra thesis = FAIL); the real numbers ONLY (AW may not invent or adjust any); an anonymization gag section (no internal bot names / real work descriptions / other home systems — nameable tools only); voice rules (เรา, short blunt sentences, loanwords as-is, first-use Thai glosses); and EVERY approved-outline section represented in the pack, because the AW can only write what the pack carries (the first run dropped the assistant-intro, the industry-evidence section and the closing questions exactly because the pack omitted them). Critic gets +2 checks: every number matches the pack (one deviation = FAIL) and gag-rule leak = instant FAIL.
- Research outside evidence BEFORE drafting — a lone internal case reads as unverifiable and nobody relates; search the named products/platforms plus community threads for the same problem, then present the FINDINGS to the owner for a discussion round before any rewrite.
- Present the OUTLINE for owner approval first, never a full draft cold. Approved arc: open from our own problem and setup (hardware/model facts from live system state, never memory) → the problem appearing gradually, walking the suspicion ladder the way we actually suspected (model weak? resources? VRAM? KV cache?) → real numbers with each number's weakness stated right beside it → our fix as numbered steps only in disclosable detail → the industry-wide pattern as a GROUP (no competitor brand names per item) → a practical guide readers can try → close by inviting them to try it, report results and exchange in comments, then one mirror-question back at the reader.
- Tech loanwords (context, handoff, compact, token, KV cache, VRAM) are written as-is for this audience; each gets a one-line Thai gloss in parentheses on first use.
- Scene budget: ≤5-6 sentences per scene, one idea per paragraph, short lines — a medium personal-case piece lands ~7-9KB; an 11KB+ draft reads as AI-written to the owner. Introduce the assistant as the thinking partner mid-story at the diagnosis point in ONE short block (trained on real house work, same machine, system access, opinionated role — never a bio up top). Before the industry-evidence section place the self-doubt bridge ('หรือเพราะเรา self-host เซตไม่ดี?') and let the outside evidence answer it — the doubt is the reader's own and naming it builds trust. Closing invitation = confident exchange only ('ใครมีวิธีอื่นที่แตกต่างออกไป มาแลกเปลี่ยนกัน') — never rank alternatives; the owner rejected 'ได้ผลกว่านี้' framing.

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

- Properties: Name, Status (🔍 Review default / 🧬 DNA review when owner-bypassed), Content ID `YYYYMMDD-CNT-SLUG` (uppercase), Hashtag, Filename `YYYYMMDD-cnt-slug` (lowercase), Date `{"date":{"start":"YYYY-MM-DD"}}`, Slug, Topic, Excerpt, Source (all links, ` · `-separated), Benz Title, Review Note (mode), Energy Level (select G.1–Boss — the CD schema has no `Form` column; article mode lives only in Research Topics `Form`), Platform (WP FB IG only — never TH: Threads paused for the pipeline, option kept in the schema for future testing).
- Facts: verify external claims (issue status, pricing, dates) via web/GitHub before publishing them in the draft — a Critic pass checks sources against the live pages and bounces mismatches. HTTP-check every Sources URL (`curl -s -o /dev/null -w '%{http_code}' -L <url>`) and cite only 200s — a bot-walled 403 page gets dropped from Sources, not cited.
- Word count: space-separated tokens is the Critic's method ('นับช่วงว่าง') — Thai text counts LOW there; don't expand a real-event story toward the numeric target on that basis alone (owner has accepted short counts for real-event drafts).
