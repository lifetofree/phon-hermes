# Notion Content DBs — schema map + copy flow rules

Two production DBs, subtly different property names. **GET the target DB schema before any property write — never carry property names from one DB to the other** (they differ and Notion silently DROPS unknown property keys on PATCH instead of erroring).

## Content Drafts DB `3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520`
Key properties (exact names): `Name` (title) · `Status` (select: 🟩 → 🔍 Benz review → 🟦 รอส่ง Benz DNA → 🧬 DNA review → 🏁 พร้อมโพสต์ → 📥 รอ copy → ✅ Published) · `Filename` (lowercase n) · `Excerpt` · `Date` (date, plain) · `Alt Text (EN)` (rich_text — NOT "AltText") · `Content ID` (rich_text, WITH space) · `Cover` (files) · `Review Note` · `Benz Verdict` (reserved — only the real Benz DNA writes it) · `Categories` (multi_select) · `Law Alignment` (multi_select).

## Adduckivity Content DB `303df8d8-8d8c-8013-baa1-c2fd25e7c9a5`
`Headline` (title) · `Excerpt` · `FileName` (capital N) · `ContentID` (no space, UPPERCASE value) · `Publish Date` (date — not "Date") · `Status` (select: ⬜ Idea / 🟨 Drafting / 🟧 Visualizing / 🟦 Ready / ✅ Published) · `Platform` (WP/FB/IG/TH) · `AltText` (no space) · `Image Title` / `Image Caption` / `Image Description` (added 6 Dec) · `Hashtag` · `Slug` · `Site Category` (select) · `Law / Category` (multi_select, options have colons: `⚙️ Law 1: System > Emotion` etc. — source Law Alignment names lack colons, MAP before writing) · `Type` (🔴 Core / 🟢 Casual) · `Draft Link` (url → source page) · `Site URL` · `Note` · `Visual Brief`.

## Copy flow rules (owner decree)
- The Content Drafts page **stays 📥 รอ copy after copying** — never set the source page status in a copy script. Only the publish-sync pass flips it to ✅ Published, and only after the owner publishes on the real site.
- The copy pass must be **idempotent**: query Adduckivity for an existing row with the same `FileName` before creating; if found, skip. Manual copies and the cron watcher race — without this gate you get two rows (happened live).
- A complete copy row fills: Headline, Excerpt, FileName, ContentID (uppercase), Publish Date, Status 🟦 Ready, Platform WP/FB/IG/TH, AltText, Image Title/Caption/Description, Law / Category (mapped), Type 🔴 Core, Hashtag, Slug, Site Category.

## Notion API pitfalls
- **DELETE method on `/v1/pages/{id}` is not supported** — returns `invalid_request_url`. Archive with `PATCH {"archived": true}` (DELETE works on `/v1/blocks/{id}`).
- A rich_text element is capped at **2,000 chars** — split long notes into multiple elements `[{text:{content:part}} for part in parts]`.
- Notion 401 `Authorization header must use the format...` can appear **transiently while the token is valid** — verify the token with GET `/v1/users/me` and retry before diagnosing the credential.
- PATCH responses must be checked for an `object: error` body — a silently-dropped unknown property returns a success-looking response.

## Image SEO set (WordPress 4 fields — every cover, mandatory)
Per cover `covers/<content_id>.{png,alt.txt,title.txt,caption.txt,description.txt}`: alt = EN one sentence (screen reader/SEO) · title = EN short attribute · caption = TH one sentence (visible under image on site, Thai SEO) · description = EN paragraph (backend SEO). The Adduckivity row carries all four in `AltText` / `Image Title` / `Image Caption` / `Image Description`.
