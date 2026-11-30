#!/usr/bin/env bash
# dispatch-ig.sh — สั่งงาน Image Gen ผ่านไฟล์คำสั่ง (IG routine อ่านทุก 15,45 นาที)
# ใช้: dispatch-ig.sh <command-file.md>
CMD_DIR="$HOME/rakazo-inbox/ig-commands"
mkdir -p "$CMD_DIR"
[ -z "$1" ] && { echo "ใช้: dispatch-ig.sh <command-file.md>"; exit 1; }
[ -f "$1" ] || { echo "ไม่พบไฟล์ $1"; exit 1; }
mv "$1" "$CMD_DIR/$(basename "$1")"
echo "✓ ส่งคำสั่งแล้ว: $(basename "$1") — IG จะหยิบในรอบ :15/:45 ถัดไป"
