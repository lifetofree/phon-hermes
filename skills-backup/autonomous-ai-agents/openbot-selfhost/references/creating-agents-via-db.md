# OpenBot agent registry — diagnostics + why NOT to create agents via db

## Outcome rule (owner-visible failure, verified twice)
**Create agents ONLY in the OpenBot app.** Direct INSERT into the server's db lands server-side (the server even auto-creates companion `projection_threads`/`projection_thread_reads` rows for the injected agent on its next reconcile) — but the app NEVER lists them: the agent list the app renders is registered through the account/cloud sync that fires only on app-driven creation. Symptoms of a db-injected agent: rows intact in db, `PRAGMA integrity_check` ok, `openbot status` online, app still shows the old list after close/reopen AND after a version update. Do not retry this route; if orphan rows were already injected, remove them before the owner creates the same agent in the app (duplicate names).

**Workflows: same dead end (tested 6 Dec, 0.85.0).** A schema-legal workflow (workflows + workflow_nodes + workflow_edges + workflow_triggers + workflow_versions rows, CHECK constraints satisfied) was injected with a schedule trigger and `next_due_at` ~8 min out — the server NEVER fired it (0 rows in `workflow_runs`/`workflow_steps` past the due time) and the app canvas shows nothing. The workflow engine only processes app-created graphs. Schema contract learned anyway: `workflow_nodes.schedule_json` must be NULL unless kind='trigger' (CHECK constraint); edges use port_type ('text'/'image'/'file') and branch ('yes'/'no'); triggers kind ∈ ('manual','schedule','webhook'). Build workflows on the app canvas with the owner.

## Cleanup of injected orphan rows (stop → edit → cp → start)
1. Backup: in-container `.bak` copy + `docker cp` to host `~/hermes/backups/openbot/`.
2. `cd ~/openbot-real && docker compose stop openbot`; `docker cp` db out.
3. In the host copy: `DELETE FROM projection_agents WHERE agent_id=?` + `DELETE FROM projection_threads WHERE thread_id=?` + `DELETE FROM projection_thread_reads WHERE thread_id=?` for each injected agent (threadId from agent_json).
4. Remove the injected agents' workspace directories from the volume with a helper container (mount `openbot-real_openbot-data` at /d and delete `/d/OpenBot/Agents/agent-<uuid>` with normal directory removal, matching the existing dirs' ownership).
5. cp db in (while STOPPED), `docker compose start openbot`, verify integrity + remaining agent names.

## What the db looked like (useful for diagnosis only)
- Registry: `/data/.config/OpenBot/openbot.db` → `projection_agents` (agent_id, thread_id, model, updated_at, sort_order, **agent_json**, last_event_sequence). Name/instructions live INSIDE `agent_json` — there is no name column; use json_extract.
- Companion tables the server reconciles for a valid agent: `projection_threads` + `projection_thread_reads` keyed by threadId (`openbot-thread-agent-<uuid>`); workspace `/data/OpenBot/Agents/agent-<uuid>/`.
- Sync mechanics: the server announces the agent list to the app via `agent.preview-updated` events (aggregate_type `agents`, payload `{"agents":[<agent_json>...]}`) in `orchestration_events`. Appending such an event manually did NOT make the app show injected agents — the event log has ~2,000-row retention (old events get trimmed while you work, so never template off a sequence number you saw earlier).
- `orchestration_events.command_id` is NOT NULL — insert needs a fresh uuid for both event_id and command_id.
- `agent-data.db` under `/data/OpenBot/Shared/Data/` is just an empty metadata table — not an agent store.
- dbus ERROR lines in `docker logs` = normal Electron noise.
- Legacy gotchas that still hold: docker cp/exec INTO a stopped container fails (do container-touching steps while running, db steps while stopped); helper-container volume is `openbot-real_openbot-data` with the leading `/data` stripped from paths.

## The app-side creation pattern (what actually works)
- Owner creates the agent in the app (same flow as Watchdog/Critic); model `opencode/big-pickle`, provider `opencode`.
- **The app's description field caps at ~2,000 chars.** Paste a SHORT description (~1,100-1,500 chars) that carries persona + hard rules + a MANDATE to read the full brief file first: "ขั้นแรกของทุกงาน: อ่าน /data/outbox/<NAME>-BRIEF.md (ฉบับเต็ม ชนะข้อความนี้เมื่อขัดกัน)" — the full brief lives in the outbox and wins over the field. Future role edits = edit the file, never the field.
- Known-good short/full brief pairs: `~/hermes-agent/openbot-migration/briefs/CEO-SHORT.md` (1,150 chars) + `CEO-BRIEF.md`, `AW-SHORT.md` (1,096) + `AW-BRIEF.md`.

## Bridge conventions (core content team)
- `outbox/tasks/<สายงาน>/<date>-<job>.md` = CEO work orders per lane.
- `outbox/drafts/YYYYMMDD-cnt-<slug>.md` = AW drafts; Hermes ingests to Content Drafts (Notion writes stay Hermes-only).
- `outbox/reports/YYYY-MM-DD-daily.md` = CEO daily report across ALL lanes (KhaoKlong reads + presents to owner — one reporting mouth).
- `outbox/status.md` = Hermes-written board snapshot across all lanes; CEO must not guess Notion state without it.
- `outbox/benchmarks/` = owner-supplied Benz DNA feedback; read-only for agents.
- `outbox/AGENT_LESSONS.md` = copy of rakazo LESSONS.md; agents re-read it every job.

## Team Notion access (6 Dec) — REST token, no MCP needed
- OpenBot has an MCP framework (`/data/.config/OpenBot/openbot-mcp-access-v1.json`) but it is empty and app-registered only. Working path: agents have full shell → **Notion REST API with a token file**.
- Token file `/data/outbox/.notion-env` (host: watchdog-inbox/.notion-env, **gitignored — the outbox is now its own repo** `lifetofree/openbot-team`, split from phon-hermes per owner). Agents source it → $NOTION_API_KEY + `Notion-Version: 2022-06-28`. Verified HTTP-200 from inside the container.
- Per-role scopes (in briefs): CEO = READ-ONLY (Content Drafts/Research Topics/Idea/Books, ids in brief) · AW = Content Drafts only, own pages (create + flip ✍️→🔍), never Benz Verdict/🏁/📥/✅/schema/delete · Watchdog = Research Topics upsert (OVERWRITE rows at รอเลือก by topic/source; never เลือกแล้ว/ตัด/ส่งเขียนแล้ว; never Content Drafts/Idea) — written into AGENT_BRIEF.md · IG = no Notion (files only).
- Old "Notion writes stay Hermes-only" rule is superseded by owner decree 6 Dec ("ให้เข้า notion ได้ เหมือนที่ rakazo เข้าได้") — Hermes still owns flow-critical writes (cover embed, copy, publish gates).

## IG agent + ComfyUI (verified 6 Dec)
- **ComfyUI IS reachable from the OpenBot container** at `http://172.18.0.1:8190` (curl /system_stats = 200).
- IG flow: load `outbox/ig-workflow.json` (copy of z-image-template-cover-server.json, Z-Image Turbo cfg=1/steps=8) → edit ONLY node "3" prompt, node "6" size (1152x704 for covers), node "7" seed → POST /prompt → poll /history → GET /view → save `outbox/covers/<content_id>.png` + `<content_id>.alt.txt` (EN) → **POST /free {"unload_models":true,"free_memory":true} after EVERY render** (VRAM rule).
- Z-Image cover identity fix: turbo drops attributes placed LATE — identity adjectives FIRST: "a white duck mascot wearing **big round black sunglasses** and a red backwards cap, chibi 3D render, ..." + "no text, no letters, no words in image" tail; never negations inside positive ("no clothes" disaster). Verified on 3 covers.
- Memory toggle in app settings: ON — it is the agent's own experience accumulation ("โตไปกับนาย"); SOPs stay in outbox files, never moved into memory.
