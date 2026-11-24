#!/usr/bin/env python3
"""PDF bảng cổng cho 1 dự án KD-GW.  Dùng: python3 platform/make_ports_pdf.py projects/<ten> [ra.pdf]"""
import json, os, sys
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdir = os.path.abspath(sys.argv[1])
P = json.load(open(os.path.join(pdir, "profile.json")))
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(pdir, "docs", f"{P['project']}_bang-cong.pdf")
os.makedirs(os.path.dirname(out), exist_ok=True)
PAL = ["#2e9d4e", "#e07b24", "#1f78c8", "#c99400", "#7b4fb0", "#c0392b", "#16a085"]
COL = {z: PAL[i % len(PAL)] for i, z in enumerate(P.get("zones", {}))}
S = ParagraphStyle("s", fontName="DV", fontSize=7.8, leading=9.6)
SW = ParagraphStyle("w", fontName="DVB", fontSize=8, leading=10, textColor=colors.white)
c = canvas.Canvas(out)
c.setTitle(f"{P['name']} – bảng cổng KD-GW")
TAG = P["project"].upper()


def table_page(rows, title, sub):
    c.setPageSize(landscape(A4)); W, H = landscape(A4)
    c.setFont("DVB", 15); c.drawString(12 * mm, H - 14 * mm, title)
    c.setFont("DV", 9); c.drawString(12 * mm, H - 20 * mm, sub)
    data = [[Paragraph(h, SW) for h in ["Cổng", "Nhãn trên vỏ", "Khu", "Thiết bị", "Nguồn", "Ghi chú lắp đặt"]]]
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2f5d8a")), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#999")),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    for i, p in enumerate(rows, 1):
        z = p.get("zone", "")
        data.append([Paragraph(f"<b>{p['port']}</b>", S), Paragraph(p["label"], S), Paragraph(P["zones"].get(z, "—"), S),
                     Paragraph(p.get("device", ""), S), Paragraph(p.get("power") or "—", S), Paragraph(p.get("note") or "", S)])
        if z:
            cc = colors.HexColor(COL[z])
            st.append(("BACKGROUND", (2, i), (2, i), colors.Color(1 - (1 - cc.red) * .25, 1 - (1 - cc.green) * .25, 1 - (1 - cc.blue) * .25)))
        else:
            st.append(("BACKGROUND", (2, i), (2, i), colors.HexColor("#eeeeee")))
    t = Table(data, colWidths=[16 * mm, 30 * mm, 30 * mm, 92 * mm, 32 * mm, 69 * mm], repeatRows=1)
    t.setStyle(TableStyle(st)); w, h = t.wrap(W, H); t.drawOn(c, 12 * mm, H - 26 * mm - h); c.showPage()


ports = P["ports"]
table_page([p for p in ports if not p["port"].startswith("RLY")], f"{TAG} – Cảm biến và thiết bị theo cổng KD-GW (1/2)",
           f"{P['name']} · phần cứng {P['hardware']} · profile: {P.get('status', '')}")
table_page([p for p in ports if p["port"].startswith("RLY")], f"{TAG} – Tải đóng cắt qua relay (2/2)",
           "Relay Songle SRD-05VDC-SL-C (10A 250VAC): tải đi qua COM–NO. Tải 220V lớn → relay đóng cuộn hút contactor.")
c.setPageSize(landscape(A4)); W, H = landscape(A4)
c.setFont("DVB", 15); c.drawString(12 * mm, H - 14 * mm, f"{TAG} – Mạng, camera, nguồn")
y = H - 26 * mm
for k, v in P.get("network", {}).items():
    if not v:
        continue
    p = Paragraph(f"<b>{k}:</b> {v}", ParagraphStyle("n", fontName="DV", fontSize=10, leading=14))
    w, h = p.wrap(W - 24 * mm, H); p.drawOn(c, 12 * mm, y - h); y -= h + 4 * mm
c.showPage(); c.save(); print("pdf", out)
