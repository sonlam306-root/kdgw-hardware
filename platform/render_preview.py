#!/usr/bin/env python3
"""Ảnh xem trước 3D vỏ hộp (chữ nổi tô vàng).  Dùng: render_preview.py <file enclosure.scad> <thư mục ra> "<tiêu đề>" """
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
enc, out, title = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
WIDE = len(sys.argv) > 4 and sys.argv[4] == "2"
C = "140,55,22" if WIDE else "97,55,22"
K = 1.35 if WIDE else 1.0
VIEWS = [  # tên file, part, explode, camera, ortho, chú thích
    ("1_tong_the", "assembly", 0, f"{C},58,0,330,{400*K:.0f}", False, "Tổng thể – đã đậy nắp (phía trước–trái)"),
    ("2_thao_nap", "assembly", 45, f"{C},55,0,25,{450*K:.0f}", False, "Nhấc nắp – nhìn bên trong (phía trước–phải)"),
    ("3_phia_sau", "assembly", 0, f"{C},58,0,150,{400*K:.0f}", False, "Phía sau – LAN, USB, 12V, cầu chì, tải PWM"),
    ("4_mat_truoc", "core_base", 0, "0,0,0,90,0,0,10", True, "Mặt trước hộp lõi – cổng cảm biến"),
    ("5_mat_trai", "core_base", 0, "0,0,0,90,0,270,10", True, "Mặt trái hộp lõi – DI, 485, nguồn cảm biến"),
    ("6_mat_sau", "core_base", 0, "0,0,0,90,0,180,10", True, "Mặt sau hộp lõi – PWM, servo, I2C, USB, LAN, 12V, cầu chì"),
    ("7_nap_loi", "core_lid", 0, "0,0,0,0,0,0,10", True, "Nắp lõi – tên dự án in nổi"),
    ("8_nap_relay", "relay_lid", 0, "0,0,0,0,0,0,10", True, "Nắp relay – số kênh + tên thiết bị in nổi"),
]
procs = []
for name, part, ex, cam, ortho, _ in VIEWS:
    cmd = ["xvfb-run", "-a", "openscad", "-q", "-o", os.path.join(out, name + ".png"), "-D", f'part="{part}"', "-D", f"explode={ex}",
           f"--camera={cam}", "--imgsize=1800,1200", "--colorscheme=Tomorrow"]
    if ortho:
        cmd += ["--projection=ortho", "--viewall", "--autocenter"]
    procs.append(subprocess.Popen(cmd + [enc]))
    procs[-1].wait()
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
FT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
tiles = []
for name, *_, cap in VIEWS:
    im = Image.open(os.path.join(out, name + ".png")).convert("RGB")
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 60], fill="#1f3b5c"); d.text((20, 10), cap, fill="white", font=F)
    im.save(os.path.join(out, name + ".png")); tiles.append(im.resize((900, 600)))
cols = 2; rows = (len(tiles) + 1) // cols
sheet = Image.new("RGB", (cols * 900, rows * 600 + 90), "white")
ImageDraw.Draw(sheet).text((20, 18), title, fill="black", font=FT)
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 900, 90 + (i // cols) * 600))
sheet.save(os.path.join(out, "xem_truoc_tong_hop.png")); print("ok", out)
