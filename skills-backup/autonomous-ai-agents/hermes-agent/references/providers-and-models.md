# Providers & Model Aliases

Set via `hermes model` (picker) or `hermes setup`. 35+ provider profiles ship as
plugins under `plugins/model-providers/`; user plugins of the same name override.
Full docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

### Providers

| Provider | Auth | Key env var(s) |
|----------|------|----------------|
| openrouter | API key | `OPENROUTER_API_KEY` |
| anthropic | API key | `ANTHROPIC_API_KEY` (also `CLAUDE_CODE_OAUTH_TOKEN`) |
| nous | OAuth device code | `hermes auth add nous` (or `NOUS_API_KEY`) |
| openai-codex | OAuth | `hermes auth add openai-codex` |
| qwen-oauth | OAuth | `hermes auth add qwen-oauth` |
| minimax-oauth | OAuth | `hermes auth add minimax-oauth` |
| gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| xai | API key | `XAI_API_KEY` (SuperGrok OAuth also supported) |
| deepseek | API key | `DEEPSEEK_API_KEY` |
| zai (GLM) | API key | `GLM_API_KEY` / `ZAI_API_KEY` |
| minimax / minimax-cn | API key | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| kimi-coding / -cn | API key | `KIMI_API_KEY` / `KIMI_CN_API_KEY` |
| alibaba (+coding-plan) | API key | `DASHSCOPE_API_KEY` / `ALIBABA_CODING_PLAN_API_KEY` |
| xiaomi | API key | `XIAOMI_API_KEY` |
| huggingface | Token | `HF_TOKEN` |
| fireworks / novita / nvidia / deepinfra / gmi / arcee / stepfun / upstage / kilocode / ai-gateway / opencode-zen / opencode-go / ollama-cloud | API key | `<NAME>_API_KEY` |
| bedrock / vertex / azure-foundry | Cloud SDK / key | AWS SDK creds / Vertex ADC / `AZURE_FOUNDRY_API_KEY` |
| custom | Config | `model.base_url` + `model.api_key` in config.yaml |

GitHub Copilot (`copilot`, `copilot-acp`) is a labs plugin, not core: `hermes plugins install github-copilot`, then `hermes auth add copilot` (https://github.com/NousResearch/hermes-labs-plugins/tree/main/github-copilot).

Multiple credentials per provider pool and rotate automatically (`hermes auth`).
Fallback chain when the primary fails: `hermes fallback add|remove|list`.

### User-defined model aliases

Work with `/model <name>` in CLI and every gateway platform. Resolved by
`hermes_cli/model_switch.py::resolve_alias()`; user aliases are checked BEFORE
the built-in table, so a user `sonnet`/`grok` shadows the built-in.

```yaml
# Full form
model_aliases:
  fav:
    model: claude-sonnet-4.6
    provider: anthropic
  local-qwen:
    model: qwen3.5:397b
    provider: custom
    base_url: "https://ollama.com/v1"
  theta:
    model: theta-1
    provider: custom
    base_url: "https://theta.example.com/v1"
    key_env: THETA_API_KEY        # or: api_key: "${THETA_API_KEY}"

# Short form ("provider/model"), also via CLI:
#   hermes config set model.aliases.fav openrouter/anthropic/claude-sonnet-4.6
model:
  aliases:
    fav: openrouter/anthropic/claude-sonnet-4.6
```

`/model fav` — session-scoped; add `--global` to persist as default.

An alias with its own `base_url` authenticates with its own credential
(`api_key`, which also accepts a `"${VAR}"` reference, or `key_env`). With
neither set the key is resolved from the alias HOST, never carried over from
the provider that was active before the switch.

Built-in aliases (catalog-resolved against the active provider): `sonnet`,
`opus`, `haiku`, `claude`, `gpt5`, `gpt`, `codex`, `o3`, `o4`, `gemini`,
`deepseek`, `grok`, `llama`, `qwen`, `minimax`, `nemotron`, `kimi`, `glm`,
`step`, `mimo`, `trinity`.

### Fallback chain wiring (field-tested)

- Prefer the `hermes fallback` CLI (`add`/`remove`/`list`) over hand-editing `config.yaml`'s `fallback_providers` list — the `patch` tool refuses `~/.hermes/config.yaml` as security-sensitive, and a stray indent breaks the live gateway.
- Validate with `hermes fallback list` or `hermes config get fallback_providers` — never `import yaml`: neither the system python nor the bundled toolchain python ships PyYAML here.
- When re-reading a stored value from an env-style file, anchor the lookup to the line start (`^NAME=`) and take the LAST match — commented template lines carrying the same name (`# NAME=…`) make a substring match return the wrong line.
- Config changes take effect on the NEXT session — tell the owner to start a fresh session after wiring a new provider.
- **Registry has no `openai` provider** — the api-key OpenAI provider is `openai-api` (OAuth one is `openai-codex`). A fallback entry with `provider: openai` logs `unknown provider 'openai'` and every check reports "no usable credential" even when the entry's inline `api_key` is valid (verify by curling the endpoint directly).
- Local llama.cpp fallback entry pattern that works: `{provider: openai-api, model: <server-model-id>, base_url: http://127.0.0.1:8081/v1, api_key: <unsloth-issued key>}` — the server-side model id can differ from the GGUF filename; read `GET /v1/models` from the server for the real id.
- Picker-free chain rewrite: `hermes fallback add` needs a TTY, but `hermes config set fallback_providers '<YAML list>'` parses the literal (single-quoted) and is the scripted path; validate with `hermes fallback check --live`, not by eye.
- The live config is `$HERMES_HOME/config.yaml` (default profile: `~/.hermes/config.yaml`). A `hermes-profile/config.yaml` inside a repo can be a stale snapshot — confirm with `hermes config get model` before editing anything.
- Free-tier quirks: **OpenCode Zen** (`opencode-zen`, base `https://opencode.ai/zen/v1`) lists models publicly but gates raw-API free models by a KEY-LEVEL quota that is typically already spent — every free model then returns `FreeUsageLimitError` ("free models work in OpenCode" = the app, not the API) and paid models demand balance or the app-only Go endpoint (`x-opencode-session` header required). **OpenRouter**: `GET /api/v1/models` is public (filter `pricing.prompt=='0'` for free); the `openrouter/free` router can route to a 1.7B toy model that answers EMPTY — pin a specific strong free model and test it with a small Thai+reasoning prompt before wiring it in; free models cap ~50 req/day per model under $10 credit; `GET /api/v1/key` shows balance. Choose a backup by TEST OUTPUT, not by name.