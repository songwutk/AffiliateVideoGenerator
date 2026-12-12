# 01 — สถาปัตยกรรม 3 ชั้น

ระบบไม่ควรเป็นสคริปต์ก้อนเดียว เพราะแต่ละชั้นมีอัตราการเปลี่ยนและความเสี่ยงไม่เท่ากัน

```
[ชั้น 1] CONTENT FACTORY                    [ชั้น 2] PUBLISHER                 [ชั้น 3] RISK & MEASURE
สินค้า/ลิงก์ → สคริปต์ → วิดีโอ → แคปชัน  →  อัปโหลด + ติดสินค้า + ตั้งเวลา  →  โควตา/คูลดาวน์/ตรวจผล
(เปลี่ยนบ่อย, ต้นทุนผันแปร)                  (แตะ platform, เสี่ยง ban)          (ต้องมีก่อนสเกล)
```

## ชั้น 1 — Content Factory (ทำบน PC/server ฟรี ความเสี่ยงต่ำ)

| ขั้น | เครื่องมือ | หมายเหตุ |
|---|---|---|
| ดึงข้อมูลสินค้า | Playwright/requests ต่อหน้า product หรือ Shopee Affiliate link | เก็บ title, ราคา, จุดขาย, รูป — ใช้ `product_info.json` เป็น contract |
| เขียนสคริปต์/hook | LLM (Gemini/DeepSeek/Claude ตามที่ทีมใช้) | ต้อง forced JSON output เพื่อให้ pipeline ต่อได้ |
| ภาพ/วิดีโอ | Imagen/Gemini image → Veo/Flow, หรือ b-roll + TTS | 8 วิ/ช็อต × 2–3 ช็อต + ต่อด้วย ffmpeg |
| เสียง/เพลง | `edge-tts` (ฟรี) / Suno (เพลง) | ระวังลิขสิทธิ์เพลงถ้าใช้ commercial |
| ประกอบ | ffmpeg (`yuv420p`, `-movflags +faststart`, 9:16) | ต้อง re-encode ทุกครั้งที่รวมช็อต |
| แคปชัน/แฮชแท็ก | LLM + template 3 ชั้น (ดู `08-prompt-library.md`) | ห้ามใส่ราคาในแคปชัน TikTok (policy) |

**Output contract** ที่ควรบังคับ (ให้ชั้น 2 ทำงานง่าย):

```json
{
  "asset_path": "/data/out/2026-12-12/clip_001.mp4",
  "duration_s": 24,
  "caption": "...",
  "hashtags": ["#..."],
  "product_refs": ["<shopee item id หรือชื่อค้น>"],
  "cover_frame_s": 2,
  "account_id": "acc_01",
  "risk_flags": []
}
```

## ชั้น 2 — Publisher (ชั้นที่ต้องเลือกเส้นทางให้ดี)

รายละเอียดเต็มอยู่ที่ `docs/02-publishing-paths.md` สรุปสถาปัตยกรรมภายใน:

- **Queue + Scheduler**: 1 คลิป = 1 job มีสถานะ `queued → uploaded → drafted → scheduled → published | failed`
- **Idempotency**: เก็บ `post_id`/`video_upload_id` ต่อ job → retry ไม่โพสต์ซ้ำ (บทเรียนจาก `luno-automation` และ `bridgemekong/shopee-skill`)
- **Per-account quota**: จำนวนคลิป/วัน + ช่วงเวลา + คูลดาวน์ขั้นต่ำ ต่อบัญชี (ไม่ใช่ต่อระบบ)
- **Dry-run ก่อน live เสมอ**: สร้าง draft → คนตรวจ 1 ครั้ง → ค่อย publish (API รองรับ draft; UI ก็มี Save as draft)

## ชั้น 3 — Risk & Measure

- **Kill switch** ระดับ job และระดับบัญชี (เจอ captcha/ยืนยันตัวตน = หยุดทันที ไม่ retry อัตโนมัติ)
- **Audit log**: ใคร/เมื่อไร/โพสต์อะไร/ด้วยเส้นทางไหน — จำเป็นทั้งเพื่อ debug และเพื่อตอบ platform ถ้าถูกถาม
- **Metric ที่ต้องเก็บ**: views, CTR, add-to-cart, orders, commission/คลิป → ใช้ตัดสินว่าโหมดผลิตไหนคุ้ม (ป้อนกลับเข้า `scripts/unit_economics.py`)
- **ห้าม** scrape หน้า commission/ยอดเงินด้วย automation (ทั้ง API และ UI) — ขอจาก report ทางการเท่านั้น

## Non-functional ที่ต้องกำหนดตั้งแต่ต้น

| เรื่อง | เป้า |
|---|---|
| Throughput | 20–50 คลิป/วัน/บัญชี (กำหนดโดยโควตาปลอดภัย ไม่ใช่ขีดจำกัดระบบ) |
| เวลาต่อคลิป (ชั้น 1) | ≤ 3 นาที (โหมด b-roll) / ≤ 10 นาที (โหมด generative) |
| Storage | ~3–8 MB/คลิป 24 วิ → เก็บ 60 วันแล้วลบ (ต้นทุน object storage) |
| Backup | metadata ใน DB, ไฟล์คลิปไม่ต้อง backup (สร้างใหม่ได้) |
| Security | token/cookie เก็บนอก repo, `chmod 600`, ห้าม log เนื้อ token |
