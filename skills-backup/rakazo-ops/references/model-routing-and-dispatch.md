# Model routing + bot dispatch (rakazo fleet)

## Model routing: tiers, roles, fallbacks

Fuel lives in two places — edit the one that matches the ask:

- **9router chains** (`fleet-quality`/`fleet-chain`/`fleet-mid`): combos table in `/home/lifetofree/.9router/db/data.sqlite`, column `models` = JSON array of `provider/model` strings; gemma local is the last entry (final fallback). After editing: `docker restart 9router`, sleep 8, then probe `POST http://127.0.0.1:20128/v1/chat/completions` (Bearer = key from `apiKeys` table) with `"model": "<combo name>"` and confirm the response `model` field shows the expected lead model.
- **OpenBot role choices** (what the app's Models console edits): table `user_model_role_choices` in rakazo postgres — plural name (singular fails information_schema); rows keyed (userId, role, position); `role` ∈ `main`/`approval`/`computer` (enum in `/app/packages/contracts/src/models/model-roles.ts`); `position` order = the fallback chain; `credentialId` selects which credential's baseUrl+key the app calls. The app reads these rows live per call — no app restart needed.

Probe model availability BEFORE wiring it into a chain: tiny `"ตอบคำเดียว: ได้"` request through 9router using the exact model id. Reasoning models (kimi-class) burn tokens before any content — set `max_tokens` ≥ 300 for probes and real calls, or content comes back empty and reads like a failure.

Reachability: containers reach host services at `172.18.0.1` — gemma llama-server = `http://172.18.0.1:8080/v1`, model id = the full `.gguf` path, no key. Zen-hosted models (kimi/luna) route through 9router (prefix `zen/`); hitting the zen header proxy (8091) directly from scripts can trip upstream bot-walls — keep zen calls on 9router.

Standing rules:
- GLM/z.ai quota is Hermes-only fuel — never put `glm-api/*` into fleet chains.
- Credentials in `user_model_credentials` are encrypted server-side — read labels/ids from DB, but add/edit credentials via the app's console/API, never direct SQL.
- OpenBot source is readable in the `rakazo-api-1` container at `/app` — grep contracts/source to confirm a table name, enum, or config semantic before editing anything.

## Dispatching bots (file queue)

Proven channel instead of flaky message chains: `~/hermes-agent/scripts/rakazo-dispatch-watcher.py` polls the container dir `/home/rakazo/shared/dispatch-requests/*.md` (container name + space id are constants at the top of that script), parses `to:` (exact bot name) + `task:` (rest of file), INSERTs a task for that bot in rakazo postgres, then moves the file to `processed/` (`failed/` on error).

To dispatch: write a local `.md` with `to:` + `task:` lines, `docker cp` it into the container's `/home/rakazo/shared/dispatch-requests/`, check the watcher is alive (`pgrep -f rakazo-dispatch-watcher`), and later verify the file moved and a run appeared for that bot.

## Benz DNA verdict ingestion loop

When owner posts a Benz DNA verdict link for a Content Drafts page:

1. Read the full `Benz Verdict` property + page body via Notion API (`$NOTION_API_KEY` — the `NOTION_TOKEN` env name is absent here). Capture four things: the confirm-list (numbers verified against sources), the numbered fixes, the should-fix list, and the keep-list (strengths to preserve).
2. Distill each NEW pattern into numbered lessons appended to `~/hermes-agent/rakazo/shared/aw-lessons/LESSONS.md` under a `## จาก Benz DNA verdict ตัวจริง — #<slug>` heading, continuing the existing numbering. One rule per number, each with its real case as evidence; before adding, check the rule isn't already stated (same lesson twice = one rule, strengthened).
3. Dispatch Adduck Writer via the file queue with every fix quoted verbatim plus a pointer to the new lessons (fix-everything-literally is a LESSONS rule). Instruct it to also fix the `Excerpt` property and flip Status per process, then report item-by-item what it fixed where.
4. Commit+push LESSONS.md (repo backup contract).
5. Report owner: what the verdict taught, which lessons were added, and that AW was dispatched — every config/content action gets a short change report.
