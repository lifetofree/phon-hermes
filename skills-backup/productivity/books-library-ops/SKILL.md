---
name: books-library-ops
description: "Use when auditing or editing the Books Library Notion DB."
version: 1.0.0
author: KhaoKlong
license: MIT
metadata:
  hermes:
    tags: [books, notion, quality-control]
    related_skills: [content-pipeline, openbot-selfhost]
---

# Books Library (Notion) — audit & fill ops

## When to Use
- Auditing chapter lists / Core Message / covers in the Books Library DB
- Dispatching or QC-ing Book Keeper fill work
- Deciding what is machine-fillable vs owner-only in the library
- Any write to Books DB `426df8d8-…` or its child chapter DBs

Owner's reading-notes library: 216 books, each book page has a CHILD DATABASE of chapters.

## Schema map (verify with GET before filtering)
- Books DB: `426df8d8-8d8c-8123-92a9-f642e45693b9` — title property is **`Title`** (NOT `Name`; a title filter on `Name` returns 400).
- Child chapter DB (find via `GET /v1/blocks/{pageId}/children` → `child_database` block). Row fields: `Chapter Title (Original)` rich_text, `#` rich_text, `Name` title (duplicate of chapter title), `Core Message (ฉบับ PHON)` rich_text, `Status` select, `ผ่านฟิลเตอร์ 3 Laws ของ OPB` rich_text.
- Full audit ≈ 216 child-DB queries (~4 min) — paginate pages with start_cursor, then query each child DB at page_size 100.

## Quality rule (owner-mandated)
- **`Core Message (ฉบับ PHON)` can only be authored by the owner while actually reading the book.** Machine text in this field is a lie — the field name promises the owner's own takeaway.
- **Owner decision 2026-11-29 = OPTION C (hybrid):** (1) auto **PREVIEW** for every chapter is allowed but MUST be prefixed `🤖 พรีวิว:` and NEVER claim to be ฉบับ PHON — it is derived from chapter title + book theme only (raw material in rows is titles only; no highlights/text exist). (2) When the owner actually reads a book, the real ฉบับ PHON core = summarized **through his SOUL** (duck-os SOUL.md as the interpretive lens) and OVERWRITES the preview in `Core Message (ฉบับ PHON)`.
- Automatable text = a clearly-labeled PREVIEW derived from chapter title + book theme, only if the owner asks for it; the owner overwrites with his real notes when reading.
- If a fallback is needed (fill happens when the owner reads a book), that is an approved end state — do not auto-fill to "finish" the task.
- Bulk-templated fills are detectable: a repeated sentence stem `แก่นของบทนี้คือ <chapter title>: <generic line>` across rows means the bot bulk-filled without reading. Reject the completion — row-count completeness ≠ content quality (a 6-minute "complete" run on 121 books is definitionally templated).
- Clearing templated fills: PATCH the rich_text to `[]` (soft, reversible); never hard-delete the row.

## Book Keeper dispatch pitfalls
- One giant task (121 books) → model request timeout, and the local-gemma fallback rejects the oversized context: task dies. Dispatch batches of ≤10 books as separate tasks with fresh instructions (no thread-history carryover expectations).
- Every dispatch must be self-contained: file paths, batch book list, output field names, quality criteria. A bot that must ask a mid-flight question stalls the whole batch (owner sees the bounce).
- Always sample-read rows for the template stem before accepting any "completed" run.

## Covers
- Owner rule: covers come from Amazon (exact edition, by ASIN from the book's Source URL) and are uploaded as REAL FILES into the page, never as URL text in a property.
- Fetch pattern: `https://images-na.ssl-images-amazon.com/images/P/<ASIN>.jpg`; some ASINs are blocked/fail — collect a fallback list; the owner fills those manually when he reads the book.
- Cover generation/metadata is gated downstream: only after content passes review (pipeline gate), not on research stubs.
