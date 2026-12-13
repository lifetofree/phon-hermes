# Notion API quirks (fleet ops)

Rules distilled from live failures — follow these before writing any Notion PATCH/POST script; every item here cost a failed call or a silent data loss at least once.

## HTTP method + endpoint contract
- **DELETE /v1/pages/{id} is NOT supported** (returns `invalid_request_url`). Archive with `PATCH /v1/pages/{id}` body `{"archived": true}` instead. (DELETE works on /v1/blocks/{id} — block vs page differ.)
- **Creating a page = POST /v1/pages.** PATCH on /v1/pages returns `invalid_request_url`. POST accepts `children` blocks inline (up to 100) — create with children in one call instead of create-then-append.

## Auth flapping
- **A valid token can intermittently return 401 `unauthorized: Authorization header must use the format "Bearer <token>"`** — the token is fine; it is a transient flap. Retry with backoff (3-6 tries, ~8s apart) before concluding credentials are broken. Verify a credential quickly with GET /v1/users/me (HTTP 200 = token OK).

## Silent drops — always GET-verify after a write
- **PATCHing a property name that does not exist on the target DB is silently dropped** — the response can still look successful. After every property PATCH/POST, GET the page back and confirm the value landed; a weak success check ("response has a properties key") lies.
- Property names are case- and spacing-sensitive. Verified map (get the DB schema fresh before any write):
  - **Content Drafts DB** (`3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520`): `Name` (title), `Status`, `Filename`, `Date` (date), `Excerpt`, `Alt Text (EN)` (rich_text, with spaces), `Content ID` (rich_text, with space), `Cover` (files), `Review Note`, `Benz Verdict`, `Law Alignment` (multi_select).
  - **Adduckivity Content DB** (`303df8d8-8d8c-8013-baa1-c2fd25e7c9a5`): `Headline` (title), `Excerpt`, `FileName` (capital N), `Publish Date` (date), `ContentID` (no space; value convention = UPPERCASE `YYYYMMDD-CNT-<SLUG>`), `Hashtag`, `Slug`, `Site Category` (select; options e.g. 🛠️ Productivity Hacks, 🩺 System Awareness), `AltText`, `Image Title`, `Image Caption`, `Image Description`, `Law / Category` (multi_select; options carry colons: ⚙️ Law 1: System > Emotion), `Platform` (WP/FB/IG/TH), `Status` (⬜ Idea / 🟨 Drafting / 🟧 Visualizing / 🟦 Ready / ✅ Published), `Type` (🔴 Core / 🟢 Casual), `Draft Link` (url → back to the Content Drafts page).
- Select values that do not exist are auto-created by multi_select but select drops/needs the exact option — fetch the DB schema (GET /v1/databases/{id}) and reuse the exact option strings.

## Copy/idempotency pattern (Adduckivity copy)
- **Before creating an Adduckivity row, query for an existing row with the same `FileName`** — a manual copy plus the cron copy pass on the same source page produced two rows for one article (duplicate-archived). Gate order on a 📥 page: (1) must have a cover (property `Cover` files or an image block in body) or skip; (2) skip if a row with the same FileName exists; (3) only then create.
- Body copy rules: skip the source's first paragraph (title duplicate), skip the top `.` divider paragraph only (later `.` dividers are layout, keep them), skip image blocks (the cover travels via the cover file), and keep everything else verbatim including the trailing Law/สรุป/Sources/Hashtags tail.
- Notion create-page responses do NOT echo the children — verify a copy by GETting the children separately and counting blocks + checking for Sources/Hashtags presence.
