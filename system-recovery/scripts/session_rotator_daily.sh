#!/bin/bash
# daily fallback rotation — 03:00 ทุกวัน (เก็บ session ทุก agent ที่ idle)
exec python3 /home/lifetofree/.hermes/scripts/session_rotator.py daily
