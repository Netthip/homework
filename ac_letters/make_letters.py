#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
สร้างหนังสือ "ขอเข้าดำเนินการล้างทำความสะอาดเครื่องปรับอากาศ" เป็นไฟล์ PDF

รูปแบบหน้ากระดาษ ฟอนต์ และตำแหน่งทุกบรรทัด ถอดมาจากไฟล์ต้นฉบับ clean_air_1.pdf
(ฟอนต์ TH Sarabun ขนาด 14.04 pt / กระดาษ Letter / ขอบซ้าย-ขวา 90-522 pt)
เปลี่ยนเฉพาะ "วันที่" กับ "สถานที่" ตามตาราง JOBS ด้านล่าง

วิธีใช้ :  python3 make_letters.py         # สร้างไฟล์ทั้งหมดลงในโฟลเดอร์ out/
แก้ชื่อสถานที่หรือวันที่ ให้แก้ที่ตาราง JOBS แล้วสั่งรันใหม่
"""

from pathlib import Path

from fpdf import FPDF

BASE = Path(__file__).resolve().parent
REG = BASE / "fonts" / "THSarabunPSK.ttf"
BOLD = BASE / "fonts" / "THSarabunPSK-Bold.ttf"
OUT = BASE / "out"

# ---------------------------------------------------------------- ตารางงาน --
# (วันเริ่ม, วันสุดท้าย หรือ None ถ้าทำวันเดียว, สถานที่)
# วันที่ = (พ.ศ., เดือน, วัน)
JOBS = [
    ((2569,  9, 28), (2569, 9, 29), "อาคารดนตรี-ใหม่"),
    ((2569,  9, 30), None,          "คณะพญาไท"),
    ((2569, 10,  1), None,          "คณะจิตรลดา"),
    ((2569, 10,  2), None,          "คณะผู้บังคับการ"),
    ((2569, 10,  5), None,          "คณะดุสิต"),
    ((2569, 10,  1), None,          "อาคารทวีปัญญา"),
    ((2569, 10,  6), (2569, 10, 7), "อัศวพาหุ"),
    ((2569, 10,  7), None,          "สมาคมนักเรียนเก่า"),
    ((2569, 10,  8), (2569, 10, 9), "คณะสราญรมย์"),
    ((2569, 10,  9), None,          "บ้านพักรับรอง"),
]

# ------------------------------------------------------------ ค่าคงที่หน้ากระดาษ --
PW, PH = 612.0, 792.0          # Letter
LEFT, RIGHT, INDENT = 90.024, 522.0, 126.02
SIZE = 14.04
LINE = 18.2                     # ระยะบรรทัดในย่อหน้าเดียวกัน
SIGN_X = 414.07                 # ตำแหน่งบล็อกลงชื่อ
DATE_RIGHT = 515.28             # ขอบขวาของวันที่มุมขวาบน

NB = "\x00"                     # เครื่องหมายภายใน = ช่องว่างที่ห้ามตัดบรรทัด

THAI_MONTHS = {
    1: "มกราคม", 2: "กุมภาพันธ์", 3: "มีนาคม", 4: "เมษายน",
    5: "พฤษภาคม", 6: "มิถุนายน", 7: "กรกฎาคม", 8: "สิงหาคม",
    9: "กันยายน", 10: "ตุลาคม", 11: "พฤศจิกายน", 12: "ธันวาคม",
}


def thai_num(n) -> str:
    """แปลงเลขอารบิกเป็นเลขไทย"""
    return str(n).translate(str.maketrans("0123456789", "๐๑๒๓๔๕๖๗๘๙"))


def full_date(d) -> str:
    """(2569, 9, 28) -> '๒๘ กันยายน ๒๕๖๙'"""
    y, m, day = d
    return f"{thai_num(day)} {THAI_MONTHS[m]} {thai_num(y)}"


def date_phrase(start, end) -> str:
    """ข้อความวันที่ในเนื้อหนังสือ (วันเดียว / ช่วงวัน / ข้ามเดือน)"""
    if end is None or end == start:
        return full_date(start)
    if start[0] == end[0] and start[1] == end[1]:
        return f"{thai_num(start[2])}-{thai_num(end[2])} {THAI_MONTHS[start[1]]} {thai_num(start[0])}"
    if start[0] == end[0]:
        return (f"{thai_num(start[2])} {THAI_MONTHS[start[1]]} - "
                f"{thai_num(end[2])} {THAI_MONTHS[end[1]]} {thai_num(start[0])}")
    return f"{full_date(start)} - {full_date(end)}"


class Letter(FPDF):
    """ตัวช่วยวางข้อความโดยอ้างเส้นฐาน (baseline) ในระบบพิกัดของ PDF"""

    def __init__(self):
        super().__init__(unit="pt", format=(PW, PH))
        self.set_auto_page_break(False)
        self.set_margins(0, 0, 0)
        self.add_font("THS", "", REG)
        self.add_font("THS", "B", BOLD)
        self.set_text_shaping(True)
        self.add_page()

    def width(self, s, style=""):
        self.set_font("THS", style, SIZE)
        return self.get_string_width(s.replace(NB, " "))

    def put(self, x, y, s, style="", spacing=0.0):
        self.set_font("THS", style, SIZE)
        if spacing:
            self.set_char_spacing(spacing)
        self.text(x, PH - y, s.replace(NB, " "))
        if spacing:
            self.set_char_spacing(0)

    def put_right(self, xr, y, s, style=""):
        self.put(xr - self.width(s, style), y, s, style)

    def _spacing_to_fill(self, x, s, style):
        """หาค่าระยะห่างตัวอักษรที่ทำให้บรรทัดยาวชนขอบขวาพอดี (จัดชิดขอบแบบ Word)"""
        s = s.replace(NB, " ")
        self.set_font("THS", style, SIZE)
        w0 = self.get_string_width(s)
        self.set_char_spacing(1.0)
        w1 = self.get_string_width(s)
        self.set_char_spacing(0)
        glyphs = round(w1 - w0)                 # จำนวน glyph หลังจัดรูปอักษร
        if glyphs < 2:
            return 0.0
        return max(0.0, (RIGHT - x - w0) / glyphs)

    def paragraph(self, y, text, first_x=INDENT, cont_x=LEFT, justify=False):
        """ตัดบรรทัดที่ช่องว่างแบบเดียวกับ Word แล้ววาดทีละบรรทัด
        คืนค่าเส้นฐานของบรรทัดสุดท้าย"""
        lines, line, x = [], "", first_x
        for word in text.split(" "):
            trial = word if not line else line + " " + word
            if line and x + self.width(trial) > RIGHT:
                lines.append((x, line))
                line, x = word, cont_x
            else:
                line = trial
        lines.append((x, line))

        for i, (lx, ltext) in enumerate(lines):
            last = i == len(lines) - 1
            spacing = 0.0 if (last or not justify) else self._spacing_to_fill(lx, ltext, "")
            self.put(lx, y, ltext, spacing=spacing)
            if not last:
                y -= LINE
        return y


def build(path, start, end, place):
    header_date = full_date(start)          # วันที่มุมขวาบน = วันแรกที่เข้าพื้นที่
    body_date = date_phrase(start, end)

    p = Letter()

    # ---- หัวจดหมาย ----
    p.put(LEFT, 707.62, "ร้านอาทิตย์แอร์", "B")
    p.put(LEFT, 689.38, "เอื้ออาทร ๕/๒ เลขที่ ๖๐/๒๗ ถนนวิทยุ ต.คลองห้า อ.คลองหลวง", "B")
    p.put(LEFT, 671.26, "จ.ปทุมธานี ๑๒๑๒๐ โทร ๐๙๔๙๗๖๔๘๔๑", "B")
    p.put_right(DATE_RIGHT, 671.26, header_date, "B")

    p.set_line_width(0.75)
    p.line(89.35, PH - 644.72, 518.8, PH - 643.47)

    # ---- เรื่อง / เรียน ----
    p.put(LEFT, 614.86, "เรื่อง")
    p.put(INDENT, 614.86, f"ขอเข้าดำเนินการล้างทำความสะอาดเครื่องปรับอากาศ ณ {place}")
    p.put(LEFT, 586.66, "เรียน")
    p.put(INDENT, 586.66, "ผู้อำนวยการฝ่ายอาคาร")

    # ---- เนื้อหา ----
    p.paragraph(558.46,
                "เนื่องจากทางร้านอาทิตย์แอร์ได้ทำใบเสนอราคาเพื่อล้างเครื่องปรับอากาศชนิด "
                "Split Type และ Wall Type และได้รับมอบหมายให้ทำการปฏิบัติงานล้างทำความสะอาด")

    # วันที่ผูกด้วย NB เพื่อไม่ให้ถูกตัดกลางวันที่ (เหมือนต้นฉบับ)
    last = p.paragraph(511.99,
                       "ร้านอาทิตย์แอร์จึงขอเข้าดำเนินการล้างทำความสะอาดเครื่องปรับอากาศ "
                       f"ณ {place.replace(' ', NB)} ในวันที่ {body_date.replace(' ', NB)} "
                       "ตามเวลาที่เจ้าหน้าที่ของท่านกำหนด",
                       justify=True)

    # ถ้าย่อหน้ายาวกว่าต้นฉบับ ให้เลื่อนส่วนท้ายลงตามจำนวนบรรทัดที่เพิ่ม
    shift = 493.87 - last

    # ---- ท้ายหนังสือ ----
    p.put(INDENT, 447.43 - shift, "จึงเรียนมาเพื่อโปรดทราบ")
    p.put(SIGN_X, 401.11 - shift, "ขอแสดงความนับถือ")
    for i in range(50):                                  # เส้นประสำหรับลงนาม
        p.rect(378.07 + 2.88 * i, PH - (364.13 - shift), 1.44, 0.48, style="F")
    p.put(SIGN_X, 346.49 - shift, "( นายอาทิตย์ สายขุน )")

    p.output(str(path))


def main():
    OUT.mkdir(exist_ok=True)
    for i, (start, end, place) in enumerate(JOBS, 1):
        path = OUT / f"clean_air_{i:02d}.pdf"
        build(path, start, end, place)
        print(f"{path.name}  {date_phrase(start, end):<28s} {place}")


if __name__ == "__main__":
    main()
