# Pipeline automation — sweeper, status maps, CD↔GP join, Notion API pitfalls

Hermes-side automation for the Gap Programmer content pipeline (OpenBot runs the writing/copy/image workflows; Hermes runs the sweeper that keeps Notion state honest). Canonical script: `~/hermes-agent/scripts/drop_sweeper.py` (git-backed), cron job name `drop-sweeper` hourly, delivered via `~/.hermes/scripts/` copy — sync that copy on every edit (cron traverses-checks symlinks and rejects them).

## Sweeper duties (v4)

1. **Drop cascade**: CD row flipped to `drop` → archive the CD row AND its GP pair (matched via Draft Link, see join mechanics below). Owner decision: cascade stops at Notion — never delete from the live WordPress site (already-published pieces stay on the site).
2. **Publish-sync**: CD row in `📥 รอ copy` whose GP pair reached `✅ Published` (GP is the truth side — it carries Publish Date stamped by the real publish) → flip CD to `✅ Published`. Without this the CD list shows finished work as stuck.
3. **Research Topics cut**: Status `ตัด` → archive immediately (owner decree). `เลือกแล้ว` rows are NEVER touched — they await the owner's decision.

The sweeper is silent when there is nothing to do; every archive is logged to `~/hermes-agent/drop-sweeper.log` (recovery = unarchive by id).

## Status maps (do not invent new states — reuse)

- Content Drafts: `✍️ AW writing` → `🟦 รอส่ง Benz DNA` → `🔍 Benz review` → `🧬 DNA review` / `🔧 แก้ตาม verdict` → `🏁 พร้อมโพสต์` → `🟧 Visualizing` → `📥 รอ copy` → `✅ Published`; plus `Research`, `Phon picked`, `drop`.
- GP-Content: `⬜ Idea` → `🟨 Drafting` → `🟧 Visualizing` → `🟦 Ready` → `✅ Published`.
- Research Topics: `รอเลือก` → `เลือกแล้ว` → `ส่งเขียนแล้ว` / `ตัด`.
- CD `📥 รอ copy` is BY DESIGN until real publish — it is not a stuck marker. Diagnose stuck work by matching CD↔GP (below), not by row age.
- GP row parked at `🟨 Drafting` with a filled body = an UNFINISHED copy job (meta left blank mid-run). The Copy task carries a standing 'กติกา Drafting' rule: treat such pairs as branch (b), fill the missing image meta from the source CD's sidecar, and flip to `🟦 Ready` — diagnose 'why is this still Drafting' by checking the meta fields, not by re-running the workflow blindly.

## CD↔GP join mechanics

- GP title property is `Headline` (not `Name`) — a `Name` lookup silently returns empty titles.
- Join key: GP `Draft Link` (url) contains the CD page id with dashes stripped (`cd_id.replace('-','') in draft_link.replace('-','')`). Match by containment, never by dict lookup on the whole URL — the URL carries a slug prefix.
- Do not assume a `Source` property on GP — it does not exist; Draft Link is the only join.

## Notion API pitfalls (each cost a debug cycle)

- Data filters on select properties use `"select": {"equals": "..."}` — `"select": {"name": ...}` is schema shape, not filter shape, and 400s.
- Linked rich_text nests the link INSIDE the text object: `{"type":"text","text":{"content":..., "link":{"url":...}}}` — a `link` key beside `text` is a validation error.
- Page create accepts `children` in one call (≤100 blocks) — append-children is the fallback only for >100.
- Views cannot be created or listed via API/MCP (UPDATE_VIEW needs an existing view_id and no list tool exists) — after creating a new database, hand the owner the exact view specs to click in the Notion UI.

## Short-video class (คลิปสั้น DB `437df8d8-8d8c-81bd-876a-e51d3ee2ecdc`)

- Schema: ชื่อคลิป (title) · Status (`💡 ไอเดีย`→`📝 สคริปต์`→`🎥 ถ่ายทำ`→`✂️ ตัดต่อ`→`🔍 ตรวจ`→`🏁 พร้อมโพสต์`→`✅ โพสต์แล้ว`/`drop`) · Topic (relation→Research Topics) · Article ID · Hook 3 วิแรก · Duration (≤15/15-30/30-60/60-90 วิ) · Format (พูดหน้ากล้อง/VO+ภาพ/ข้อความเลื่อน/จับหน้าจอ/รีแคปกราฟิก) · Platform (FB Reels/FB Feed/IG Reels/TikTok/Shorts) · Aspect (9:16/1:1/16:9) · Caption · Hashtag · CTA · Post Date · Published Date · Video File · Review Note.
- Full script lives in the page body as: H2 Shot List (timed bullets) → H2 บทพูด (VO) → H2 Visual แนะนำ — never crammed into columns.
- Clip script recipe (owner records himself, Facebook-first): hook must land inside 3 s (direct question / shock line / real number); ≤60 s ≈ 130-150 spoken Thai words; first-person เรา voice; CTA is three-layer — read the full piece (link in comments) → comment-prompt (which side are you on) → service offer (audit). Reuse the WordPress launch clip page as the known-good template.
- `Clip Scripter` agent (OpenBot, deepseek-v4.1-flash via Go) writes scripts from `💡 ไอเดีย` rows into this shape; standalone agent — not wired to any workflow, invoked by chat until a trigger is attached.
