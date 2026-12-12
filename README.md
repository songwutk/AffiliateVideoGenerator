# AffiliateVideoGenerator — KM: ใช้ AI ทำวิดีโอหารายได้แบบ Affiliate

KM นี้ตอบคำถามว่า **"จะสร้างระบบผลิต + โพสต์วิดีโอ affiliate ด้วย AI เองได้อย่างไร ขายได้จริงไหม และเสี่ยงอะไร"**
เน้นตลาดไทย (Shopee Affiliate TH) และเทียบกับของต่างประเทศที่มีคนทำขายอยู่แล้ว

> จัดทำโดย SA (Hermes) — 12 ธ.ค. 2026 · ทุกตัวเลข/ลิงก์ใน KM นี้ตรวจจากต้นทาง ณ วันเดียวกัน
> ตัวเลขที่ไม่มีแหล่งอ้างอิงจะเขียนกำกับว่า **"สมมติฐาน"** เสมอ

## อ่านอะไรก่อน (3 นาที)

1. `docs/02-publishing-paths.md` — **หัวใจของงานนี้**: โพสต์ยังไงให้ไม่โดนแบน
2. `docs/06-unit-economics.md` — ตัวเลขบอกว่าเกมนี้คุ้มหรือไม่คุ้ม
3. `docs/07-mvp-plan.md` — ถ้าจะลงมือ ทำอะไรก่อน

## ข้อสรุปที่ตัดสินแล้ว (TL;DR)

- **ชั้นที่ยากไม่ใช่การทำวิดีโอ แต่คือการโพสต์** — การผลิตคลิปด้วย AI ตอนนี้เป็น commodity (Veo/Flow/Imagen + ffmpeg) ส่วนการเอาคลิปขึ้น Shopee Video พร้อมติด product 1–6 ชิ้น คือจุดที่คนทั้งกลุ่ม Facebook ถามหากัน
- **มี API ทางการแล้ว**: `v2.media.*` (upload) + `v2.video.*` (edit info / post) บน Shopee Open Platform, Affiliate ใช้ `auth_type=user` → **เส้นทางหลักที่ควรลงทุน** เพราะถูกกติกาและสเกลได้ ไม่ต้องมีมือถือเป็นฟาร์ม
- **Playwright ยิงเว็บ UI = ทางสำรองที่เร็วที่สุด** (มี repo ทำขายแล้ว) แต่เปราะเมื่อ UI เปลี่ยน และเสี่ยงถูก flag มากกว่า API
- **Automation บนมือถือ (ADB/scrcpy/AccessibilityService) = ทางเลือกสุดท้าย** — ได้ผลแต่ความเสี่ยงบัญชีสูงสุด และต้องดูแลเครื่องจริง
- **คณิตศาสตร์ไม่เข้าข้างเกม 2%**: Shopee TH จ่าย 2% direct / 0.6% indirect เพดาน 225 บาท/ออเดอร์ → กำไรจริงมาจาก **EXTRA COMM ของร้านค้า (สูงสุด 60%, ไม่มีเพดาน)** ไม่ใช่จาก Shopee
- **ทางออกที่ margin ดีกว่าการเป็น affiliate เอง = ขายระบบ/บริการติดตั้งให้ affiliate รายย่อย** (SaaS 990–4,990 บาท/เดือน) ซึ่งเป็นจุดแข็งของ gwserv อยู่แล้ว
- **ข้อห้ามที่ต้องยึด**: ห้าม repost คลิปคนอื่นเป็นแกนหลัก (ลิขสิทธิ์), ห้ามใช้บริการ sign/`x-sap-ri` ที่ bypass anti-bot ของ Shopee, ห้าม automate ขั้น login

## แผนที่เอกสาร

| ไฟล์ | เนื้อหา |
|---|---|
| `docs/01-architecture.md` | สถาปัตยกรรม 3 ชั้น (Product → Publish → Risk/Measure) และ data flow |
| `docs/02-publishing-paths.md` | 3 เส้นทางโพสต์ + ตารางเปรียบเทียบ + คำตัดสิน (API ก่อน, UI รอง, มือถือสุดท้าย) |
| `docs/03-content-pipeline.md` | ผลิตคลิป 3 โหมด, ffmpeg ที่ใช้จริง, QC ก่อนโพสต์ |
| `docs/04-repo-survey.md` | 14 repo ที่ศึกษาจริง + หยิบอะไรไปใช้ + license |
| `docs/05-risk-tos-legal.md` | ToS, ความเสี่ยงบัญชี, PDPA, ภาษี, ลิขสิทธิ์ |
| `docs/06-unit-economics.md` | ค่าคอมจริงของ Shopee TH + ต้นทุน/คลิป + จุดคุ้มทุน (ผลรันจริง) |
| `docs/07-mvp-plan.md` | แผน 4 เฟส + acceptance criteria + ใครทำงานไหน |
| `docs/08-prompt-library.md` | คลัง prompt: hook / keyframe / video / caption / hashtag |
| `scripts/unit_economics.py` | โมเดลต้นทุน–กำไร รันได้ (`python3 scripts/unit_economics.py`) |
| `sources/` | บันทึกต้นทาง (โพสต์ Facebook, ตารางค่าคอม) — ห้ามแก้ ยกเว้น append |

## ข้อจำกัดของ KM นี้ (อ่านก่อนเอาไปใช้)

- โพสต์ต้นทาง `facebook.com/share/p/193aUhudgd/` อยู่ในกลุ่มปิด **Antigravity Thailand** — อ่านได้ 3 จาก 10 ความเห็น (ที่เหลืออยู่หลัง login wall) จึงใช้เป็น "เสียงตลาด" ไม่ใช่ข้อมูลอ้างอิงเต็ม
- ยัง**ไม่ได้ยืนยันด้วยบัญชีจริง**ว่า (ก) Shopee TH อนุมัติ app ประเภท *Shopee Video Management* ให้ affiliate รายบุคคลเร็ว/ยากแค่ไหน (ข) จำนวนสินค้าสูงสุดต่อคลิปผ่าน API (ตัวเลข 6 ชิ้นมาจากแอป/รีโปอื่น) — อยู่ใน open questions ของ `docs/07-mvp-plan.md`
- อัตราค่าคอมเปลี่ยนได้ทุกไม่กี่เดือน (ล่าสุดมีผล 20 เม.ย. 2569) → ก่อนตัดสินใจลงทุน ให้ตรวจ `help.shopee.co.th` ซ้ำ
