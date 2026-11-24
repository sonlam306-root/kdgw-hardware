"""PDF hướng dẫn hàn: sơ đồ vị trí linh kiện + bảng linh kiện + phụ kiện."""
import json, re, collections
from reportlab.lib.pagesizes import A3, A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVC", FD + "DejaVuSansCondensed.ttf"))
data = json.load(open("/tmp/asm.json"))
P = ParagraphStyle("p", fontName="DV", fontSize=8, leading=10)
PB = ParagraphStyle("pb", fontName="DVB", fontSize=8, leading=10, textColor=colors.white)

CONN = {
    "main": {
        "J1": ("Jack nguồn DC 5.5×2.5 mm (≥5 A)", "Jack DC nằm"),
        "J2": ("Domino vít 2P 5.08 mm – dây tới giá cầu chì", "Domino vít 5.08"),
        "J4": ("Hàng rào cái 1×19 – cắm ESP32 DevKit", "Header cái 2.54"),
        "J5": ("Hàng rào cái 1×19 – cắm ESP32 DevKit", "Header cái 2.54"),
        "J6": ("Hàng rào cái 2×5 – cắm module W5500", "Header cái 2.54"),
        "J7": ("JST-SH 4P nằm (I2C-EXT / Qwiic)", "SMD JST-SH 1.0"),
        "J8": ("IDC 2×8 đứng có hộp – RELAY-A", "IDC 2.54"),
        "J9": ("IDC 2×8 đứng có hộp – RELAY-B", "IDC 2.54"),
        "J10": ("Domino cắm rút 3.5 mm 10P – DI1…DI8", "KF2EDGK 10P cong"),
        "J11": ("Domino cắm rút 3.5 mm 9P – 3V3/5V/G, DI-F, RS485", "KF2EDGK 9P cong"),
        "J12": ("Domino cắm rút 3.5 mm 9P – AI1…AI3", "KF2EDGK 9P cong"),
        "J13": ("Domino cắm rút 3.5 mm 9P – AI4…AI6", "KF2EDGK 9P cong"),
        "J14": ("Domino cắm rút 3.5 mm 7P – OW + LOAD", "KF2EDGK 7P cong"),
        "J15": ("Domino cắm rút 3.5 mm 4P – PWR1, PWR2", "KF2EDGK 4P cong"),
        "J16": ("Header đực 1×3 cong 90° – SERVO", "Header đực 2.54"),
    },
    "relay": {
        "J1": ("IDC 2×8 đứng có hộp – từ mạch chính", "IDC 2.54"),
        "J2": ("Domino cắm rút 3.5 mm 2P đứng – JD-VCC ngoài", "KF2EDGV 2P"),
        "JP1": ("Header đực 1×3 thẳng + 1 jumper (VCC–JDVCC)", "Header đực 2.54"),
    },
}
for i in range(8):
    CONN["relay"][f"J{3+i}"] = ("Domino vít 3P 5.08 mm – NC / COM / NO", "Domino vít 5.08")

def pkg(fp):
    n = fp.split(":")[1]
    for k, v in [("R_0603", "SMD 0603"), ("C_0603", "SMD 0603"), ("R_0805", "SMD 0805"), ("C_0805", "SMD 0805"),
                 ("LED_0603", "SMD 0603"), ("LED_0805", "SMD 0805"), ("SOT-223", "SOT-223"), ("SOT-23", "SOT-23"),
                 ("TO-263-5", "TO-263-5"), ("SOIC-28W", "SOIC-28 rộng"), ("SOIC-18W", "SOIC-18 rộng"),
                 ("SOIC-8", "SOIC-8"), ("SOP-16", "SOP-16"), ("D_SMC", "SMC"), ("D_SMB", "SMB"), ("D_SMA", "SMA"),
                 ("SOD-123", "SOD-123"), ("CP_Elec_10x10.5", "SMD Ø10×10.5"), ("CP_Elec_6.3x7.7", "SMD Ø6.3×7.7"),
                 ("L_12x12", "SMD 12×12"), ("PKMCS0909E", "SMD 9×9"), ("DIP-4", "DIP-4 (cắm)"),
                 ("SRD", "Relay cắm 5 chân"), ("SolderJumper", "Cầu hàn trên PCB")]:
        if k in n:
            return v
    return n

def describe(board, ref, val, fp):
    if ref in CONN[board]:
        return CONN[board][ref][0], "", CONN[board][ref][1], "Chú ý hướng (xem sơ đồ)"
    pre = re.match(r"[A-Z]+", ref).group(0)
    v = val
    note = ""
    if pre == "R":
        d = "Điện trở"; v = val.replace("k", " kΩ") if "k" in val else val + " Ω"
    elif pre == "C":
        if "CP_Elec" in fp:
            d = "Tụ hóa nhôm (có cực)"; note = "Vạch trên nắp = cực (−); chấm đỏ sơ đồ = (+)"
        else:
            d = "Tụ gốm"
    elif pre == "L":
        d = "Cuộn cảm công suất"
    elif pre == "D":
        if "LED" in val:
            d = "LED"; v = "xanh (nguồn)" if "nguon" in val else "đỏ"; note = "Vạch/chấm xanh = Cathode (K)"
        elif "SS54" in val:
            d = "Diode Schottky 5 A (chống cắm ngược)"; v = "SS54"; note = "Vạch = Cathode (K)"
        elif "SS34" in val:
            d = "Diode Schottky 3 A"; note = "Vạch = Cathode (K)"
        elif "SMBJ" in val:
            d = "Diode TVS 2 chiều"; note = "Không phân cực"
        elif "BAT54S" in val:
            d = "Diode kẹp đôi"; note = "Đúng chiều SOT-23"
        elif "1N4148" in val:
            d = "Diode xả cuộn relay"; note = "Vạch = Cathode (K)"
        else:
            d = "Diode"
    elif pre == "U":
        d = {"LM2596S-5.0": "IC hạ áp 12 V → 5 V", "AMS1117-3.3": "IC ổn áp 3.3 V", "ULN2803A": "IC kéo relay 8 kênh",
             "HX711": "IC đọc cảm biến cân", "MAX3485": "IC giao tiếp RS485", "PC817": "Opto cách ly"}.get(val, None)
        if val.startswith("MCP23017"):
            d = "IC mở rộng I/O I2C"; v = val.replace("@", "địa chỉ ")
        note = "Chấm/khấc = chân 1"
    elif pre == "Q":
        d = {"AO3400A": "MOSFET kênh N (ngõ PWR)", "2N7002": "MOSFET tín hiệu", "MMBT3904": "Transistor NPN",
             "SS8550": "Transistor PNP", "SS8050": "Transistor NPN"}.get(val, "Transistor")
    elif pre == "K":
        d = "Relay Songle (hộp xanh)"; v = "SRD-05VDC-SL-C"; note = "Chỉ cắm được 1 chiều"
    elif pre == "BZ":
        d = "Còi áp điện SMD (PWM)"; v = "PKMCS0909E"
    elif pre == "JP":
        d = "Cầu hàn điện trở cuối 120 Ω"; v = "để hở"; note = "Chỉ hàn nối ở thiết bị cuối đường RS485"
    else:
        d = ""
    return d, v, pkg(fp), note

def is_hole(ref):
    return ref.startswith("H")

def keyref(r):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2)))

# ------------------------------------------------------------------ sơ đồ
CAT = {"U": colors.HexColor("#3b6fb6"), "Q": colors.HexColor("#3b6fb6"), "J": colors.HexColor("#2e8b57"),
       "K": colors.HexColor("#7b4fb0"), "D": colors.HexColor("#d9822b"), "BZ": colors.HexColor("#d9822b"),
       "L": colors.HexColor("#8a6d3b"), "R": colors.HexColor("#777777"), "C": colors.HexColor("#999999"),
       "JP": colors.HexColor("#777777"), "H": colors.HexColor("#bbbbbb")}

def draw_board(c, board, title, edges_text):
    W, H = landscape(A3)
    c.setFont("DVB", 16); c.drawString(15 * mm, H - 15 * mm, title)
    c.setFont("DV", 9)
    c.drawString(15 * mm, H - 21 * mm, "Nhìn từ MẶT TRÊN. Tất cả linh kiện hàn ở mặt trên. Chấm đỏ = chân 1 / cực (+) / Cathode tuỳ loại (xem bảng).")
    e = data[board]["edge"]
    bw, bh = e[2] - e[0], e[3] - e[1]
    s = min((W - 140 * mm) / bw, (H - 62 * mm) / bh)
    ox, oy = 22 * mm, 20 * mm
    def X(x): return ox + (x - e[0]) * s
    def Y(y): return oy + (e[3] - y) * s
    c.setStrokeColor(colors.black); c.setLineWidth(1.2)
    c.rect(X(e[0]), Y(e[3]), bw * s, bh * s)
    for p in sorted(data[board]["parts"], key=lambda p: -(p["bb"][2] - p["bb"][0]) * (p["bb"][3] - p["bb"][1])):
        ref = p["ref"]; pre = re.match(r"[A-Z]+", ref).group(0)
        col = CAT.get(pre, colors.grey)
        x0, y0, x1, y1 = p["bb"]
        c.setStrokeColor(col); c.setLineWidth(0.6)
        c.setFillColor(colors.Color(col.red, col.green, col.blue, alpha=0.10))
        if is_hole(ref):
            c.setDash(2, 2)
        c.rect(X(x0), Y(y1), (x1 - x0) * s, (y1 - y0) * s, fill=1)
        c.setDash()
        # chân
        c.setFillColor(colors.Color(0.55, 0.45, 0.2, alpha=0.5))
        for px, py in p["pads"]:
            c.circle(X(px), Y(py), 0.35 * s * 0.6, stroke=0, fill=1)
        if p["p1"] and not is_hole(ref):
            c.setFillColor(colors.red)
            c.circle(X(p["p1"][0]), Y(p["p1"][1]), max(0.45 * s * 0.6, 1.4), stroke=0, fill=1)
        # ký hiệu
        w, h = (x1 - x0) * s, (y1 - y0) * s
        fs = max(3.6, min(9, min(w / (0.62 * len(ref)), h * 0.75)))
        c.setFillColor(colors.black); c.setFont("DVC", fs)
        cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        if h > w * 1.6 and fs < 5 and pre not in ("U",):
            c.saveState(); c.translate(cx, cy); c.rotate(90)
            fs2 = max(3.6, min(9, min(h / (0.62 * len(ref)), w * 0.75)))
            c.setFont("DVC", fs2); c.drawCentredString(0, -fs2 / 3, ref); c.restoreState()
        else:
            c.drawCentredString(cx, cy - fs / 3, ref)
    # tên cạnh
    c.setFont("DVB", 9); c.setFillColor(colors.HexColor("#333333"))
    c.drawCentredString(X(e[0] + bw / 2), Y(e[3]) - 6 * mm, edges_text[0])
    c.drawCentredString(X(e[0] + bw / 2), Y(e[1]) + 3 * mm, edges_text[1])
    c.saveState(); c.translate(X(e[0]) - 4 * mm, Y(e[1] + bh / 2)); c.rotate(90)
    c.drawCentredString(0, 0, edges_text[2]); c.restoreState()
    c.saveState(); c.translate(X(e[2]) + 6 * mm, Y(e[1] + bh / 2)); c.rotate(90)
    c.drawCentredString(0, 0, edges_text[3]); c.restoreState()
    # chú giải
    lx = X(e[2]) + 16 * mm; ly = H - 40 * mm
    c.setFont("DVB", 10); c.setFillColor(colors.black); c.drawString(lx, ly, "Chú giải màu")
    items = [("U", "IC / transistor"), ("J", "Cổng, socket, domino"), ("K", "Relay"), ("D", "Diode / LED / còi"),
             ("L", "Cuộn cảm"), ("R", "Điện trở / tụ / cầu hàn"), ("H", "Lỗ bắt vít (không hàn)")]
    for i, (k, t) in enumerate(items):
        y = ly - 8 * mm - i * 6 * mm
        c.setStrokeColor(CAT[k]); c.setFillColor(colors.Color(CAT[k].red, CAT[k].green, CAT[k].blue, alpha=0.15))
        c.rect(lx, y - 1 * mm, 8 * mm, 4 * mm, fill=1)
        c.setFillColor(colors.black); c.setFont("DV", 9); c.drawString(lx + 11 * mm, y, t)
    y = ly - 8 * mm - len(items) * 6 * mm - 4 * mm
    c.setFillColor(colors.red); c.circle(lx + 4 * mm, y + 1 * mm, 1.6, stroke=0, fill=1)
    c.setFillColor(colors.black); c.drawString(lx + 11 * mm, y, "Chân 1 / (+) / Cathode")
    c.showPage()

# ------------------------------------------------------------------ bảng linh kiện
def bom_rows(board):
    g = collections.OrderedDict()
    for p in data[board]["parts"]:
        if is_hole(p["ref"]):
            continue
        d, v, pk, note = describe(board, p["ref"], p["val"], p["fp"])
        key = (d, v, pk, note, p["tht"])
        g.setdefault(key, []).append(p["ref"])
    rows = []
    for (d, v, pk, note, tht), refs in g.items():
        refs = sorted(refs, key=keyref)
        rows.append([d, v, pk, "Cắm" if tht else "Dán", len(refs), ", ".join(refs), note, keyref(refs[0])])
    order = {"U": 0, "Q": 1, "D": 2, "R": 3, "C": 4, "L": 5, "BZ": 6, "JP": 7, "K": 8, "J": 9}
    rows.sort(key=lambda r: (r[3] != "Dán", order.get(r[7][0], 9), r[7]))
    return rows

def draw_bom(c, board, title, count_note):
    W, H = A4
    rows = bom_rows(board)
    head = ["#", "Linh kiện", "Giá trị", "Kiểu / gói", "Hàn", "SL", "Ký hiệu trên mạch", "Lưu ý khi hàn"]
    body = [[Paragraph(h, PB) for h in head]]
    for i, r in enumerate(rows, 1):
        body.append([str(i), Paragraph(r[0], P), Paragraph(r[1], P), Paragraph(r[2], P), Paragraph(r[3], P),
                     str(r[4]), Paragraph(r[5], P), Paragraph(r[6], P)])
    total = sum(r[4] for r in rows)
    cw = [7 * mm, 40 * mm, 21 * mm, 22 * mm, 13 * mm, 10 * mm, 43 * mm, 34 * mm]
    first = True
    while body:
        top = H - (30 if first else 15) * mm
        if first:
            c.setFont("DVB", 14); c.drawString(12 * mm, H - 15 * mm, title)
            c.setFont("DV", 9); c.drawString(12 * mm, H - 21 * mm, f"Tổng {total} linh kiện hàn lên mạch ({count_note}). Thứ tự: dán SMD trước, cắm THT sau.")
        # chia trang
        n = len(body)
        while n > 1:
            t = Table(body[:n], colWidths=cw, repeatRows=1)
            t.setStyle(style())
            w, h = t.wrap(W, H)
            if h <= top - 12 * mm:
                break
            n -= 1
        t.drawOn(c, 12 * mm, top - h)
        rest = body[n:]
        body = ([body[0]] + rest) if rest else []
        first = False
        c.showPage()

def style():
    return TableStyle([
        ("FONT", (0, 0), (-1, -1), "DV", 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2f5d8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f9")]),
        ("ALIGN", (5, 1), (5, -1), "CENTER"),
    ])

def text_page(c, title, blocks):
    W, H = A4
    y = H - 18 * mm
    c.setFont("DVB", 15); c.drawString(15 * mm, y, title); y -= 10 * mm
    for head, lines in blocks:
        c.setFont("DVB", 11); c.drawString(15 * mm, y, head); y -= 6 * mm
        for ln in lines:
            p = Paragraph(ln, ParagraphStyle("q", fontName="DV", fontSize=9.5, leading=13, leftIndent=8, bulletIndent=0))
            w, h = p.wrap(W - 32 * mm, H)
            p.drawOn(c, 17 * mm, y - h + 3 * mm); y -= h + 1.5 * mm
        y -= 4 * mm
    c.showPage()

c = canvas.Canvas("/home/claude/kdgw/dist/KD-GW_Huong-dan-han_v1.pdf")
c.setTitle("KD-GW – Hướng dẫn hàn mạch v1")
c.setPageSize(A4)
text_page(c, "KD-GW v1 – Hướng dẫn hàn mạch", [
    ("Bộ tài liệu gồm", [
        "• Mạch chính 100 × 100 mm: sơ đồ vị trí (trang 2) + bảng linh kiện.",
        "• Mạch relay 8 kênh 75 × 100 mm: sơ đồ vị trí + bảng linh kiện (mỗi bộ 16 kênh cần 2 mạch relay).",
        "• Phụ kiện không hàn lên mạch (trang cuối)."]),
    ("Thứ tự hàn gợi ý", [
        "1. IC nhiều chân (MCP23017, ULN2803A, HX711, MAX3485): canh chấm/khấc chân 1 trùng chấm đỏ trên sơ đồ.",
        "2. Transistor, MOSFET SOT-23, diode nhỏ (SOD-123, SOT-23), LED – chú ý vạch Cathode.",
        "3. Điện trở, tụ gốm 0603/0805.",
        "4. Linh kiện nguồn lớn: diode SMA/SMB/SMC, AMS1117, LM2596 (TO-263), cuộn cảm 12×12, tụ hóa (vạch = cực âm).",
        "5. Linh kiện cắm từ thấp đến cao: header, socket DevKit/W5500, IDC (khe khoá theo sơ đồ), domino, jack DC, relay."]),
    ("Kiểm tra trước khi cấp nguồn", [
        "• Đo thông mạch +12V–GND, +5V–GND, +3V3–GND: không được chập.",
        "• Cấp 12 V khi CHƯA cắm DevKit/W5500: đo +5V ≈ 5.0 V và +3V3 ≈ 3.3 V, rồi mới cắm module.",
        "• Mạch relay: đo trên 1 relay mẫu để xác nhận NC/NO đúng nhãn domino (NC – COM – NO) trước khi đấu 220 V."]),
    ("Giả định cần đối chiếu linh kiện thật", [
        "• Module W5500 xanh 2×5 (HSHOP): đã đối chiếu nhãn chân. Phải gỡ hàng chân vàng và hàn lại cho chân chĩa XUỐNG (mặt dưới module) trước khi cắm vào J6; RJ45 quay ra mép sau. Chân 3.3V để trống.",
        "• ESP32 DevKit 38 chân, 2 hàng chân cách nhau 25.4 mm; cắm với cổng USB quay ra mép sau.",
        "• Relay Songle SRD-05VDC-SL-C (hộp xanh, 5 chân)."]),
])
c.setPageSize(landscape(A3))
draw_board(c, "main", "MẠCH CHÍNH KD-GW 100 × 100 mm – Sơ đồ vị trí linh kiện",
           ["MÉP TRƯỚC: AI1–AI6, OW, LOAD", "MÉP SAU: PWR, SERVO, I2C, USB, LAN, 12V",
            "MÉP TRÁI: DI1–8, nguồn, DI-F, RS485", "MÉP PHẢI: cáp bẹ sang relay"])
c.setPageSize(A4)
draw_bom(c, "main", "MẠCH CHÍNH – Danh sách linh kiện hàn", "cho 1 mạch, không tính 4 lỗ vít")
c.setPageSize(landscape(A3))
draw_board(c, "relay", "MẠCH RELAY 8 KÊNH 75 × 100 mm – Sơ đồ vị trí linh kiện",
           ["MÉP TRƯỚC: RLY1–RLY4 (NC – COM – NO)", "MÉP SAU: RLY5–RLY8 (NC – COM – NO)",
            "MÉP TRÁI: IDC từ mạch chính", ""])
c.setPageSize(A4)
draw_bom(c, "relay", "MẠCH RELAY – Danh sách linh kiện hàn", "cho 1 mạch relay")
c.setPageSize(A4)
text_page(c, "Phụ kiện không hàn lên mạch (cho 1 bộ gateway 16 kênh)", [
    ("Module & nguồn", [
        "• ESP32 DevKit 38 chân × 1 • Module W5500 xanh (2×5) × 1",
        "• Adapter 12 V / 5 A, đầu 5.5 × 2.5 mm × 1 (kiểm tra đầu 2.1 hay 2.5)",
        "• Giá cầu chì ống 5 × 20 mm gắn vách × 1 + cầu chì 5 A × 2 (1 dự phòng)",
        "• (Tuỳ chọn) Module ADS1115 + cáp Qwiic/JST-SH 4P cho AI7–AI10"]),
    ("Phích domino cắm rút 3.5 mm (KF2EDGK)", [
        "• 3P × 10 (AI1–AI6, OW, nguồn 3V3/5V/G, DI-F, RS485) • 4P × 1 (LOAD)",
        "• 5P × 2 (DI1–4 + G, DI5–8 + G) • 2P × 2 (PWR1, PWR2) • 2P × 2 (JD-VCC, mỗi mạch relay 1)"]),
    ("Kết nối mạch chính ↔ relay", [
        "• Cáp bẹ 16 sợi dài ≤ 30 cm × 2 + đầu bấm IDC cái 2×8 × 4", "• Jumper 2.54 mm × 2 (JP1 mỗi mạch relay)"]),
    ("Cơ khí (vỏ in 3D)", [
        "• Đai ốc cấy nhiệt M3 × 12 (4 lõi + 4 mỗi module relay) • Trụ đồng M3 × 30 mm đực-cái × 4",
        "• Vít M3 × 8 đầu chìm × 4 (nắp lõi) • Vít M3 × 6 × 8 (mạch relay)",
        "• Đầu siết cáp PG7 × 8 (4 mỗi module relay)"]),
])
c.save()
print("ok")
