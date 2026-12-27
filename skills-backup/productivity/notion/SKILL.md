---
name: notion
description: "Notion API + ntn CLI: pages, databases, markdown, Workers."
version: 2.0.0
author: community
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  env_vars: [NOTION_API_KEY]
metadata:
  hermes:
    tags: [Notion, Productivity, Notes, Database, API, CLI, Workers]
    homepage: https://developers.notion.com
---

# Notion

Talk to Notion two ways. Same integration token works for both — pick by what's available.

◆ **`ntn` CLI** — Notion's official CLI. Shorter syntax, one-line file uploads, required for Workers. macOS + Linux only as of May 2026 (Windows support "coming soon"). **Default when installed.**
◆ **HTTP + curl** — works everywhere including Windows. **Default fallback** when `ntn` isn't installed.

## Setup

### 1. Get an integration token (required for both paths)

1. Create an integration at https://notion.so/my-integrations
2. Copy the API key (starts with `ntn_` or `secret_`)
3. Store in `${HERMES_HOME:-~/.hermes}/.env`:
   ```
   NOTION_API_KEY=ntn_your_key_here
   ```
4. **Share target pages/databases with the integration** in Notion: page menu `...` → `Connect to` → your integration name. Without this, the API returns 404 for that page even though it exists.

### 2. Install `ntn` (preferred path on macOS / Linux)

```bash
# Recommended
curl -fsSL https://ntn.dev | bash

# Or via npm (needs Node 22+, npm 10+)
npm install --global ntn

ntn --version    # verify
```

**Skip `ntn login` — use the integration token instead.** This works headlessly, no browser needed:
```bash
export NOTION_API_TOKEN=$NOTION_API_KEY      # ntn reads NOTION_API_TOKEN
export NOTION_KEYRING=0                       # don't try to use the OS keychain
```

Add those exports to your shell profile (or to `${HERMES_HOME:-~/.hermes}/.env`) so every session inherits them.

### 3. Choose path at runtime

```bash
if command -v ntn >/dev/null 2>&1; then
  # use ntn
else
  # fall back to curl
fi
```

Windows users: skip step 2 entirely until native `ntn` ships — Path B works fine. If you want CLI ergonomics now, install `ntn` inside WSL2.

## API Basics

`Notion-Version: 2025-09-03` is required on all HTTP requests. `ntn` handles this for you. In this version, what users call "databases" are called **data sources** in the API.

## Path A — `ntn` CLI (preferred, macOS / Linux)

### Raw API calls (shorthand for curl)
```bash
ntn api v1/users                                  # GET
# POST with inline body
ntn api v1/pages parent[page_id]=abc123 \
  properties[title][0][text][content]="Notes"
ntn api v1/pages/abc123 -X PATCH archived:=true   # PATCH; := is non-string (bool/num/null)
```

Syntax notes:
- `key=value` — string fields
- `key[nested]=value` — nested object fields
- `key:=value` — typed assignment (booleans, numbers, null, arrays)

### Search
```bash
ntn api v1/search query="page title"
```

### Read page metadata
```bash
ntn api v1/pages/{page_id}
```

### Read page as Markdown (agent-friendly)
```bash
ntn api v1/pages/{page_id}/markdown
```

### Read page content as blocks
```bash
ntn api v1/blocks/{page_id}/children
```

### Create page from Markdown
```bash
ntn api v1/pages \
  parent[page_id]=xxx \
  properties[title][0][text][content]="Notes from meeting" \
  markdown="# Agenda

- Q3 roadmap
- Hiring"
```

### Patch a page with Markdown
```bash
ntn api v1/pages/{page_id}/markdown -X PATCH \
  markdown="## Update

Shipped the prototype."
```

### Query a database (data source)
```bash
ntn api v1/data_sources/{data_source_id}/query -X POST \
  filter[property]=Status filter[select][equals]=Active
```

For complex queries with `sorts`, multiple filter clauses, or compound logic, pipe JSON in:
```bash
echo '{"filter": {"property": "Status", "select": {"equals": "Active"}}, "sorts": [{"property": "Date", "direction": "descending"}]}' | \
  ntn api v1/data_sources/{data_source_id}/query -X POST --json -
```

### File uploads (one-liner — biggest CLI win)
```bash
ntn files create < photo.png
ntn files create --external-url https://example.com/photo.png
ntn files list
```

Compare to the 3-step HTTP flow (create upload → PUT bytes → reference).

### Useful env vars
| Var | Effect |
|---|---|
| `NOTION_API_TOKEN` | Auth token (overrides keychain) — set this to your integration token |
| `NOTION_KEYRING=0` | File-based creds at `~/.config/notion/auth.json` instead of OS keychain |
| `NOTION_WORKSPACE_ID` | Skip the workspace picker prompt |

## Path B — HTTP + curl (cross-platform, default on Windows)

All requests share this pattern:

```bash
curl -s -X GET "https://api.notion.com/v1/..." \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json"
```

On Windows the `curl` shipped with Windows 10+ works as-is. PowerShell users can also use `Invoke-RestMethod`.

### Search
```bash
curl -s -X POST "https://api.notion.com/v1/search" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{"query": "page title"}'
```

### Read page metadata
```bash
curl -s "https://api.notion.com/v1/pages/{page_id}" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03"
```

### Read page as Markdown (agent-friendly)

Easier to feed to a model than block JSON.

```bash
curl -s "https://api.notion.com/v1/pages/{page_id}/markdown" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03"
```

### Read page content as blocks (when you need structure)
```bash
curl -s "https://api.notion.com/v1/blocks/{page_id}/children" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03"
```

### Create page from Markdown

`POST /v1/pages` accepts a `markdown` body param.

```bash
curl -s -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"page_id": "xxx"},
    "properties": {"title": [{"text": {"content": "Notes from meeting"}}]},
    "markdown": "# Agenda\n\n- Q3 roadmap\n- Hiring\n\n## Decisions\n- Ship MVP Friday"
  }'
```

### Patch a page with Markdown
```bash
curl -s -X PATCH "https://api.notion.com/v1/pages/{page_id}/markdown" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{"markdown": "## Update\n\nShipped the prototype."}'
```

### Create page in a database (typed properties)
```bash
curl -s -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"database_id": "xxx"},
    "properties": {
      "Name": {"title": [{"text": {"content": "New Item"}}]},
      "Status": {"select": {"name": "Todo"}}
    }
  }'
```

### Query a database (data source)
```bash
curl -s -X POST "https://api.notion.com/v1/data_sources/{data_source_id}/query" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "filter": {"property": "Status", "select": {"equals": "Active"}},
    "sorts": [{"property": "Date", "direction": "descending"}]
  }'
```

### Create a database
```bash
curl -s -X POST "https://api.notion.com/v1/data_sources" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "parent": {"page_id": "xxx"},
    "title": [{"text": {"content": "My Database"}}],
    "properties": {
      "Name": {"title": {}},
      "Status": {"select": {"options": [{"name": "Todo"}, {"name": "Done"}]}},
      "Date": {"date": {}}
    }
  }'
```

### Update page properties
```bash
curl -s -X PATCH "https://api.notion.com/v1/pages/{page_id}" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{"properties": {"Status": {"select": {"name": "Done"}}}}'
```

### Append blocks to a page
```bash
curl -s -X PATCH "https://api.notion.com/v1/blocks/{page_id}/children" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{
    "children": [
      {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": "Hello from Hermes!"}}]}}
    ]
  }'
```

### File uploads (3-step flow)
```bash
# 1. Create upload — the endpoint is exactly `/v1/file_uploads` (plural, underscore); variants like `/v1/file/uploads`, `/v1/file/create`, `/v1/files` all return `invalid_request_url` 400 regardless of Notion-Version, so do not probe around the name
curl -s -X POST "https://api.notion.com/v1/file_uploads" \
  -H "Authorization: Bearer $NOTION_API_KEY" \
  -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{"mode": "single_part", "filename": "photo.png", "content_type": "image/png"}'   # mode enum: single_part | multi_part | external_url; any other value 400s 'body.mode should be …'

# 2. Send bytes — the upload_url is an API endpoint (/v1/file_uploads/{id}/send), NOT a pre-signed URL. POST multipart form-data field `file` WITH the same auth headers (a plain PUT/POST body fails: 'body.file should be defined' or 'Invalid request URL'):
curl -s -X POST "{upload_url}" \
  -H "Authorization: Bearer $NOTION_API_KEY" -H "Notion-Version: 2025-09-03" \
  -F "file=@photo.png;type=image/png"
# Verify with GET /v1/file_uploads/{id} → status: uploaded

# 3. Reference {file_upload_id} in a payload — page COVER: PATCH /v1/pages with {"cover":{"type":"file_upload","file_upload":{"id":…}}}; image BLOCK: PATCH /v1/blocks/{page_id}/children with {"children":[{"object":"block","type":"image","image":{"type":"file_upload","file_upload":{"id":…}}}],"after":"<prev block id>"} — both need the 2025-09-03 header; in one script you can keep plain reads/queries on 2022-06-28 and send only the upload/attach calls with 2025-09-03 (per-request header; under 2025-09-03 /v1/databases/{id}/query is invalid). To replace a broken image in place: capture the previous block id from a live GET children, DELETE the dead block, then append the new image with "after"= that id.
# Verify AFTER attaching: GET the block back, fetch its file url with a real HTTP GET — a 403 means the file was purged/expired (attachments not attached within their expiry window die) and the block renders broken forever; re-upload + re-attach in place instead of leaving it.
```

As a page COVER the reference shape is NOT the generic file shape — `PATCH /v1/pages/{id}` with `{"cover": {"type": "file_upload", "file_upload": {"id": "..."}}}` (header `Notion-Version: 2025-09-03`). The generic `{"cover": {"type": "file", "file": {"upload_id": ...}}}` shape 400s with `cover.file_upload should be defined`.

When an integration can't upload files at all, host the image externally and reference the URL: commit it to a PUBLIC GitHub repo and use the `raw.githubusercontent.com` URL — Notion renders page covers and `external` image blocks from it reliably (verified end-to-end). Ephemeral hosts break silently later (tmpfiles.org expires ~1h, leaving a permanently-broken image block; 0x0.st is closed; catbox.moe can be unreachable from the owner's region) — verify what the reader will see days later, not just that the POST returned 200.

## Property Types

Common property formats for database items:

- **Title:** `{"title": [{"text": {"content": "..."}}]}`
- **Rich text:** `{"rich_text": [{"text": {"content": "..."}}]}`
- **Rich text with a link (the `link` key lives INSIDE the text object):** `{"rich_text": [{"text": {"content": "Label (Publisher)", "link": {"url": "https://..."}}}]}` — a sibling `{"text": {...}, "link": {...}}` 400s with `rich_text[0].link should be not present`.
- **Select:** `{"select": {"name": "Option"}}`
- **Multi-select:** `{"multi_select": [{"name": "A"}, {"name": "B"}]}`
- **Date:** `{"date": {"start": "2026-01-15", "end": "2026-01-16"}}`
- **Checkbox:** `{"checkbox": true}`
- **Number:** `{"number": 42}`
- **URL:** `{"url": "https://..."}`
- **Email:** `{"email": "user@example.com"}`
- **Relation:** `{"relation": [{"id": "page_id"}]}`

## API Version 2025-09-03 — Databases vs Data Sources

- **Databases became data sources.** Use `/data_sources/` endpoints for queries and retrieval — `POST /v1/databases/{id}/query` no longer exists and returns "Invalid request URL".
- **Two IDs per database:** `database_id` and `data_source_id`.
  - `database_id` when creating pages: `parent: {"database_id": "..."}`
  - `data_source_id` when querying: `POST /v1/data_sources/{id}/query`
  - Only have the `database_id`? Resolve it with `GET /v1/databases/{database_id}` and read `.data_sources[0].id` — do this instead of guessing the data source shares the ID.
- **Read the schema from the data source, not the database:** `GET /v1/data_sources/{data_source_id}` returns `properties`; `GET /v1/databases/{id}` omits them in this version.
- **Build filter and row payloads from the actual schema, never from convention:**
  - A property named "Status" can be `select` OR `status` — a filter with the wrong type fails with a property-type mismatch error. Same for the title property: its name varies per database (`Name`, `Headline`, `Title`), so read it from the schema instead of hardcoding `Name`.
  - Select option names must match exactly, emoji prefix included (`"⬜ Idea"`, not `"Idea""). On a name miss the error lists all valid option names — read it and retry rather than probing names one by one.
- Search returns databases as `"object": "data_source"` with the `data_source_id` field.
- **Add properties to an existing data source with `PATCH /v1/data_sources/{data_source_id}`** and a `properties` object (one call adds N properties at once: `{"properties": {"Year": {"number": {"format": "number"}}, ...}}`). `POST /v1/data_sources/{id}/properties` does not exist — it returns `invalid_request_url` even with a 2025-09-03 header. Relations use `data_source_id` here (2022-06-28's `database_id` form fails on this endpoint).
- **Relations require the integration to READ the destination data source.** `PATCH` fails with a validation error naming the destination if the integration hasn't been shared with it. Probe first: `GET /v1/data_sources/{destination_id}` → 404 means not shared → either share it in the Notion UI or split the PATCH into per-accessible-source calls instead of losing the whole batch.
- **Schema operations beyond add-property** (changing a property's type, relations with a synced reverse, rollups, removing a property): see `references/database-schema-ops.md` — property types are immutable so 'turn this text column into a relation' is a migrate recipe, and relation/rollup configs have validation quirks that cost round-trips (single_property creates no reverse, rollup_property_name required even for count_values).

## Notion Workers (advanced, requires `ntn`)

Workers are TypeScript programs Notion hosts for you. One worker can expose any combination of:
- **Syncs** — pull data from external APIs into a Notion database on a schedule (default 30 min).
- **Tools** — appear as callable tools inside Notion's Custom Agents.
- **Webhooks** — receive HTTP events from external services (GitHub, Stripe, etc.) and act in Notion.

**Plan / platform gating:**
- CLI works on all plans. **Deploying Workers requires Business or Enterprise.**
- `ntn` is macOS/Linux only as of May 2026. Windows users need WSL2 or to wait for native support.
- Free through August 11, 2026; metered on Notion credits after.

### Minimal Worker

```bash
ntn workers new my-worker      # scaffold
cd my-worker
# Edit src/index.ts
ntn workers deploy --name my-worker
```

`src/index.ts`:
```typescript
import { Worker } from "@notionhq/workers";

const worker = new Worker();
export default worker;

worker.tool("greet", {
  title: "Greet a User",
  description: "Returns a friendly greeting",
  inputSchema: { type: "object", properties: { name: { type: "string" } }, required: ["name"] },
  execute: async ({ name }) => `Hello, ${name}!`,
});
```

### Webhook capability

```typescript
worker.webhook("onGithubPush", {
  title: "GitHub Push Handler",
  execute: async (events, { notion }) => {
    for (const event of events) {
      // event.body, event.rawBody (for signature verification), event.headers
      console.log("got delivery", event.deliveryId);
    }
  },
});
```

After deploy: `ntn workers webhooks list` shows the URL Notion generates. Treat that URL as a secret — anyone with it can POST events unless you add signature verification.

### Worker lifecycle commands

```bash
ntn workers deploy
ntn workers list
ntn workers exec <capability-key> -d '{"name": "world"}'
ntn workers sync trigger <key>            # run a sync now
ntn workers sync pause <key>
ntn workers env set GITHUB_WEBHOOK_SECRET=...
ntn workers runs list                     # recent invocations
ntn workers runs logs <run-id>
ntn workers webhooks list
```

When asked to build a Worker, scaffold with `ntn workers new`, write the code in `src/index.ts`, set any secrets with `ntn workers env set`, and deploy. Notion's docs at https://developers.notion.com/workers cover the full API surface.

## Notion-Flavored Markdown (used by `/markdown` endpoints)

Standard CommonMark plus XML-like tags for Notion-specific blocks. Use **tabs** for indentation.

**Blocks beyond CommonMark:**
```
<callout icon="🎯" color="blue_bg">
	Ship the MVP by **Friday**.
</callout>

<details color="gray">
<summary>Toggle title</summary>
	Children indented one tab
</details>

<columns>
	<column>Left side</column>
	<column>Right side</column>
</columns>

<table_of_contents color="gray"/>
```

**Inline:**
- Mentions: `<mention-user url="..."/>`, `<mention-page url="...">Title</mention-page>`, `<mention-date start="2026-05-15"/>`
- Underline: `<span underline="true">text</span>`
- Color: `<span color="blue">text</span>` or block-level `{color="blue"}` on the first line
- Math: inline `$x^2$`, block `$$ ... $$`
- Citations: `[^https://example.com]`

**Colors:** `gray brown orange yellow green blue purple pink red`, plus `*_bg` variants for backgrounds.

Headings 5/6 collapse to H4. Multiple `>` lines render as separate quote blocks — use `<br>` inside a single `>` for multi-line quotes.

## Choosing the Right Path

| Task | mac / Linux | Windows |
|---|---|---|
| Read/write pages, search, query databases | `ntn api ...` | curl |
| Read a page for an agent to summarize | `ntn api v1/pages/{id}/markdown` | curl `/markdown` endpoint |
| Upload a file | `ntn files create < file` | 3-step HTTP flow |
| One-off API exploration | `ntn api ...` | curl |
| Build a sync / webhook / agent tool hosted by Notion | `ntn workers ...` | WSL2 + `ntn workers ...` |

## Long-running scripts & structural rewrites (hard-won shapes)
- **Identical query bodies from a scheduled poller get STALE cached snapshots** — a timer re-sending the same JSON every tick can miss rows created mid-window (the cache serves a minutes-old result set). Vary the request body per tick (rotate `page_size`, alternate a sort direction) on any Notion polling loop, and verify a suspicious empty result with a differently-shaped query before concluding the row does not exist.
- **Structural rewrite of a DB-backed page: create a NEW page with the full `children` array inside `POST /v1/pages`, copy over Status/Date properties, then archive the old page.** Sequential per-block DELETEs on a DB-backed page can 400 on the very first call (page left untouched) — the identical content inserts cleanly as one new page, so the new-page route is zero-risk; snapshot the old block list first either way.
- **`after=` anchors in `PATCH /blocks/{id}/children` must be block ids captured from a LIVE `GET /blocks/{id}/children` query** — a recalled-from-memory id 404s even though the page exists. Pass `after` inside the PATCH **body** (`{"children": [...], "after": "<id>"}`), never the query string — the query-string form 400s even with a valid id.
- **`table_row.cells` parses as a list of cell-lists, each cell a list of rich_text objects:** `' | '.join(' '.join(x['plain_text'] for x in cell) for cell in row['table_row']['cells'])` — treating a cell as one rich_text object crashes with AttributeError.
- **Filter condition keys are the equals-style set (`equals`, `does_not_equal`, `is_empty`, `is_not_empty`), NOT the write-style `name` key** — a query filter written as `{"select": {"name": "X"}}` (the shape that works when SETTING a property) 400s with `body.filter.select.equals should be defined`. Rewrite to `{"select": {"equals": "X"}}` first; only fall back to code-side filtering after that also fails.
- **Sorts have their own key shape: `{"timestamp": "last_edited_time", "direction": "descending"}`** — the shorthand `{"last_edited_time": "descending"}` 400s with a validation error that names `sorts[0]` and reads like the database is unreachable, not like a syntax slip. Property sorts use `{"property": "Date", "direction": ...}` instead. Print `e.read()` on every Notion HTTPError — the body names the exact offending key path, and without it every retry guesses blind.
- **When a select filter 400s with a misleading validation error, fall back to querying ALL pages (paginated) and filtering in code** — page values can be perfectly present while the filter shape is rejected; verify what is actually in the rows before concluding the data is missing.
- **A smoke test that matches 0 rows never exercises the script's WRITE path — assert the assembled URL once with a real idempotent write or `print(repr(url))` before trusting a sync script.** A base constant ending `/v1` concatenated with a relative path missing its leading `/` produced `…/v1pages/<id>` → 400 `invalid_request_url` on every PATCH while all GET/POST call sites (which carried the slash) passed, and the bug survived repeated runs because the write function's only prior test found 0 pages to touch; keep every path argument in a script ABSOLUTE (`/pages/…`) when the base lacks a trailing slash, and grep all call sites of the shared api() helper for the same pattern when one is found.
- **Page-body children blocks cap each rich_text element at ~2,000 chars too** — when creating a page with a long `children` array, chunk the body ≤~1,900 chars per paragraph block (split on line boundaries); one oversized text element 400s the entire create. And before composing ANY page create, GET the target database's property list first — an unknown property name or wrong value-type 400s the create even when the property name seems obvious (one database has `Topic`, not `Type`).
- **To APPEND to a rich_text property whose stored content is already past one element's 2,000-char cap, GET the property, PATCH the existing elements back unchanged, and add the new text as an extra trailing element** — rewriting it as one concatenated string 400s (the cap is per element and PATCH replaces the whole array), which reads as 'the write failed' when only the shape was wrong.
- **Renaming a select option via PATCHing the database's options array (with the id kept and the name changed) is SILENTLY IGNORED** — the PATCH returns 200 echoing the old name and the fresh GET still shows the old one. To rename reliably: (1) append the NEW name to the options array, (2) query pages holding the old name and PATCH each page's value to the new name, (3) once no page uses the old name, PATCH the options array without it (unused options are removable). After any status rename, grep every hardcoded reference (scripts, workflow node tasks, brief files) and replace before the old filter queries run empty.
- **Select options auto-mint on write:** writing a property value with a select `name` that does not exist yet creates the option — pipeline stages can be introduced by flipping statuses, no schema PATCH needed (but note: PATCHing a database's `options` array with a partial list REPLACES the whole list — never add options that way; write via a page instead).
- **Re-appending blocks copied from `GET /blocks/{id}/children` voids the whole batch on `icon: null`** — typed blocks come back with `"icon": null` and the append endpoint rejects the batch with `paragraph.icon should be an object or undefined` (batch failure = nothing lands). Strip every None-valued key plus `children` from each type payload and skip non-appendable types (image, divider, table, link_to_page) before PATCHing; send per-block or small cleaned batches so one bad block cannot void the rest.
- **Repair a half-appended page by DELETEing ALL its child blocks first, then re-appending the cleaned set in one ordered pass** — appending repair blocks on top of partial results leaves the body scrambled (tail headings sitting above body paragraphs), and delete-then-reappend in source order is the only clean restore.
- **PATCH `/v1/blocks/{non-page-block}/children` NESTS the payload under that block (indent) — page-level inserts go to PATCH /v1/blocks/{page_id}/children**; but the body `after` param can be SILENTLY IGNORED there (verified: block landed at page end despite a live `after` id on a 2022-06-28 page) — verify placement after every ordered append, and when order matters fall back to delete-all + re-append in the wanted order (or move the OTHER blocks instead of the new one).
- **Every children payload needs its type key wrapper (`"paragraph": {"rich_text": ...}`)** — `{"object":"block","type":"paragraph","rich_text":...}` without the `"paragraph"` key 400s with a giant misleading list (`embed should be defined / bookmark should be defined …`) that names every OTHER block type first.
- **Page ids are timestamp-based: ids minted the same day share the same leading hex chars** — dedupe checks, state files, and display keys must use the full id (or a content property like ContentID), never `id[:8]`; two genuinely different rows can look identical under an 8-char prefix.
- **In long sync/watcher scripts, a gate whose `except` only logs and falls through still performs the action it was guarding** — structure `try: gate-check; <skip-action>; continue / except: note` with the action BELOW means a gate-side error (e.g. undefined name) lands in `except`, then execution continues into the action anyway, producing duplicate rows with divergent statuses. Every gate's `except` must `continue`/`return` past the action, and helpers referenced by multiple sections (dedupe sets, path constants) must be defined right after the imports — a bottom-of-file definition makes the first section crash every run and feeds that crash into the gate's `except`.
- **When an automation-created row collides with a pre-created one (same ContentID/unique key), keep the row with the richer property set, append the missing body from the other, archive the duplicate soft, then close only after a fresh query by the unique key returns exactly 1 row with block/word counts matching the source** — and remember ids minted the same day share an 8-char prefix (bullet above), so the count check must query by content property, not id prefix.
- **Persist every (page_id, block_id, type) to a state file BEFORE running a bulk DELETE loop over blocks** — soft-deleted blocks are restorable via API only by their block id (`PATCH /v1/blocks/{id}` `archived:false`; 30-day window), and `GET /blocks/{id}/children` never returns archived blocks, so an unlogged mass deletion has no API recovery path — the app's Page history (manual, per page) is the only fallback. Bound the loop's scope by an explicit rule, never by a heuristic match (e.g. fix the 4 rows the owner named, not 'every row matching a pattern'), and re-run the deletion-idempotently with a has-block check so an interrupted or repeated run can't double-apply.
- **Bulk PAGE archives are invisible to `/query` — log every page id BEFORE running one** — archived pages never reappear in any query (not even with a status filter), so a killed mid-run archive has no API enumeration of what it already touched: restore via the Notion UI trash, or `PATCH archived:false` per known page id, and confirm the target count with the owner before executing.
- **File URLs on pages/blocks expire after ~1 hour** — a poller reusing yesterday's image URL gets 404 on download; re-fetch the page for fresh URLs each run and wrap the download in try/except so one stale URL skips the media step instead of crashing the loop.
- **Native webhooks on API 2026-12-01: database-level events (`database.content_updated`) are REMOVED — subscribe to page-level events (`page.properties_updated` covers status flips) and route by the parent database id in the payload.** The `X-Notion-Signature` header is `sha256=<hex>` — strip the prefix before comparing with your HMAC-SHA256(raw_body, verification_token) digest, or every real event 401s while your synthetic self-test passes.

## Notes

- Page/database IDs are UUIDs (with or without dashes — both accepted). When extracting a page id from a copied `notion.so` URL slug, take the LAST 32 hex chars and re-hyphenate 8-4-4-4-12 — slug tails accumulate extra characters and an overlong id 400s while urllib masks the error body with an internal TypeError.
- **A pagination cursor must be re-assigned from every page's response (`cursor = dd.get("next_cursor")`) and the loop breaks when it is falsy** — forgetting the re-assignment re-fetches page 1 forever, an infinite query loop that silently burns API calls (verified on a published-CDs query that exceeded 1,200 rows and never advanced past page 1).
- Rate limit: ~3 requests/second average. The CLI doesn't bypass this.
- The API cannot set database **view** filters — that's UI-only.
- Use `"is_inline": true` when creating data sources to embed them in a page.
- Always pass `-s` to curl to suppress progress bars (cleaner agent output).
- Hosted Notion MCP gotchas: `CREATE_DATABASE` accepts only `{name, type}` per property — select/multi-select options must be PATCHed onto the database afterward; `UPDATE_VIEW` exists but nothing enumerates view ids, so creating NEW views stays UI-only.
- Pipe JSON through `jq` when reading: `... | jq '.results[0].properties'`.
- Notion also ships a hosted MCP server (`Notion MCP`, `https://mcp.notion.com/mcp`, ~91% more token-efficient on DB ops than the previous version) — on Hermes, wire it with `hermes mcp install notion` then `hermes mcp login notion` (headless OAuth procedure: see the hermes-agent skill's native-mcp reference). Hosted Notion MCP is **OAuth-only** — the integration token (`NOTION_API_KEY`) does NOT work as its bearer header; browserless MCP tokens exist only on Business/Enterprise plans. The npx `@notionhq/notion-mcp-server` that uses an integration token is soft-deprecated. The paths above (ntn / curl) remain enough for most one-shot tasks.
