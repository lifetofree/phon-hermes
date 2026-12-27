---
name: udo-knowledge-base
description: "Use when working in ~/hermes-agent or the Notion KB."
---

# UDO Knowledge Base (Notion)

Every session involving this repo or the KB:

1. READ `~/hermes-agent/AGENT.md` (canonical copy at `scripts/AGENT.md`) — UDO persona, Notion KB CRUD flows, schema, safety rules.
2. READ `~/hermes-agent/STATE.md` — current KB state, open tasks, recent activity.
3. Search KB before answering (via Notion API, token in `~/hermes-agent/.env` as NOTION_TOKEN — never print it).
4. Confirm with user before Create/Update/Delete on Notion.
5. Update STATE.md when state changes or a session ends.

## Key facts
- Repo: github.com/lifetofree/phon-hermes → ~/hermes-agent, branch main.
- KB DB: "Knowledge Base", ID 3c9df8d8-8d8c-81ac-ba5e-fa129e493638, parent page "Hermes agents" (3c7df8d8-8d8c-801c-87f9-e845700178af).
- Schema: Title, Summary, Category (tech/life/work/reference), Tags, Source, Created, Updated, Status (active/archived/deprecated).
- Known inconsistency: crud scripts expect AGENT.md at repo root; actual location is scripts/AGENT.md.

## KB policy — knowledge only, never a news dump (owner rule)
KB = distilled, reusable knowledge from genuine research (same spirit as the OPB "brain" DB) — NOT a dump of scouted news topics. Every new entry must meet ALL of:
- Reusable core that survives the news cycle; Summary states the takeaway, not a headline or hook question.
- Source = real external link (vendor blog / docs / research / benchmark). **Never** a Notion CD/RT/GP page link.
- Page body with real content (≥3-5 blocks: core + key numbers + references) — a properties-only row is a defect.
- Category + Tags set.

Enforcement lives in the bot-side canon: AW-BRIEF section "คลังความรู้" + AGENT_LESSONS item 97 — keep the live copy (`/data/outbox/` inside container openbot-real-openbot-1) and repo `scripts/outbox-templates/` in sync.

## Mass-cleanup pattern (validated)
Classify rows by Source: `notion.so`/`app.notion.com` links = production-line news dumps → archive (recoverable from Notion trash; write an undo log first); external http links = keep; no-Source rows = review case-by-case — internal knowledge docs (guides, playbooks, meeting summaries) are often legitimate, check the Summary before archiving. Show the owner the no-source list and get approval before archiving. Investigation tip: `created_by` cannot identify a writer when every component shares one Notion integration — distinguish writers by Source linkage, body presence, and timing instead.
