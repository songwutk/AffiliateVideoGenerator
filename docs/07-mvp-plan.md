# 07 — แผน MVP: 4 เฟส + acceptance criteria

หลักคิด: **พิสูจน์เรื่องที่แพงที่สุดและช้าที่สุดก่อน** (การอนุมัติ API) แล้วค่อยสร้างของที่สร้างได้ทุกเมื่อ (content factory)
งบ/เวลารวมที่เสนอ: ≤ 3 สัปดาห์, ≤ 10,000 บาท ก่อนตัดสินใจลงทุนต่อ

---

## เฟส 0 — พิสูจน์ว่า "โพสต์ได้" (สัปดาห์ 1) · เจ้าของ: พี่ทรงวุฒิ + `codegen`

งาน:
1. สมัคร Shopee Open Platform partner, สร้าง app ประเภท **Shopee Video Management**
2. ประกาศ IP whitelist (VPS ของเรา)
3. ส่งคำถามเป็นลายลักษณ์อักษรถึง partner support: affiliate บุคคลธรรมดาใช้ Video OpenAPI กับบัญชีตัวเองได้ไหม, เพดาน linked products/คลิป, จำนวนโพสต์/วัน
4. `codegen` เขียนสคริปต์ smoke test 1 ไฟล์: OAuth (`auth_type=user`) → upload 3-part → `get_video_upload_result` → `get_cover_list` → `edit_video_info` (caption + 1 product) → **save as draft** (ยังไม่ post)

Acceptance criteria (ทดสอบได้):
- [ ] ได้ `partner_id` + `partner_key` และ app ผ่าน review (หรือได้ sandbox credential เป็นลายลักษณ์อักษร)
- [ ] สคริปต์รันจบด้วย exit 0 และพิมพ์ `video_upload_id` จริง 1 ค่า
- [ ] `get_cover_list` คืนรายการเฟรม ≥ 3 เฟรมของคลิปทดสอบ
- [ ] draft ปรากฏในบัญชีจริง (พี่ตรวจด้วยตา) — **ยังไม่กด publish**
- [ ] token เก็บที่ `~/.config/shopee/app.env` mode 600, ไม่ปรากฏใน log/repo
- [ ] มีเอกสาร `docs/runbook-oauth.md` วิธีขอ/refresh token

จุดหยุดรอ: **publish จริง 1 คลิปต้องได้ GO จากพี่ในรอบนั้น** (ย้อนกลับไม่ได้)

## เฟส 1 — Content Factory (สัปดาห์ 2) · เจ้าของ: `codegen`

งาน: CLI เดียว `make_clip.py --product <url|item_id> --mode g2 --out <dir>` ที่ทำ:
ดึงข้อมูลสินค้า → สคริปต์ 3 บรรทัด (LLM, forced JSON) → TTS (`edge-tts`) → b-roll/ภาพสินค้า → ffmpeg รวม 24 วิ 9:16 → เขียน `clip.json` ตาม contract ใน `docs/01-architecture.md`

Acceptance criteria:
- [ ] รัน 5 คลิปจากสินค้าต่างกัน ได้ไฟล์ 1080×1920, 20–30 วิ, มีเสียง, `ffprobe` ยืนยัน
- [ ] `clip.json` ครบทุก field ตาม contract + ผ่าน JSON schema check
- [ ] ต้นทุนที่บันทึกจริง/คลิป ≤ 10 บาท (วัดจาก usage log ของ API)
- [ ] caption ผ่าน blocklist คำต้องห้าม + ไม่มีราคาในแคปชัน
- [ ] รันซ้ำ product เดิมได้ไฟล์ไม่ซ้ำกัน (คนละ hook/คนละ b-roll) — กัน duplicate content
- [ ] มี test: `pytest -q` ผ่าน, ทดสอบด้วย fixture ไม่ยิง network

## เฟส 2 — Publisher + Queue (สัปดาห์ 2–3) · เจ้าของ: `codegen` (โค้ด) / `coder` (deploy)

งาน: service เล็ก (FastAPI + SQLite ก่อน) ที่รับ `clip.json`, จัดคิว, รายงานสถานะ, มี dry-run/draft และ retry แบบ idempotent

Acceptance criteria:
- [ ] สถานะ job ตรงตาม state machine: `queued → uploaded → drafted → scheduled → published | failed`
- [ ] รัน job เดิมซ้ำ 3 ครั้ง → ไม่เกิด draft/post ซ้ำ (พิสูจน์ด้วย `video_upload_id`/`post_id` ใน DB)
- [ ] `--dry-run` ไม่เรียก API ที่เปลี่ยนสถานะ (ตรวจจาก HTTP log)
- [ ] kill switch: ตั้ง flag แล้ว job ใหม่ไม่ถูกหยิบ, job ที่ค้างถูก mark `halted`
- [ ] script deploy ขึ้น VPS + systemd unit + log rotate; restart แล้วคิวไม่หาย
- [ ] endpoint `/healthz` ตอบ 200 และรายงานจำนวน job ค้าง

## เฟส 3 — Pilot 50 คลิป + วัดผล (สัปดาห์ 3) · เจ้าของ: พี่ (บัญชี/การตัดสิน) + `codegen`

งาน: โพสต์จริง 50 คลิปจากสินค้าที่ **extra comm ≥ 20%** (คัดจาก Shopee Affiliate portal), 5–10 คลิป/วัน, เก็บข้อมูล 14 วัน

Acceptance criteria / สิ่งที่ต้องได้คำตอบ:
- [ ] ต้นทุนจริง/คลิป (จาก log) และ views/คลิป จริง
- [ ] CTR (views → คลิก affiliate) และ CVR (คลิก → ออเดอร์)
- [ ] commission รวม และ commission/คลิป
- [ ] ไม่มี warning/แบนจากแพลตฟอร์ม
- [ ] **Decision gate**: ถ้า commission/คลิป < ต้นทุน/คลิป → หยุด; ถ้าผ่าน → ไปเฟส 4 (สเกล/SaaS)

---

## Open questions (ต้องได้คำตอบก่อนเขียนสเปกproduction)

1. Shopee TH อนุมัติ app "Shopee Video Management" ให้ **บุคคลธรรมดา** ได้หรือต้องนิติบุคคล (gwserv จดทะเบียนหรือยัง)
2. จำนวน linked products สูงสุด/คลิป ผ่าน `edit_video_info`
3. ข้อจำกัดขนาด/ความยาว/bitrate ของวิดีโอที่ Shopee Video รับ (ต้องอ่าน `v2.media.init_video_upload`)
4. Rate limit: request/วินาที ต่อ app, โพสต์/วัน ต่อ user_id
5. นโยบายของ Shopee ต่อการโพสต์คลิปที่ผลิตด้วย AI ล้วน
6. ต้องแจ้ง/หัก ณ ที่จ่ายอย่างไร และออกหนังสือรับรองการหักภาษีให้ affiliate หรือไม่
7. TikTok: ถ้าจะทำด้วย มี Content Posting API ที่แนบ product anchor ได้หรือยัง (ถ้าไม่ได้ → ใช้ทาง B เฉพาะบัญชีของเรา)

## ลำดับการส่งงาน (ถ้าเปิด kanban)

| # | การ์ด | assignee | ขึ้นกับ |
|---|---|---|---|
| 1 | `สคริปต์ smoke test Shopee Video API (OAuth → upload → draft)` | codegen | เฟส 0 ข้อ 1–2 |
| 2 | `CLI make_clip (G2: product → clip 24 วิ + clip.json)` | codegen | — |
| 3 | `Publisher service + queue + idempotency + kill switch` | codegen | การ์ด 1 |
| 4 | `deploy publisher ขึ้น VPS (systemd + log + healthz)` | coder | การ์ด 3 |
| 5 | `Pilot 50 คลิป + สรุป funnel/commission` | SA + พี่ | การ์ด 2,4 |

การ์ด 1 และ 2 ทำขนานได้ (ไม่แย่ง RAM เกิน 2 worker) — ที่เหลือเรียงตามลำดับ
