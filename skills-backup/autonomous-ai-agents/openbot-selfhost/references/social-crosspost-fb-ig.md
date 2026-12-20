# FB + IG native cross-post (spec, owner-approved Dec 2026)

Trigger: pipeline-bridge stops mirroring CD ✅ at GP 🟦 Ready; the OWNER's manual flip GP → ✅ Published is the go-signal. Bridge fires an n8n cross-post webhook; n8n posts to FB + IG and writes post links back into the GP row (Facebook URL / Note).

## Channel truth table

| Constraint | Fact |
|---|---|
| FB posting | Graph API posts to PAGES only, never personal profiles. **Dev mode is ENOUGH for own-page posting: `published=true` with a proper Page token posts fine and the post is PUBLIC — verified from an incognito, not-logged-in browser showing the 🌐 public badge. No business verification, no Live, no app review needed for a solo planner posting to his own Page.** Earlier "published 403s publish_actions deprecated" reads came from wrong token CONTEXT (user/system tokens used where a minted Page token was required), not from dev mode. Business verification pass/fail is irrelevant to this lane — do not retry it for posting purposes. |
| FB links | FB caps shared links per month per domain — owner already hit it: **never put the WP article link in FB post content**. |
| FB image | PNG upload supported directly (no re-encode = sharpest). |
| IG posting | Content Publishing API requires a Business/Creator IG account linked to the FB Page; uses the SAME Page access token + IG user id. |
| IG image | JPEG ONLY (same as JetPack's auto-share path — JetPack converts too). |
| IG links | Links in captions are not clickable — omit; WP link would never render anyway. |
| og:image | Facebook does not digest webp previews — see the SKILL.md stale-preview lesson; upload WP covers as jpg. |

## Template Facebook (owner-confirmed v2 — source = GP ROW ONLY, never Content Drafts)

```
{Headline จาก GP}
.
{GP body blocks ก่อน divider ============ — hook/เนื้อหา/จุดคั่น/heading/hashtag ท้าย ตามที่ owner เรียบเรียงไว้ ห้ามแตะง้องับ}
```

- Floating dot = own line (FB surface; the Benz no-floating-dot rule is article-only).
- No WP link anywhere in the post.
- Everything (Headline, body, hashtags-at-tail, image) comes from the GP row — Content Drafts is the ARTICLE table and is never read for social posts.
- Image = owner's edited picture placed under the `===========` divider INSIDE the GP body (NOT the cover).
- No divider / no image = flow WAITS (hard gate).

## Template Instagram (default — owner may revise)

Same shape as FB (title + floating dot + content). No link. Image same source.

## Image routing (owner places ONE png master under the `===========` zone)

| Channel | Format sent | Who converts |
|---|---|---|
| WordPress | webp | copy flow (at article upload; JetPack serves webp to browsers regardless) |
| Facebook | png as-is | nobody — no re-encode keeps it sharpest |
| Instagram | JPEG | bridge (Pillow 13 webp/png→jpg verified on host) — plays JetPack's old role |

## Metadata mapping (one data set → per-channel fields)

| Data | WP | FB | IG |
|---|---|---|---|
| Edited image (=11 zone) | ✅ webp | ✅ png direct | ✅ JPEG converted |
| Title | ✅ heading | first line of post text | first line of caption |
| Content | ✅ body | after the floating dot | after the floating dot |
| Hashtags | ✅ in body | come inside content (no append) | same |
| Alt text | ✅ | FB API alt_text field | IG API alt text field |

## Gates

- Edited-image block empty under `===========` = flow WAITS silently (no post, no error) — the edited image is a hard precondition.
- Bridge keeps one-fire-per-transition state; absence of a row (archived) is never a transition.
- First live post = owner reviews before enabling full auto.

## Owner one-time setup (Meta side)

1. developers.facebook.com → Create App (Business use case; dev mode is enough for admins — enough FOREVER for own-page posting, see the channel truth table).
2. Business Settings → Business assets: brand FB Page + IG account in the portfolio; system user `gap-poster` holds Page + IG + the App itself (Full access); the OWNER's personal account = Administrator in App Roles (both admins is the expected shape).
3. Link IG↔Page: Business Settings → Instagram profiles → (account) → **Connect assets** → pick the Page; the IG account must ALSO be professional (Business/Creator) — personal accounts link in the Suite but the API ignores them.

## Token acquisition (verified live — the 9-token recipe + the never-expiring ladder)

- **`business_management` is the scope that unblocks everything**: Explorer permissions = `business_management` + `pages_show_list` + `pages_read_engagement` + `pages_manage_posts` + `instagram_content_publish`. Without business_management `/me/accounts` returns EMPTY and the OAuth dialog never shows a Page picker — this one missing scope was the entire 9-token loop.
- In the OAuth popup click **Edit settings** and tick the brand Page — plain "Continue" reuses the PREVIOUS pageless grant.
- After a grant that includes the Page: `GET /me/accounts?fields=id,name,access_token` returns the **Page access token** → POST photos with THAT. Posting with the user token itself 403s `publish_actions deprecated` (= using a user token where a page token is required).
- **The never-expiring ladder (the production credential):** Graph API Explorer → user token with `pages_manage_posts` + `pages_show_list` → Access Token Debugger → **Extend Access Token** (becomes a 60-day user token) → `GET /me/accounts` with it → the returned Page `access_token` **never expires** (only dies if the FB password changes). Owner does 3 UI clicks and hands Hermes the 60-day user token; Hermes exchanges, stores, and uses the Page token as the primary posting credential.
- `GET /debug_token?input_token=T&access_token=APP_ID|APP_SECRET` = definitive check (token_type/scopes/expiry) — never judge a token from the UI display; the Explorer box keeps showing the stale token after Generate.
- Tokens issued by the dialog flow expire ~60 days (debug_token shows the exact date). Renewal = the never-expiring ladder above (preferred) or `fb_exchange_token` grant (Meta intermittently 500s `is_transient` — retry ×4 with backoff before blaming inputs).
- IG publish = POST `/{ig-user-id}/media` {image_url (public), caption} → wait ~10-15s → POST `/{ig-user-id}/media_publish` {creation_id}, same Page token. IG id comes from `/me/accounts?fields=instagram_business_account` once linked + professional (propagation after linking/professional-switch can take minutes–hours — probe a few times).
- Credentials/tokens/page+IG ids live in `~/.hermes/cache/crosspost-state.json` (chmod 600). First FB test post verified live: photo + alt + `Headline\n.\n{content}` caption; the never-expiring token + a published photo post verified live the same day.

## Implementation state (live — bridge-direct, n8n dropped)

Cross-post runs DIRECTLY in `pipeline_bridge.py` + `~/.hermes/scripts/crosspost.py` (n8n dropped — the bridge already polls every minute, so n8n duplicated a trigger layer). **`FB_ENABLED=True` since the dev-mode-publicity proof — the bridge posts FB live with the never-expiring Page token (`page_token_never` = primary posting credential).** `IG_ENABLED=False`: the owner REMOVED IG from JetPack Social by decree (one channel = one owner — JetPack and a Meta-API IG leg running together would double-post, and JetPack's caption is title-only while the Meta path carries the full GP body); IG returns via the Meta API leg once `instagram_business_account` propagation completes, then flip IG_ENABLED=True. Trigger is **edited-time based, not transition-based**: any GP row at ✅ whose `last_edited_time` changed (and not yet attempted at that edited value) is re-read — the owner can flip ✅ first and add the image later; the flow posts the moment divider+image exist. WP leg (slug → `wp-json/wp/v2/posts?slug=` → Site URL; wp-json reads work publicly with a browser UA) runs BEFORE the divider gate — it needs neither divider nor image. Seed run records statuses only; rows older than 72h are never fired retroactively. IG failures retry up to 12 sweeps automatically (propagation tolerance).

## Token pitfalls (each cost hours — all generalizable)

- **Testing whether a FB post is publicly visible needs the right URL FORMAT per post type:** photo posts = `facebook.com/photo.php?fbid=<PHOTO_ID>` (the photo object id from `/page/photos?type=uploaded` or the upload response's `id`); `permalink.php?story_fbid=` is the TEXT-post format and reports "This content isn't available" for photo posts even when they are public. "Isn't available" ALSO means deleted — confirm `/page/photos?type=uploaded` still lists the photo before reading the message as dev-mode hiding.
- **"Cannot parse access token" = whitespace, not expiry.** Tokens copied from web UIs carry trailing newlines/spaces; GET tolerates them in the query string while POST multipart fields trip "Cannot parse" — `.strip()` every token read from state/UI before use, and re-test after stripping before concluding a token is dead.
- **Generating a new token can invalidate previously minted ones mid-day.** A page token that posted successfully in the morning 403/400s hours later after further token generations (Meta revokes older grants on re-auth) — when a stored token suddenly fails, mint a fresh one via the same recipe instead of debugging the upload code. (The never-expiring Page token from the ladder sidesteps this churn.)
- **User tokens can never post to a Page**: `publish_actions` is deprecated and the API 403s it for user tokens even with `pages_manage_posts` granted — posting requires the PAGE token (minted via `/me/accounts` after a grant that includes the Page).
- **Unpublished FB photos require the page token too**: `published=false` with a user token 403s "must be posted to a page as the page itself".
- IG publish recipe (verified chain): FB-upload JPEG as `published=false` → `GET /{photo-id}?fields=images` → FB CDN `images[].source` (public JPEG) → use as IG container `image_url`. IG API refuses local/webp sources; the FB CDN round-trip is the public-hosting trick.
- IG publish = POST `/{ig-user-id}/media` {image_url (public), caption} → wait ~10-15s → POST `/{ig-user-id}/media_publish` {creation_id}, same Page token. IG id comes from `/me/accounts?fields=instagram_business_account` once linked + professional (propagation after linking/professional-switch can take minutes–hours — probe a few times).
- Credentials/tokens/page+IG ids live in `~/.hermes/cache/crosspost-state.json` (chmod 600). First FB test post verified live: photo + alt + `Headline\n.\n{content}` caption.

## Hermes build steps (parallel-safe, token-independent)

1. Bridge: stop mirroring ✅ (stop at 🟦) + detect owner ✅ flips → fire n8n webhook + image conversion routing.
2. n8n workflow: webhook → read GP row (Notion node) → assemble per-channel template → FB photo node → IG media node → write links back to GP.
3. Bulk OG re-scrape of the whole back catalog once the crawler allowlist lands (`/?id=<url>&scrape=true`).

## Token lifetime matrix (verified live)

| Token | Lifetime | Notes |
|---|---|---|
| Explorer Page token | HOURS (died at its session expiry the same day) | never a production credential |
| User token (OAuth dialog) | ~60 days | invalidated whenever newer grants are minted; `/me/accounts` stays EMPTY unless the grant ticked the Page asset |
| **Never-expiring Page token (THE production token)** | no expiry until the FB password changes | mint via the ladder above (user token → Extend → `/me/accounts`); owner does the UI clicks, Hermes exchanges + stores |
| System User token (`gap-poster`) | effectively non-expiring | backup lane; verify identity via `/me` returning the system user, not the owner's profile |

Dev mode publishes own-page posts publicly (see the channel truth table) — the old "unpublished passes + published 403s = dev mode" diagnostic described the token-context problem, not a mode limit.

## WP leg rules (bridge-direct — crosspost.py)

- The WP leg creates a post ONLY when the slug lookup misses AND the row passes the age gate (`allow_create`); publish-immediate keeps the WP date = the flip day with no patching. Duplicate GP rows for one content = merge meta into the row bearing divider+image, archive the other (owner confirms archival before the archive PATCH).
- **GATE SPLIT: the 7-day age gate guards CREATE only, never link-backs.** Writing Site URL / Publish Date / Facebook URL back for an EXISTING post is safe at any row age; gating the whole WP leg by age leaves old rows permanently un-linked while the bridge reads them as done. Pass `allow_create = edited >= 7 days` into run_crosspost; an old row whose slug has no post = skip with a log line, never back-create.
- **Bulk-seed (queue-clearing) may only mark rows it VERIFIED.** Blanket-marking every ✅ row `site_url_seen` without checking the link actually exists strands those rows forever: the bridge reads them as done, never writes the link, never advances — the owner catches it as "why isn't it writing links back". Mark `site_url_seen` only after confirming the Site URL property is actually filled.
- **Only the OWNER's flips are processed, not the archived backlog.** Rows carrying the bulk-seed marker are never touched; re-running one row = pop that row's record keys manually (site_url_seen, attempted, fb, fb_post_id, ig, ig_attempts, wp_date_patched, bulk_seeded_at) — never a blanket reprocess.
- The write-back triple on every successful WP leg: `Site URL` (url), `Publish Date` (`{"date":{"start": <ISO datetime>}}` — the flip day; the GP DB has this date column), `Facebook URL` (`https://www.facebook.com/<page>_<post_id>` once the FB leg succeeds).
- Featured upload is IDEMPOTENT: GET the post's `featured_media` first; non-zero = skip — never ship a second cover.
- **Seed the PERSISTED crosspost record into the transient state before calling `run_crosspost`** — the function reads its per-row flags (`wp_date_patched`, `fb`) from the state dict handed to it; seeding a fresh empty record there makes every flag die with the run, and the one-per-row guards re-fire on every sweep. This exact gap re-bumped old posts' publish dates minute-by-minute until the owner saw a months-old article dated today.
- **Brand-safety gate (owner correction — any feature that mutates PUBLIC content):** prove persistence + idempotence on ONE test row across at least one full poll cycle BEFORE letting the minute-cadence poller act on the whole catalog. A date published wrongly is visible to every reader and reads as brand damage; check the back catalog (`orderby=modified`) after enabling anything, not just the test row.
- Publish-date patch (owner requirement: date = actual firing day) fires ONCE per row via a `wp_date_patched` marker in cp state — unguarded, every sweep bumps the date. NEVER put `date` inside the Notion properties patch: an unknown property 400s the whole PATCH and reads as a Site URL failure. WP date + Notion marker go through separate calls. Keep the patch behind `WP_DATE_ENABLED` until the persistence test passes.
- Locate WP posts with the `slug=` parameter — `search=` matches BODY TEXT and returns unrelated posts that merely mention the word (a search for a brand name returned a different article that cited it); read `featured_media`/`date` from the slug query only.
- Cover format per channel (owner ships webp masters): WP featured = webp (`_to_webp` q90); FB = png (`_to_png` passes png through); IG = JPEG (`_to_jpeg`). Image meta for WP = title from Headline, alt from AltText.

## IG via JetPack Social (RETIRED by owner decree — kept for reference)

RETIRED: the owner disconnected IG from JetPack — one channel = one owner. JetPack auto-share would double-post once the Meta-API IG leg went live, and its caption is title-only (no GP body). Do not reconnect it; the IG lane = the Meta API leg below, gated by `instagram_business_account` propagation.

- WP posts published over REST are seen by JetPack Social; auto-share fires the featured image to IG on publish. Needs NO Meta app on our side, NO app review, NO tokens in our state (JetPack connects through Automattic's pre-approved Meta app; owner = one connect in wp-admin → Jetpack → Social). Free tier = unlimited shares (the 30/month cap was removed).
- JetPack FB sharing = link PREVIEW only, never the full post — FB stays on the native Graph API path.
- og:image webp still previews badly on FB shares (JetPack serves the original format) — the crawler allowlist + jpg cover fix from SKILL.md still applies.

## Notion native webhook receiver (live)

- Receiver: `~/.hermes/scripts/notion_hook.py` (HTTP :8890, log `notion-hook.log`). Security: HMAC-SHA256 of the raw body vs `X-Notion-Signature` against the verification token stored in `notion-hook-token` — LEARN mode (accept + log sig status) until the token lands from the owner, then ENFORCE (bad sig = 401). **Notion prefixes its signature with `sha256=` — strip it (`sig.lower().removeprefix("sha256=")`) before comparing; a log where sig_hdr equals my_calc byte-for-byte yet returns 401 means the prefix wasn't stripped, not a wrong token.** Answers Notion's `verification_token` handshake during subscription.
- Public exposure: `tailscale funnel --bg --set-path=/notion http://127.0.0.1:8890` — expose as a PATH on 443; a second funnel PORT fails `listener already exists for port 443` when any serve/funnel route already holds it.
- On a GP ✅ event the receiver shells the proven `pipeline_bridge.py` (idempotent, 1-fire cap, skip-old) instead of reimplementing the WP leg — fan-out reuses audited code.
- Owner setup: developers.notion.com → the integration → Webhooks → Add → paste the funnel URL → tick `page.properties_updated` (plus `page.content_updated` optionally) → save → paste the verification token back for ENFORCE mode.
- **Event-version gotcha:** on API version 2026-12-01 `database.content_updated` is NOT supported (`Event types database.content_updated are not supported in API version …`) — keep the newest API version and subscribe page-level events; page events cover every shared database, and the receiver tells which DB a change came from via the payload's parent, so no database-level event is needed. The verification POST itself is UNSIGNED (sig=MISS) — LEARN mode must stay on until after the owner activates the subscription, or the handshake 401s.
