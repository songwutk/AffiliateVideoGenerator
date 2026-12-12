# 04 — Repo Survey: ใครทำอะไรไว้แล้ว (ตรวจ 12 ธ.ค. 2026)

วิธีตรวจ: `gh api "repos/<owner>/<repo>"` สำหรับ metadata และ `gh api repos/<owner>/<repo>/readme --jq .content | base64 -d` สำหรับ README ต้นฉบับ (ไม่เก็บ README ของคนอื่นลง repo นี้ เพราะ license ต่างกัน)
ตัวเลข stars/license คือค่าที่ API คืน ณ วันตรวจ — ใช้ประกอบการตัดสินใจ ไม่ใช่ตัวชี้คุณภาพ

## กลุ่ม 1 — โพสต์ขึ้น Shopee/TikTok (ชั้นที่ยากที่สุด)

| Repo | Stack | ☆ | License | ทำอะไร | หยิบอะไรไปใช้ |
|---|---|---|---|---|---|
| `alzahraramadhani/ShoFast` | Kotlin (AccessibilityService) + FastAPI + PG | 2 | MIT | Shopee Affiliate Video automation ครบวงจร: โหลดคลิป TikTok, scrub fingerprint ด้วย FFmpeg, caption Gemini, scheduler รายเครื่อง, ติดสินค้า 1–6 ชิ้นในแอป Shopee | **แม่แบบชั้น 3 (risk)**: โควตารายเครื่อง, คูลดาวน์ ≥45 นาที, jitter, abort เมื่อเจอ captcha; โครง DB/สถานะงาน |
| `TonCD/luno-automation` | Electron + React + FastAPI + Playwright | 3 | MIT | Bulk-post คลิป + product link ไป TikTok และ Shopee Video จากแอป desktop, cookie login, save-as-draft, retry ที่ไม่โพสต์ซ้ำ | **แม่แบบชั้น 2 ทาง B**: โครง backend แยกจาก UI, idempotent retry, draft-first, ข้อจำกัด 30 คลิป schedule/30 วันของ TikTok |
| `etomun/tokvideo` | Python + Playwright + Appium | 12 | ไม่มี license | Scrape คลิป TikTok (Playwright) + อัปโหลด Shopee Video (Appium) | ไอเดียการใช้ Appium แทน ADB ดิบ (อ่านเท่านั้น — ไม่มี license ห้ามลอกโค้ด) |
| `cvsz/zsp-aitool` | full-stack SaaS | 3 | — | SaaS workflow ของ Shopee Affiliate: เก็บข้อมูลสินค้า → สร้างคอนเทนต์ | ไอเดียโครง SaaS ถ้าจะขายเป็นบริการ |
| `JuamVictorTeles/shopee-video-publisher` | Flask + Shopee Open API | 0 | ไม่มี | OAuth (`auth_type=user`) → MediaSpace upload (init→parts→complete) → `v2.video/post_video` → ติดสินค้า ≤6 | **ยืนยันว่า flow API ตามเอกสารทำงานได้จริง** + ลำดับ call ที่ถูก |
| `bridgemekong/shopee-skill` | Python stdlib CLI + skill | 1 | MIT | สร้าง tracked link, เขียนแคปชันไทย/อังกฤษ, คิวงาน, cron `tasks.py due`, โพสต์ TikTok/IG/FB/X/Telegram, dry-run เป็นค่าเริ่มต้น | **แม่แบบ CLI + state/idempotency**: dry-run ก่อน live, รันซ้ำไม่โพสต์ซ้ำ, credential อยู่นอก repo (`~/.shopee-skill`, chmod 600) |
| `minmin2402/shopeeapi` | native DLL + 7 language wrappers | 3 | NOASSERTION (พาณิชย์) | SDK sign `x-sap-ri`/`af-ac-enc-sz-token` ครอบ 8 ภูมิภาค (รวม TH) + Shopee Affiliate APIs | ⚠️ **ไม่ใช้** — เป็นบริการข้าม anti-bot ต้องซื้อ key; เก็บไว้เป็น "แผนที่ความเสี่ยง" ว่าในตลาดมีของแบบนี้ |

## กลุ่ม 2 — ผลิตวิดีโอ (ชั้น 1)

| Repo | Stack | ☆ | License | ทำอะไร | หยิบอะไรไปใช้ |
|---|---|---|---|---|---|
| `syarief02/gemini-flow` | Python + Playwright + Gemini + Flow/Veo | 11 | ใช้เชิงพาณิชย์ได้ (ตาม README) | TikTok Shop link → 3 keyframe (9:16) → 3 video prompt 8 วิ → caption SEO + เพลง Suno | **แม่แบบ G1 ครบสุด**: โครง `product_info.json`, กฎ prompt (ระบุ duration/aspect/ภาษา/no watermark), กรอบ hashtag 3 ชั้น |
| `SaarD00/AI-Youtube-Shorts-Generator` | Python + Gemini + edge-tts + Pexels + FFmpeg | 294 | — | Faceless shorts: สคริปต์ → เสียง → b-roll 2 คลิป/ฉาก → ffmpeg ต่อ + transition | **แม่แบบ G2**: dual-visual A/B split, edge-tts, ffmpeg flags กันไฟล์เสีย (`yuv420p`, `faststart`) |
| `SamurAIGPT/AI-Faceless-Video-Generator` | Python/Node | 554 | — | สคริปต์ → เสียง → talking face | ไอเดีย avatar/presenter (ระวัง: talking-head AI มีปัญหาความน่าเชื่อถือ/นโยบาย) |
| `rediumvex/ai-video-generator-claude` | Claude skills (prompt only) | 530 | — | คลัง prompt สร้างวิดีโอระดับ studio (Seedance/Higgsfield): hook, demo, viral | คลัง prompt ไปเทียบกับ `08-prompt-library.md` |
| `45ck/content-machine` | npm CLI + flows | 21 | — | script → short video (TikTok/Reels/Shorts) เป็น CLI | ไอเดียการทำ pipeline เป็นคำสั่งเดียว (`generate-short`) |
| `Alex-safari/AI-Product-Video-Generator-Using-Veo-3.1-n8n-` | n8n + Veo 3.1 | 16 | — | รูปสินค้า 1 รูป → คลิปโปรโมทอัตโนมัติ | ไอเดีย flow แบบ no-code สำหรับส่งมอบให้ลูกค้า |

## กลุ่ม 3 — ควบคุมมือถือ (ชั้น 2 ทาง C)

| Repo | Stack | ☆ | License | ทำอะไร | หยิบอะไรไปใช้ |
|---|---|---|---|---|---|
| `ghost-in-the-droid/android-agent` | Python + ADB/WDA + MCP (66 tools) | 444 | — | ให้ AI agent คุมมือถือ Android/iOS ผ่าน ADB, มี skill ต่อแอป, สเกลเป็น phone farm | ถ้าต้องทำทาง C: ใช้เป็น layer สั่งงานแทนเขียน ADB เอง (ประเมิน license ก่อนใช้เชิงพาณิชย์) |
| `masterFuf/taktik-bot` | Python + real devices | 187 | — | IG/TikTok automation บนเครื่องจริง (likes/follow/DM) | ตัวอย่างสถาปัตยกรรม device farm + คิวงาน |

## ข้อสรุปที่ได้จากการอ่าน repo

1. **ทุกคนเจอปัญหาเดียวกัน**: official API ครอบไม่ครบ (TikTok ไม่มี product anchor; Shopee มีแต่ต้องผ่าน app review) → จึงมี 3 สายทางที่ `02-publishing-paths.md` สรุป
2. **ทุกคนที่ทำจริงจังลงเอยที่ "แยกชั้น"**: content production ออกจาก publishing ออกจาก scheduling/risk — ไม่มีใครทำสคริปต์ก้อนเดียวแล้วรอด
3. **สิ่งที่ repo ดัง ๆ ทำถูกและเราต้องลอก**: dry-run/draft ก่อน live, idempotent retry, credential นอก repo, ไม่ automate ขั้น login, abort เมื่อเจอ captcha
4. **สิ่งที่ repo ดัง ๆ ทำและเราไม่ควรลอก**: strip metadata + micro-mutation เพื่อให้ fingerprint ไม่ซ้ำ (= หลบตัวตรวจจับ), ใช้คลิปคนอื่นเป็นวัตถุดิบ, ใช้ DLL sign ข้าม anti-bot
