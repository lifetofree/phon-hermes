#!/usr/bin/env bash
# transcribe_fw.sh <audio-or-video> <out.txt> — faster-whisper large-v3 on GPU1 (PCM bypass)
# Usage: transcribe_fw.sh live-01a.mp4 live-01a-transcript.txt
# Bypasses PyAV (faster-whisper decode_audio breaks on the installed av version):
# ffmpeg -> 16 kHz mono s16le PCM -> numpy float32 -> model.transcribe(audio_array)
set -euo pipefail
IN="${1:?usage: transcribe_fw.sh <input> <out.txt>}"
OUT="${2:?usage: transcribe_fw.sh <input> <out.txt>}"
BASE="/home/lifetofree/.hermes/cache/opb-course"
VENV="/home/lifetofree/.hermes/venvs/whisper"
PCM="$BASE/$(basename "${IN%.*}").pcm"

ffmpeg -y -loglevel error -i "$IN" -vn -ac 1 -ar 16000 -f s16le -acodec pcm_s16le "$PCM"

NVLIBS=$(ls -d /home/lifetofree/.hermes/venvs/whisper/lib/python*/site-packages/nvidia/*/lib 2>/dev/null | tr '\n' ':')
LD_LIBRARY_PATH="$NVLIBS${LD_LIBRARY_PATH:-}" "$VENV/bin/python" - "$PCM" "$OUT" <<'PY'
import sys, numpy as np, time
from faster_whisper import WhisperModel
pcm_path, out_path = sys.argv[1], sys.argv[2]
t0 = time.time()
model = WhisperModel("large-v3", device="cuda", device_index=1, compute_type="float16")
print(f"model ready ({time.time()-t0:.0f}s)", flush=True)
raw = np.fromfile(pcm_path, dtype=np.int16)
audio = raw.astype(np.float32) / 32768.0
print(f"audio {len(audio)/16000/60:.1f} min — transcribing...", flush=True)
t0 = time.time()
segments, info = model.transcribe(audio, language="th", vad_filter=True, beam_size=5)
lines = [f"[{int(s.start)//60}:{int(s.start)%60:02d}] {s.text.strip()}" for s in segments]
txt = "\n".join(lines)
open(out_path, "w", encoding="utf-8").write(txt)
print(f"done {len(txt):,} chars in {time.time()-t0:.0f}s (audio {info.duration/60:.0f} min)", flush=True)
PY
rm -f "$PCM"
echo "transcript: $OUT"
