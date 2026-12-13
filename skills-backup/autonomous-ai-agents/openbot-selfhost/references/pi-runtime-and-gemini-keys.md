# pi runtime — wire Gemini/OpenRouter API keys into OpenBot (verified working 10 Dec 2026)

OpenBot's third provider runtime is `pi` (a valid provider id in the app code). It bridges ANY OpenAI-compatible endpoint (Gemini API, OpenRouter, own gateways) so nodes can use keys that are not in the runtime catalog.

## Setup (two files inside the container, then node fields)
1. `/data/.pi/agent/auth.json` — `{"<provider-id>": {"type": "api_key", "key": "<KEY>"}}`
   - Schema is EXACT: `"type": "api"` is silently ignored and pi reports `No API key found for <provider>`. `pi auth login <provider> --api-key` writes it correctly but requires a TTY — on a headless box, write the file directly.
2. `/data/.pi/agent/models.json` — `{"providers": {"<provider-id>": {"baseUrl": "<endpoint>/v1beta/openai", "api": "openai-completions", "apiKey": "<literal key>", "models": [{"id": "…", "type": "chat", "input": ["text", "image"], "compat": {"supportsStore": false}}]}}}`
   - A literal `apiKey` beats `$ENV` interpolation — the cron/watcher context carries no environment.
3. Node fields: `provider = "pi"`, `model = "<provider-id>/<model-id>"`.
4. **Restart the container after editing models.json** — OpenBot's provider-runtime lists pi models ONCE at startup; edits land in the app only after `docker compose restart` (safe, ~30s). Verify with `docker logs <c> | grep provider` — the line `{"provider":"pi","count":N}` must show the new count before the dropdown offers the model.
5. **Pick a provider id that is NOT one of pi's known-provider names.** Registering under id `openrouter` merged pi's built-in 384-model OpenRouter catalog into the listing (the custom model drowned among `~anthropic/claude-*` / `~google/gemini-*` aliases); renaming the id to something unique (e.g. `openrouter-lite`) lists exactly the declared models.

## Gemini API specifics
- The Gemini OpenAI-compat endpoint is `https://generativelanguage.googleapis.com/v1beta/openai`.
- It REJECTS the OpenAI `store` field (400 `Unknown name "store"`) — every model entry needs `"compat": {"supportsStore": false}`.
- New-format keys (`AQ.` prefix, no `AIza`) authenticate via header `x-goog-api-key` (or `?key=`), NOT `Authorization: Bearer`.
- 2.5 model ids are RETIRED for new accounts (`404 … no longer available to new users`) — use `gemini-3.5-flash-lite`, `gemini-flash-lite-latest`, `gemini-3-flash-preview`.
- A key from a prepaid-enabled project with depleted credits authenticates fine but fails generate with `402 … prepayment credits are depleted` — unusable until topped up; prefer keys from projects on the free tier.

## Spawn requirements
- pi MUST run with `HOME=/data` in this container — the agent dir is `/data/.pi`; the default `/root/.pi` finds nothing (`No models available`).

## Debugging pattern: runtime never invoked / fails at spawn
Wrap the binary: `mv pi pi.real`, then a shell shim `pi` that logs `argv` + `HOME` to a file and `exec env HOME=/data pi.real "$@"`. The log shows exactly what OpenBot passes to the runtime and which env it inherits — no guessing the resolution path. Remove the wrapper when done.

## Critical caveat — agent model changes belong to the UI
The workflow engine resolves AGENTS by `agentId` from the app layer's Agent settings; node `fields_json` provider/model edits do NOT reach the runtime (verified: graph snapshot showed the switched provider while the run still failed on the old pool's quota error, and the spawn-wrapper log proved the new runtime was never invoked). The UI's per-agent **Backup models** panel (Agent settings → Backup models) stores fallback lists in the app's internal store, tried in order on usage/provider errors, gated by `Ask before switching`. Set agent primary/backup models ONLY through that UI. Condition nodes are the exception — they honor their `fields_json` model/provider.

## OpenRouter specifics
- Use the OpenRouter credential already provisioned for Hermes (see Keys hygiene below); smoke-test before wiring: list models via the API, then run a tiny chat completion on the target id.
- Model ids are full slugs (`google/gemini-2.5-flash-lite`); the plain `google/gemini-2.5-flash` id no longer exists in the catalog — check the live list before promising a model. Pricing fields are per-token; multiply by 1e6 for $/1M.
- `google/gemini-2.5-flash-lite` ($0.10/$0.40 per 1M) = the cheapest tool-capable non-3.x Gemini — the current escape for the thought_signature 400 (owner-approved small budget; per-run cost ~3-5 satang at pipeline sizes).
- **Per-key spend cap vs account balance — check BOTH when calls start failing:** `GET /api/v1/key` exposes `budgets[0].limit_usd / spend_usd / remaining_usd`; a key capped at $2 that spends $2 rejects every request while `GET /api/v1/credits` still shows the account's full balance, so the balance watcher does not fire and the run cascades through fallbacks into a dead pool. Fix = raise the cap on openrouter.ai/keys (owner action). The /key endpoint can return 401 transiently while completions still succeed — diagnose with a real tiny completion, not the info endpoint alone.
- Model tiering by node role (owner-approved budget headroom for quality): light/check nodes = `google/gemini-2.5-flash-lite`; comprehension-heavy (Distiller) = `deepseek/deepseek-chat-v3.1` ($0.25/$0.95) — lite models bail on multi-step tasks that name a Notion DB ('file does not exist') unless the task carries the explicit database_id + 'query via Notion API, not a file' note; WRITING node (AW) = `anthropic/claude-sonnet-4.6` ($3/$15 ≈ $0.5-1/day at pipeline volume, best Thai voice of the non-3.x options). All three are registered under the `openrouter-lite` provider; the dropdown shows them after a container restart.
- Balance alarm: `GET /api/v1/credits` → balance = `total_credits − total_usage`. Cron `openrouter-balance-watch` (every 12h, no_agent, script `~/.hermes/scripts/openrouter_balance_watch.py`) prints a Telegram alert once when balance drops under the owner's threshold ($2), with hysteresis re-arm at $2.50 via state file `~/.hermes/scripts/openrouter_balance.state.json` — silent rounds deliver nothing.

## Free-pool rule
All free OpenCode-hosted models (big-pickle, antigravity) share ONE quota pool — switching between them under pool exhaustion is a no-op. A useful backup must be from a different pool (own Gemini key, OpenRouter paid model). The owner's Google-account pool (Gemini 3.5 Flash / Gemini 4 Hydrogen / Claude Sonnet+Opus — the picker has no Haiku) drains fast under pipeline load; Claude Sonnet there is an emergency writer (AW only), not a primary.