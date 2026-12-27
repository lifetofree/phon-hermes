# Container edits & bot-rule patches (PHON-SERVER, openbot-real container)

## Where bot standing rules live
- Persistent, read-before-every-task canon: `/data/outbox/AW-BRIEF.md` + `/data/outbox/AGENT_LESSONS.md` (numbered lessons; append new ones before the `## กลไก STOP_NOW` section).
- NEVER rely on `/data/.config/OpenBot/provider-state/openbot-pi-*/instructions.md`: pi state dirs are regenerated on respawn — old dir names vanish (e.g. an id seen earlier in the day can be gone hours later) and local patches are silently lost. Treat provider-state as ephemeral.
- Mirror every live outbox rule change to repo `~/hermes-agent/scripts/outbox-templates/` (same anchors) and commit+push per the repo backup rule. Template files may lag the live ones — after syncing rule X, copy the live file over the template rather than re-deriving, so lesson numbering stays consistent.

## docker exec stdin gotcha
- `docker exec C cmd` does NOT receive piped stdin/heredocs without `-i` — the command runs on empty input and exits 0 as if it succeeded (patches silently don't land).
- Always `docker exec -i C python3 - <<'EOF'` for scripted in-container edits, and verify the edit landed (grep the file in the same call) before reporting success.
- `docker exec C python3 -c "..."` is fine without `-i` (args, not stdin).

## Reading provider state safely
- List provider-state dirs fresh each time (ids rotate); glob instead of hardcoding an id.
- Bot identities/config that are NOT in the container (routines, saved memories, server-side instructions) are only visible in the OpenBot UI — when a behavior can't be traced to any local file, say so and point the owner at the UI instead of guessing.