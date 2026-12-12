#!/usr/bin/env python3
"""unit_economics.py — คำนวณต้นทุน/จุดคุ้มทุนของธุรกิจ affiliate video

รัน:  python3 scripts/unit_economics.py
ทุกค่าตั้งต้นเป็นค่าที่ "ประกาศไว้ชัด" ไม่ใช่ความจริงสากล — แก้ได้ที่ CONFIG
ที่มาของตัวเลข: docs/06-unit-economics.md (อัตรา Shopee TH, cap 225 บาท/ออเดอร์)
"""
from __future__ import annotations

# ----------------------------------------------------------------------------
CONFIG = {
    # --- ฝั่งรายได้ (Shopee TH Affiliate, อัตรามีผล 20 เม.ย. 2569) ---
    "shopee_direct_rate": 0.02,      # 2% คำสั่งซื้อ Direct (ลูกค้าปัจจุบัน, ช่องทาง social)
    "shopee_indirect_rate": 0.006,   # 0.6% = 30% ของ direct
    "shopee_cap_thb": 225.0,         # เพดานค่าตอบแทน Shopee ต่อ 1 คำสั่งซื้อ
    "indirect_share": 0.35,          # สมมติฐาน: 35% ของออเดอร์เป็น indirect (ไม่มีข้อมูลจริง)
    "seller_extra_rate": 0.10,       # EXTRA COMM จากร้าน (0–60%, ไม่มีเพดาน) — ตั้งสมมติฐาน 10%
    "aov_thb": 500.0,                # ยอดเฉลี่ยต่อออเดอร์
    # --- ฝั่ง funnel (สมมติฐาน ต้องวัดจริง) ---
    "views_per_clip": 800,           # reach ต่อคลิป
    "ctr_to_click": 0.03,            # 3% ของคนดูคลิก
    "cvr_click_to_order": 0.02,      # 2% ของคนคลิกสั่งซื้อ
    # --- ฝั่งต้นทุน ---
    "clips_per_month": 300,          # 10 คลิป/วัน
    "cost_per_clip_cheap": 4.0,      # ตัดต่อเอง + TTS ฟรี + stock ฟรี (ค่าไฟ+API caption)
    "cost_per_clip_gen": 95.0,       # generative video (Veo/Flow-class) ~8 วิ/คลิป
    "fixed_cost_month": 3000.0,      # VPS/เน็ต/มือถือ/ChatGPT-sub รายเดือน
    "labor_hours_month": 20.0,       # เวลาคนดูแลระบบ/คลิป
    "labor_rate_thb": 250.0,         # ค่าเสียโอกาสต่อชั่วโมง
}


def commission_per_order(price: float, c: dict, extra_rate: float | None = None) -> float:
    """ค่าตอบแทนต่อ 1 ออเดอร์ (รวม indirect share + seller extra comm)"""
    extra = c["seller_extra_rate"] if extra_rate is None else extra_rate
    direct = min(price * c["shopee_direct_rate"], c["shopee_cap_thb"])
    indirect = min(price * c["shopee_indirect_rate"], c["shopee_cap_thb"])
    shopee = direct * (1 - c["indirect_share"]) + indirect * c["indirect_share"]
    seller = price * extra
    return shopee + seller


def orders_from_clips(clips: int, c: dict) -> float:
    views = clips * c["views_per_clip"]
    return views * c["ctr_to_click"] * c["cvr_click_to_order"]


def monthly(c: dict, cost_per_clip: float, extra_rate: float | None = None) -> dict:
    orders = orders_from_clips(c["clips_per_month"], c)
    rev = orders * commission_per_order(c["aov_thb"], c, extra_rate)
    content_cost = c["clips_per_month"] * cost_per_clip
    labor = c["labor_hours_month"] * c["labor_rate_thb"]
    total = content_cost + c["fixed_cost_month"] + labor
    return {
        "orders": orders,
        "revenue": rev,
        "cost_content": content_cost,
        "cost_fixed": c["fixed_cost_month"],
        "cost_labor": labor,
        "cost_total": total,
        "profit": rev - total,
        "per_clip_net": (rev - total) / c["clips_per_month"],
        "break_even_orders": total / commission_per_order(c["aov_thb"], c, extra_rate),
    }


def thb(x: float) -> str:
    return f"{x:,.0f}"


def main() -> None:
    c = CONFIG
    print("=" * 74)
    print("UNIT ECONOMICS — AI AFFILIATE VIDEO (Shopee TH)")
    print("=" * 74)
    print(f"AOV {thb(c['aov_thb'])} บาท | Shopee direct {c['shopee_direct_rate']:.1%} cap {thb(c['shopee_cap_thb'])}"
          f" | indirect share {c['indirect_share']:.0%}")

    print("\n[1] ค่าตอบแทนต่อ 1 ออเดอร์ ตาม EXTRA COMM ของร้านค้า (AOV 500 บาท)")
    print(f"{'extra comm':>11} | {'Shopee':>8} | {'seller':>8} | {'รวม/ออเดอร์':>12}")
    shopee_part = commission_per_order(c["aov_thb"], c, extra_rate=0.0)
    for extra in (0.0, 0.05, 0.10, 0.20, 0.30, 0.60):
        total = commission_per_order(c["aov_thb"], c, extra_rate=extra)
        print(f"{extra:>10.0%} | {shopee_part:>8.2f} | {c['aov_thb']*extra:>8.2f} | {total:>12.2f}")

    print("\n[2] เดือนละ 300 คลิป — สองเส้นทางต้นทุน คู่กับ extra comm 0% / 10% / 30%")
    print(f"{'เส้นทาง':<26} | {'ค่าตอบแทน/เดือน':>16} | {'ต้นทุน/เดือน':>13} | {'กำไร':>10} | {'กำไร/คลิป':>10}")
    for label, cc in (("stock/ตัดต่อเอง (4 บาท/คลิป)", c["cost_per_clip_cheap"]),
                      ("generative (95 บาท/คลิป)", c["cost_per_clip_gen"])):
        for extra in (0.0, 0.10, 0.30):
            m = monthly(c, cc, extra_rate=extra)
            tag = f"{label.split(' ')[0]} · extra {extra:.0%}"
            print(f"{tag:<26} | {thb(m['revenue']):>16} | {thb(m['cost_total']):>13} | "
                  f"{thb(m['profit']):>10} | {m['per_clip_net']:>10.1f}")

    print("\n[3] จุดคุ้มทุน: ต้องขายกี่ออเดอร์/เดือน (มีค่าใช้จ่ายคงที่+ค่าแรง)")
    print(f"{'ต้นทุน/คลิป':>12} | {'extra 0%':>10} | {'extra 10%':>10} | {'extra 30%':>10}")
    for cc in (c["cost_per_clip_cheap"], c["cost_per_clip_gen"]):
        row = [monthly(c, cc, extra_rate=e)["break_even_orders"] for e in (0.0, 0.10, 0.30)]
        print(f"{thb(cc):>12} | {row[0]:>10.1f} | {row[1]:>10.1f} | {row[2]:>10.1f}")

    print("\n[4] ต้องได้ reach เท่าไรต่อคลิปถึงจะ 'กำไร' (เส้นทางถูก, extra 30%)")
    base_cost = (c["clips_per_month"] * c["cost_per_clip_cheap"] + c["fixed_cost_month"]
                 + c["labor_hours_month"] * c["labor_rate_thb"])
    need_orders = base_cost / commission_per_order(c["aov_thb"], c, extra_rate=0.30)
    need_clicks = need_orders / c["cvr_click_to_order"]
    need_views = need_clicks / c["ctr_to_click"]
    print(f"ต้นทุนรวม/เดือน {thb(base_cost)} บาท → ต้องได้ {need_orders:.0f} ออเดอร์")
    print(f"= {need_clicks:.0f} คลิก = {thb(need_views)} views/เดือน "
          f"({thb(need_views / c['clips_per_month'])} views/คลิป)")
    print(f"สมมติฐาน funnel ปัจจุบัน: {thb(c['views_per_clip'])} views/คลิป → "
          f"{'ผ่าน' if c['views_per_clip'] >= need_views / c['clips_per_month'] else 'ไม่ผ่าน'}")

    print("\n[5] ทางเลือกที่รายได้ไม่ขึ้นกับ reach: ขายระบบให้ affiliate รายอื่น (SaaS)")
    for price in (990, 1990, 2990, 4990):
        for n in (10, 30, 100):
            print(f"  {thb(price)} บาท/เดือน × {n:>3} ราย = {thb(price * n):>9} บาท/เดือน "
                  f"({thb(price * n * 12)} บาท/ปี)")
    print("\nหมายเหตุ: ทุกตัวเลข funnel เป็น 'สมมติฐาน' — ต้องวัดจากบัญชีจริงก่อนตัดสินใจลงทุน")


if __name__ == "__main__":
    main()
