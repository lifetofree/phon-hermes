---
name: phons-production-board
version: 1.0.0
author: KhaoKlong (Hermes)
license: internal
metadata:
  hermes:
    tags: [adduckivity, notion, production-board, sync, publish]
    related_skills: [content-notion-ops, content-pipeline]
description: "Use when working Phon's content production board in Notion."
---

# Phon's Production Board — sync contract (KhaoKlong-exclusive)

## When to use
Any job touching the owner's real-content production board `303df8d8-8d8c-8013-baa1-c2fd25e7c9a5` (adduckivity workspace): filling fields from Content Drafts, syncing publish status back to drafts, or changing those rules. Transport/verification rules live in `content-notion-ops`; the owner granted KhaoKlong — NOT the bot fleet, he explicitly withheld this from bots — exclusive rights on this board, on a trial basis that may become standing.

## Status lifecycle on the board
`⬜ Idea` → `🟨 Drafting` → `🟧 Visualizing` → `🟦 Ready` → `✏️ DraftingWP` → `✅ Published` (select — option names must match exactly, emoji included).

## Property whitelist (the ONLY writes allowed on the board)
`ContentID`, `Slug`, `FileName`, `Excerpt`, `Hashtag`, `AltText` (rich_text) + `Draft Link` (url, property added for this contract).
Plus one cross-DB flip: when a board row turns `✅ Published`, flip the matching Content Drafts page (`3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520`) to `✅ Published` — BUT never flip when the draft sits in an active review state (`🔍 Benz review` / `🧬 DNA review` / `📝 Metadata`): the owner can publish a piece and then send it through a DNA round afterward (that happened), and the review state outranks the publish sync. sync-phons-board.py skips those states explicitly.

Owner's operational protocol (told to him as the contract): he creates the row at `🟧 Visualizing` = his 'fill metadata now' signal (the filler actually triggers on draft `🟦 Ready` + row match and is status-agnostic on the board), and flips `✅ Published` only when the FB post is live = the sync trigger.

**DNA approval ≠ published.** KhaoKlong must NEVER flip a draft to `✅ Published` himself, not even after the owner confirms a DNA pass — the draft follows the owner's board status, and the owner may run DNA rounds on a piece that is already live (then the draft carries the review state while the board stays `✅ Published`, and the sync's review-guard is what keeps them from fighting). After a DNA pass, flip the draft only to the pre-publish state it belongs in (`🟦 Ready`), and let the owner's board flip drive the publish sync.

NEVER touch: `Headline`, page content, row creation, `Engagement`, `Site URL`, `Facebook URL`, `Shorten link`, `Note`, `Publish Date`, `Site Category`, `Law / Category`, `Platform`, `Type`, `Audience Mood` — the owner writes those himself. The owner rewrites Headline at publish time, so never trust title equality; `Draft Link` is the primary matching key.

Never overwrite a non-empty value — write only when the current value is empty. If no unambiguous matching row exists, skip silently and wait for the next cycle (pre-pipeline historical rows are ignored by design, not errors). Ambiguity = ask the owner, never guess.

## Field formats
- `ContentID` = `YYYYMMDD-CNT-SLUG-UPPER` (date = draft's ready date), e.g. `20261130-CNT-GOOGLE-WORKSPACE-MCP-QUOTA-THROTTLE-AUDIT`
- `Slug` = ContentID with the `YYYYMMDD-CNT-` prefix stripped (owner's rule)
- `FileName` = ContentID verbatim
- `Excerpt` = draft's Meta Description (TH) from the Metadata PART 5 block section
- `AltText` = draft's Alt Text (EN) — but only fill it when a cover image actually exists and is owner-approved, and it must describe the REAL image: cover QA records can claim props the rendered image lacks (a QA said 'black glasses' while the image had none), so verify against the image itself; an unpublished piece with no cover leaves `AltText` empty
- `Hashtag` = `#\w+` tokens collected from the whole draft body
- `Site Category` / `Law / Category` have NO equivalent in Content Drafts (draft taxonomy ≠ board taxonomy) — leave empty and tell the owner, or get a one-time mapping table approved before automating them.


- `~/hermes-agent/scripts/fill-board-from-drafts.py` — fills the whitelist on rows matching a `🟦 Ready` draft (timer `fill-board-from-drafts.timer`, 5 min). Reads Metadata PART 5 by parsing the draft's blocks; state file `books-batches/.board-fill-done.json` prevents refills; log = `~/hermes-agent/books-batches/.phons-board-sync.log`.
- Commit + push `~/hermes-agent` after every rule change — the owner audits via the log and git history.

## Pitfalls
- Match via `Draft Link` URL before any title heuristic — normalized-title equality alone breaks the moment the owner rewrites a headline (this silently stranded the first published piece in `🟦 Ready`).
- **Notion serves STALE query snapshots to scheduled pollers that re-send an identical query body every tick** — the filler missed a newly created board row for a full cycle because the repeated query returned a snapshot where the draft was still pre-Ready. Vary the body per tick (rotate `page_size`, add a sort) on any timer-driven Notion poll, or verify fresh reads with a differently-shaped query.
- python `urllib.request.Request(url, data, headers, method='POST')` — pass method/data/headers as KEYWORDS; positionally the method string lands in `data` and the request 400s confusingly.

- Metadata PART 5 can be STAGED on the draft before the owner's DNA round — append the block set while holding Status at 🧬 DNA review (never flip), then merge the DNA edits into it. Staging costs one pass; authoring metadata from scratch after DNA costs a full round.
- Composing a cover from generated background + crisp brand assets: render the WHOLE cover in Chromium (file:// HTML with the gen background + official SVG logos) and screenshot the viewport via `Emulation.setDeviceMetricsOverride` — rasterizing SVGs locally needs converters the host lacks, and AI-generated brand logos are always wrong.
