# OpenBot DB introspection — proven recipes

Read-only access from the host: write the probe to a local file, `docker cp` it into the
OpenBot container, run `python3 /tmp/<probe>.py` inside (heredocs via `docker exec` run
but produce zero output). Connect read-only:

```python
import sqlite3
con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True)
con.row_factory = sqlite3.Row
```

Column names differ from guesses — always `PRAGMA table_info(<table>)` first.

## Tables that matter

- `workflows` — `workflow_id`, `title`, `paused`, `updated_at` (NOT id/name).
  Find a flow by scanning `title` for image/draft/copy.
- `projection_agents` — `agent_id`, `thread_id`, **`model`**, `agent_json`.
  **Model-per-agent lives here.** When a flow agent claims a capability it should have
  ("โมเดลอ่านภาพไม่ได้", refuses tools), read its `model`: a text-only local model
  (`local-unsloth/...`) genuinely cannot see images — the fix is an owner UI swap to a
  vision model (Qwen/Gemini), not code. Join `workflow_steps.agent_id` to know which
  agent served a run.

  **Model swap & task-text edit (proven):** `UPDATE projection_agents SET
  model='opencode-go/deepseek-v4.1-flash' WHERE agent_id=?` — takes effect on the
  agent's NEXT run with NO container restart (the first turn of the next run logged the
  new model). The runtime rewrites this column itself sometimes (fallback decisions) —
  re-read it before assuming your last edit is still in place. Editing `agent_json` (the
  task text lives in its `description`): save a backup copy first
  (`/data/outbox/backup-<agent>-agent_json-<date>.json`), round-trip via
  `json.loads`/`json.dumps(ensure_ascii=False)`, and note the edit lands on runs STARTED
  after it — the in-flight run keeps the task it loaded. For the workflow-graph node
  text (`workflow_nodes.fields_json`) use the clash procedure in SKILL.md instead.
  `workflow_runs.number` repeats across days — select runs by `rowid`/`run_id`, never
  by number alone.
- `workflow_runs` — `run_id`, `workflow_id`, `started_at`, `status`. A run marked 'done'
  can still mean the payload was skipped internally — read the steps, not just the run.
- `workflow_steps` — `node_id`, `kind` (trigger/agent/condition/output), `agent_id`,
  `status`, `error`, **`output`**. The agent `output` text holds the real report:
  generated file paths, seed ids, QC verdicts, refusal reasons. Print it in full.
- `workflow_output_deliveries` — no rows for a run = nothing was delivered anywhere.

## Common joins

- Steps of the latest run of a flow:
  `workflow_steps WHERE run_id = (SELECT run_id FROM workflow_runs WHERE workflow_id = ? ORDER BY started_at DESC LIMIT 1)`
- Model of the agent that served a step: `projection_agents WHERE agent_id = <step.agent_id>`
- 'done' run + no `workflow_output_deliveries` rows = the deliverable is probably sitting
  in the flow's output area (e.g. `/data/outbox/covers/`) — go look there next.

## Related environment facts

- ComfyUI = systemd user unit `comfyui-server.service`, port **8190**, GPU1
  (`/system_stats` answers when alive; GPU1 memory near-zero = idle, not dead).
- Cover artifacts land in the container at `/data/outbox/covers/<filename>.png` plus
  `.alt.txt/.title.txt/.caption.txt/.description.txt` sidecars; `docker cp` them out
  and QC with your own vision before sending to the owner.
