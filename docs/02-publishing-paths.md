# 02 — เส้นทางการโพสต์: 3 ทาง + คำตัดสิน

โจทย์จริงที่คนในกลุ่ม Facebook ถามคือ **"จะโพสต์วิดีโอใน Shopee (พร้อมติดสินค้า affiliate) ด้วยระบบตัวเองได้ยังไง"**
คำตอบที่พบในตลาดมี 3 สาย และทุกสายมีข้อแลกเปลี่ยนชัดเจน

---

## ทาง A — Shopee Open Platform API (แนะนำ)

**หลักฐานว่าทำได้จริง:** เอกสารทางการ `Shopee Video API Integration Guide` (open.shopee.com/developer-guide/706)

ขั้นตอนจริงตามเอกสาร:

1. `v2.media.init_video_upload` → 2. `v2.media.upload_video_part` (แบ่ง part) → 3. `v2.media.complete_video_upload`
4. รอ push `video_upload_result_push` (SUCCEEDED/FAILED/CANCELLED) → ได้ `video_upload_id`
5. `v2.video.get_cover_list` เลือกเฟรมปก
6. `v2.video.edit_video_info` ใส่ caption, cover, **linked products**, post time, เปิด/ปิด stitch & duet
7. `v2.video.post_video` เผยแพร่
8. วัดผลด้วย `v2.video.get_overview_performance`, `get_metric_trend`, `get_product_performance_list` (ข้อมูลดีเลย์ ≥ 1 วัน)

ข้อกำหนดที่ต้องเตรียม (ตัดสินใจ/ทำก่อนเขียนโค้ด):

- **ต้องมี Partner account + สร้าง app ประเภท "Shopee Video Management"** — เอกสารระบุชัดว่าเฉพาะ app ประเภทนี้เท่านั้นที่เรียก Video OpenAPI ได้
- **Affiliate ใช้ `auth_type=user`** → `get_access_token` คืนเฉพาะ `user_id`; ทุก call ใช้ `user_id` เป็น common param และ **sign ต้องคำนวณจาก `user_id` ไม่ใช่ `shop_id`**
- **ต้องประกาศ IP whitelist** ใน Console → server ต้องมี IP คงที่ (VPS fix IP หรือ NAT gateway)
- มี **sandbox** (`openplatform.sandbox.test-stable.shopee.sg`) ให้ทดสอบก่อน
- Draft แก้ได้หลายครั้ง, **published แล้วแก้ไม่ได้** → flow ที่ปลอดภัยคือ "สร้าง draft ให้คนตรวจแล้วค่อย post"

ข้อดี: ถูกกติกา, สเกลได้, ไม่ต้องมีมือถือ, วัด performance ได้ในตัว, ไม่มีความเสี่ยง ban จากพฤติกรรม UI
ข้อเสีย: ต้องผ่าน app review (เวลาไม่แน่นอน), มี rate limit/IP whitelist, ยังไม่ยืนยันว่า affiliate รายบุคคลใน TH อนุมัติง่ายแค่ไหน, ไม่ครอบ TikTok

## ทาง B — Automate เว็บ (Playwright) บน Shopee Creator Center / TikTok Studio

**หลักฐาน:** `TonCD/luno-automation` (MIT) ใช้ pattern นี้จริง และระบุเหตุผลตรงๆ ว่า TikTok ไม่มี official API ที่แนบ product anchor ได้ ส่วน Shopee มี API แต่การขอ+integrate ไม่ได้เร็วกว่าการ automate UI

- Login **ไม่ automate**: ผู้ใช้ copy cookie string จาก DevTools มาใส่ครั้งเดียว (เจ้าของ repo อธิบายว่า platform ตรวจขั้น login หนักกว่าการกระทำหลังล็อกอินมาก)
- ใช้ `channel='chrome'` ขับ Chrome จริงของผู้ใช้ ไม่ใช่ Chromium ที่โหลดมาใหม่
- Batch ทำงานใน browser session เดียว, autosave batch, ข้ามคลิปที่สำเร็จแล้วเมื่อ retry
- Shopee: **ไม่รองรับ custom cover** → เลือกเฟรมจากวิดีโอเอง (API ก็ใช้ `get_cover_list` แบบเดียวกัน)
- ข้อจำกัด TikTok: ตั้ง schedule ได้สูงสุด 30 คลิป/บัญชี และล่วงหน้าไม่เกิน 30 วัน (เป็นข้อจำกัดของ TikTok ไม่ใช่ของ tool)

ข้อดี: เร็วต่อสัปดาห์, ใช้ได้ทั้ง Shopee+TikTok, ไม่ต้องรอ app review
ข้อเสีย: selector เปราะ (UI เปลี่ยน = พัง), ต้อง refresh cookie, เสี่ยงถูก flag มากกว่า API, ไม่มี SLA

## ทาง C — Automation บนมือถือจริง (ADB/Appium/AccessibilityService)

**หลักฐาน:** `alzahraramadhani/ShoFast` (MIT, Kotlin + FastAPI) ทำครบวงจรมาก — และความเห็นในโพสต์ FB ต้นทาง 2 ใน 3 เสนอทางนี้ (`scrcpy + adb + yaml พิกัด`, `automation บนมือถือ 100%`, `แกะ device id แล้วโพสต์ผ่าน python webui`)

เทคนิคที่ ShoFast ใช้ และควรลอกเฉพาะเมื่อจำเป็น:

- `AccessibilityService` ในแอป Shopee เพื่อค้นหา+ติดสินค้า 1–6 ชิ้น
- Humanized delay 1.8–4.2 วิ, jitter พิกัด ±12px, คูลดาวน์ ≥ 45 นาที/เครื่อง, โควตารายเครื่อง, ช่วงเวลาแบบ stratified random
- ตรวจ keyguard/PIN flow, overlay นับถอยหลัง + ปุ่ม STOP
- MediaStore `IS_PENDING=1→0` เผยแพร่ไฟล์ 3 วิก่อนเปิดแอป แล้วลบหลังโพสต์
- **หลักการที่เขาตั้งเอง**: ไม่แตะ cookie/private API, ไม่ scrape หน้า commission, เจอ captcha = abort ทันที (เพราะกลัวรหัส `F01`/`D01`)

ข้อดี: ได้ทุกอย่างที่แอปทำได้ (รวม anchor ที่ API ยังไม่เปิด), ใช้บัญชีไทยได้ทันที
ข้อเสีย: ต้องมีเครื่องจริง/ฟาร์ม, ดูแลเปราะ (OS update, แอป update), **ความเสี่ยงบัญชีสูงสุด**, ขัด ToS ชัดกว่าทางอื่น

---

## ตารางตัดสิน

| เกณฑ์ | A: Official API | B: Playwright UI | C: Android automation |
|---|---|---|---|
| ถูก ToS | ✅ สูงสุด | ⚠️ ขึ้นกับข้อกำหนดห้าม automate | ❌ เสี่ยงที่สุด |
| เวลาถึงวันแรกที่โพสต์ได้ | 2–6 สัปดาห์ (รอ review) | 3–7 วัน | 1–2 สัปดาห์ + ค่าเครื่อง |
| ต้นทุนต่อเนื่อง | ต่ำ (VPS) | ต่ำ | มือถือ + ไฟ + ซิม |
| ความทนต่อการเปลี่ยน UI | ✅ ไม่ได้ผลกระทบ | ❌ เปราะ | ❌ เปราะมาก |
| สเกลบัญชี | หลาย user_id | 1 cookie/บัญชี | 1 เครื่อง/บัญชี |
| ครอบ TikTok | ❌ | ✅ | ✅ |
| วัด performance | ✅ ในตัว | ❌ ต้อง scrape | ❌ |
| ความเสี่ยง ban | ต่ำ | กลาง | สูง |

## คำตัดสินของ SA

1. **ลงทุนทาง A เป็นเส้นหลัก** สำหรับ Shopee — เริ่มด้วยการยื่น app "Shopee Video Management" + ทดสอบบน sandbox ด้วย flow 3 คลิปจบ (upload → cover → edit info + linked products → post → อ่าน performance)
2. **ทาง B เป็น fallback / เครื่องมือชั่วคราว** สำหรับ (ก) ช่วงรอ review (ข) TikTok ที่ต้องมี product anchor — ใช้แบบ **draft-first** และโพสต์มือกด publish ในรอบแรก ๆ
3. **ทาง C ไม่ทำ** จนกว่าจะพิสูจน์แล้วว่า A+B ตัน และต้องยอมรับว่าบัญชีอาจถูกระงับ — ถ้าจะทำเพื่อ *ขายเป็นบริการ* ให้ลูกค้า ต้องแจ้งความเสี่ยงเป็นลายลักษณ์อักษรก่อน
4. **ห้ามใช้บริการ sign/anti-bot bypass** (เช่นตระกูล `minsign`/`x-sap-ri` ที่มีขายเป็น API key) — เป็นการหลบมาตรการรักษาความปลอดภัยของแพลตฟอร์มทั้งที่เป็นพาณิชย์ และผูกบัญชีลูกค้าไว้กับบริการนอกที่เราไม่ควบคุม

## สิ่งที่ยังไม่ยืนยัน (ต้องทดสอบก่อนเขียนสเปกเต็ม)

- Shopee TH เปิดให้ affiliate บุคคลธรรมดาสมัคร partner app ได้หรือต้องเป็นนิติบุคคล
- จำนวน linked products สูงสุดต่อคลิปผ่าน `edit_video_info` (repo/แอปอื่นบอก 1–6)
- ข้อจำกัดขนาด/ความยาว/bitrate ของวิดีโอที่ API รับ
- rate limit ต่อ app และต่อ user_id
