#!/usr/bin/env python3
"""Ảnh nhìn từ trên xuống các nắp (chữ nổi) của 1 dự án.  Dùng: draw_lids.py projects/<ten>"""
import json, os, subprocess, sys, tempfile
import cairosvg
from PIL import Image, ImageDraw, ImageFont
pdir = os.path.abspath(sys.argv[1]); P = json.load(open(os.path.join(pdir, "profile.json")))
enc = os.path.join(pdir, "enclosure", "enclosure.scad")
jobs = [("core_lid()", "core_out", "Nắp lõi")] + [(f"relay_lid({m})", "relay_out", f"Nắp relay {'AB'[m]}") for m in range(P.get("relay_modules", 1))]
tmp = tempfile.mkdtemp(); imgs = []
procs = []
for i, (obj, sz, _) in enumerate(jobs):
    sc = os.path.join(tmp, f"{i}.scad")
    open(sc, "w").write(f'include <{enc}>\ndifference(){{ offset(r=3) offset(r=-3) square([{sz}.x,{sz}.y]); offset(-0.8) square([{sz}.x,{sz}.y]); }}\n'
                        f'projection(cut=true) translate([0,0,-(lid_t+0.3)]) {obj};\n')
    procs.append(subprocess.Popen(["openscad", "-q", "-D", 'part="none"', "-o", sc[:-5] + ".svg", sc]))
for p in procs: p.wait()
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
for i, (_, _, title) in enumerate(jobs):
    s = open(os.path.join(tmp, f"{i}.svg")).read().replace('fill="lightgray"', 'fill="#1f3b5c"').replace('stroke="black"', 'stroke="none"')
    png = os.path.join(tmp, f"{i}.png"); cairosvg.svg2png(bytestring=s.encode(), write_to=png, scale=5, background_color="#e8eef4")
    im = Image.open(png); c = Image.new("RGB", (im.width + 40, im.height + 110), "white"); c.paste(im, (20, 100))
    ImageDraw.Draw(c).text((20, 20), title + " – nhìn từ trên (chữ in nổi)", fill="black", font=F); imgs.append(c)
W = sum(i.width for i in imgs); H = max(i.height for i in imgs); out = Image.new("RGB", (W, H), "white"); x = 0
for im in imgs: out.paste(im, (x, 0)); x += im.width
out.save(os.path.join(pdir, "enclosure", "nap_chu_noi.png")); print("png")
