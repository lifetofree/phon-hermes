---
name: gp-publish-pipeline
version: 1.4.0
author: KhaoKlong (Hermes)
license: internal
metadata:
  hermes:
    tags: [gap-programmer, publish, wordpress, facebook, notion-webhook]
    related_skills: [content-notion-ops, content-pipeline, openbot-selfhost]
description: "Use when the flip→WP→FB publish pipeline runs or breaks."
---

# GP Publish Pipeline (flip → WordPress → Facebook → write-back)

## When to Use

Load this when the owner flips a Gap Programmer row to ✅ and you must watch/verify the auto-publish chain, when the receiver/bridge/crosspost scripts need changes, or when Facebook/WordPress publishing behaves wrong. Notion write-back conventions live in `content-notion-ops`; draft/content rules in `content-pipeline`.

## Delegation rule (owner preference — hard)

When a flow agent can perform a task, fix its CONFIG (model, capability) and let the agent do it — never hand-roll an API workaround that duplicates an agent's job. Hand-rolled duplicates also hit capability walls the agent does not have (the flow's integration can insert content into CD rows; the Hermes integration cannot).

## Owner communication (hard)

Present choices as **a/b or 1/2/3 — never ก/ข/ค**: the owner dictates replies through voice-to-text, which garbles Thai letter names ("ข.ก" lands mangled); Latin letters and digits are dictation-safe. Confirm the pick by echoing the option's content, not just its letter.

## The chain (in order)

1. Owner flips a GP row to ✅ (must have divider + their edited image, or the row waits at the gate).
2. Notion webhook fires the receiver (`http://127.0.0.1:8890/`) — HMAC verified; strip the `sha256=` prefix before comparing signatures (missing strip = 401 with a matching sig).
3. Bridge (cron every 5 min + lock file) picks up the row: lookup the WP post by slug; if missing, CREATE with `status=publish` immediately — WP self-dates, never patch dates retroactively. Attach the owner's edited image as featured (webp kept, converted to PNG only for FB).
4. Write back to the GP row — exactly 3 columns: `Site URL`, `Publish Date` (Thai time, literal `+07:00` — never send UTC for the owner to add), `Facebook URL`.
5. Facebook post via Page token, 1 post per row (flood guard).
6. FB Story on the same publish — upload the SAME cover unpublished (`published=false`), then `POST /{pid}/photo_stories` with `photo_id`. The edge takes NO text (title/excerpt live on the feed post only) and the landscape cover ships as-is (owner decision — no 9:16 variant). Deduped by `cp["story"]`, gated on the feed post being ok.

## Notion webhook scope (owner asks about this — know it cold)

The subscription is per-INTEGRATION, not per-database: Notion's webhook UI has no "add database" and no table scoping, so every DB shared with the integration (GP, Research Topics, Content Drafts) already streams its events to the one receiver. Event payloads are minimal — the parent carries only `type: database`, never the database id — so do NOT try to route by parent id in the receiver. The receiver has two routing duties: (1) wake the bridge on any page event — the bridge stays the router for GP crosspost + RT→content-draft; (2) the CD leg: read the page's Status from the API and fire the next flow's webhook DIRECTLY on a flip into 🏁 (image) or 📥 (copy), deduped by a per-page last-status file with first sighting = seed silently (a receiver restart must never mass-fire on pre-existing rows). Flip routing has since grown: 📥 with NO cover file (`docker exec ls /data/outbox/covers/<filename>.png`) fires the IMAGE webhook instead of copy — copy must never run pre-cover — and 🔧/🧬 flips fire the DRAFT webhook so AW starts verdict fixes immediately instead of idling until the daily schedule. Dedupe caveat: a status seeded before its rule existed never self-fires — after upgrading the router, fire that one transition by hand. The bridge's own CD-fire leg stays OFF (`CD_FIRES_ENABLED=False` — its state-save bug caused a firing loop) — the hook is the only CD firer. The cron stays as the second layer so nothing depends on the webhook alone. The receiver runs as systemd user unit `notion-hook.service` (Restart=always) — run bare it dies silently and the webhook starves; funnel path `https://phon-server.scorpion-tint.ts.net/notion → 127.0.0.1:8890`. Publish schedules (Bangkok): draft daily 09:00, image 09/12/15/18, copy 08:30, scout 07/13/19.

Scripts: `~/.hermes/scripts/pipeline_bridge.py`, `crosspost.py`, `notion_hook.py` (synced to `~/hermes-agent/system-recovery/scripts/`; commit + push after every change).

## Facebook API facts (proven empirically)

- **Development-Mode posts to the OWN page are PUBLIC** — no Business Verification, no Live Mode, no App Review needed (an app no outsider logs into never needs review). A rejected Business Verification = drop it, do not retry.
- **Never-expiring Page token:** Graph API Explorer (pages_manage_posts + pages_show_list) → Access Token Debugger "Extend" (60 days) → GET /me/accounts with the long token → the resulting Page token never expires (revoked only by a FB password change). Keep it in the auth state file and have code read it from there.
- **Visibility test = `photo.php?fbid={photo_id}` ALWAYS.** `permalink.php?story_fbid` (the text-post URL) shows "content isn't available" for photo posts that are public; a deleted post shows the same. Never conclude "hidden" from a not-available page.
- **`403 publish_actions deprecated` = a stale/legacy token, not a permission problem** — a freshly exchanged Page token publishes fine; re-exchange rather than debugging scopes.
- **IG must have ONE owner: the bridge (Meta API).** Never also enable JetPack IG auto-share — WP publishes would double-post to IG. JetPack's share format is also title-only (no full caption).
- **IG posting prerequisite = the Page↔IG business link, and only the owner can create it** (Page settings → Linked accounts → Instagram; the API cannot create the link). Verify with `GET /{pid}?fields=instagram_business_account` — empty means blocked even when the token has `instagram_content_publish`; after the owner connects, propagation can lag — poll before concluding failure. Jetpack Social's `Instagram Business` connection demands the same professional account, so it is NOT a workaround; if it is wired as an interim IG poster, connect IG ONLY (FB leg double-posts) and keep the bridge's IG leg off. Capture the new `instagram_business_account` id into the state (a hardcoded old id goes dead and 400s).
- **Story publishing** rides `pages_manage_posts` via the `photo_stories` edge (photo — image only, no text field) or `video_stories` (video — the only story form that accepts a description).
- **WP posts inserted directly as `publish` never trigger Jetpack Social** — no draft→publish transition means share-status reads `done:true, shares:[]` while IG stays silent. `_wp_create_post` creates as draft then PATCHes to publish in the same run so the transition fires the IG auto-share; an already-published post can be flipped draft→publish by hand (a seconds-long unpublish) to force the share.
- **Read a Page token's scopes with `GET /debug_token?input_token={page_token}&access_token={app_id}%7C{app_secret}`** (id + secret live in the auth state) — `/me/permissions` rejects Page tokens with `(#100) nonexisting field`.

## Pitfalls (each cost a debugging round)

- **Tokens live in the auth state file (`crosspost-state.json`), records in the pipeline state file** — resolve the posting token from the auth file DIRECTLY; resolving through the pipeline state finds no token and silently falls back to a dead one ("Cannot parse access token" while the new token tests fine).
- **Skip gates must know when the chain is done:** skip "unchanged" only when EVERY enabled leg has succeeded (`fb == ok` when FB is on) — a plain attempted+unchanged skip starves a failed leg of retries forever. Two nested skip layers (bridge gate + runner's own early-exit) must agree. **But never add a NEW leg's flag to a pre-existing skip gate:** rows completed before the leg existed read as incomplete, so sweeps re-run the whole library — old posts get stories and Publish Dates get bumped to processing time (the story rollout re-fired a row within minutes). New legs fire inside the runner behind their own per-row flag and grandfather pre-existing rows; a missed new leg on an old row stays missed until the owner re-triggers.
- **Patch the dict that is actually fired:** before adding keys to a patch dict, check whether it gets rebuilt before the send (adding to a rebuilt-away dict = silent key loss). Grep references before removing/renaming a variable — a mid-sweep NameError silently kills the whole leg.
- **Logs: a sweep started before a commit runs the old code/token** — never conclude "the fix didn't work" from log lines older than the fix; wait for a fresh run after the lock clears.
- Re-running a row = reset that row's record BY HAND (pop its flags); never auto-clear per last_edited — the write-backs update edited themselves and would loop forever.
- **A `schedule` trigger with `next_due_at = NULL` never fires** — the engine reads only that column, and a manual cron edit leaves it NULL while sibling triggers keep advancing (the image flow starved ~2 days this way). Fix: UPDATE it to a past timestamp — the engine fires within ~60s and snaps next_due back to the grid.
- **In script `api()` helpers that concatenate `"/v1" + path`, keep the leading slash on every path** — `"pages/{id}"` builds `v1pages/…` → 400 `invalid_request_url`. And a smoke test that matches 0 rows never exercises the write path — prove a write once with a real matching row (the slash bug survived weeks because every smoke test flipped 0 rows).
- **Research Topics DB rejects server-side select filters** (400 on `{"property":"Status","select":{…}}`) — query unfiltered and filter in code. `rich_text` elements cap at ~2,000 chars each: appending to an over-cap property means PATCHing the existing elements array back PLUS a new element, never lengthening one.
- **A webhook relay must target the FULL webhook URL — route id PLUS the secret path suffix — and post plain JSON mirroring the bridge's proven transport** — a relay built on the bare route id 401s forever (the suffix IS the auth), and Svix-signing with a rotated secret 401s too; symptom is upstream 401 wrapped as relay 502. When a previously-working relay starts failing, check `workflow_trigger_webhooks.updated_at` for a secret rotation — and never declare a relay working without one end-to-end run (the copy relay sat broken for days because nothing ever exercised it).
- **Never blanket-mark flags true across many rows** (bulk "already bound" seeds): any row whose leg never actually ran is silently starved — its Site URL never gets written and no retry ever fires. Flags must reflect what really happened per row; fix by clearing the wrongly-marked flags (only rows that have a real post to bind), then let the sweep finish them.
- **A Notion title-filter query returning 0 rows = suspect the filter, not the data**: the title filter matches an exact substring ("Apple iCloud" misses "Apple เปิด iCloud+"), and a silent empty result made a manual flow-fire skip without printing anything. Echo the row count before acting on a query result. Property names differ per DB: CD title = `Name`, GP title = `Headline` — a filter on the wrong property name is a 400, not an empty list.
- **docker exec with a heredoc runs but produces no output** — either pipe it with `docker exec -i <c> python3 -` (no `-i` = stdin never attaches and the command exits silently empty) or write the probe to a local file, `docker cp` it in, run `python3 /tmp/<file>` inside the container. A probe that "succeeds" with zero bytes is the missing stdin, not a clean result.
- **Split the age gate by action, not by leg:** binding an existing WP post's link back is safe for any row (no create), while CREATING a post must stay behind the 7-day gate (old rows without a post are skipped, never back-dated into existence). One blunt gate that blocks both either floods old rows or starves harmless write-backs.
- **Notion row PATCH succeeding while children append 400s `invalid_request_url` = the integration lacks the 'Insert content' capability** — properties and content-blocks sit behind separate capability toggles (Notion → Settings → My connections → the integration → Capabilities). Isolate by appending a paragraph-only block: if that also 400s, it is the capability, not the payload. `/v1/fileUploads` needs a newer API version than 2022-06-28 — fallback: upload to WP media, embed as an external-URL image block, clean temp uploads with `DELETE /media/{id}?force=true`.
- **When checking 'can X insert into Notion', read a row X already processed** — a published CD row's image block backed by `prod-files-secure.s3` proves the flow's integration uploads into Notion itself; do not infer capability from a capability list or from one failed attempt of a different integration.

## Verification contract (after every flip)

Confirm from Notion itself, not from logs: the 3 columns populated (Publish Date = Thai +07), the WP and FB posts open for real, no ERR from a post-fix run, and the sweep settles to clean skips. Report each stage with its timestamp as it happens — never go silent and summarize at the end.

## Flow-agent statuses (Content Drafts side)

AW/Critic agents that finish without flipping the CD status leave rows stuck (🔍 Benz review / 🔧 แก้ตาม verdict). Fix: re-fire the flow webhook (a fresh run continues from the current status) AND permanently fix the agent task text so finishing = always PATCH the next status. A stuck status with flow=done = fix the task text, not just re-fire.

Flow task text IS editable through the OpenBot DB (`workflow_nodes.fields_json`) but ONLY behind the clash procedure: read `graph_revision`, wait ~70s, require it unchanged, patch the node text, bump the revision, read back — and the owner must reload the canvas tab before re-editing (a stale open tab pushes the old graph over the edit; one AW edit was lost this way and had to be re-applied). Paste-ready rules (append to each agent's task):

- AW: `กติกาบังคับ: เมื่อเขียนบทและบันทึกลง CD เสร็จ ต้องเปลี่ยนสถานะแถวนั้นเป็น "🔍 Benz review" ทุกครั้ง — ห้ามจบงานโดยไม่เปลี่ยนสถานะ`
- Critic: `กติกาบังคับ: เมื่อตรวจและเขียน verdict เสร็จ ต้องเปลี่ยนสถานะแถวนั้นเป็น "🔧 แก้ตาม verdict" ทุกครั้ง — ห้ามจบงานโดยไม่เปลี่ยนสถานะ`
- Copy flow: `กติกาบังคับ: เมื่อ copy เนื้อหาลง GP เสร็จ ต้องเปลี่ยนสถานะแถวใน CD เป็น "🏁 พร้อมโพสต์" ทุกครั้ง (เพื่อ trigger image flow สร้างรูปต้นฉบับ) — ห้ามจบงานโดยไม่เปลี่ยนสถานะ`

### Image stage (🏁 → content-image flow) — name WHO performs each flip

The image flow fires from the receiver's CD leg on a flip into 🏁 พร้อมโพสต์ OR 📥 รอ copy (both are valid flip points — the image task's gate accepts either status). If a flip produced nothing, fire by hand: POST the flow webhook (WEBHOOKS dict in pipeline_bridge.py) with `{contentId: <CD page id>, status: "🏁 พร้อมโพสต์"}` — HTTP 200 and the ComfyUI image lands in the CD within minutes. The image agent writes its own order file (`tasks/image/<content_id>.md`, ends with `WROTE ORDER`) when one is missing and then GENS IN THE SAME ROUND (owner order: fire consecutively, never wait for a schedule slot between stages — cap 2 pages per run; pages beyond the cap wait for the next trigger). On QC PASS the QC agent closes the loop itself: `curl -s -X POST http://172.23.0.1:8787/copy -d '{"contentId":"<content_id>","status":"รอ copy"}'` fires the copy flow (172.23.0.1:8787 = `openbot-wh-relay.service`; QC FAIL = no curl, fix the cover first). Generation runs on ComfyUI — systemd user unit `comfyui-server.service`, port **8190** (not the usual 8188; testing 8188 makes it look dead when it is fine). The finished cover plus 4 sidecar files (`.alt.txt/.title.txt/.caption.txt/.description.txt`) land in the OpenBot container at `/data/outbox/covers/<filename>.png`; fetch with `docker cp container:/data/outbox/covers/<name>.png <local>` and send the image to the owner directly. A QC Vision agent reporting "โมเดล session นี้อ่านภาพไม่ได้" = check the configured model FIRST (`projection_agents.model` — see `references/openbot-db-introspection.md`): a text-only local model (e.g. `local-unsloth/UD-Q3_K_XL`) makes the claim TRUE — the fix is the owner swapping that agent to a vision model (Qwen/Gemini) in the OpenBot UI, model-per-agent is UI-only. If the configured model IS a vision model, the claim is false — QC the image yourself and never gate a publish on it. Either way the cover is usually already generated in the outbox; verify the files exist before re-firing. Permanent fix = the copy flow's task text gains "after copying, flip the CD row to 🏁 every time". Rule: for every status transition in a flow chain, name WHO performs the flip — an orphaned transition is a silently dead stage, discovered only when the owner asks why an artifact is missing.

### Benz RE loop (verdict → playbook — know what enters the stockpile)

The receiver's CD leg collects verdicts: on any CD page event with a non-empty `Benz Verdict` property, append to `~/hermes-agent/content-study/benz-re/verdicts_raw.json` (dedupe title+verdict; repo dir, committed). **Skip any verdict whose opening carries the owner's label "AI วิจารณ์ ไม่ใช่เบนซ์เอง"** — the owner pastes AI critiques into the same property but tags them; the playbook stockpile takes REAL Benz DNA verdicts only (owner ruling — RE source = Benz DNA ตัวจริงเท่านั้น). The distilled playbook lives in the OpenBot container at `/data/outbox/BENZ-PLAYBOOK.md`, and AW + Critic read it at STEP 0; the RE cron (every 6h) proposes new rules and KhaoKlong filters/merges them (owner directive: Hermes filters so the stockpile stays lean). Stockpile entries predating live collection carry no timestamp — never re-import them.

### Local-model agents: pi sessions accumulate — monitor + reset

A pi-runtime agent keeps ONE conversation across every workflow run, and on a local model each call re-reads that whole stack as cached tokens (AW peaked ~8M cached/call → 30–90 min runs). The unsloth server caps context at its `-c` value with `--no-context-shift` — over the cap calls ERROR, nothing trims. Monitor pattern (no_agent cron, zero tokens): read the agent's latest `agent_usage_records.tokens_json` → when `cachedInput` crosses the threshold (1M) AND its flow has no `running` workflow_run, archive the agent's pi session dir `/data/.pi/agent/sessions/--data-OpenBot-Agents-<agent_id>--` to `sessions_archive/` — the next run starts fresh. Script: `scripts/aw_context_monitor.py` (repo + `~/.hermes/scripts/`; its state file records the last usage rowid so one reset never repeats). Never reset mid-run; durable knowledge lives in files (playbook / lessons / task text), not the conversation — a between-topics reset loses nothing.

## Research Topics lifecycle (select → write → publish)

When the owner accepts a topic, AW sets the RT row to "ส่งเขียนแล้ว" (sent-to-writing) instead of archiving, and appends `CD: <page_url>` as a NEW rich_text element in the row's Note — that link is the only join between RT and CD (no relation column exists, and the CD title can be renamed later). The publish-sync `archive_written_topics()` (sync_gap_programmer_content.py) archives the row once the linked CD page hits ✅ Published. Rows created before this rule carry no CD link and never auto-archive — archive them by hand at publish time. Append to Note by PATCHing the whole existing elements array plus one new element; never replace the array with only the appended text. Agents with no RT authority must never touch RT rows — the copy agent once archived a live 'ส่งเขียนแล้ว' row minutes before its publish as improvised cleanup; the copy task now carries a permanent RT prohibition. If an RT row vanishes mid-flow, suspect an agent, recover from Trash, and add the prohibition line to the offending task.

## Research Topics trigger (owner re-selects topics — know this)

Firing on STATUS-CHANGE ONLY misses re-selections: re-picking the same topic leaves the status "เลือกแล้ว"→"เลือกแล้ว" and the old diff never fires (the owner's "ไม่วิ่งเข้า CD" bug). The state now stores `name|status|last_edited_time` per row and fires when status is เลือกแล้ว AND (newly selected OR edited differs). Old 2-part state entries migrate to the new format WITHOUT firing (already fired once) — a format migration must never duplicate flow runs. The RT→draft flow accepts 200 and continues from the existing CD row; a 200 does not guarantee a NEW row for a topic the flow has seen.

## Token economics (owner asks — answer precisely)

Bridge, receiver, and cron are pure Python — zero LLM tokens at runtime, unlimited polling is free. Token costs live only in (1) the flow agents (AW/Critic/Scout/Copy — owner's Go/kilo/local side) and (2) owner chat with KhaoKlong. The cron "insurance" is the same script, so the fallback layer costs nothing extra.

When auditing stuck CD rows, verify against reality before flipping: a row whose article is already live on WP (check the slug) gets flipped to ✅ Published as pure bookkeeping; a row with no image in GP is CORRECTLY waiting (the gate works — the owner adds divider+image and the pipeline takes over). Also sweep for rows with an EMPTY status or a weeks-old 🏁 — both need an owner decision (set/archive), not automation.

OpenBot DB introspection recipes (real table/column names — guesses return `no such column`): `references/openbot-db-introspection.md`.
