# Book chapter-list pipeline (Books Library → body tables, at library scale)

Class: generating a per-book chapter list table (ordered, OPB-filtered, status-tracked) into each book page's Notion body — for one book or a 250+ book library, WITHOUT the owner typing book names.

## Canonical command template (per book)

```
ทำ Chapter List ของหนังสือ "<title>" (Notion page id: <page_id>) ตามนี้:
1) หาสารบบจริงจากแหล่งจริงเท่านั้น (child DB ของเล่ม / สำนักพิมพ์ / official summary) —
   ห้ามเรียงจากความจำ ห้ามสลับ/ข้าม/เติมบท ถ้าหาสารบบชัวร์ไม่ได้ ให้รายงานว่าหาไม่ได้แล้วจบ (ห้ามเดา)
   หน้าเป็น template เปล่าก็ทำได้ปกติ — สารบบมาจาก research ไม่ใช่จากเนื้อหาหน้า;
   ถ้า body มี section 📚 Chapter List อยู่แล้ว ให้ข้ามและรายงานว่ามีอยู่แล้ว (กันซ้ำ)
2) เขียน section ใหม่ท้ายสุดของ body (append block เท่านั้น) หัวข้อ "## 📚 Chapter List (OPB Filter)"
   — ห้ามแก้/ลบ/แตะ block เดิมใดๆ
3) ตาราง markdown 5 คอลัมน์: # | Chapter Title (Original) | Core Message (ฉบับ PHON) |
   ผ่านฟิลเตอร์ 3 Laws ของ OPB | Status
   - Core Message: สรุปแก่นบท 1-2 ประโยค ภาษาพูดแบบพร
   - ตัดสินผ่าน/ไม่ผ่านด้วยกฎนี้ตรงๆ:
     • Law #1 System > Emotion: อย่าให้อารมณ์เป็นคนตัดสินใจ ความรู้สึกคือ ข้อมูล ไม่ใช่ คำสั่ง
     • Law #2 Action Precedes Motivation: ไฟไม่มาก่อน การขยับต่างหากที่จุดไฟ
     • Law #3 Protect the System: งานยังไม่สำคัญเท่าระบบที่ทำงานได้พรุ่งนี้
     บทที่แก่นไม่ตรงกฎใดๆ เลย ใส่ -
   - Status 3 ค่าเท่านั้น: ⬜ QUEUED / ⏳ LOADING... / ✅ INSTALLED (ตัวอย่างต้องเห็นครบ 3 สถานะ)
ห้าม dispatch บอทอื่น ห้ามแตะฐาน/หน้าอื่น เสร็จรายงาน: กี่บท แหล่งสารบบคืออะไร
```

Non-negotiable guards (each maps to a real past failure):
- **Order from source, never model memory** — model-recalled chapter order scrambles; allow the bot to REPORT 'source not found' instead of guessing.
- **Paste the 3 Laws verbatim into the prompt** (source of truth: `duck-os/Main_Data_for_UDO.md` §The 3 Laws) — no fleet bot knows the criteria; unprompted it invents a filter.
- **Append-only body write** — existing body blocks are owner content; the bot adds its own section at the end only.
- **Lock the status vocabulary + format** — otherwise output drifts every run.

## Scale pattern (250+ books, owner never types titles)

1. Build the queue: query Books Library data source (title + page_id per row) → `books_queue.json` persisted in the repo shared dir (a /tmp copy dies).
2. TEST BATCH FIRST (5 books: 1 known-problem book + 4 from the queue) as one-shot routines to the chosen bot (Chief = proven Notion-MCP writer) before opening the full queue.
3. Snapshot-before-QC: before the batch, dump the sample page's body blocks (`GET /blocks/{page_id}/children` → ids+types+count to a JSON file). After, verify the old block list is intact and new blocks only APPENDED at the end — this is the proof that 'ของเดิมไม่โดนแตะ'; without it, an overwrite claim is unverifiable.
4. One book = one routine run (serial per bot). A 250-book library is days of queued runs, not one mega-run — a single run over the whole library dies on context, the failure that killed the ebook attempts.
5. Books without a real chapter source in the system must get their TOC researched per book (web, authoritative source); never let the batch fall back to model recall for missing books — skip-and-report instead.

## Validated run facts (test batch, QC-passed)
- Template-page rows exist in Books Library: some rows point at unfilled template pages (`Chapter #x- template`, `======` placeholder walls). OWNER DECISION — template pages STILL get the full chapter list: the TOC comes from web research, NOT from the page's own content, so the ONLY skip case is a TOC that cannot be verified from any reliable source (a skip list is still a deliverable, but it must hold only truly unverifiable books). When a rule changes mid-queue, already-skipped books never re-enter on their own — re-queue exactly those with the corrected prompt, staggered behind the main queue (e.g. +11h).
- Add a duplicate guard to the per-book prompt: if the body already contains a `📚 Chapter List (OPB Filter)` section, skip-with-report — prevents stacked sections on re-runs or previously-processed pages.
- Runtime expectations: a real book lands in ~5-10 min; a book needing multi-source TOC cross-checking can run 25+ min with 60+ tool calls (web_search ×14, web_fetch ×11) — that pace is CORRECT behavior, not a stall; confirm activity from `docker logs rakazo-worker-1 | grep agent.tool.completed` before declaring anything stuck.
- QC reads: Notion `table_row.cells` are lists of rich_text DIRECTLY (iterate and join each cell's list — no `.get("rich_text")` inside a cell); a long page read needs pagination AND a >60s timeout or the children endpoint times out mid-loop.
- `/v1/search` is FUZZY: querying the section heading loosely matches ~100 pages that merely mention 'chapter list' in prose — never infer widespread duplicate/old sections from a search hit count; open sample pages and check for actual `heading_2` + `table` blocks.
- Book pages hold per-chapter reading notes as `heading_3` (`Chapter #N- …`) — partially filled and that is fine; the new table is additive context, and a missing-chapter-notes page still gets a full table.

## Full-library reset to a NEW database (owner-decree pattern)
"Reset ฐาน" from this owner means: backup the old database → build a NEW database object with the SAME schema → rebuild from the authoritative source list — the OLD database stays untouched so anyone can still open its data (owner corrected an in-place archive-and-rebuild on this). Layers: old db = accessible archive · backup db (schema-mirrored copy of every row) = safety net · new db = production going forward.

### New-db creation
- Mirror the old schema by type: scalar types map straight (select/multi_select keep their option lists); `status` type is API-uncreatable → use select; relations fail when mirrored with dual_property — add them as one-way `{"relation":{"database_id":…}}` (validated) on a second PATCH pass; a property whose whole-batch create 400s is usually one bad entry (e.g. relations) — split the pass and add the failures individually to find it.

### Per-book page format (the owner-verified pilot)
- Row fields: Title verbatim from the source list · Author from the list · Energy Group assessed by the bot from the reading-energy profile (🟢 G.1 light browse / 🟡 G.2 medium / 🟠 G.3 heavy theory / 🔴 Boss academic-deep) · Status ⬜ QUEUED for new · Tags ONLY from the db's existing tag set · Year only when actually known (empty over guessed) · Source URL = the source-list link · Progress 0.
- Body order: cover image block FIRST → inline "Chapter List" database. REST cannot append a child_database block — create it with `POST /v1/databases` (parent page_id, `is_inline: true`, schema: Name(title) / #(rich_text) / Chapter Title (Original) / Core Message (ฉบับ PHON) / ผ่านฟิลเตอร์ 3 Laws ของ OPB / Status select ⬜ QUEUED·⏳ LOADING...·✅ INSTALLED).
- Covers from Amazon: CDN pattern `https://images-na.ssl-images-amazon.com/images/P/{ASIN}.01.L.jpg` works per-ASIN without scraping. Owner preference: convert to .webp (Pillow q85 ≈ −27%) before upload — uploads go through the hosted Notion connector only (see SKILL.md Notion bullet); REST tokens can't touch file_uploads.

### Chapter list rules
- Restore existing chapter data VERBATIM (titles, Thai core messages, per-chapter statuses including INSTALLED/LOADING) — never reset reading state to QUEUED on rebuild.
- RE-SORT at the destination: Intro → part headers BEFORE the first chapter of their section → chapter numbers ascending → Appx/Conclusion last. Never carry the source table's row order across — old queues come out scrambled and the owner reads by order.
- TOC source hierarchy: real published TOCs (Open Library, publisher pages, web) → consumer Gemini chat as a WITNESS ONLY for books nothing else covers — its answers ride Google's Books index but may be model recall, so cross-check ≥1 other trace + structural sanity (Intro first, contiguous chapter numbers, parts precede their chapters, appendix last) before insert; mismatches go to an owner-decision list.
- Kindle cloud books are DRM-walled — no direct TOC pull from the cloud library; local epub/mobi files (if the owner ever keeps them) are the only true one-shot source.

### List hygiene + phase split
- One row per TITLE (duplicate purchases merge onto the first ASIN); an omnibus/box-set = one row whose chapter rows are the sub-volumes; skip only rows the source list itself duplicates.
- Build a template row (status QUEUED, instruction paragraph + empty Chapter List) — the owner duplicates it for future manual adds (a real dropdown template is UI-only; API cannot create db templates).
- ONE BRIEF = ONE PHASE: bulk row creation (fast, scriptable) and per-book TOC hunting (slow, web research) are separate dispatches. A run that started on a brief cannot be re-steered — prompt edits mid-run have no effect; folding a slow research phase into a fast bulk phase makes the fast work crawl and forces a costly kill/requeue.
- Route rebuild work to the book-domain bot (Book Keeper) with a fully self-contained brief; Hermes keeps judgment + the cover-upload phase (the hosted connector lives on the Hermes profile — bots cannot file-upload).

### Display-title hygiene (owner: cards must stay ≤2 lines / equal size)
Notion has NO line-clamp or max-lines setting for card titles — the fix is shortening what the Title property holds. Split `Main Title: Long Tagline` at the first `: ` into Title = main + a rich_text `Subtitle` property (data moves, nothing is lost). Most Amazon-sourced titles (~95%) split cleanly; the remainder (edition-suffix titles with no colon, e.g. 'Expanded 10th Anniversary Edition') either stay or get hand-shortened by owner decision. After any bulk title rewrite, verify with a differently-shaped query or a direct `GET /pages/{id}` — the identical POST query body serves a stale pre-edit snapshot for minutes and will read as 'nothing changed'.

### Post-build QC phase (run AFTER bulk phases fully drain)
Two checks the builder's own dedupe misses:
1. Duplicate scan: normalize titles (strip subtitle — titles are split now — collapse spaces, lowercase); a normalized title with >1 row = keep the fuller row (has cover/has Source URL) and ARCHIVE the rest (never hard-delete; archived rows are the recoverable layer). Count the pre/post totals and report kept/dropped per pair.
2. Cover-ASIN cross-check: the cover image-block URL must embed the SAME ASIN as the row's Source URL (`amazon.com/dp/{ASIN}`) — a mismatch means the builder matched a row to the wrong source entry; fix the image-block URL to the row's own ASIN CDN pattern, and fill rows missing an image block entirely with the same pattern. Report per-fix title lists.
3. Chapter-count sanity (the third check, found in the first real sweep): over-extracted TOCs exist — a TOC hunter that scrapes sub-headings/sentence lines turns them into fake chapters (real 5-20-chapter books shipped 40/73/93/179 rows). Rule: business/self-help runs 5-25 chapters — a Chapter List ≥30 rows, or rows whose titles are whole sentences, is over-extraction. Cleanup = re-source from STRICT sources only (Open Library `table_of_contents`, publisher page — never random review text), keep rows present in the verified TOC, ARCHIVE rows outside it (never hard-delete), re-add missing real chapters in book order, and books with NO verifiable TOC get their rows fully archived + a report line (owner fills via Gemini chat later).

### Status backfill (TOC hunter briefs specify only # + title)
The TOC hunter's rows ship WITHOUT a Status value by design — backfill ⬜ QUEUED over every row missing one as a separate mechanical pass. Write the backfill as a RESUMABLE skip-if-already-filled script: it re-scans every book, patches only rows whose Status is empty, and therefore survives a kill without duplicating work — a full-library sweep WILL hit 429s (the fleet's own jobs draw the same 180 req/min budget), so gate each PATCH with retry-and-backoff (429/5xx → wait 10s×attempt) and a ≥0.4s inter-patch sleep instead of trusting a sleep-only loop.

### Core Message ฉบับ PHON fill (voice layer — after TOC exists)
The TOC phase fills structure only; Core Message and the 3 Laws column ship EMPTY by design and get filled by **Adduck Writer** (the voice bot — Book Keeper is mechanics and cannot write in the owner's voice). Kit files copied to `shared/soul-kit/` for the bot; it must read ALL five before writing: adduck-SOUL.md (voice/identity), Main_Data_for_UDO.md (owner's core data), OPB_Core_System.md (the 3 Laws — source for the filter column), Rakazo_Drafting_Voice_Guide.md, phon-identity.md. Batch 8-10 books per run in alphabetical order with a continuation pointer in the report (the full library is thousands of chapters — multiple runs, never one). Per chapter: Core Message = the chapter's core in the owner's voice (Thai, 1-2 sentences, straight talk, no publisher voice) written from the chapter title + model knowledge of the book; the 3 Laws column = a one-line verdict citing which law applies; Status untouched. The bot must report an UNCERTAIN-CONFIDENCE chapter list (deep-cut/omnibus editions are not reliable from model memory) for owner review instead of presenting guesses as settled.

### Manual transcription into the Products table (PDF manuals → product pages)
Same shape as book chapter lists, different target: each manual PDF maps to its product ROW in the Products database (match by name; all rows already exist for a released manual — never create product rows). Rules: (1) mirror the chapter-table structure of an ALREADY-transcribed product page (open one first, copy its child-DB name/properties) — never invent a schema; (2) for products already transcribed, VERIFY the table against the PDF and only append missing chapters; (3) per chapter: original chapter title + a 2-4 sentence Thai summary of the chapter's core (transcribe the core, not raw sentences); (4) update the row's `Chapters` number property to the final count. Extract PDF text with pypdf/pdfplumber in the bot sandbox (no pdftotext on the host).