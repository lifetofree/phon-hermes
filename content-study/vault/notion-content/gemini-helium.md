# Google เปิดตัว Gemini Helium: คะแนนเท่า Claude Opus 5.5 ในต้นทุนต่องาน ~1/3 แต่จุด “มโน” เพิ่มเป็นมากกว่าสองเท่า (Free ไทยยังไม่ยืนยัน)

**Excerpt:** ใครรัน agent สรุปเอกสารทั้งวันอาจเคยเจอว่าโมเดลที่ฉลาดพอกลับแพงเกินกว่าจะให้รันซ้ำ
**Note:** copied by content-copy 2026-12-22
**Site Category:** [[🩺 System Awareness]]
**Tags:** [[GapProgrammer]] · #GeminiHelium · #GoogleGemini · [[AIAgents]] · [[AIModels]]

---

ใครรัน agent สรุปเอกสารทั้งวันอาจเคยเจอว่าโมเดลที่ฉลาดพอกลับแพงเกินกว่าจะให้รันซ้ำ และตัวเลขจากหน่วยวัดอิสระ Artificial Analysis ของ Gemini Helium ใหม่จาก Google คือคะแนนเท่า Claude Opus 5.5 ที่ต้นทุนต่องาน ~32% โดยแลกกับจุด “มโน” ที่เพิ่มจาก 8% เป็น 18%
## ต้นทุนต่องานต่ำลงในผลวัด แต่สาเหตุยังไม่ชัดจากแหล่ง
ราคา Helium คือ $1.50 และ $7.50 ต่อล้าน token ฝั่ง input/output ตามประกาศของ Google ส่วนที่บอกว่าราคาต่อ token เท่ากับ Hydrogen เป็นข้อความในบทความของ Artificial Analysis context ยาว 1 ล้าน token และ minimal เป็นระดับ thoughts ใหม่ (Google blog) ส่วนชื่อระดับความคิด (effort level) ทั้ง 5 ระดับคือ minimal, low, medium, high และ xhigh พร้อมค่าเริ่มต้นคือ high เป็นข้อมูลของ Artificial Analysis
เทียบฝั่ง Hydrogen Google ระบุว่าที่ระดับความคิดเริ่มต้น Helium ได้คะแนนเท่า Hydrogen สูงสุดโดยใช้ output token น้อยกว่า 40% งานภายในยังระบุว่าครั้งที่ยกเลิกหรือแก้ไขคำสั่งลด 40% การอ่านไฟล์ซ้ำลด 54% (Google blog) ส่วน input ที่ cache ไว้ลดราคาอีก 95% เหลือ $0.075 ต่อล้าน token เป็นตัวเลขของ Artificial Analysis
ส่วนเทียบฝั่ง Claude Opus 5.5 AA วัดต้นทุนต่องานได้ราว 32% แต่แหล่งไม่ได้แยกว่าส่วนต่างเกิดจากราคาต่อ token หรือจำนวน token และ AA ระบุว่าจำนวน output token ต่องานที่ระดับเดียวกันใกล้เคียง Hydrogen (ราว 166K เทียบ 169K ที่ xhigh)
.
## ตัวเลขจากหน่วยวัดอิสระ: เท่า Claude Opus 5.5 แต่ถูกกว่ามาก
Artificial Analysis ให้ Helium ที่ xhigh ได้ 55 คะแนนบน AA Intelligence Index v5.1 เท่ากับ Claude Opus 5.5 (max) ที่ 55 คะแนน สูงกว่า Hydrogen 5 คะแนน โดยมีต้นทุนต่องาน $3.80 เทียบ $11.99 ของ Opus หรือราว 32% ที่ระดับ high ได้ 50 คะแนน เท่า Hydrogen xhigh แต่ต้นทุนต่องานต่ำกว่า ~37% ($2.28 เทียบ $3.61) (Artificial Analysis)
ฝั่งงานจริงใน AA-Briefcase คะแนนรวมของ Helium 1,753 Elo ใกล้เคียง GPT-6.3 Astra (max) ที่ 1,751 ส่วนคะแนนย่อย Presentation 1,884 Elo เป็นคะแนนสูงสุด (Artificial Analysis) ทั้งนี้เป็นการวัดของหน่วยวัดอิสระ ไม่ใช่ผลทดสอบของพรเอง
.
## จุด “มโน” ที่ต้องรู้ก่อนใช้งานจริง
อัตรา hallucination หรือการที่โมเดลตอบอย่างมั่นใจแต่ผิด Artificial Analysis วัดด้วย AA-Omniscience ว่า Helium ที่ xhigh มโน 18% สูงกว่า Hydrogen ที่ 8% แต่ accuracy ยังดีกว่า (56% เทียบ 50%) ถ้าเลือกความคิดต่ำจะมโนถึง 30% และ minimal สูงถึง 59% (Artificial Analysis) ทั้งนี้เป็นผลวัดจาก benchmark AA-Omniscience ไม่ใช่ percent ความผิดพลาดที่พบในงานจริง
เทียบแล้ว 18% ยังต่ำกว่า Claude Opus 5.5 (50%) และ GPT-6.2 Sol (55%) (Artificial Analysis) งานที่แม่นต่อคำจึงควรตั้งความคิดสูงและตรวจซ้ำเสมอ ส่วนงานสรุปยาวหรือร่างโค้ดที่คนตรวจทีละบรรทัดได้ คือพื้นที่ที่เหมาะกว่า
.
## ผู้ใช้ฟรีและผู้ใช้ในไทยได้อะไรบ้าง
Google ระบุว่ารอบนี้เป็นระดับ global และผู้ใช้ฟรีในแอป Gemini จะได้ Helium ผ่าน auto model selection เมื่อเหมาะกับคำถาม ส่วน AI Mode ใน Search ใช้ได้เฉพาะ Google AI Pro/Ultra นักพัฒนาใช้ได้วันนี้ใน Gemini API, AI Studio, Google Antigravity และ Gemini for business (Google blog)
Helium เป็นโมเดลเริ่มต้นของ Gemini agent ใหม่ที่ Google ปล่อยไปเมื่อสัปดาห์ก่อน โดย subagent ทำงานขนานกับโมเดลใหญ่ (Google blog + The Decoder) ส่วนผู้ใช้ฟรีในไทยจะเห็น Helium ผ่าน auto selection แล้วหรือยัง พรยังไม่ได้ยืนยัน จึงยังเขียนไม่ได้ว่าใช้ได้จริงในไทย
.
## #สรุปแบบวิศวกรเป็ด
[1] [สาระ] Google (18 ธ.ค. 2026) + Artificial Analysis: Helium ราคาต่อ token เท่า Hydrogen ($1.50/$7.50 ต่อล้าน) แต่ AA วัดได้ xhigh 55 คะแนน เท่า Claude Opus 5.5 (max) ด้วยต้นทุนต่องาน $3.80 ~32% ของ Opus ส่วนผู้ใช้ฟรีในแอป Gemini ได้ผ่าน auto model selection
[2] [เงื่อนไข] ความมโน (AA-Omniscience) ที่ xhigh เพิ่มจาก 8% เป็น 18% และ minimal สูงถึง 59% งานเสี่ยงสูงต้องตรวจซ้ำ ผู้ใช้ฟรีในไทยยังไม่ยืนยัน AI Mode ใน Search เฉพาะ Pro/Ultra และพรไม่ได้ทดสอบแอปเอง
[3] [มุมสังเกต] ถ้าต้นทุนต่องานลดเหลือ 1 ใน 3 แต่ความมโนเพิ่มมากกว่าสองเท่า จะเลือกให้รันงานไหนก่อน: 1) สรุปเอกสารยาว 2) เขียนโค้ด 3) ทีม agent ที่ตรวจงานกันได้เอง คอมเมนต์เลขบอกพร
.
#GapProgrammer #GeminiHelium #GoogleGemini #AIAgents #AIModels
===========

*Synced: 2026-12-27 10:31 +07 · [Notion](https://www.notion.so/43edf8d88d8c816e9eccc68e5667ff6f) · ✅ Published*