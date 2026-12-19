#!/bin/bash
# skills-backup — snapshot ~/.hermes/skills → repo skills-backup/ + commit+push (weekly)
set -o pipefail
REPO=/home/lifetofree/hermes-agent
rsync -a --prune-empty-dirs --delete /home/lifetofree/.hermes/skills/ "$REPO/skills-backup/"
# ลบ symlink 3 ตัว content-pipeline (canonical อยู่ใน repo แล้ว ไม่ต้องซ้ำ)
for l in creative/content-critique-cycle creative/content-research creative/content-pipeline; do
  [ -L "$REPO/skills-backup/$l" ] && rm "$REPO/skills-backup/$l"
done
cd "$REPO" || exit 1
git add skills-backup/ 2>/dev/null
if git diff --cached --quiet; then
  echo "$(date '+%F %T') skills-backup: no changes"
else
  git commit -q -m "backup: weekly skills snapshot $(date '+%F')"
  git pull --rebase -q origin main 2>/dev/null
  git push -q origin main && echo "$(date '+%F %T') skills-backup: pushed"
fi
