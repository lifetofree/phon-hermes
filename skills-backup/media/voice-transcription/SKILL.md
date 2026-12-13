---
name: voice-transcription
version: 1.0.0
author: KhaoKlong (Hermes)
license: internal
metadata:
  hermes:
    tags: [whisper, thai, transcription, telegram]
    related_skills: [local-llm-serving]
description: "Use when a Telegram voice note needs local transcription."
---

# Voice note transcription (Thai) — faster-whisper on PHON-SERVER

## When to Use

A Telegram voice note from พร arrives with `could not be transcribed automatically` (or any .ogg voice attachment that needs text) — transcribe it locally with faster-whisper.

พร sends short Thai voice notes as .ogg Telegram attachments. Gateway auto-transcription fails (`could not be transcribed automatically`) — transcribe locally.

## Procedure

1. Convert: `ffmpeg -y -i <ogg> -ar 16000 -ac 1 /tmp/voice_note.wav`
2. Transcribe with `/usr/bin/python3` (faster-whisper installed there via `pip install --break-system-packages`; the agent's venv python is 3.14 and has NO pip):

```python
import wave, numpy as np
w = wave.open('/tmp/voice_note.wav', 'rb')
audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
segs, info = m.transcribe(audio, language='th', beam_size=5)
for s in segs:
    print(s.text.strip())
```

## Hard rules

- **Feed a numpy array — never let faster-whisper open the path.** `av` on this box's python 3.14 has no compatible wheel (its `av.open()` lacks `metadata_errors`, so `transcribe(path)` raises TypeError); decoding via ffmpeg/wave first sidesteps av entirely.
- **Never use the `small` model for Thai** — short Thai notes come back as garbage (`โอ้ โอ้ โอ้`); `medium` transcribes them correctly ('ขอบคุณครับ'). Don't downgrade for speed.
- The agent venv python has NO pip — install with `/usr/bin/pip install --break-system-packages` and run with `/usr/bin/python3`.
- 2-3 second notes are normal (quick acknowledgements); transcribe before assuming they contain a task.
