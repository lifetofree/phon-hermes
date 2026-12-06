# Rendering diagram PNG with Thai + emoji on this host

Use when: the architecture-diagram deliverable must be a PNG/JPEG image (Telegram photo, repo asset) containing Thai or emoji text. For HTML-only deliverables, follow the main SKILL.md workflow.

When the deliverable is a sendable IMAGE (Telegram photo, repo asset) — not an HTML file — render with a Pillow script, not headless Chrome. Chrome headless hung past 300s twice on this host even with `--no-sandbox --user-data-dir` flags; the Pillow path rendered the same diagram in seconds.

## Fonts (what works)
- Text font: **Loma** — `/usr/share/fonts/opentype/tlwg/Loma.otf` + `Loma-Bold.otf` (contains Thai + Latin in one font).
- **Do NOT use Noto Sans Thai** (`noto/NotoSansThai-*.ttf`) for anything containing Latin or emoji — this build is Thai-script-only, so every Latin word and emoji renders as tofu boxes. `fc-list :lang=th` lists it and it passes a Thai-only check, which hides the problem.
- libraqm is installed (`PIL.features.check('raqm')` → True) so Thai shaping/tones are correct via normal `ImageDraw.text`.

## Emoji (NotoColorEmoji)
Pillow cannot mix fonts in one `text()` call, and NotoColorEmoji renders at a fixed 136px bitmap strike — draw emoji as separate segments and paste resized:

```python
def draw_mixed(img, d, x, y, text, font, fill):
    # 1) split text into runs of emoji vs non-emoji
    #    emoji test: ord>=0x1F000, 0x2600-0x27BF, 0x2B00-0x2BFF, or 0x25D4/0x2696/...
    #    skip FE0F variation selectors and ZWJ
    # 2) non-emoji run: d.text((cx,y), run, font=font, fill=fill); cx += d.textlength(run, font=font)
    # 3) emoji run: render on temp RGBA at size 136 with ImageFont.truetype(EMOJI_PATH, 136),
    #    embedded_color=True; crop getbbox(); resize to ~1.05*font.size height; img.paste(mask=alpha)
```

## Layout recipe (validated on a 1800x1150 pipeline diagram)
- Canvas `#020617` + 40px grid lines in `(20,30,50)`.
- Boxes: opaque fill `(15,23,42)` rounded_rectangle first, then outline stroke — same double-rect technique as the SVG skill, prevents arrows showing through.
- Arrows: `d.line` + filled triangle polygon at the end (compute angle with atan2). Dotted arrows: place 2px dots every 16px along the line then arrowhead.
- Emoji in titles shift text width — always position with a shared `draw_mixed` that advances the cursor, never precomputed centered x.
- Vision-check the output at full res AND a cropped region: downscaled review makes 14px Thai text look like tofu when it is actually fine, and hides real tofu at the same time.

Working reference script: `~/.hermes/cache/scratch/draw-flow2.py` (flow-v2 pipeline diagram, 5 ธ.ค. 2026) — copy and adapt before writing from scratch.
