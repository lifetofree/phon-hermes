# -*- coding: utf-8 -*-
# ถอดเสียง OPB ทั้งชุด (template พิสูจน์แล้ว 23 ธ.ค. 2026): scp → ffmpeg → whisper medium/CPU → transcripts
# ใช้: แก้ CLIPS ตามชุดนั้น แล้วรันเป็น background job (heartbeat 900s) แจ้ง owner เมื่อจบ
#
# ทำไมไม่ใช่ large-v3 บน GPU: การ์ด 5060 Ti = Blackwell (sm_120) ซึ่ง ctranslate2 ใน venv
# ไม่รองรับ — WhisperModel(device='cuda') fallback ไป CPU เงียบ ๆ แล้วช้าจน timeout 2 ชม.
# → ประกาศ device='cpu' + medium/int8 ตรง ๆ (~40-60 นาที/คลิป 101 นาที)
# vad_filter=False เสมอ: VAD วิ่งบน CPU สแกนทั้งคลิปก่อนถอด (30+ นาทีแรกไม่มีอะไรปรากฏ —
# อ่านว่า 'แฮ้ง' ทั้งที่ยังสแกน) — ปิดแล้ว whisper ถอดตรงเข้า ส่วนเงียบออกมาเป็นเสียงครึ่งจอ ไม่เป็นไร
# เขียน transcript แบบ line-buffered (buffering=1): ไม่งั้นไฟล์ดูเหมือน 0 byte ทั้งคลิป
# (python buffer flush ที่ ~8KB — อ่านว่า 'ไม่ทำงาน' ทั้งที่ถอดอยู่)
import subprocess, os, time

MAC = "lifetofree@100.107.249.87"
REMOTE_DIR = "~/Documents/Projects/focusroom-opb-notes/videos"
WORK = "/home/lifetofree/.hermes/cache/opb-course"
OUT = "/home/lifetofree/hermes-agent/opb/transcripts"
WHISPER = "/home/lifetofree/.hermes/venvs/whisper/bin/python"
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

CLIPS = ["live-0Xa-<ชื่อคลิป>.mp4", "live-0Xb-qa-<ชื่อคลิป>.mp4"]  # แก้ตามชุด

for clip in CLIPS:
    name = clip.replace(".mp4", "")
    local_mp4 = f"{WORK}/{clip}"
    wav = f"{WORK}/{name}.wav"
    txt_out = f"{OUT}/{name}.txt"

    if os.path.exists(txt_out) and os.path.getsize(txt_out) > 0:
        print(f"⏭️ {name} มี transcript แล้ว — ข้าม"); continue

    t0 = time.time()
    print(f"\n=== {name} ===", flush=True)

    if os.path.exists(wav):
        print("1/4+2/4 ⏭️ มี wav ค้าง — ข้าม scp+ffmpeg", flush=True)
    else:
        print("1/4 scp จาก Mac…", flush=True)
        r = subprocess.run(["scp", "-q", f"{MAC}:{REMOTE_DIR}/{clip}", local_mp4],
                           capture_output=True, text=True, timeout=3600)
        if r.returncode != 0:
            print("scp FAIL:", r.stderr[:150]); continue
        print("2/4 ffmpeg → wav 16k mono…", flush=True)
        r = subprocess.run(["ffmpeg", "-y", "-i", local_mp4, "-vn", "-acodec", "pcm_s16le",
                            "-ar", "16000", "-ac", "1", wav],
                           capture_output=True, text=True, timeout=1800)
        if r.returncode != 0:
            print("ffmpeg FAIL:", r.stderr[:150]); continue

    print("3/4 whisper medium (CPU, ปิด VAD, line-buffered)…", flush=True)
    code = f'''
import wave, numpy as np
w = wave.open("{wav}", "rb")
audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
w.close()
from faster_whisper import WhisperModel
model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, language="th", vad_filter=False)
with open("{txt_out}", "w", encoding="utf-8", buffering=1) as f:
    for seg in segments:
        mm, ss = divmod(int(seg.start), 60)
        f.write(f"[{{mm:02d}}:{{ss:02d}}] {{seg.text.strip()}}\\n")
print("done")
'''
    r = subprocess.run([WHISPER, "-c", code], capture_output=True, text=True, timeout=10800)
    if r.returncode != 0 or not os.path.exists(txt_out):
        print("whisper FAIL:", (r.stderr or "")[:300]); continue

    n_lines = sum(1 for _ in open(txt_out, encoding="utf-8"))
    for f_ in (local_mp4, wav):
        if os.path.exists(f_):
            os.remove(f_)
    print(f"4/4 ✓ transcript {n_lines} บรรทัด — {(time.time()-t0)/60:.0f} นาที", flush=True)

print("\n🎉 ครบทุกคลิป — transcripts อยู่ที่ opb/transcripts/")
