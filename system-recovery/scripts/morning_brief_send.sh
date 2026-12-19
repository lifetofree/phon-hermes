#!/bin/bash
# morning-brief cron wrapper — เรียกสคริปต์ตัวจริงจาก repo (canonical git-backed)
# job cron: script = ไฟล์นี้ (ห้ามใส่ args ในช่อง script ของ cronjob — ทำให้ path lookup พัง)
exec python3 /home/lifetofree/hermes-agent/scripts/morning-brief.py --send
