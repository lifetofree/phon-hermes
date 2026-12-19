#!/bin/bash
# Weekly sync: Notion "Gap Programmer Content" (publish master) + Books Library (chapters + INSTALLED notes) -> vault + auto-commit
set -u
cd /home/lifetofree/hermes-agent || exit 1

echo "== Gap Programmer Content (publish master) =="
python3 /home/lifetofree/.hermes/scripts/sync_gap_programmer_content.py

echo "== Books Library (catalog + chapter notes) =="
python3 skills/content-pipeline/scripts/sync_books_library.py

# commit เฉพาะเมื่อมีไฟล์เปลี่ยนจริง (ทั้งสอง sync idempotent — รอบเงียบไม่มี diff)
if ! git diff --quiet -- content-study/vault/notion-content/ research/books/ || \
   ! git diff --cached --quiet -- content-study/vault/notion-content/ research/books/; then
  git add content-study/vault/notion-content/ research/books/
  git commit -q -m "weekly sync: notion-content + books chapters/notes

$(git diff --stat HEAD~1 2>/dev/null | tail -1)" || exit 0
  git push -q origin main && echo "PUSHED $(git rev-parse --short HEAD)" || echo "PUSH FAILED"
else
  echo "NO CHANGES — no commit"
fi
