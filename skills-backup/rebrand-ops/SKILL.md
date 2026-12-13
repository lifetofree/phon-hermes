---
name: rebrand-ops
version: 1.1.0
author: KhaoKlong (Hermes)
license: MIT
description: Use when a brand rename/rebrand sweeps the whole system.
metadata:
  hermes:
    tags: [brand, rebrand, migration, notion, wordpress, cron]
    related_skills: [content-pipeline, content-notion-ops, openbot-selfhost, hermes-agent]
---

# Rebrand Ops — renaming a brand across the whole system

## When to Use

Load when the owner announces a brand rename/rebrand, or when any step of the identity migration is pending (domain move, Notion title changes, code/canon string sweep, cron renames, bot doc updates, social handle planning). Also load for a follow-up session resuming an unfinished rebrand — the brand canon + STATE pending list is the source of truth for what is left.

Class: migrating a brand identity (name, spelling, hashtag, mascot) across every surface the agent manages — WordPress/domains, Notion titles, repo code + skills canon, cron jobs, bot team docs, social handles.

## 0. Standing rules

- The check/inventory report comes FIRST; run the sweep only after an explicit owner go.
- Owner-owned decisions: spelling standard (space vs hyphen), mascot/nickname, hashtag set. Propose one recommendation with reasons — never pick silently.
- The owner keeps a brand canon file under `~/hermes-agent/brand/` — after any sweep it must reflect reality the same day.

## 1. Survey before touching anything

- Build the inventory with case-insensitive grep per surface, split every hit into LIVE (must change) / HISTORY (never touch — published posts, archives, dated fold lines inside skills) / INTERNAL-KEEP (email addresses, plumbing account names).
- Count history dirs (posts/, archives/) through their REAL paths — `grep -r` does not traverse symlinked directories, so the symlink view undercounts and misclassifies history as clean.
- Run one UNFILTERED scan pass, then classify. Filtering by a name pattern (`grep -vi somebotname`) silently drops hits inside files that bear that name — those are usually the worst offenders.
- Check the same surfaces outside the repo: `~/.hermes/scripts`, cron job definitions (jobs.json), Notion titles via search API, site domains via curl, bot docs, social handles.

## 2. Backup anything being retired BEFORE the sweep

- Three layers: dated copy `~/backups/<name>-<date>/`, a tar.gz verified with `gunzip -t`, and a git commit+push. Verify with `diff -rq` + sha256 against the source — file counts alone miss content drift.

## 3. External-facing layer first (domains/web)

- Follow the full redirect chain of every old domain (`curl -sIL`): old → … → new must end 200. A chain stopping at an intermediate host means every old URL pasted anywhere is broken.
- Site display name (og:site_name / WP site title) is set independently of the domain — check it separately.
- Spelling standards legitimately differ by surface and must be fixed explicitly: prose/title spelling (space/hyphen), domain (hyphen only), hashtags (no space, usually no hyphen), IG usernames (no space, no hyphen; 2 changes/14 days, old handle locked 14 days).
- Brand email is an owner decision, not an INTERNAL-KEEP default: before writing the new address anywhere, check MX on the new domain (`dig +short MX <domain>`) — no MX = no receiving mailbox exists yet. Prefer adding the new domain as an ALIAS in the existing Google Workspace (admin console → Account → Domains → verify via TXT) so mail lands in the current mailbox and calendar/OAuth/app-password integrations need zero changes. Functional account bindings (IMAP GMAIL_USER, ICS URLs, OAuth connections) keep the old address until the alias is live — and keep working after, because it is the same mailbox.

## 4. Notion renames

- Renaming DB/page titles is safe for all automation — scripts and relations reference IDs, never titles. The only real coupling is string matches in code.
- Verify renames with direct `GET /databases/{id}` / `GET /pages/{id}` — the search index lags behind PATCHes and returns stale titles.
- Property `rich_text` values cap at 2,000 characters PER ELEMENT — a longer note returns HTTP 400 on PATCH and NOTHING lands (the pre-patch read-back still shows the old value). Chunk long Review Notes / verdict accumulations into several elements split on paragraph boundaries, then GET back and compare full length.
- Resolve a page for PATCHing by DATABASE QUERY + a unique property (FileName / Content ID), never by search-query rank — Notion search ranks fuzzily and the top hit can flip between calls, so "the page I just searched" can be a different page with a near-identical title. GET the page back after every PATCH and assert the new value landed.
- PATCH a page title only after reading the page to find the title property's actual key (not always `Name`).
- Select/multi_select OPTION names are data-on-pages: renaming needs a full options-array PATCH (replace-all semantics) plus a taxonomy decision — bundle with the new taxonomy design, never rename ad hoc. Before deleting stray options, census every row's current values and PATCH pages holding a stray value to the canonical option first (the stray text survives on the page after the option is removed); keep options the pipeline gates on by name (flow statuses referenced in the governing skill/docs) even when they sit outside the canonical lifecycle list.

## 5. Code + canon sweep

- Map exact strings per file first (`grep -n` with context), then apply all replacements in one scripted pass driven by a per-file old→new table; finish with an unfiltered re-grep asserting only the intended leftovers remain.
- Sync scripts with a persistent STATE_KEY: renaming the key without migrating the state JSON forces a full re-scan on the next run. Migrate the old key's value to the new key in place, then smoke-test one real run — expect skip-count ≈ previous state size and 0 errors.
- Domain strings live in BOTH docstrings/comments and executable match patterns — update the pattern to a regex accepting old AND new domains, or archived links fail published-only filters.
- Skills canon: update the operative blocks (frontmatter description/tags, current-form rules like the hashtag default) but leave dated fold-history lines untouched — they are lessons with provenance, rewriting them corrupts the record.
- Sweep DEPLOYED standing docs, not just the repo canon: agent-facing brief/lessons files that agents are mandated to read every run (and declared to override the brief) are the highest-impact surface — an outdated formula there regenerates the old brand on every new draft. Update the repo canon copy AND the deployed outbox copy in the same pass (two physical files, keep them identical).

## 6. Cron + wrappers + symlinks

- `~/.hermes/scripts/` often holds SYMLINKS pointing into the repo. Renaming the repo file strands the symlink silently while cron keeps calling the old name — after any rename, `ls -la` the scripts dir, recreate symlinks under the new name, and `hermes cron edit <job> --script <new>`.
- Wrapper scripts referencing renamed files get a fresh copy under the new name; keep the old wrapper as `.bak` until the next scheduled run has succeeded.
- Close the loop by asserting zero old-brand matches inside jobs.json job definitions.

## 7. Bot team docs

- Update brand strings and operative hashtag rules inside bot docs/briefs, but do NOT rename bot identity files or display names without an explicit owner call — that is product naming, not a string sweep.
- Functional account bindings stay (IMAP user, ICS URLs, OAuth connections are accounts, not brand text — the brand-facing contact email route lives in §3); mascot closer/headings stay unless the mascot itself changed.
- Metadata taxonomies tied to a retired identity (tag families, energy groups, category labels) belong to the NEW taxonomy design — park them on the pending list instead of renaming in place.

## 8. Close-out

- Content rebrands accumulate style learnings: keep an APPENDING reverse-engineering file (e.g. `brand/<brand>-learnings.md`) with one section per review/rewrite round — an old→new sampling table, the reviewer's stated principles (marked as hypotheses to test on the next article, never silently promoted to rules), and the divergences between the new format and the existing briefs' conventions (each divergence gets an explicit owner alignment decision before the brief convention is touched — the divergence list is the agenda, not a licence to rewrite).
- Update brand canon + STATE.md + memory in the same turn; commit+push everything; report with per-layer verification evidence (GET read-backs, smoke-test numbers, zero-leftover greps) and an explicit pending-owner list (social handles, workspace names, other profiles' sessions).
