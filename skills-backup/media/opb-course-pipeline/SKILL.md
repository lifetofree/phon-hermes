---
name: opb-course-pipeline
description: Use when turning OPB course videos into lessons/playbook.
---

# OPB Course Pipeline (Gap Programmer)

## Source & env
- Videos: `lifetofree@100.107.249.87:~/Documents/Projects/focusroom-opb-notes/videos/` (125 คลิป; โฟลเดอร์ split-and-convert = ไฟล์เพี้ยน ห้ามใช้ — owner ยืนยัน)
- Work dir: `~/.hermes/cache/opb-course/` · whisper venv: `~/.hermes/venvs/whisper` — **ตั้งค่าที่พิสูจน์แล้วมี 2 แบบ: (1) ตัวหลัก large-v3/GPU1 — `WhisperModel("/home/lifetofree/models/faster-whisper-large-v3", device="cuda", compute_type="float16", local_files_only=True)` + `vad_filter=False` (ctranslate2 build รองรับ sm_120 แล้ว, โหลดไว+ถอดไทยถูก, ~15-25 นาที/คลิป) (2) fallback `WhisperModel("medium", device="cpu", compute_type="int8")` (~2.5-3 ชม./คลิป) — เหตุผลทั้งหมดใน Gotchas ด้านล่าง** · **numpy อยู่ใน venv นี้เท่านั้น: งาน numpy (dedupe/FFT) ใช้ `~/.hermes/venvs/whisper/bin/python` ตรง ๆ ไม่ใช่ system python3**
- Chain: scp mp4 → ffmpeg pcm_s16le 16k mono → transcribe → transcript `[mm:ss] text` ต่อบรรทัด
- **GPU ต้อง set env เอง**: รัน whisper ทุกครั้งด้วย `CUDA_VISIBLE_DEVICES=1` — ไม่ set = โหลดไป GPU 0 ที่ llama-server กิน ~15/16GB อยู่แล้ว = CUDA OOM ทันที (llama ห้าม restart ตามกติกา)
- **device='cuda' ไม่ได้แปลว่าใช้ GPU จริง**: การ์ด 5060 Ti เป็น Blackwell (sm_120) ซึ่ง ctranslate2 ใน venv ไม่รองรับ — WhisperModel fallback ไป CPU **เงียบ ๆ** (โหลด 'สำเร็จ' ใน 2s แต่ 101 นาทีเสียง = timeout 2 ชม.) · ยืนยันใช้ GPU จริงด้วย `nvidia-smi --query-gpu=utilization.gpu` **ระหว่างถอด** — 0% = วิ่ง CPU ล้วน · ทางเลือกพิสูจน์แล้ว: `WhisperModel("medium", device="cpu", compute_type="int8")` ~40-60 นาที/คลิป (คุณภาพพอสำหรับ transcript ที่จะสกัดแก่นต่อ)
- **PyAV พังไม่ใช่งานตาย**: `transcribe(path)` ตายใน decode_audio ด้วย `open() got an unexpected keyword argument 'metadata_errors'` = av ใน venv ใหม่เกินกว่า faster-whisper จะรองรับ (python 3.14 pin av<14 ไม่ได้ — ไม่มี wheel เก่า สร้างจาก source ก็ fail) → bypass decode_audio เลย: อ่าน wav ด้วย stdlib `wave` + numpy (int16 → float32/32768) แล้วส่ง array ตรงเข้า `model.transcribe(audio, language="th", vad_filter=True)` — ผลเหมือนกัน ทดสอบแล้ว · template ที่พิสูจน์แล้วทั้ง flow อยู่ที่ `scripts/transcribe_set.py`
- **Resume ตามไฟล์ค้าง**: ก่อน scp คลิปไหนใหม่ เช็ค wav/transcript ค้างใน work dir ก่อนเสมอ — คลิป ~2GB ผ่าน Tailscale ≈ 10 นาที/โหลดซ้ำ; ถอดทั้งชุด = background job + heartbeat + แจ้ง owner เมื่อครบทุกคลิป

## บทเรียน (owner ตรวจไฟล์ที่วิเคราะห์แล้ว ไม่ใช่ transcript ดิบ)
- ไฟล์: `~/hermes-agent/opb/lessons/live-0Xx.md` โครงตาม live-01a/01b: หัว+ความยาว+สถานะ "รอพรตรวจ" → แก่นหลักของตอน → Quotes สำคัญ พร้อม timestamp จาก transcript จริง → แปลงใช้กับ Gap Programmer (ตาราง)
- ตัดออกเสมอ แบบ**ตัดเงียบ ห้ามใส่ section "ตัดออกตามกติกา" ในไฟล์สุดท้าย** (owner 21 ธ.ค.): สถิติ/ตัวเลขเครดิตคอร์ส, demo ทีละปุ่ม, มุกในห้อง, บริหารคลาส, **homework/การบ้านทุกชนิด (ใช้กับทุก live)**, framework "4 บ้าน"
- สะกดชื่อ: "**เบ๊น**" (regex เบน(?!ส) — คงคำ "เบนส์" ไว้) · "**Dan Koe**" (ไม่ใช่ Danco)
- PLAYBOOK: `~/hermes-agent/opb/PLAYBOOK.md` — เพิ่ม framework ใหม่ (อย่าซ้ำเดิม) + อัปเดตบรรทัดสถานะการถอด
- commit + push ทุกไฟล์ (repo main)

## ไฟล์รวมฉบับตรวจ (owner ขอไฟล์เดียว ไม่รับหลายไฟล์)
- พอชุดวิเคราะห์ครบ → รวมบทเรียนทุกตอนเป็น `<set>-complete.md` เดียว (โครง: ภาพรวมชุด → แกน blueprint/โครงคอร์ส → หลักคิดประกอบจัดกลุ่ม → ตารางแปลงใช้ GP merge ไม่ซ้ำ → Quotes ทอง 10-15 → ตัดออกรวม) — ไฟล์รายตอนเดิมเก็บไว้เป็นข้อมูลอ้างอิง ห้ามลบ · PLAYBOOK เพิ่มบรรทัดชี้ไฟล์รวม "รอ owner ตรวจ"
- งานรวม/วิเคราะห์หนัก → delegate subagent แล้วยืนยันของจริง (ls + git log) ก่อนส่ง owner เสมอ

## สไลด์จากวิดีโอ (vision)
- สกัด (ฟรี): `ffmpeg -i <mp4> -vf "select='gt(scene,0.35)',showinfo" -vsync vfr -frames:v 60 slides-XX/slide-%02d.png` — ตอนยาวจะชน cap 60 ทันที อย่าสรุปจำนวนจาก ls ขณะวิ่ง
- กรองซ้ำก่อนวิเคราะห์ (ฟรี): decode แต่ละเฟรม scale=32:18 gray → numpy หา mean-abs-diff กับตัวที่เก็บไว้ (< 0.035 = ซ้ำ ทิ้ง) — ตอน 88 นาทีจริง: 60 → 32 ใบ
- เซฟรูปไม่ซ้ำไว้ `~/hermes-agent/opb/slides/<ep>/` ใน repo (เช่น live-01d = 32 ใบ 15MB)
- วิเคราะห์ (vision ~1-2K token/ใบ): จำแนก (a) สไลด์สอน → ถอดข้อความ/ตัวเลขตรงตัว + md (b) flow → ```mermaid``` (c) แชร์จอเว็บ → โน้ต 1 บรรทัด (d) เฟรมพูดคุย → ข้าม — แทรกเป็นหัว "🖼️ สไลด์สำคัญจากวิดีโอ" ท้ายไฟล์รวม
- แบ่งงานเกิน 8 ภาพ → delegate_task images รับได้แค่ 8/task จึงแบ่ง 4 ทีม × 8 คืน md ในคำตอบ แล้ว assembler รวมเอง

## จังหวะการเรียน
- ถอด: medium/int8 บน CPU ≈ 2.5-3 ชม./คลิป → ทีละคลิปต่อคิวพื้นหลัง ใช้เวลาว่างยาว (ค้างคืน) · วิเคราะห์: 1-2 ตอน/วัน (กิน GLM — จัดตามโควตา owner; owner สั่งวิเคราะห์ครบชุดได้เมื่อขอชุดตรวจ) — ctranslate2 build รองรับ sm_120 เสร็จแล้ว → ถอด large-v3/GPU1 เป็นตัวหลัก (~15-25 นาที/คลิป, 0 token) — medium/int8 CPU เป็น fallback
- ก่อนส่งชุดให้ owner ตรวจ = ต้องวิเคราะห์**ครบทุกตอนในชุด**เสียก่อน (owner ตรวจเฉพาะบทวิเคราะห์ ไม่รับ transcript ดิบ) — เมื่อถึงจุดปิดชุด ให้จังหวะโควตาถอยให้การวิเคราะห์ครบชุด

- **ปิด vad_filter เสมอ**: VAD วิ่งบน CPU และสแกนเสียงทั้งคลิปก่อนถอด — คลิป 101 นาที = 30+ นาทีแรกไฟล์ transcript ยังว่าง (อ่านว่า 'แฮ้ง' ทั้งที่ยังสแกน) · vad_filter=False แล้ว whisper ถอดตรงเข้าทันที
- **ไฟล์ transcript ว่าง ≠ 'ไม่ทำงาน'**: Python เขียนไฟล์แบบ buffered — flush ที่ ~8KB ครั้งแรก ยืนยันว่าถอดอยู่จริงด้วย `ps aux | grep venvs/whisper` (CPU% สูง = ทำงานอยู่) และเขียน transcript แบบ **เขียนทีละ segment + `f.flush()` ทุกบรรทัด** (buffering=1 ไม่พอ — generator ของ faster-whisper คำนวณเป็นช่วง ๆ flush ต่อ segment เท่านั้นที่รับประกันว่าโดน kill/timeout เมื่อไหร่ของที่ถอดแล้วยังอยู่ในไฟล์)
- **เขียน code ส่งให้ `python -c` แล้วเช็ค syntax ก่อนยิงจริง**: คอมเมนต์ที่แทรกพลาดเข้าไปในวงเล็บฟังก์ชันกลายเป็น SyntaxError เงียบ ๆ (step ตายทันที แต่ script วนไปคลิปถัดไปเหมือนผ่าน) — `ast.parse` ทุกครั้งก่อนรัน

## Gotchas การถอดเสียง (เจอจริง 23 ธ.ค. 2026 — ห้ามทำซ้ำ)

- **ห้ามให้ whisper ผ่าน PyAV**: av 19.1.0 ตัด kwarg `metadata_errors` ซึ่ง faster-whisper 1.2.1 (ตัวล่าสุด) ยังเรียกอยู่ → อ่าน wav ด้วย stdlib wave + numpy แล้วส่ง array ตรงเข้า `model.transcribe(audio)` — ไม่มีผลกับคุณภาพเลย
- **การ์ด RTX 5060 Ti = Blackwell (sm_120) ไม่รองรับโดย ctranslate2 เวอร์ชันติดตั้ง** — มัน fallback ไป CPU เงียบ ๆ ทั้งที่ขอ device="cuda" (ช้าจน timeout) — ตอนนี้ใช้ model="medium" + compute_type="int8" บน CPU พอสำหรับ transcript ที่จะส่งให้ GLM วิเคราะห์
- อยากได้ large-v3 บน GPU ต้อง **build ctranslate2 เองรองรับ sm_120** (เก็บไว้ทำหลังจบ 12 ชุดย่อ) — llama.cpp ไม่มีปัญหานี้เพราะ build เอง
- **ห้าม pip อัปเกรดอะไรใน ~/.hermes/venvs/whisper เอง** — av เคยถูกอัปเป็น 19.1.0 จนพัง pipeline ทั้งสาย; ถอย <14 ก็ทำไม่ได้ (Python 3.14 ไม่มี wheel เก่า)
- whisper วิ่ง CPU อยู่แล้ว แต่ GPU 0 ถูก llama-server กิน ~14.7/16GB ตลอด อย่าไปยุ่ง
- **timeout ต้องตามโมเดล ไม่ใช่ตั้งครั้งเดียว**: large-v3 บน GPU = 101 นาทีเสียงจบใน ~20 นาที แต่ medium/int8 บน CPU = ~2.5-3 ชม./คลิป — subprocess timeout 7200s ตายก่อนงานจบและ buffer หายทั้งไฟล์ · วิ่ง CPU ตั้ง timeout ≥ 4 ชม. และถอดเป็นช่วง (chunk) เพื่อ resume ได้
- **ตรวจไฟล์โมเดลก่อนยิงงานยาวทุกครั้ง**: `WhisperModel("<name>")` ที่ HF cache ไม่สมบูรณ์ (model.bin หาย เหลือแต่ config/tokenizer + dangling symlink จากดาวน์โหลดที่ขาด) จะ**ค้างตอนโหลดเงียบ ๆ เป็นชั่วโมง** (กำลังพยายามดาวน์โหลดซ้ำ) จนหมด subprocess timeout แล้วเสียทั้งรอบ — ใช้ local dir ตรง ๆ (`~/models/faster-whisper-large-v3`, model.bin ~3GB) + `local_files_only=True` ไม่พึ่ง HF cache · เช็คก่อนรัน: `ls -la ~/models/faster-whisper-large-v3/model.bin` ต้องได้ ≥ 3GB

## ชุดย่อรายตอน — รูปแบบที่พรอนุมัติ (23 ธ.ค.)

- ต่อตอน = สรุปแก่น + **สไลด์แคปประกอบทุกใบ** (เก็บ PNG ที่ opb/slides/<live>/ แล้วลิงก์เข้าไฟล์ชุดย่อ)
- ครบ 12 ตอน → พรอ่านทบทวน → ช่วยกันวิเคราะห์ **ปั้น "สมอง" ชุดเดียว เอาแต่แกนคิด-ตัดสินใจ** → merge/แทนที่ opb/legacy (ห้ามลบ legacy)
- transcript เต็มเก็บทุกคลิปไว้เสมอ เป็นคลังเติมเวลาชุดย่อขาดความคิด
- วิเคราะห์ตอนยาว/หลายตอน → สั่ง subagent (delegate_task) พร้อมฝังกติกา owner + โครงไฟล์ + path transcript ใน context (ประหยัด context หลัก) — ลูกอ้างว่าเขียนเสร็จ/push แล้วต้องยืนยันเองด้วย ls ไฟล์ + git log ก่อนรายงาน owner เสมอ
- ครบชุด → ส่ง**ไฟล์รวม**ให้ owner ตรวจ (MEDIA: path) ก่อน finalize
- ลำดับคอร์ส: Live 01 (survive+blueprint) → 02 design game → 03 second brain → 04 attention → 05-06 product/funnel → 07-08 offer → 09 AI 101 → 10-12 automation/scale