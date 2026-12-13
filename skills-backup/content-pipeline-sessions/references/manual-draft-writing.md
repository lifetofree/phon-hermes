# Hand-writing a draft into Content Drafts (owner-ordered stories)

Trigger: the owner asks Hermes to write/put a real-event story or comparison directly into Content Drafts (Hermes writes on GLM — no Go tokens; pipeline untouched). Followed successfully by the webhook-bug story, the OpenRouter experience, the 6-days OpenBot story, and the Rakazo comparison.

## Body skeleton (house format — same order every time)
1. Hook paragraph — personal/event opening, never a bare "บริษัท X ประกาศว่า…"
2. Provenance paragraph — "เนื้อหานี้เรียบเรียงจาก…" + real sources/dates
3. H2 sections with substance paragraphs
4. `#สรุปแบบวิศวกรเป็ด` heading
5. `[1] [สาระ]` / `[2] [เงื่อนไข]` / `[3] [มุมสังเกต]` — [3] ends with an open question to the reader
6. Hashtag line as the LAST block — nothing after it; never `============` / Sources

## Properties template (set at create)
Name (title) · Status = `🔍 Benz review` · Content ID `YYYYMMDD-CNT-<SLUG>` · Hashtag · Filename `YYYYMMDD-cnt-<slug>` · Date · Slug · Topic · Excerpt (1-3 sentences) · Source · Benz Title

## Benz Title format (bounce rule)
- `บน:` hook line · `ล่าง:` punchline · `เน้นคำ (เหลือง):` a SHORT phrase that appears VERBATIM inside บน or ล่าง (e.g. ถามเราก่อน / แก้เองไม่ได้) — an analytical sentence absent from both lines gets bounced for rewrite.
- Multi-line values = SEPARATE rich_text objects, each continuation object starting with a literal `\n` — one object containing a raw \n 400s.

## Mode declaration (drafts without a Research Topics pair)
The Critic has no Form column to read on standalone drafts and defaults to the current default mode — write the owner-decreed mode into the **Review Note** property at create: `[โหมดที่ owner กำหนด {date} ในแชท] MEDIUM (800-1,200 คำ) …`. Word counts are SPACE-SEPARATED tokens (the Critic's 'นับช่องว่าง' method) — Thai text counts low there, so do not expand a real-event draft on the raw count alone; the owner accepts short real-event drafts as-is when he says so.

## Status flow for owner-ordered drafts
- Create at `🔍 Benz review`.
- The owner may flip to `🧬 DNA review` (his personal review lane — while a page sits there the automated flow must NOT touch it) or straight to `🏁 พร้อมโพสต์`. Real-event drafts the owner has pre-approved may go straight to 🧬 on his word.
- Status option names are exact — verify against the database schema before writing.

## Notion API pitfalls (verified this stack)
- Updating a page = PATCH `/v1/pages/{id}`; POST `/v1/pages` with an id in the path = invalid_request_url.
- Database QUERY filter on a select = `{"select": {"equals": "X"}}`; a page PATCH write = `{"select": {"name": "X"}}`.
- Inserting a block at a position = PATCH `/v1/blocks/{page_id}/children` with `"after": <anchor_block_id>` — GET children first to find the anchor; delete + re-append is the fallback when `after` is ignored.
- Select options auto-create when a PATCH writes a new name — pin exact option names.
- Unknown property keys in a PATCH are silently dropped — GET back and verify.

## Comparison-paragraph pattern (own-system comparisons)
When the owner asks to compare with a previous in-house system: two concrete difference points (the house pair = cost ceiling per channel + workflow triggering), framed as answering a question the owner posed when closing the old system, inserted just before the `#สรุป` heading.
