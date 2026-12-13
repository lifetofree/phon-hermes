# Driving the OpenBot workflow canvas (browser automation)

## Getting there
- Rail button (aria-label=Workflows) opens the gallery; switch workflows via the "All workflows N" dropdown. An empty canvas shows a template gallery first; the "Blank canvas" button can sit BELOW the ~380px-tall harness viewport — scroll the page, re-measure, then click (clicks at off-screen coordinates silently miss).
- Node-kind menu via "+ Add node": Inputs (Trigger/Prompt/Asset), Steps (LLM/Agent/Image/Video/Flow/Condition/Approval/Output). "Output" = a Notification sink node; it is optional — run reports are readable from workflow_runs/workflow_steps without it.

## Nodes
- "Add node → Agent" adds an EMPTY agent node defaulted to the FIRST agent in the list — there is no picker at add time. Change the agent via the card's own dropdown (a "Search agents" list; click the exact row — a missed row silently leaves the previous agent selected).
- The prompt = the card's contenteditable box: focus it, then type_text. Agent node fields_json keys: `agentId`, `model`, `provider`, `task` (task = the prompt); trigger node: `trigger` + `timezone`.
- Trigger kinds: Schedule / Manual / Webhook / GitHub. Selecting Webhook auto-creates the address + signing secret. A demand-driven set (e.g. cover generation) uses Webhook or Manual — never the default Schedule.
- Node cards drift when panned/zoomed; re-measure getBoundingClientRect immediately before every click or drag.
- Watch for duplicate/empty agent nodes after a failed picker attempt — click the card, then the "Delete agent step" toolbar button; confirm by re-reading the canvas text.

## Edges (the hard part)
- An edge = drag from the source port circle (the small floating `T` icon at the card edge, roughly 50–65px below the card top) to the target port circle; port types must match (text→text).
- Pressing on the CARD BODY moves the NODE — only the port circle draws an edge. Drive it with CDP Input.dispatchMouseEvent (mousePressed → moved in steps → mouseReleased) aimed exactly at the measured T position; success signals = the "Connected Trigger to Agent." toast or a row in workflow_edges.
- The port hit area is tiny on the zoomed headless canvas. If the port coordinates are uncertain, hand the 2–3 edge draws to the owner in the Mac app (minutes) instead of burning calls.

## Persistence & state
- Canvas edits sync to the server with DELAY: workflow_nodes can read 0 while the canvas visibly holds nodes. Before reloading a hung/blank SPA, check the sync state in db — a reload discards unsynced canvas edits. The SPA hangs (blank white) frequently after a run of canvas clicks; reload restores the server-synced state.
- `workflows.paused=1` silently ignores the Run button. Un-pause in the UI, or stop the container → `UPDATE workflows SET paused=0` → start.
- A container restart fails in-flight runs (`status='failed'`) and wipes openbot.run/app login sessions; a run also auto-pauses when its browser view disconnects (UI shows Resume while db still says running). UI Stop and db state lag each other.

## Verifying
- Ground truth for what served each turn = `agent_usage_records` (provider, model per turn); the row is written only when the turn ENDS — a missing row during a long stuck run means the turn is stuck, not that fallback fired.
- Run/step status = workflow_runs / workflow_steps; the "Next run <time>" line on the trigger card = the schedule is armed.
