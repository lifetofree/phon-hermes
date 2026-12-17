#!/usr/bin/env bash
# Wait until the NVIDIA driver + CUDA UVM are actually usable.
# Fixes the boot race where llama-server starts before driver init finishes
# and silently falls back to CPU-only ("failed to initialize CUDA: unknown error").
set -u
timeout_s=120
elapsed=0
while [ "$elapsed" -lt "$timeout_s" ]; do
  if nvidia-smi -L >/dev/null 2>&1 && [ -c /dev/nvidia-uvm ]; then
    dev_major=$(ls -l /dev/nvidia-uvm 2>/dev/null | awk '{print $5}' | cut -d, -f1)
    reg_major=$(awk '$2=="nvidia-uvm"{print $1}' /proc/devices)
    if [ -n "$dev_major" ] && [ "$dev_major" = "$reg_major" ]; then
      echo "CUDA ready (nvidia-uvm major $reg_major)"
      exit 0
    fi
  fi
  sleep 2
  elapsed=$((elapsed+2))
done
echo "Timed out waiting for CUDA/UVM readiness after ${timeout_s}s" >&2
exit 1
