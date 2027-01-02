# AW-created CD page gates (Notion Content Drafts property checks)

Standing checks run AFTER AW creates/revises a Content Drafts page. Each rule is owner-decreed and bit in production before being written down.

## 1. Categories = exactly ONE value from the site's real list, mapped by article ANGLE

AW invents category names ('AI', 'Productivity') that do not exist on gap-programmer.com — the WP post then ships with no category at all. Site's real list (verify live via `wp-json/wp/v2/categories`): Archive / Asset Library / Blogging / Decision Protocols / Duck OS Logs / Productivity Hacks / Survival Guide / System Awareness / System Core / System in Action.

Map by ANGLE, not topic: landscape/risk news and model/benchmark announcements → System Awareness · work tools → Productivity Hacks · hands-on/how-to → System in Action.

**Never create a blanket 'AI' category** even though most content is AI news — a category holding 90% of posts loses its navigation value (owner explicitly rejected this option). If the site's category structure ever needs rebranding, that is a one-pass whole-site sweep decided by the owner, never a per-article workaround.

**Rule placement matters:** put the whitelist in the "มาตรฐานบทเขียน" section at the TOP of AW-BRIEF — a rule buried at the file bottom is not read and AW still invents categories (proven twice).

Gate: after AW creates a page, compare its Categories against the site's live category list every time.

## 2. Opening paragraph = natural spoken voice, no formulaic openers — and dead templates live in the NODE TASK

The source-listing opener formula ("สำหรับบทนี้ พรอ่านเอกสารทางการของ…") reads as AI-written and stiff — banned. Open by narrating how the topic/number was encountered and why it raised a question; cite sources inline where they are actually used; every article opens differently.

System-level lesson: when patching the brief does not kill the pattern, grep the AW **node task in `workflow_nodes` DB** (edit only with the Mac app closed) — the template lived there and overrides whatever the brief says.

## 3. Owner-supplied personal experience stays FIRST PERSON — never reframed as a third party

AW reframed the owner's own stats (from his own app Insights page) as "numbers from some user's review" — inventing a fictional reviewer. When an RT row marks data/anecdotes as the owner's own (ประสบการณ์ตรง), every sentence stays first-person; never invent a user/reviewer persona.

The RT-drafter's job (idea→brief role): write ownership explicitly in the row's Note — "ข้อมูลนี้ = ของพรเอง ประสบการณ์ตรง" — ambiguous wording ("เจ้าของช่อง") is what caused the reframe. Personal data needs no independent verification, but must be labeled as the owner's own experience, not a universal fact.

## 4. Mascot/identity switch = sweep Image Brief + Alt Text (EN) on every pending page

These fields keep carrying the OLD mascot long after the brief files changed. Sweep every page in a fix round; for new pages where AW left Image Brief empty or Alt Text stale, write them per the current identity block (with the reference-image path) — otherwise the next cover renders the old mascot.

Gate: grep 'เป็ด|duck' inside properties of every page not yet ✅ Published.

## 5. Routing fix instructions to AW (status mechanics)

- A page at 🔍 Review does NOT get Benz Verdict instructions processed — gate (b3) reads Benz Verdict only on 🔧/🧬 pages. Writing a verdict instruction requires flipping the page Status to 🔧 แก้ตาม verdict in the same pass.
- Time-sensitive topics (fresh launches — posting late = missing the wave): flip the RT row to เลือกแล้ว immediately; gate (a) new-draft work runs BEFORE fix loops, so the new article cuts ahead of old fixes on its own.
