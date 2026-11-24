#!/usr/bin/env python3
"""Vẽ mặt các vách (trước/trái/sau) với cửa sổ + nhãn khắc, đúng toạ độ layout.scad.  Dùng: draw_walls.py projects/<ten>"""
import json, os, sys, re
from PIL import Image, ImageDraw, ImageFont
pdir = os.path.abspath(sys.argv[1]); P = json.load(open(os.path.join(pdir, "profile.json")))
txt = open(os.path.join(pdir, "enclosure", "layout.scad")).read()
def arr(name):
    body = txt.split(f"{name} = [", 1)[1].split("];", 1)[0]
    return [json.loads(l.strip().rstrip(",")) for l in body.strip().splitlines()]
win, lab = arr("windows"), arr("labels")
fh = json.loads(re.search(r"fuse_hole = (\[.*?\]);", txt).group(1))
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
K, M = 10, 40                       # px/mm, lề
SIDES = [("F", "MẶT TRƯỚC (cảm biến)", False), ("L", "MẶT TRÁI (DI, 485, nguồn)", True), ("B", "MẶT SAU (tải, mạng, nguồn)", True)]
Wmm, Hmm = 106, 32                  # chiều dài vách, chiều cao tính từ mặt PCB (-4 → 28)
img = Image.new("RGB", (Wmm * K + 2 * M, len(SIDES) * (Hmm * K + 90) + 60), "white"); d = ImageDraw.Draw(img)
d.text((M, 12), f"{P['name']} — nhãn khắc vách (nhìn từ ngoài)", fill="black", font=ImageFont.truetype(FB, 20))
for i, (s, title, flip) in enumerate(SIDES):
    oy = 60 + i * (Hmm * K + 90)
    X = lambda v: M + ((100 - v) if flip else v) * K + 3 * K
    Z = lambda z: oy + 40 + (28 - z) * K
    d.text((M, oy), title, fill="#2f5d8a", font=ImageFont.truetype(FB, 22))
    d.rectangle([M, Z(28), M + Wmm * K, Z(-4)], fill="#3b6ea5")
    d.line([M, Z(0), M + Wmm * K, Z(0)], fill="#9cc", width=1)
    for w in win:
        if w[0] == s:
            a, b = sorted([X(w[1]), X(w[1] + w[2])]); d.rectangle([a, Z(w[3] + w[4]), b, Z(w[3])], fill="white")
    if s == "B":
        cx, cz, r = X(fh[0]), Z(fh[1]), fh[2] * K / 2
        d.ellipse([cx - r, cz - r, cx + r, cz + r], fill="white")
    for l in lab:
        if l[0] != s:
            continue
        f = ImageFont.truetype(FB, max(8, int(l[3] * 1.343 * K * 0.98)))
        tw = d.textlength(l[4], font=f)
        d.text((X(l[1]) - tw / 2, Z(l[2]) - l[3] * K), l[4], fill="#ffd54a", font=f)
img.save(os.path.join(pdir, "enclosure", "nhan_cac_vach.png")); print("png")
