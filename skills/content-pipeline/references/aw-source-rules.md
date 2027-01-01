# AW source-material rules (standing)

Owner-directive rules for AW (the writer bot) on where draft material comes from and who does which job in the content lane. Always-on; the AW-BRIEF.md copy is the bot-facing version, this file is the operator-facing version.

## (1) RT rows are RAW MATERIAL — never wholesale copy (owner directive, 1 Jan 2027)

For EVERY new article: open the source row in the Research Topics DB (link carried in the CD page's Topic property) and read its three columns — Hook / Post ideas / CTA — then use them as INGREDIENTS only:

- **Hook (RT)** = the opening ANGLE — must be rewritten as a one-sentence question of the owner's own voice (the Critic criterion is unchanged).
- **Post ideas (RT)** = the outline/angle direction — mix with the fact-pack, re-order freely; NOT every item must be used, and the RT order does not bind.
- **CTA (RT)** = the closing direction — rephrase into the owner's voice; verbatim copying is a defect.

**Any sentence too close to the RT text = FAIL** — every section must be re-written in the owner's voice before it lands on the CD page.

Reading is allowed; WRITING is not: never touch any property of the Research Topics row (the Dec 22 standing rule — RT Status is the owner's decision column, production status lives on the CD page).

## (2) Image/cover generation = Image Gen bot's job (owner correction)

Content covers and images are the IMAGE GEN BOT's lane — dispatch there (order file + owner ping). Rendering covers directly on ComfyUI is using the wrong person for the job even when the tooling allows it and the output is good; the exception is a project the owner explicitly assigns for direct rendering (e.g. the LoRA dataset QC loop in character-lora-training). Not an authority boundary — a job-assignment rule.

## Where the same rules live

- Bot-facing: `~/hermes-agent/content-study/watchdog-inbox/AW-BRIEF.md` (section Hook / ไอเดีย / CTA) — committed + pushed.
- The RT↔CD link convention and the do-not-touch-RT rule live in the OpenBot content-draft workflow node task + this repo's STATE.md.
