<!-- Archived from https://gap-programmer.com/openai-agent-builder/ on 2026-12-04 by sync_wp_posts.py -->
Title: OpenAI ปิด Agent Builder เมื่อ 30 พ.ย. 2026 ย้ายไป Agents SDK หรือ ChatGPT Workspace Agents
Date: 2026-12-04T16:41:17
Link: https://gap-programmer.com/openai-agent-builder/
-->

OpenAI ปิด Agent Builder เมื่อ 30 พ.ย. 2026 ย้ายไป Agents SDK หรือ ChatGPT Workspace Agents

ปิดแล้ว และอะไรที่ปิดพร้อมกัน

หน้า deprecations ของ OpenAI ลงทั้งสามรายการไว้ในตารางปิดแล้ว คือ Agent Builder, Evals API และ dashboard รวมถึง Datasets prompt optimizer และ graders และ /v1/prompts ที่เก็บ prompt object ไว้ ทั้งสามแถวใช้วันแจ้งล่วงหน้า 3 มิ.ย. 2026 และวันปิด 30 พ.ย. 2026 เดียวกัน (ตรวจ 4 ธ.ค. 2026)

พรอ่านว่าการปิดครั้งนี้เป็นการสิ้นสุดตามกำหนด ไม่ใช่บั๊ก เพราะวันแจ้งกับวันปิดถูกประกาศไว้ล่วงหน้า 180 วัน (3 มิ.ย. ถึง 30 พ.ย. 2026) และหน้า Agent Builder เขียนว่า shut down ไว้ตรงๆ

ส่วนวันที่ Evals เป็น read-only นั้น หน้า deprecations ที่เปิดอยู่ไม่มี และหน้า evals ที่เปิดอยู่ก็ไม่มีวันที่ระบุว่าเมื่อไร read-only พรอ่านจากหน้า evals ที่เก็บไว้ 19 พ.ย. 2026 ซึ่งเขียนว่า Evals จะเป็น read-only สำหรับผู้ใช้เดิมตั้งแต่ 31 ต.ค. 2026 และแพลตฟอร์มมีกำหนดปิด 30 พ.ย. 2026

.

สองทางที่คู่มือย้ายเสนอ

คู่มือย้ายบอกว่า Agent Builder shut down on November 30, 2026 และให้ใช้ exported Agents SDK code เพื่อรัน workflow ในแอปที่พรสร้างเอง หรือสร้าง workflow ใหม่เป็น ChatGPT Workspace Agent ถ้าไม่มี export ให้ใช้ workflow requirements กับ configuration ที่มีอยู่มาสร้างใหม่ แล้ว validate พฤติกรรมหลังย้ายก่อนใช้จริง

.

Agents SDK

เหมาะกับ: คนที่สร้าง agent ผ่านโค้ด

ต้องมีอะไร: โค้ด TypeScript หรือ Python จาก dialog Code ถ้ายังมี หรือโค้ดที่ export มาแล้วเป็นโค้ดของ Agents SDK โดยคู่มือเขียนว่า exported code targets the Agents SDK

ต้องทำอะไรเอง: ติดตั้ง Agents SDK แล้ว copy โค้ดเข้าแอป กำหนด agent กับ tool แล้วทำ orchestration ใหม่ พร้อมรีวิว runtime configuration tool authentication permission และ deployment ของแอปตัวเอง

ความเสี่ยงที่เอกสารเตือน: บางพฤติกรรมต้องทำมือ recreate และต้อง validate runtime configuration tools authentication permissions และ deployment ของแอปเอง

.

ChatGPT Workspace Agents

เหมาะกับ: คนที่สร้างด้วยภาษาธรรมดาแล้วแชร์ให้ทีมใช้

ต้องมีอะไร: workflow requirements หรือโค้ดที่ export ไว้ บน workspace แบบ Business Enterprise หรือ Edu ที่เข้าถึง workspace agents และมีสิทธิ์สร้าง agent

ต้องทำอะไรเอง: สร้าง workspace agent ใน ChatGPT วางโค้ดหรือ requirements ลงแชท แล้วรีวิวพฤติกรรมที่ builder ระบุว่าต้องแก้ การต่อแอป การยืนยันตัวตน การเผยแพร่ และการตั้ง permission ใน ChatGPT ต้องรีวิวใหม่

ความเสี่ยงที่เอกสารเตือน: workflow ที่ deterministic แรงอาจย้ายมาไม่ faithfully

เงื่อนไขฝั่ง workspace agent มาจากคู่มือตรงๆ ว่าต้องเป็น ChatGPT Business, Enterprise หรือ Edu workspace ที่เข้าถึง workspace agents และมีสิทธิ์สร้าง agent และคู่มือเตือนว่า workflow ที่ deterministic แรงอาจย้ายมาไม่ faithfully

เอกสารยังเปิดทางที่สามไว้ ถ้า workflow ต้องการ session ที่ยาว โดยให้ OpenAI จัดการ Codex harness ก็ทำได้ด้วย Agents API

.

งานที่ต้องทำเอง เพราะ node ไม่ได้แปลงมาให้ทั้งหมด

หน้า node reference ของ OpenAI อธิบายว่าแต่ละ node ใน Agent Builder ทำอะไร ส่วนรายการด้านล่างเป็นการอ่านของพรว่าแต่ละ node ต้องกลายเป็นอะไรเมื่อย้ายไปเป็นโค้ด ไม่ใช่ตารางจับคู่ที่ OpenAI ทำไว้ให้ (ตรวจ 4 ธ.ค. 2026)

.

node ที่ไม่มีพฤติกรรมตอนรัน

Note เป็นแค่โน้ต ไม่มีพฤติกรรมตอนรันเลย เก็บเป็นคอมเมนต์ในโค้ดหรือเอกสารแทนได้ ส่วน Human approval ต้องกลายเป็นการหยุดรอคนอนุมัติก่อน tool call และคู่มือย้ายให้ตรวจว่า tool ไหนรัน ได้ข้อมูลอะไร และการปฏิเสธมีผลข้างเคียงหรือไม่

.

node ที่ต้องตั้งค่าใหม่

If/else แตกเป็น branch และเก็บ fallback path เดิมไว้

While พรมองว่าเมื่อเขียนเป็นโค้ดควรตั้งจำนวนรอบสูงสุด แล้วทดสอบเงื่อนไขที่จบลูป

MCP พรมองว่าต้องต่อ credential กับ permission ใหม่ใน runtime ที่ย้ายไป ซึ่งตรงกับที่คู่มือย้ายให้รีวิว tool authentication กับ permission

คู่มือเตือนว่าบางพฤติกรรมอาจต้องทำมือ recreate การย้ายจึงไม่ได้แปลว่าเสร็จในวันเดียว และต้อง validate พฤติกรรมหลังย้ายก่อนเอาไปใช้จริง

.

ChatKit ยังอยู่ แต่มีลำดับ

หน้าแจ้งปิด Agent Builder เขียนว่า ChatKit remains available และหน้า ChatKit เขียนว่า ChatKit remains available เหมือนกัน (ตรวจ 4 ธ.ค. 2026) ถ้าจะรัน agent หลังแชท UI ของตัวเองบนเซิร์ฟเวอร์ตัวเอง ต้องทำเป็น custom ChatKit integration ติดตั้งด้วย openai-chatkit แล้วเขียนเป็น ChatKitServer ที่ต่อกับ Agents SDK

หน้า custom ChatKit เขียนแค่ว่า workflow ที่โฮสต์ด้วย Agent Builder อยู่ในช่วงเปลี่ยนผ่าน (transition window) ไม่ได้ระบุลำดับขั้น พรจึงอ่านว่าควรย้าย workflow ก่อนต่อ server ใหม่ ซึ่งเป็นข้อสรุปของพรเอง ส่วนเรื่อง workflow ID หน้า ChatKit เขียนว่าถ้าเคยใช้ Agent Builder ให้หา workflow ID ที่ session request ของ server แล้วเปลี่ยนไปต่อ ChatKit endpoint ของตัวเอง พร้อมตั้ง authentication กับ thread storage บน server ใหม่

.

อีกสองอย่างที่ปิดพร้อมกัน และทางออกของแต่ละอัน

ฝั่ง Evals API กับ dashboard แถวในหน้า deprecations ระบุทางออกไว้สองทางคือ Promptfoo กับ fine-tuning แต่หน้า Evals เขียนขั้นตอนไว้เฉพาะฝั่ง Promptfoo พรเล่าเฉพาะทางนี้ โดยเริ่มจากเคสที่มือให้คะแนนได้ ตั้งค่า request แปลง case กับ grader ให้เป็น test แล้วค่อยเช็คคะแนนกับผลที่บันทึกไว้

ส่วนฝั่ง /v1/prompts กับ prompt object ทางออกคือย้าย prompt content ออกจาก managed object เข้าโค้ดเอง หา prompt ID กับ version ที่ยังใช้อยู่ แล้วสร้างใหม่ในโค้ดพร้อมตัวแปร บทบาทข้อความ และค่าของโมเดล ถ้ามีแค่ ID ก็ต้องสร้าง instruction ใหม่จากพฤติกรรมที่แอปต้องการ แล้วเทียบผลกับเทสต์เดิม

.

เคสตัวอย่าง workflow ที่ต้องตัดสินใจเร็ว

สมมติว่ามี workflow รับอีเมล แยกกลุ่ม แล้วหยุดรอคนอนุมัติก่อนยิง API ภายนอก เคสนี้ไม่ใช่ของจริงของพร แต่มันโชว์ช่องที่เอกสารเตือน

ถ้ายังมี export เป็น TypeScript หรือ Python จาก dialog Code คู่มือให้ติดตั้ง Agents SDK เวอร์ชันที่ตรงกันแล้ว copy โค้ดเข้าแอป แล้วทดสอบกับ configuration ของแอปก่อน deploy แต่ Human approval ยังต้องทำใหม่ เพราะต้องดูว่าการกดไม่อนุมัติมีผลข้างเคียงหรือไม่ และพรอ่านว่าคู่มือไม่ได้สัญญาว่าจะรันได้เหมือนเดิม เพราะสั่งให้ validate พฤติกรรมหลังย้ายก่อนใช้จริง

ถ้าไม่มี export ต้องร่าง workflow requirements กับ configuration ที่มีอยู่ขึ้นใหม่ ถ้างานนั้นตัดสินใจตามเงื่อนไขตายตัว ย้ายฝั่ง workspace agent มีโอกาสไม่เหมือนเดิม

พรมองว่าคำถามที่ควรตอบก่อนเลือกทาง ไม่ใช่ว่าทางไหนง่ายกว่า แต่คือโค้ดกับเทสต์ของมันยังอยู่ในมือพรหรือเปลี่ยนไปแล้ว ถ้าตอบไม่ได้ นั่นแปลว่าย้ายจะยากกว่าที่คิด

.

หลังปิดแล้ว พรจะเช็คอะไร ยังไม่ได้ทำ

เช็คก่อนว่ามี workflow ไหนยังเรียก Agent Builder หรือ Evals อยู่บ้าง พรอ่านว่าถ้ายังมีอยู่ในวันที่บริการปิดแล้ว จุดนั้นคือจุดที่ต้องแก้ ไม่ใช่งานที่รอได้

เก็บ export จาก dialog Code ไว้ก่อนถ้ายังมี แล้วค่อยตัดสินใจว่าจะไปทางโค้ดหรือไม่โค้ด

ถ้าไม่มี export ร่าง workflow requirements ที่ทำงานได้จริงขึ้นมาใหม่ พร้อมเทสต์ตัวแทนที่ใช้ตอนรัน

เลือกทางก่อน เพราะงานที่ต้องการ deterministic แรง ย้ายฝั่ง workspace agent ไม่ค่อยรอด

ถ้ามี ChatGPT workspace ระดับ Business, Enterprise หรือ Edu ที่เข้าถึง workspace agents และมีสิทธิ์สร้าง agent ก็เป็นทางเลือก เอกสารเขียนว่าทางนี้เหมาะกับการสร้าง agent ด้วยภาษาธรรมดาแล้วแชร์ให้ทีม แต่ไม่ได้จัดอันดับว่าทางนี้ดีกว่าทางโค้ด

.

#สรุปแบบวิศวกรเป็ด

[สาระ] Agent Builder ปิดไปแล้วเมื่อวันที่ 30 พฤศจิกายน 2026 พร้อมกับ Evals API กับ /v1/prompts โดยแจ้งล่วงหน้าตั้งแต่ 3 มิ.ย. 2026 ทางออกที่ OpenAI วางไว้คือ Agents SDK สำหรับคนทำด้วยโค้ด หรือ ChatGPT Workspace Agents สำหรับคนทำด้วยภาษาธรรมดาแล้วแชร์ให้ทีม ส่วน ChatKit ยังอยู่ แต่แอปที่เคยใช้ workflow จาก Agent Builder ต้องหา workflow ID แล้วเปลี่ยนไปต่อ ChatKit endpoint ของตัวเอง พร้อมตั้ง authentication กับ thread storage บน server ใหม่

[เงื่อนไข] ต้องมี export หรือ workflow requirements กับเทสต์มาสร้างใหม่ งานที่ deterministic แรงย้ายเป็น workspace agent ไม่ค่อยรอด การต่อแอปกับ permission ต้องรีวิวใหม่ และต้อง validate พฤติกรรมหลังย้ายก่อนใช้จริง ข้อมูลตรวจ 4 ธ.ค. 2026 พรยังไม่ได้ย้าย workflow จริง

[มุมสังเกต] จุดที่พรมองว่าสำคัญที่สุดคือคำนิยามของ workflow อยู่ในมือใคร ถ้าอยู่ในแคนวาสของผู้ให้บริการ วันปิดก็คือวันที่ต้องเริ่มนับใหม่ แล้วโค้ดกับเทสต์ของ workflow ตัวนั้นอยู่ที่ไหน?

.

#Adduckivity #DuckOS #NeuroDivergent #SystemAwareness #AIAgents #OpenAI #AgentBuilder
