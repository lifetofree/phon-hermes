# Providers & Rules — 2026-12-11 (owner-approved changes)

## Custom providers (openbot-custom-providers-v1.json)
- **Kilo ✓ working** — baseUrl `https://api.kilo.ai/api/gateway/v1` (kilocode.ai is outdated → kilo.ai), harness=pi, 12 models: claude-opus-5.5/haiku-5.5, gpt-6.2-astra/sol, gemini neon/carbon/hydrogen, minimax-m4, glm-5.4, deepseek-v4.1-flash, nemotron-3.5-super-vl:free, kilo-auto/efficient (vision ✓, auto-routes to cheapest capable)
- Tested live 11 ธ.ค.: haiku-5.5 replied OK, $0.000004/call (is_byok:false = Kilo subscription credit)
- Key: kilo.ai dashboard → API Keys (JWT, exp ~1 month; stored encrypted — never paste real key into notes)
- **MiniMax: removed** — Coding Plan key (sk-cp-) failed OpenAI-compat `/v1/chat/completions` on MiniMax-M3 AND M2.1; Coding Plan covers only the M2 family. Go pack already includes minimax-m3/m3.1-flash/m4 (multimodal, in-plan) — QC-vision candidate once bug #28624 is fixed

## Benz division of labor (owner ruling 11 ธ.ค.)
- **Benz RE** = Hermes/KhaoKlong on GLM — cron `bnzrev001` every 6h (09:00–18:50 Thai); data `~/hermes-agent/content-study/benz-re/verdicts_raw.json` (34 verdicts)
- **Benz verdicts (Critic rounds)** = OpenBot Critic on OpenCode (claude-haiku-5.5) — owner: "งาน Benz ทั้งหมด OpenCode ทำ ยกเว้น benz re"
- Loop: RE report → พร approves pattern proposals → Hermes patches Critic task rules (db) → next round applies

## Content length default = SHORT (400–600)
- Patched in AW (agent-404473df) + Critic (agent-1ce6d378) task rules: "Form ว่าง = SHORT ~400-600 คำ (default ตามสั่ง 11 ธ.ค.)" (was MEDIUM per 9 ธ.ค. order)
- All Research Topics rows flipped MEDIUM→SHORT (6 rows); Form options: SHORT/MEDIUM/LONG/THREAD

## Research Scout / Distiller → Knowledge Base
- Save PRINCIPLES (reusable concepts) only — NOT research-topic news
- Dedupe: search KB first; add only not-yet-summarized knowledge; existing row = update + bump Updated
- Rules live in BRIEF files `/data/outbox/RESEARCH_*_BRIEF.md` — **brief files override the app description**; `projection_agents` db edits get reverted on app restart (projection rebuilt) — patch briefs, not the table

## OpenCode economics (measured 11 ธ.ค.)
- $40 Go ≈ 38M output tokens/month (11% = 4.2M in 2 days)
- $10 ≈ 3M tokens (burned in ONE day on 10 ธ.ค.) — never fits the pipeline (needs 95% cut)
- Steady state ~1.0M/day → $40 fits (~31M/month, ~7M margin)
- Benz work (RE + Hermes session) = GLM/zai — zero OpenCode cost

## Open bug reports (nightly-labs/openbot)
- #28606 — webhook signature 400s after 0.87 (gateway secrets ≠ UI secrets)
- #28624 — pi/opencode-go refuses image attachments though catalog declares image input → QC vision workaround = non-Go provider (kilo-auto/efficient works)
- CEO dispatcher script (ceodisp01) PAUSED pending webhook fix; พร commands CEO via chat instead ("รัน workflow content-copy ตอนนี้")

## Gotchas
- Critic word count ≠ space-split count (Duet: Critic 715 vs space-split 242 on similar Thai text) — verify against Critic verdicts, not local counts
- Kilo key = JWT from kilo.ai dashboard (~1 month expiry); custom-provider secrets encrypted with OpenBot's own safeStorage scheme (v11 prefix, NOT Chromium "peanuts" — decryption attempts fail)
- Notion PATCH on existing page = method PATCH (POST /v1/pages/{id} → invalid_request_url); DB query select filter = {"equals": name}, page property patch = {"name": name}