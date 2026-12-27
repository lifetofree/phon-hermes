# Whisper local model — gotchas จากถอดจริง (24 ธ.ค. 2026)

## โมเดล local (ใช้อันนี้เสมอ)
- path: `/home/lifetofree/models/faster-whisper-large-v3` (model.bin 3,087,284,237 bytes + config.json + tokenizer.json + vocabulary.json + preprocessor_config.json)
- เรียก: `WhisperModel(path, device="cuda", compute_type="float16", local_files_only=True)` + env `CUDA_VISIBLE_DEVICES=1`
- โหลด ~2s · GPU1 แชร์กับ ComfyUI idle (~304MB) ได้สบาย
- **ห้ามโหลดจาก HF (`WhisperModel("large-v3")`)** — HF cache เครื่องนี้ไม่ครบ (3.5MB จาก 3GB) ทำให้ค้างดาวน์โหลดเป็นชั่วโมงแบบเงียบ ๆ

## gotcha vocab (เจอจริง 24 ธ.ค.)
- repo ของ large-v3 มี **vocabulary.json เท่านั้น ไม่มี vocabulary.txt** — curl ไฟล์ .txt จะได้หน้า 404 "Entry not found" แบบเงียบ ๆ
- ผลคือ error `ValueError: <|startoftranscript|> token was not found in the prompt` — เจอ error นี้ = เช็คไฟล์ vocab ก่อน
- เช็ค: `head -c 80 vocabulary.json` ต้องขึ้นต้น `[` ไม่ใช่ HTML

## เขียน transcript ให้ปลอดภัย
- **open file ก่อน loop + flush ทุก segment** — โดน kill/timeout เมื่อไหร่ ของที่ถอดแล้วอยู่ครบ
- ระวังรอบ relaunch: ไฟล์ txt 0-byte ทิ้งไว้ = สคริปต์ถือว่า "มี transcript แล้ว" แล้วข้ามคลิป (เช็ค `os.path.exists(txt)` ก่อนลบ)
- วิ่ง 2 process พร้อมกันบน GPU1 ได้ (~10GB/16GB) แต่ช้าลง ~2x — คิด ETA แบบ ~2x realtime ต่อคลิปเมื่อวิ่งคู่

## ความเร็วที่วัดจริง
- 30 วิแรก = warmup ช้า (62s) แล้วค่อยเร็วขึ้น · วิ่งคู่ ~2-3 segs/min/wallclock
- ดาวน์โหลดจาก HF 1.4 MB/s (3GB ≈ 36 นาที) · scp จาก Mac ~2MB/s (ติด Wi-Fi ของ Mac)

## ไฟล์ที่เกี่ยว
- `/home/lifetofree/.hermes/cache/transcribe_live02.py` (pipeline 02a+02b)
- `/home/lifetofree/.hermes/cache/transcribe_02a.py` (runner เดี่ยว)
- transcripts: `/home/lifetofree/hermes-agent/opb/transcripts/` · wav/mp4: `/home/lifetofree/.hermes/cache/opb-course/`