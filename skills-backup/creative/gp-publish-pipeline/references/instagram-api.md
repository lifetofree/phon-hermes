# Instagram Graph API — working recipes & proven killers (all verified live 2026-12)

## Permission model (new Meta console — permissions live in USE CASES, not products)
- The Graph API Explorer only offers permissions the app's configured use cases grant. `instagram_basic` never appears in the picker until it is added inside the app's **"Manage messaging & content on Instagram" use case → Permissions → Add permissions**.
- **A token only ever holds permissions it was generated WITH** — adding a permission later never upgrades an existing token; always Generate a fresh token after touching the use case, then exchange short→long-lived (`GET /oauth/access_token?grant_type=fb_exchange_token&client_id&client_secret&fb_exchange_token=<short>`; app id + secret live in the auth state file).
- **Missing `instagram_basic` produces a false "dead id" picture:** the Page's `instagram_business_account` field reads None/EMPTY and posts to the IG id return `(#10) Application does not have permission` or `Unsupported get request — does not exist`. Diagnose permissions BEFORE concluding an id is unusable. (`178414…` ids are the canonical stable IG user ids; the only genuinely unusable id is Business Suite's separate asset-page id namespace.)
- Permission debug: `GET /me/permissions` with the user token lists granted scopes — compare against what the flow needs before posting again.

## Linking & id capture
- Page↔IG must be linked at the Page-asset level (Business Suite desktop → the PAGE → Connected assets → Instagram), then `GET /{pid}?fields=instagram_business_account` returns the real id; capture it into the auth state. Propagation can lag minutes — poll, don't conclude.

## Publishing flows (all need instagram_content_publish + instagram_basic on the token)
- **Reel:** host the MP4 publicly (WP media upload) → container `POST /{ig_id}/media {media_type: REELS, video_url, caption}` → poll `{cid}?fields=status_code` to FINISHED → `POST /{ig_id}/media_publish {creation_id}`. **The publish endpoint is `/media_publish` — posting `creation_id` to `/media` instead creates a NEW container and errors `(#100) image_url is required` (classic misroute).**
- **NEVER pass `share_to_feed=true` on a REELS container — IG silently deletes the published reel every time (verified 2/2: publish returns an id, the object ceases to exist within minutes).** A reel without the flag is a TRUE reel (Reels tab + reel algorithm) and survives. Feed/grid coverage comes from a separate IG IMAGE feed post, not from share_to_feed.
- **Image feed post:** container `{image_url, caption}` → media_publish — works, shows on the profile grid. `image_url` must be publicly fetchable: upload bytes to WP media (Basic auth with the app password) first; Notion-signed S3 urls expire in ~1h — re-host on WP for anything that may retry.
- **Story:** container `{image_url, media_type: STORIES}` — the image MUST be exactly 1080x1920 (9:16) and NO caption field (Meta rejects captions on stories). Build the 9:16 frame from the cover with the same blur-fill filter as the reel (`-filter_complex '[bg][fg]overlay…[v]' -map '[v]'`).
- **Deletion is impossible via the API** (`(#10) Insufficient permissions` even on your own minutes-old post) — wrong posts are removed by the owner in the app; post deliberately and verify before moving on.
- **Burst moderation:** several publishes within ~10 minutes on an account that historically posts rarely → reels vanished while image posts survived; verify each publish (`GET /{media_id}` right after + again later) and space posts when history is thin.
- Verify with `GET /{ig_id}/media?fields=id,media_type,media_product_type&limit=N` — `media_product_type` REELS vs FEED tells you which surface the object landed on.

## Image sourcing rule (owner ruling)
- IG post + story images come from the **GP page's own image blocks (`img_urls[0]`)** — the same image the FB feed post uses. The CD cover PNG (covers outbox) is a fallback only when the GP page has no image block. Using the CD cover produced "wrong image" complaints even when it was the technically-canonical cover.
- Download the GP url (Notion-signed, needs a User-Agent header) at post time and re-host on WP.

## ffmpeg: labeled filter chains
- Any chain with labels (`[bg][fg]…[v]`) needs **`-filter_complex` + `-map '[v]'`** — passing it to `-vf` fails with exit 234 (simple filtergraph cannot take labeled streams).

## Reel music pool (owner taste — enforced)
- Owner rejects dark/ambient "creepy" tracks outright. Pool = calm tracks WITH a light rhythm. Vet candidates by decoding 30s → spectral centroid (brightness Hz) + onset count (rhythm): dark (<~500Hz) + low onsets = reject. Keep 4-5 vetted tracks + manifest mapping file→title for the CC-BY attribution line.
