# Model lanes & resolution — why a fleet bot runs the wrong model

Debugging playbook for "bot uses the wrong/broken model" complaints in the rakazo fleet. Current per-bot lane assignment lives in repo `STATE.md` Infra; this file carries the resolution mechanics and the pitfalls.

## Resolution chain (read in order)
1. A bot's `modelProvider`+`modelId` (bots table) must name a model the platform has LEARNED — typed into the Models UI once (OpenCode-native names like `gpt-5.6-luna`/`beam-free`, or owner-added combos `fleet-chain`/`fleet-quality`/`fleet-mid`). An unlearned name inserts cleanly into `bots` and is then SILENTLY served as the default `local-gemma` — the DB row looks right while every request runs the weak local model. After setting any new name via SQL, fire one run and verify the model in the 9router log/`usageHistory`; never trust the bots row alone.
2. Continuations resolve to the THREAD'S LAST RUN's `modelId`, not the bot's current setting. One chain-walk ending on the last-candidate fallback (`local-gemma`) records that model on the run, and every retry in the thread repeats it forever — N × `Model stream idle timeout` with zero new output = a trapped thread. Unstick at the runs level: `UPDATE runs SET "modelId"='<combo>', "modelProvider"='openai-compatible' WHERE "threadId"=… AND "startedAt">…` then requeue. The worker honors a runs-level edit on its next attempt; restarting the 9router alone does NOT clear the pin (its sticky is per session; the pin lives worker-side).
3. Bots have exactly ONE thread each (UNIQUE constraint on `threads.botId`) — a task insert can never fresh-thread its way out of a poisoned session. Always reuse the bot's existing threadId in dispatch inserts and fix the model at the runs level.
4. If retries STILL resolve wrong after the runs-level fix, the worker is caching a stale registry — `docker restart rakazo-worker-1` re-reads the bots table (worker restarts are ~20 s and safe; healthy in 20 s, re-picks queued runs immediately).

## Lane map (owner decree "free first")
- `fleet-chain` = minimax → local-gemma (light lane, ZERO Go-usage). `fleet-mid` = same shape. Quality lane = luna-headed (`fleet-quality` combo exists on the 9router).
- **BEAM IS NOT FREE.** The OpenCode Go plan counts beam against the quota — one day of light-chain traffic = 20M beam tokens ≈ 22% of the monthly limit. Beam was cut from every lane after measuring that; never re-add it on a "it's called beam-free" assumption.
- Per-bot assignment lives in STATE.md Infra. Audit what actually burned: `SELECT model, count(*), sum(promptTokens) FROM usageHistory WHERE timestamp>… GROUP BY model` on the 9router sqlite — trust usageHistory over dashboards and over any "free" label.

## Output verifier (Part C — completed ≠ done)
No-LLM cron (systemd timer, 10 min): `scripts/verify-fleet-output.sh` (hermes repo).
- Content Drafts page stuck at `Phon picked` >75 min → re-dispatch AW (idempotent per page, marker dir `.aw-rescued/`).
- `✍️ AW writing` idle >120 min → alert file only (don't interrupt a possibly-long write).
- `🟦 Ready` with an empty Cover Image File >3 h → alert (IG dead or cache-stuck).
Log = `~/rakazo-inbox/fleet-verify.log`; alerts = `~/rakazo-inbox/alerts/fleet-verify-*.json`. Pairs with Part B (the dispatch-drop rescue inside `check-research-picked.sh`) so both the dispatch drop AND the silent no-op are covered.

## Scoring provenance
Score N/10 + "Critic's view" stamped on Research Topics pages is written by the PRODUCING agent itself (the OpenBot watchdog's own rubric), not by fleet Benz. Treat it as the source's self-assessment when picking topics; the real gates stay Benz (on the drafted article) and owner DNA.

## psql quoting (cost 3 dead statements in one day)
- Inside `psql -c "…"` a DOUBLE-quoted literal is a quoted identifier, not a string — `coalesce(col,"คำไทย")` errors `column "…" does not exist` and kills the whole statement. Use ASCII coalesce defaults (`'-'`) in `-c` strings, or write quoted-identifier-heavy SQL as a stdin heredoc.
- The digest→topics pipeline itself is proven end-to-end: OpenBot watchdog writes `ai-news-YYYY-MM-DD.md` into the outbox (=`content-study/watchdog-inbox/`), `dispatch-watchdog.sh` (timer 15 min) auto-dispatches to Research Scout, Scout writes Research Topics pages with triage statuses (`เลือกแล้ว`/`ตัด`) — no manual pull step exists or is needed for this lane.