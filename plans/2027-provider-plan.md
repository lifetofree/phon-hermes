# แผน Provider ปีหน้า (2027) — เมื่อ Kilo ปิด

> ร่าง 17 ธ.ค. 2026 · รอพรเลือกแนวทาง OpenBot (เดี๋ยวค่อยคิดอีกทีตามที่พรบอก)

## 1. สถานะปัจจุบัน (หลังสลับ Qwen4 เมื่อ 16 ธ.ค.)

| ผู้ใช้ | งาน | Provider ปัจจุบัน | การใช้จริง (วัด 17 ธ.ค.) |
|---|---|---|---|
| Hermes (ผม) | ผู้ช่วยพร | **GLM (zai)** | เฉพาะผม+พร (กติกา owner 6 ธ.ค.) |
| OpenBot | AW เขียนบท / QC Vision / Fact-pack | **local Qwen4** (UD-Q3_K_XL) | ฟรี 100% (333K out/วัน) |
| OpenBot | Critic / Copy / Scout | **Go (big-pickle)** | ~1.2M out/วัน |
| OpenBot | Distiller | **Kilo (auto/efficient)** | ~484K out/วัน |
| — | สำรองผม | OpenRouter (เหลือ $14.29) | เติมเมื่อจำเป็น |

## 2. เมื่อ Kilo ปิด — สิ่งที่ต้องย้าย
- **ตรวจสอบจริง 18 ธ.ค.:** ผู้ใช้ Kilo ที่เหลือมีแค่ 3 ตัว: Research Distiller · Research Scout · CEO (paused) — Copy/Scout/Critic/IG/Clip อยู่ Go อยู่แล้ว
- **การตัดสินของพร (18 ธ.ค.): ใช้ Kilo ต่อจนหมดต้นปีหน้า** (จ่ายแล้ว หมดพร้อมกัน ~ต้น ม.ค. เหมือน Go) — **ไม่ปิดก่อน**
- ตอน Kilo หมด → ย้ายทั้ง 3 ตัว → `opencode-go/deepseek-v4.1-flash` (พรแก้ผ่าน UI — กติกา per-agent model = UI) หรือ local ตามผล A/B ตอนนั้น

## 3. โครงเป้าหมาย (เหลือ 3 ตัวตามที่พรว่า)

| ตัว | หน้าที่ | เหตุผล |
|---|---|---|
| **GLM (zai)** | ผม + พร เท่านั้น | กติกาเดิม (ห้ามแจกทีม OpenBot) |
| **OpenRouter** | สำรองผม (เติมเงินเมื่อจำเป็น) + fallback จุดวิกฤตของ OpenBot | จ่ายต่อการใช้ ไม่มี subscription ตายตัว |
| **OpenBot = local Qwen4 เป็นแกน** | AW/QC/Fact-pack/Distiller + ขยายได้อีก | ฟรี 100% · พิสูจน์แล้ว 3 ตำแหน่ง |
| **Gemini ×2 accounts** | **เขียนโค้ดเมื่อจำเป็น (สลับเข้า)** + QC fallback ได้หาก quota เหลือ | free quota ต่อ account — ใช้เฉียบ ไม่ผูกตำแหน่งงานหลัก |

## 4. ตัวเลือกของ OpenBot (รอพรตัดสิน)

| ตัวเลือก | รายละเอียด | ค่าใช้จ่าย | ความเสี่ยง |
|---|---|---|---|
| **A: Local ทั้งหมด** | Critic/Copy/Scout = local ด้วย | 0 | self-review bias (เขียน+ตรวจโมเดลเดียวกัน) + คุณภาพ ceiling |
| **B (แนะนำ): Local แกน + OpenRouter FREE-tier** | Critic/Scout = โมเดล free ของ OpenRouter (:free — DeepSeek/GLM/Llama, มี rate limit รายวัน) | ≈ 0 | rate limit (แต่งานเราน้อยพอ) — คงด่าน "สายตาคนนอก" ให้ Critic |
| **C: จ้าง subscription ใหม่** | หาตัวทดแทน Kilo แบบจ่ายรายเดือน | ~$10-20/เดือน | ค่าใช้จ่ายตายตัว — พรตัดสิน |

## 5. เส้นทาง migrate (ลำดับความเสี่ยงต่ำ → สูง)
1. **Distiller → local** ทดลอง 1 สัปดาห์ วัดคุณภาพ (ง่ายสุด ย้ายก่อน)
2. **Scout → local** (งานค้น/สรุป — มาตรฐานเดียวกับ Fact-pack ที่ผ่านแล้ว)
3. **Critic** A/B 1 สัปดาห์ (local vs OpenRouter free) — ตัดสินจากผล verdict จริง (จำนวนรอบแก้/คุณภาพบทออก)
4. **Copy → local** (งาน caption — AW ผ่านแล้ว = น่าจะผ่าน)
5. **ปิด Kilo** เมื่อไม่มีใครชี้มาที่ Kilo แล้ว (backup db ก่อน)
6. OpenRouter = เติมขั้นต่ำ ($5-10) เมื่อจำเป็นเท่านั้น

## 6. งบประมาณ
- ปัจจุบัน: ~$40 / 2 สัปดาห์ (Go + Kilo + Gemini)
- เป้าหลัง migrate: **GLM (ค่าเดิม) + OpenRouter ≈ $0-10/เดือน + local ฟรี**

## 7. ความเสี่ยง + แผนสำรอง
| เสี่ยง | แผนสำรอง |
|---|---|
| local ล่ม (GPU/รีบูต/โมดูลหาย) | provider OpenRouter ตั้งไว้ล่วงหน้า — สลับ 1 คลิกใน UI (ต้องวาง key ผ่าน UI เท่านั้น) |
| คุณภาพ Critic ตกหลังย้าย | เกณฑ์ Benz DNA ล็อกใน template + ผมสุ่ม audit + ย้อนกลับ 1 คลิก |
| โมเดลใหม่แรงกว่า (Qwen รุ่นถัดไป) | ทบทวน quarterly — upgrade local ฟรีเสมอ (ห้ามให้ runtime จัดหาเอง — HF_HUB_OFFLINE) |
| งานเขียนโค้ดต้องใช้สมองแรงเกิน local | สลับ Gemini ×2 account เข้างานโค้ด (quota ต่อ account — ใช้หมดสลับอีกบัญชี) |
| Gemini quota หมดระหว่างใช้ | สลับ account / งานโค้ดหนักจริง ๆ → OpenRouter |

## 8. หมายเหตุ
- ตำแหน่งที่ local ยังไม่เคยพิสูจน์: **Critic** (ด่านคุณภาพสำคัญสุด — เพราะนั่นคือสายตาคนนอก) · **Scout** · **Copy** · **Distiller**
- IG (ภาพ) ทำงานบน ComfyUI local อยู่แล้ว — ไม่กระทบ
- ทดสอบจริงต้องวัดผ่าน quota-watch ทุกเช้า (มีตัววัดครบแล้ว)
