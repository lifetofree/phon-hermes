# Workflow graph loops (in-run review cycles)

Use when a multi-stage cycle (write → review → fix → re-review) should loop INSIDE one workflow run instead of waiting for the next schedule tick to re-enter the gates.

## Graph shape (owner-built content-draft layout, verified in production)
```
trigger → distiller → AW → critic → C1 "ผ่าน?"
  C1 yes → C3 "NO WORK?" → yes: (NO edge — dead-end ends the run quietly)
                        → no:  output notify "✅ ผ่าน — Status 🧬 พร้อมส่ง Benz"
  C1 no  → C2 "ครบ 3 รอบ?" → yes: output notify "❌ ครบ 3 รอบ — Status 🔍 รอ owner"
                          → no:  edge back → AW (the loop)
```

## Rules
1. Condition nodes are BINARY (one yes edge + one no edge). More than two outcomes = chain conditions; never try to encode 3+ outcomes in one condition's rule text.
2. The reviewer's output must end with a FIXED machine-readable verdict line — task addition: `ท้าย output รายงานบรรทัดสรุปเสมอ (บังคับ): RESULT: PASS (ไม่มีจุดบล็อก) หรือ FAIL (มีจุดที่ต้องแก้) หรือ CAP3 (ครบ 3 รอบ รอ owner) + รอบที่ N/3`. Conditions judge from the upstream node's OUTPUT text; judgment-worded rules (`ถ้าผ่านทุกข้อและไม่มีจุดที่ต้องแก้`) work but drift, and round counts are invisible to them — word the rules as `อ่านบรรทัด RESULT: PASS = yes · FAIL หรือ CAP3 = no` / `อ่านบรรทัด RESULT: CAP3 (หรือ FAIL และรอบครบ 3/3) = yes · FAIL แต่ยังไม่ครบ = no`.
3. Cap the loop in the REVIEWER's task, not the graph: confirmatory re-review only when the page's `last_edited_time` is newer than the latest `[รอบตรวจ …]` block, max 3 rounds/day/page, then append `รอ owner ดำเนินการ` and stop. A loop-back edge with no cap re-runs forever on a never-passing page.
4. NO-WORK livelock guard (mandatory): idle rounds answer NO WORK at every node and STILL flow into the conditions — the condition LLM then guesses a branch, which either fires a false `✅ ผ่าน` notify on every idle tick or loops AW↔critic endlessly. Guard condition: `ถ้าข้อความเป็น NO WORK หรือไม่มีบรรทัด RESULT = yes (จบเงียบ) · มีผลตรวจจริง = no`, and its YES-branch carries NO outgoing edge (a dead-end branch ends the run silently — that is the intended mechanism, not a wiring mistake).
5. Status flips stay in AGENT task lines; graph branches only notify. Writer flips 🔍 when the body is complete, the fix-round flips back to 🔍, the reviewer flips 🧬 on pass and keeps 🔍 on fail/cap. Notify messages state the resulting status (`✅ … Status 🧬 DNA review` / `❌ … Status 🔍 ค้าง รอพรดำเนินการ`) — a bare `แจ้งพรว่าผ่านแล้ว` tells the owner nothing.
6. Every node in the loop must be state-self-sufficient (re-query Notion/db for its own target, never accept a relayed page_id from the previous node's report) so the SAME task text serves both the schedule-entry path and the in-run loop path.

## Wiring verification (from the db, never trust the canvas)
- `workflow_edges.branch` must be `yes`/`no` on EVERY edge leaving a condition node — NULL = unrouted and the walk cannot branch.
- The loop-back edge must EXIST (second condition `no` → upstream agent); a missing one dead-ends the run silently after the cap-check condition and nothing loops.
- Every branch ends in exactly one of: an output node, an agent node, or an intentional dead-end (NO-WORK only).
- Verify after the owner saves/closes the canvas tab (canvas flushes to db only on tab close — see SKILL.md canvas rules).
- **Verify with FULL node ids mapped to labels, and count the total edges against the spec.** Printing `from→to` as collapsed KIND labels ("agent → condition") hides wrong endpoints — the owner mis-wired the same graph across three attempts (condition fed from the wrong upstream agent, a branch routed to the second condition instead of its output, the pass-output edge left dangling) and each round looked correct under kind-collapsed output. Map every endpoint through a name dict built from `workflow_nodes`, then assert the exact edge SET (source, branch, target) — the set-diff exposes strays and missing edges in one line. Expect wrong-edge patterns: an extra feed straight from a non-upstream agent, a branch landing on the wrong sibling condition, and the old target edge surviving next to the new one (delete = click the EDGE LINE itself, not a card, then press Delete).

## Proving the loop fires
Wait for a scheduled run that has real work (a page at 🔍 whose Review Note lists fixes): ONE run should visit AW → critic → conditions → AW again (check `workflow_runs` duration growing past one node-pair, and the page's Review Note gaining a second `[รอบตรวจ …]` block within the same run) instead of one stage per 10-minute tick.
