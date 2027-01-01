# 📘 OPB PLAYBOOK — แบบฉบับธุรกิจคนเดียว (Gap Programmer)

> **สถานะ: 🚧 ยังสร้างไม่จบ** — ระหว่างนี้ให้ใช้ของเดิมไปพลางก่อน: [`opb/legacy/`](legacy/) (โน้ต/สรุปเดิมทั้งหมด)
> หลังคอร์ส OPB#4 (Live 01-12) ถอด+เรียบเรียงครบ จะเอาป้ายนี้ออก แล้วไฟล์นี้กลายเป็นตัวจริง

## โครงสร้าง
- `lessons/` — สรุปรายตอนจากคอร์ส (live-01a → live-12b) ละเอียดจาก transcript จริง
- `transcripts/` — transcript ดิบที่ถอดด้วย whisper large-v3 (GPU)
- `legacy/` — ของเดิมทั้งก้อน (จดเอง + สรุปโครง + json) — backup ไม่ลบ
- แหล่งวิดีโอ: MacBook `~/Documents/Projects/focusroom-opb-notes/videos/` (125 คลิป 103GB)

## สถานะการถอด: 20/37 (Live 01 ครบ: 01a-01d ✓ · Live 02 ครบ: 02a/02b ✓ 29 ธ.ค. รอ owner ตรวจ · Live 03 ครบ: 03a-03d ✓ 1 ม.ค. · Live 04 ครบ: 04a-04c ✓ 1 ม.ค. · Live 05 ครบ: 05a-05c ✓ 1 ม.ค. · Live 06 ครบ: 06a-06d ✓ 1 ม.ค. 2027 บทเรียนรอ owner ตรวจ)
📁 ฉบับรวมตรวจ: [`opb/lessons/live-01-complete.md`](lessons/live-01-complete.md) (รอ owner ตรวจ)

## 🧠 Framework แกนหลัก (จาก Live 01)

1. **Education → Knowledge → Wisdom**: รู้ (ใบเซอร์) → เข้าใจ+ทำได้ → เป็นตัวตน · คน fail เพราะติดชั้น Education ("King of Self Development")
2. **สูตรได้ผลลัพธ์ = การกระทำ + Framework** · ทำให้ลงมือ = **System + Map + Community** (ไม่ใช่ motivation)
3. **Active Recall + "I write therefore I think"** (Sean D'Souza) — เขียนคือเครื่องมือคิด
4. **The One Thing + Domino effect** (Gary Keller) — โฟกัสสิ่งเดียวซ้ำ: domino ทบ 50% → ครั้ง 57 ถึงดวงจันทร์ · ห้าม cherry-pick คอร์ส
5. **Signal vs Noise** — signal ต่างกันตามคน: มือใหม่ = เข้าใจธุรกิจก่อน, คนมีธุรกิจ = AI
6. **เรียนจากคนทำมา 20+ ปี** (Sean D'Souza: OPB 24 ปี, ~$500K/ปี, ทำงาน 3 หยุด 1)
7. **ยุคคำถาม (จาก 01b)** — ยุคที่คำตอบไม่แน่นอน คนที่ถามถูกคือคนเก่ง: content/ธุรกิจตั้งบนคำถามจริงของลูกค้า · "Your problem is your friend's problem"
8. **Database ปัญหากลาง (จาก 01b)** — โยนปัญหา/บทเรียนลงกองกลางที่ทุกคนเห็น → ไม่ตอบซ้ำ คนต่อไปเรียนเร็วขึ้น · เรามีอยู่แล้ว = skills + STATE + lessons
10. **Sprint 2 สัปดาห์ (จาก 01b)** — โฟกัส 1 หัวข้อ/2 สัปดาห์ ปิดก่อนข้าม · 90 นาที signal/วัน · Too big to care (โปรเจกต์ใหญ่แบ่งย่อยเสมอ) · Group Flow (ทำพร้อมเพื่อน = ไม่หลุด)
11. **ยืนยัน Benz DNA (จาก 01b)** — เบ๊นทำ Benz DNA AI จริง (เทรน 600-700 ไฟล์ ไว้ตรวจการบ้าน "ดุ") → โปรเจกต์ Benz DNA ของเรา = ทิศทางตรงกับคอร์ส ✓ เร่งทำฉบับใช้งานได้
12. **OPB Blueprint = Economy of Intelligence (จาก 01d)** — เริ่มจาก Self ไม่ใช่ปัญหาตลาด: loop Sales(ตัวเอง) → Attention → Idea → Offer → Sale → Build → Scale · ทุกปัญหาที่แก้มาแล้ว = ของขาย ถ้า reframe เป็น ("ทุกคนมี $100K ติดในหัว" — Dan Koe) · Sale first, Build last · เลือกงานที่กับเราเหมือนเล่น แต่กับคนอื่นคืองาน
13. **ลำดับ 5 โมเดล OPB (จาก 01d)** — E-commerce/Software/Education/Service/Media · คนยังไม่มีรายได้เริ่ม **Service → Education → Media → ค่อย Software/E-commerce** (ได้เงิน Day 1 ไม่นั่งรอสปอนด์ 2 ปี) · Attention ≠ Demand — test demand = หาคนยอมจ่ายก่อน build
14. **Freedom Equation (จาก 01d)** — Magic Number (ค่าใช้จ่ายขั้นต่ำ ไม่หรูหรา = ตัวเลขที่ซื้ออิสระ พอให้ exit เกมที่ไม่อยากเล่น) + 1,000 True Fans (Kevin Kelly) · สูตร: **Magic ÷ 1,000 = ราคาของ** · serve วงแคบได้แฟนจริง ไม่ล่าไวรัล
15. **โพสต์ทุกวัน 90 วัน + Embarrassment (จาก 01d)** — 3 เหตุผล: Habit / Platform (เห็นคอนเทนต์ต่อเนื่อง **6-8 สัปดาห์** ถึงตัดสินใจซื้อ) / Skill (ไม่ใช่ 10,000 ชั่วโมง แต่ **10,000 ครั้ง** · ช่วงแรกเขียนเอง ไม่ให้ AI เจนแทน) · "Embarrassment is the price of entry" — คอนเทนต์แรกเงียบ = ราคาที่ต้องจ่าย

### จาก Live 02 — Design Your Own Game
16. **Finite → Infinite Game** — เก่งที่สุดในเกมของ expert ถูกปิดไปแล้ว (ยีน/DNA ตั้งแต่เกิด); คนธรรมดาชนะทางเดียว = ออกแบบ infinite game ของตัวเอง ("No one can beat you at being you")
17. **Game Design System 4 ตัว** — Player (การ์ด/Unfair Advantage 5 ตัว) → Weakness → Stack (Skill stacking 3 ชั้น: Core + Supporting + Differentiate; เก่ง Top 25% × 6 ด้าน = No.1) → Arena (สนามที่สกิลเราหายาก)
18. **Player Stats 4 สแตท** — Attention / Sell / Build / System: เก่งอะไรทำเยอะ อ่อนอะไร distribute — อย่าทำหนักในสแตทที่ตัวเองต่ำ
19. **อย่าเก่งลึกเกิน (กฎ 8 ใน 10)** — เล่าให้ 10 คนฟัง เกิน 8 คนไม่เข้าใจ = expert เกิน ให้ถอยมาเก่งกว้าง · ระวัง Five Dollar Illusion (ยึดทรัพยากรที่โดนแจก = ปริญญา 4 ปี ตัดสิน 80 ปี)
20. **Sell first, Build last** — ยุคนี้คนสร้างของเก่งเสียเปรียบ; Attention+Sell แรง = ทำอะไรก็ได้ (สปอนเซอร์/ขายของคนอื่น/partner แบ่ง 30%) — อย่าบังคับตัวเอง One Person ทุกช่อง
21. **14 วันแรก = เปลี่ยนนิสัย ไม่ใช่ทำธุรกิจ** — ไอเดีย "หวยแตก" กลายเป็นไอเดียดีที่สุดเมื่อเริ่มปล่อย; ห้ามเทียบตัวเองกับคนที่ผ่านเฟสค้นหาตัวเองแล้ว
22. **สมการหมู่บ้าน 3% + Limit Your Input** — คนด่าคงที่ ~3% แต่คูณตาม reach (10,000 คน = 300 คน) — ด่าเยอะขึ้น = reach โต; อ่าน 4-5 ประโยค กดลบ ไม่อ่าน (Stillness is the Key)
23. **กฎ Input = Output** — ดู 1 คลิป = เขียน 1 บทความ (ตัด FOMO/dopamine หลอกของสายพัฒนาตัวเอง) · 14 วันแรกหัวข้อเพี้ยนก็ได้ วันที่ ~30 ค่อยตอบตัวเอง

### จาก Live 03a — Intro Second Brain (เปิด Sprint 2: Attention)

24. **ออกคำสั่งให้ตัวเองได้ก่อน (Kevin O'Leary)** — โลกมีแต่คนสั่งกับคนถูกสั่ง; ข้อที่ 1 ของ OPB = สั่งให้ตัวเองพัฒนาตัวเองได้
25. **Entrepreneur = okay with uncertainty (Naval)** — งานประจำมี JD, ธุรกิจ 80% เดินเอง; ธุรกิจเหมือนงานบ้านไม่มีวันจบ; The Hard Thing Curve: sprint 1 ยากสุดโดยจงใจ เพื่อจำหน้าความรู้สึกตอนหลงทาง (เบ๊นเองยังกุมขวดอับทุกวัน)
26. **ห่วงโซ่ Attention (4 ขั้น)**: Attention ← Hook ← Content ← Idea ← **System** — ไอเดียไม่ใช่พรสวรรค์ มาจากระบบจัดการความรู้ → เรียน BASB (CODE: Capture Organize Distill Express) เป็นพื้นก่อน Content Machine
27. **Second Brain ใช้กับ "คน" ได้ (Relationship File)** — สมองมีไว้คิด ไม่ได้มีไว้ถือ; เก็บโน้ตความชอบ/วันเกิด/ข้อมูลคนสำคัญ = เครื่องมือใส่ใจคน (เคสเพื่อนคุณพ่อชอบกินเกาหรัก)

### จาก Live 03b — The Content Machine

28. **ทุกปัญหาคือคอนเทนต์ / Content = System Design ไม่ใช่ creativity** — แก้ปัญหาตัวเอง → ชีวิตดีขึ้น → คอนเทนต์ไหลเอง
29. **3 framework ทำให้ไอเดียไม่หมด**: OTP (Observe ปัญหาตัวเอง → Transformation สะพาน Level 1→2 → Plain คำชัดที่คนอยากได้) · Document Your Life (Gary Vee: Observe→Reflect→Connect→Share — ข่าว/หนัง/อีเวนต์ + มุมเรา) · Past Experience (Recall→Reflect→Reframe→Relate หลังผ่าน 90 วัน)
30. **3E + สะพาน**: Entertainment/Education/Empower = transform ทางอารมณ์ 3 ทาง; bad content = พูดอยากพูด, great content = พูดสิ่งที่คนรู้สึกแต่อธิบายไม่ออก; คอนเทนต์คือสะพานระหว่างปัญหากับ "คำที่คนอยากได้" (ตื่นเช้าทรมาน + อยากตื่นแบบมีไฟ → "6 Neuroscience Hack...")
31. **Mr. PooPoo**: มือใหม่เล่าเรื่องตัวเอง = ไม่มีใครฟัง เว้นแต่ story fancy พอ; อย่า copy คนดัง (ของเขาเวิร์คเพราะเขาดัง) — ego โลว์: ให้คนเจอตัวเองผ่านคอนเทนต์เรา
32. **Attention ก่อนยอดขาย + Tiny Experiment loop**: Sprint 2 build attention เท่านั้น; ทดลองรายสัปดาห์แบบ +/− (work = เรารู้สึกดี + คนสนใจ → ทำต่อ, ไม่ work → เลิก); "Business = playing with unknown with discipline"

### จาก Live 03c — Game Update + Q&A

33. **Focus Platform Rule** — มือใหม่ล็อก 1 แพลตฟอร์มที่ "เล่นบ่อยที่สุด" (ไม่ใช่ที่มีลูกค้า) เพื่อ build habit; 90 วันผ่านค่อยย้ายไปที่ลูกค้าอยู่; คอนเทนต์เดียวกัน cross-post = นับ 1 ชิ้น · **Low-lift ก่อน Quality** (quality ต้องมาจากประสบการณ์; Mr. Beast mode = จุดปลายทาง) · **True Fan over Viral** (ไม่วิ่งตามอัลกอริทึม) · เทคนิคลึก → เล่าเป็นเคสชีวิต; เคส confidential → เหตุการณ์คู่ขนาน

### จาก Live 03d — Notion 101 (PARA)

34. **Notion PARA + Inbox-first** — Projects (กำลังทำ) · Areas (ภาระยาว) · Resources (คลัง) · Archive + Inbox หน้าแรก (แปะก่อน คัดทีหลัง) · คอนเทนต์ pipeline เป็น Board (Idea→Writing→Posted) · Books DB ให้คะแนน 5 ดาว + filter · "ทำ Notion เหมือนสร้างบ้าน ค่อย ๆ ปั้น" — อย่าตกแต่งก่อนมีข้อมูล

### จาก Live 04a — Physics of Attention (ครึ่งแรก)

35. **Reverse Engineering + Judgment** — ยุค Agentic คือยุคของ Judgment (Musk ถอดย้อนจรวด: ต้นทุน 2% ของราคาขาย → ทำเอง) · **3 ระบบมนุษย์ที่ถอดมาได้**: Fear (negative bias ยุคถ้ำ) · Dopamine (เป้า/ความก้าวหน้า/curiosity) · Community (Oxytocin/Serotonin, story lover) · **Same as Ever**: หยุดถาม "อะไรจะเปลี่ยน" ให้ถาม "อะไรจะยังอยู่" (Bezos: cheap/fast/easy; สนิกเกอร์ 1962=2009) · Hook = ของชิม ต้อง make it tasty · WeLearn เปลี่ยนปกขายดี = ปกสู้ไม่ได้ไม่มีใครซื้อ

### จาก Live 04b — Cheat Code Algorithm

36. **Social Media First Principle**: ธุรกิจ→เงิน→แอด→คนอยู่นาน→platform รักคอนเทนต์ที่ make people spend more time (เข้าใจแล้วไม่ตกยุกแม้ platform เปลี่ยน) · Media 4 ยุค: Social→Interest→Identity→Intention (สองยุคหลัง = prediction) · **Full Law of Creator 4 ข้อ**: Stay Long (Mr. Beast hook ทุก 5 วิ) · Stand for Something · Feel Return · Clarity · **Be Signal Not Noise** (หมานอนในพับ: context ตัดสิน) · Baseline Dopamine = secret sauce · วงจร Signal↔Noise (infographic→NAS Daily→ตายหมด) + Meta 1/2026 reward original · AI Slop = โอกาสของมนุษย์จริง

### จาก Live 04c — Q&A (ปิด Sprint 4)

37. **ธุรกิจ = Product · Marketing · Delivery (· Management)** — รายได้ = ราคา × จำนวนชิ้น → หาเงินยาก = ถอดว่าตัวไหนขาด · Delivery ต้องตรง Expectation ไม่งั้นคืนเงิน (เบ๊นเคยแอดให้แล้วยังคืน) · 20-Year Test เลิก/ทำต่อ + Sell/หา Partner แทนปล่อยของนอน · "ไม่เก่ง" วัดผิดฐาน (5 ปีประสบการณ์สอนได้) · **Bootcamp = สนามฝึก ไม่ใช่สนามจริง — คนใน bootcamp ไม่ใช่ลูกค้าจริง** (หา feedback จากคนนอก: แจก/ลดจัดใหญ่) · ลูกค้าถามโน่นตอบนี่ = สัญญาณอัปสกิล

### จาก Live 05a — Discover Your Product

38. **3 Engine of Earning: Do for them → Do with them → Do by themselves** — 1 solution ขยาย 3 product; มือใหม่เริ่ม Do for them (เงินก้อนแรกมาจาก skill ไม่ใช่ follower; ขายผลลัพธ์ไม่ใช่การเรียนรู้) · Invisible Knowledge → framework/template/checklist/playbook = จุดเริ่ม digital product · **Validate: ตลาดระเบิดไว้หรือยัง + Pricing tier (Udemy low/Skillshare กลาง/Gumroad/Coach แพง) + 3% Rule × Magic Number** (ไม่ match = เปลี่ยน idea) · Positioning Gap (หามุมว่างในตลาดแดง) · ห้ามเริ่มของมีสต๊อก

### จาก Live 05b — Audience Ecosystem + SPCL

39. **Follower ≠ Influence, Attention ≠ Trust** (เคสพี่ยู talk show ขายบัตรไม่ออก, TikToker จีน 50M launch 13 ครั้งล้ม) · **SPCL (Hormozi)**: Status (จาก position) · Power (ผลลัพธ์จริง = act cheat) · Credibility (proof/testimonial) · Likeability (ความจริงที่โกหกไม่ได้) — มือใหม่ไม่มี = เปลี่ยนคำถาม · **Output คือ Signal ก่อน Framework** (ต้องมี 15-30 ชิ้นก่อน) · Big Attention Scope (POV + Cross Domain) ก่อน Identity Scope (ใช้เมื่อ audience >1,000) · เขียนยาวเพราะขาย value

### จาก Live 05c — Q&A

40. **Tiny Increment** (เวอร์ชันเล็กสุดที่นับว่าทำแล้ว; ได้ใน 2 นาที) · Scope เลือกตามสถานะ (มีแฟน = Identity / ยังไม่มี = Big Attention / เปิดขาย = เนียน) · "ไม่มี expert มีแต่ generalist ที่ stack สกิล" + เก็บ Mental Model เป็นก้อนสะสมไว้เทรน DNA · ไม่มีเพจใหญ่ = แชร์ลงกลุ่ม 5-20 กลุ่ม · **Limited + Deadline = 2 ปุ่มปิดการขาย** (evergreen = วน launch ใหม่ด้วยคอนเทนต์) · Educator: product มีดีอยู่แล้ว เราแค่ educate ไม่พอ

### จาก Live 06a — Craft Your First Product Pt.1

41. **Product = Plug & Play ยุค AI** (ความรู้ใกล้ฟรี; ของที่เสียบแล้วเล่นได้ทันทียังหายาก) · ส่งมอบ 10 > คาดไว้ + ส่งไม่ถึงสัญญา = คืนเงินทันที · **Decode 4 คำถาม** (เริ่มยังไง/ทำยังไง/เครื่องมืออะไร/รู้สึกไง) → เรียง step = วัตถุดิบ product (product = unconscious process ทำให้ visible) · Document ตั้งแต่วันแรก = decode ง่าย (เคสหัวหน้าหง) · มือเก่าออกไปขายนอกบ้าน (Obstacle is the way), มือใหม่ฝึกในบ้าน

### จาก Live 06b — Blackhole Funnel

42. **G = Mass × Proximity × Curvature** (มวลความเชื่อ Stand for something × ความใกล้ชิดที่รู้สึก (interact แบบมนุษย์ + Meet & Greet) × วินาทีที่คนตัดสินใจเดินตามวิธีคิดเรา) · ท่อ **Attention → Feel → Task → Home** (Home = moment commitment happens; ปลายทาง 1,000 True Fans จาก Kevin Kelly) · Task = แจกของแตะได้ (คน task แล้วเราจำหน้าได้ — เคสพี่ตั้ง comment ทุกโพสต์) · Friction สร้างความหมาย ("ยิ่งอยู่ในโลกเรานาน หัวใจยิ่งใกล้") แต่คอนเทนต์ยาว = ดาบสองคม สั้นก่อนค่อยยาว

### จาก Live 06c — Email Marketing (Home)

43. **Own Media = Email + Line OA + Website** (social ทั้งหมดไม่ใช่บ้าน) · top creators เสียใจเริ่ม email ช้า · Dan Koe ไม่โพสต์ขายเลย ขายผ่าน email ทั้งหมด · James Clear: Atomic Habits เกิดจาก newsletter → 90% revenue จาก email (sub 1M) · email-first สาย deep knowledge (coding/AI/productivity อยู่ในแกง) · open-rate 30% = happy · automation sequence (เบ๊น 81%) · ขายในที่ที่คนไว้ใจ = ไม่น่ารำคาญ (เบ๊นขายปีละ 1-2 ครั้ง) · ไม่มี website = ตาย (ยุค AI)

### จาก Live 06d — Q&A (ปิด Sprint 6)

44. **Skill Speed Test** (สกิลดีขึ้น = ทำชิ้นเดิมเร็วขึ้น — เบ๊น 1.5 ชม.→30-40 นาที, 500+ ชิ้น) · **Outcome-based KPI** สำหรับคลาส (วัดผลนักเรียนจริง — "ถ้าอยากรู้ว่าเข้าใจไหม จัดสอบสิ = active recall") · Testimonial ไม่เฟค = เอาผล application จริงมาเป็นรีวิว · **Niche Subset**: ของเดิมห่อกลุ่มเฉพาะ (คอร์สสำหรับนักบัญชี/นักแข่งการ์ตูน) = ตลาดแข่งน้อย ขายง่าย · Bootcamp: วัน 14-21 หยุด วัน 21 กลับมาเรียน "สร้าง Offer"

## ลำดับการเรียน (คิวทยอยถอด 1-2 ตอน/วัน)
Live 01 (Survive OPB era + Blueprint) → 02 (Design your game) → 03 (Second brain + Content machine) → 04 (Physics of attention) → 05 (Discover product) → 06 (Product + Blackhole funnel + Email) → 07 (Meteor offer) → 08 (Value path) → 09 (Tiny experiments + AI 101) → 10-12 (AI automation + Scale)

*✅ บทแรกเสร็จ: [`opb/lessons/live-01a.md`](lessons/live-01a.md) (21 ธ.ค.)*
