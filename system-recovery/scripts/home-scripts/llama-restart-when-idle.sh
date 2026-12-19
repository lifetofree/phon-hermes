#!/usr/bin/env bash
# One-shot (2026-11-17): wait until all llama-server slots are idle, then add
# --slot-save-path (enables /slots erase action), restart, verify erase works.
export XDG_RUNTIME_DIR=/run/user/$(id -u)
LOG=~/scripts/restart-when-idle.log
echo "=== started $(date) ===" >> "$LOG"
for i in $(seq 1 240); do
  busy=$(curl -s --max-time 5 http://127.0.0.1:8080/slots | python3 -c "import sys,json;print(sum(1 for s in json.load(sys.stdin) if s.get(\"is_processing\")))" 2>/dev/null || echo "?")
  [ "$busy" = "0" ] && break
  sleep 30
done
if [ "$busy" != "0" ]; then echo "still busy after 2h, giving up" >> "$LOG"; exit 1; fi
echo "all idle at $(date) — applying flag + restart" >> "$LOG"
mkdir -p /tmp/llama-slots
grep -q "slot-save-path" ~/.config/systemd/user/llama-server.service || \
  sed -i "s|--jinja|--slot-save-path /tmp/llama-slots --jinja|" ~/.config/systemd/user/llama-server.service
systemctl --user daemon-reload
systemctl --user restart llama-server
for i in $(seq 1 60); do curl -s --max-time 3 http://127.0.0.1:8080/health | grep -q ok && break; sleep 3; done
echo "server back $(date)" >> "$LOG"
echo "erase test: $(curl -s -w " [HTTP %{http_code}]" --max-time 5 -X POST "http://127.0.0.1:8080/slots/0?action=erase")" >> "$LOG"
systemctl --user start llama-clear-slots.service
sleep 2
journalctl --user -u llama-clear-slots.service --no-pager -n 6 | tail -5 >> "$LOG"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader >> "$LOG"
echo "=== done $(date) ===" >> "$LOG"
