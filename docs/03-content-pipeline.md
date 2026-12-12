# 03 — Content Pipeline: ผลิตคลิปด้วย AI 3 โหมด

เลือกโหมดตาม **ต้นทุนต่อคลิป** และ **ความเสี่ยงลิขสิทธิ์** ไม่ใช่ตามความสวย

| โหมด | ต้นทุน/คลิป (ประมาณ) | เวลา/คลิป | ความเสี่ยงลิขสิทธิ์ | เหมาะกับ |
|---|---|---|---|---|
| **G1 Generative เต็มรูปแบบ** (ภาพ AI → Veo/Flow) | 60–120 บาท (ค่า credit โมเดลวิดีโอ) | 5–15 นาที | ต่ำ (ถ้าไม่ก็อปแบรนด์/คนดัง) | สินค้าที่ถ่ายเองยาก, แฟชั่น/ของใช้ |
| **G2 Hybrid UGC-style** (รูปสินค้าจริง + b-roll ฟรี + TTS) | 2–6 บาท (ค่าไฟ + API เขียนสคริปต์) | 2–4 นาที | ต่ำ–กลาง (b-roll ต้องเช็ค license) | สินค้า gadget/ของใช้ในบ้าน — **คุ้มสุดสำหรับปริมาณ** |
| **G3 Remix คลิปคนอื่น** (yt-dlp + FFmpeg scrub) | ~0 บาท | 1 นาที | **สูง — ละเมิดลิขสิทธิ์** | ใช้ได้เฉพาะคลิปที่เราได้สิทธิ์/ของเราเอง |

> **คำตัดสิน:** เริ่มที่ **G2** เป็นแกน (ต้นทุนต่อคลิปถูกจนทดลองได้ 300 คลิป/เดือน) ใช้ **G1** เฉพาะสินค้าที่มี margin สูงจริง (extra comm ≥ 20%) และ **ไม่ใช้ G3 เป็นโมเดลธุรกิจ** — ShoFast ทำเรื่องนี้ละเอียดถึงขั้น strip metadata + micro-mutation เพื่อให้ fingerprint ไม่ซ้ำ ซึ่งพิสูจน์ว่ามันได้ผลทางเทคนิค แต่นั่นคือการหลบระบบตรวจจับ content ของแพลตฟอร์ม และยังเป็นงานของคนอื่น

## G1: product → keyframe → video

Pipeline ที่ `syarief02/gemini-flow` ทำ (และควรลอก):

1. `scrape_product.py` — ตาม short link → หน้า product, ดึง title/สเปก/สี/รีวิว, โหลดรูปเป็น JPG ความละเอียดสูง, เซฟ `output/<ts>/product_info.json`
2. `generate_prompts.py` (LLM) — คืน JSON: 3 keyframe prompts (9:16), 3 video prompts (8 วิ), caption + hashtag, prompt เพลง
3. สร้าง 3 keyframe: **Front (hook)** → **Side/3-4 profile (โชว์สินค้า)** → **Over-the-shoulder (CTA)** — อ้างเฟรมก่อนหน้าเพื่อคุม character consistency
4. Veo/Flow: image-to-video 8 วิ/ช็อต, ระบุกล้อง (slow zoom-in / slow pan / subtle slow-mo), สั่ง **no text overlay, no watermark**, ระบุภาษาพากย์ให้ชัด
5. รวม 3 ช็อต + เพลง + แคปชัน → ffmpeg

จุดที่พลาดบ่อย: prompt ที่ไม่ระบุ aspect ratio/duration/ภาษา แล้วได้ผลลัพธ์แก้ไม่คุ้ม; character consistency พังเมื่อไม่ reference เฟรมก่อนหน้า

## G2: b-roll + TTS (โหมดหลักที่แนะนำ)

- สคริปต์ 3 บรรทัด: **Hook (0–3 วิ) → Problem/Proof (3–18 วิ) → CTA (18–24 วิ)**
- TTS: `edge-tts` (ฟรี, เสียงไทยใช้ได้) — ตรวจการอ่านตัวเลข/ชื่อแบรนด์ด้วยหูทุกครั้ง
- b-roll: stock ฟรี (Pexels ตามที่ `SaarD00/AI-Youtube-Shorts-Generator` ใช้) หรือคลิปที่เราถ่ายเองจากร้าน — สินค้าจริงให้ภาพสินค้าจริงดีกว่า stock
- ประกอบด้วย ffmpeg: normalize ความดัง, ใส่ subtitle (hard-sub เพิ่ม retention), ตั้ง `-r 30 -pix_fmt yuv420p -movflags +faststart`

ffmpeg ที่ใช้จริง (ตัวอย่างต่อช็อต + รวม):

```bash
# 1) normalize แต่ละคลิปให้ 1080x1920 30fps
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
       -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -an seg_01.mp4

# 2) ต่อคลิป + เสียงพากย์ + เพลง (duck เพลงลง)
ffmpeg -f concat -safe 0 -i list.txt -i voice.wav -i bgm.mp3 \
  -filter_complex "[2:a]volume=0.18[bg];[1:a][bg]amix=inputs=2:duration=first[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 21 -pix_fmt yuv420p -movflags +faststart final.mp4
```

## QC ก่อนส่งเข้า publisher (ต้องผ่านทุกข้อ ไม่งั้น reject)

- [ ] 1080×1920, 9:16, 20–30 วิ, ไม่มี watermark แอปอื่น/โลโก้คู่แข่ง
- [ ] เสียงพากย์ดังชัด, ไม่มีคำต้องห้าม (ราคา/คำอวดอ้างสุขภาพ/การันตีรายได้) ตาม policy แพลตฟอร์ม
- [ ] ปก (cover) เลือกเฟรมที่เห็นสินค้าชัด ไม่ใช่เฟรมเบลอ/Transition
- [ ] caption ≤ limit ของแพลตฟอร์ม, hashtag 4–6 ตัวตาม 3 ชั้น, **ไม่ใส่ `#fyp` `#viral`**
- [ ] product_ref ตรงกับสินค้าจริงในลิงก์ (เช็ค item id ไม่ใช่แค่ชื่อ)
- [ ] ถ้าเป็นภาพ/เสียง AI ล้วน → เปิด label "AI-generated" ตามที่แพลตฟอร์มกำหนด
- [ ] ลิขสิทธิ์: เอกสิทธิ์ภาพ/เพลง/b-roll ที่ใช้ เก็บที่มาไว้ใน `rights.json` ต่อคลิป

## ต้นทุนจริงต่อเดือน (โหมด G2, 300 คลิป)

- ค่า API เขียนสคริปต์/แคปชัน: ~1,000–1,500 บาท (LLM ราคาถูก, 300 คลิป × ~10 คำขอ)
- TTS: 0 (edge-tts) หรือ ~500–1,500 ถ้าใช้เสียง premium
- b-roll/เพลง: 0 ถ้าใช้ฟรี
- ไฟ+VPS: ~1,500–3,000
- **รวม ~2,500–6,000 บาท/เดือน** → ใช้ตัวเลขนี้ใน `scripts/unit_economics.py` (`cost_per_clip_cheap`)

ตัวเลขชุดนี้เป็น **ประมาณ** จากราคา listing ของบริการในตลาด ไม่ใช่ใบเสร็จจริง — ต้องแทนที่ด้วยต้นทุนจริงหลังรัน Pilot 1 สัปดาห์
