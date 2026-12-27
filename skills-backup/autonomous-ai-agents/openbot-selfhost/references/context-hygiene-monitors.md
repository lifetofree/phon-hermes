# Context hygiene: STOP_NOW protocol, monitors, session-dir ops, bridge service

Companion to the session-hygiene bullet in SKILL.md — the 23 Dec hardening that turned the guessed-at stop mechanism into formal law. Covers the AW (pi runtime, local llama slot) and Critic (opencode runtime, cloud model).

## Token counters ≠ context size
- llama `/slots` usage (`cachedInput`/eval) is a CUMULATIVE counter of prompt reads across the whole session life — millions of 'tokens' does NOT mean live context is that big (cache re-reads pile the same content in repeatedly; ~90% hits is why local still completes). True size = files on disk (`du` the session jsonl).
- Runtime trees differ per agent: AW = `/data/.pi/agent/sessions/--data-OpenBot-Agents-agent-<id>--/`; **Critic = opencode runtime — sessions live under `/data/.config/opencode/` (`storage/` + `opencode.db`), NOT the pi dir.** Measuring the wrong agent in the wrong tree makes every threshold read wrong.

## STOP_NOW is per-agent by file
- `STOP_NOW-AW.md` (AW reacts only to this) and `STOP_NOW-CRITIC.md` (Critic's) in `/data/outbox/`. Never one shared file: the wrong agent stops, and an agent seeing its own file mid-loop once stopped WITHOUT writing handoff and looped on re-finding it.
- Protocol (embedded in AW-BRIEF + AGENT_LESSONS): see file → stop immediately → write HANDOFF.md (state/left/next) → archive own session dir → DELETE the STOP_NOW file → next dispatch resumes from the handoff. Monitors may write these on threshold; the owner writes them by hand for planned stops.

## Monitor reset safety
- NEVER reset mid-turn: `aw_context_monitor.py`'s do_reset checks llama `/slots` `is_processing` and DEFERS to the next cron round when busy. Yanking (mv) the session dir mid-turn surfaces `A required file or folder could not be found` in the app.
- Recovery: `mkdir -p` the empty session dir back inside the container, then fire the stage webhook — the agent starts a fresh session; the archived context is gone by design (briefs/fact-pack are the truth, not the session). Apply the same busy-guard to the Critic monitor before its resets go live.
- Every monitor that stops an agent must alert the owner on Telegram (sendMessage from the monitor script) — silent stops get discovered hours later.

## Zombie runs and resume
- DB `running` rows with idle slots AND zero usage growth after an upgrade = zombies (upgrade killed the process; row never updated). Fix = `status='stopped'` in DB, then re-fire the webhook. Diagnose by slots+usage, never the row's own claim; sweep post-upgrade.
- Resume = re-fire the stage webhook (route id = full UUID from `workflow_trigger_webhooks`; secret key in phon-hermes-webhooks.json = the full id — a short-id prefix 401s twice before you think to check).

## Bridge service formalization
- `pipeline_bridge.py` runs as systemd user service `openbot-bridge.service` (`Restart=always`, `RestartSec=15`, enabled at boot). Before enabling, kill any ad-hoc spawn from a past session — two bridges double-fire. The old `n8n-bridge.service` shell was deleted (it sat `failed` for days while the bridge ran from an ad-hoc process — fragility hidden by success).
- Flip→OpenBot end-to-end latency ≈ 1-2 min: bridge cycle ~60s (poll) + webhook→run start ~1 min. Not worth tightening: Notion rate limits.

## Version-upgrade window (companion to version-upgrade-runbook.md)
- Never upgrade mid-run when avoidable; when an agent is mid-turn and blind to STOP_NOW for 30+ min, owner-approved call = hard `docker compose up -d` — nothing real is lost (fact-pack + CD page are the source of truth; drafts rebuild), then sweep zombies.
- This product's tags = nightly-labs yyy.z.w (0.94.0 → 0.95.0). A `1.3.2`-style tag in searches = CopilotKit's unrelated npm `openbot` — never pin/pull it. The Mac app must be ⌘Q-verified after any restart/upgrade (push pipe dies silently; see SKILL.md restart rules).
