#!/usr/bin/env python3
"""Sinh gói phần cứng cho 1 dự án dựa trên KD-GW (không sửa phần cứng gốc).

Dùng:  python3 platform/make_project.py projects/<ten-du-an>
Đọc:   projects/<ten>/profile.json  (+ hardware/<hw>/ports/*)
Sinh:  enclosure/layout.scad, enclosure/enclosure.scad, enclosure/stl/*.stl, PORTS.md
"""
import json, os, re, subprocess, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdir = os.path.abspath(sys.argv[1])
P = json.load(open(os.path.join(pdir, "profile.json")))
HW = os.path.join(ROOT, "hardware", P["hardware"])
cat = json.load(open(os.path.join(HW, "ports", "kdgw_port_catalog.json")))
known = {p["port"]: p for p in cat["ports"]}

# 1. Kiểm tra profile khớp danh mục cổng phần cứng
err = []
seen = set()
for p in P["ports"]:
    if p["port"] not in known:
        err.append(f"Cổng {p['port']} không có trên {P['hardware']}")
    if p["port"] in seen:
        err.append(f"Cổng {p['port']} khai báo 2 lần")
    seen.add(p["port"])
    if p.get("zone") and p["zone"] not in P.get("zones", {}):
        err.append(f"{p['port']}: khu '{p['zone']}' chưa khai báo trong zones")
if err:
    sys.exit("LỖI profile:\n  " + "\n  ".join(err))

# 2. Sinh layout có nhãn dự án
enc = os.path.join(pdir, "enclosure")
os.makedirs(os.path.join(enc, "stl"), exist_ok=True)
layout = os.path.join(enc, "layout.scad")
subprocess.run([sys.executable, os.path.join(HW, "enclosure-generic", "gen_layout.py"),
                os.path.join(HW, "ports", "kdgw_main_ports.json"), os.path.join(HW, "ports", "kdgw_relay_ports.json"),
                os.path.join(pdir, "profile.json"), layout], check=True)

# 3. Đo bề rộng chữ thật (DejaVu Bold, hệ số khớp OpenSCAD đo được 1.343) và tự co chữ khi 2 nhãn cạnh nhau chồng lên
from PIL import ImageFont
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 100)
def width(t, size):
    return FONT.getlength(t) / 100 * 1.343 * size
MIN_SIZE, GAP = 1.4, 0.8
txt = open(layout).read()
head, rest = txt.split("labels = [", 1)
body, tail = rest.split("];", 1)
labels = [json.loads(l.strip().rstrip(",")) for l in body.strip().splitlines()]
warn, err = [], []
for _ in range(20):
    changed = False
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            if a[0] != b[0] or abs(a[2] - b[2]) > max(a[3], b[3]):
                continue
            need = (width(a[4], a[3]) + width(b[4], b[3])) / 2 + GAP
            if abs(a[1] - b[1]) < need:
                big = a if width(a[4], a[3]) >= width(b[4], b[3]) else b
                if big[3] > MIN_SIZE:
                    big[3] = round(max(MIN_SIZE, big[3] - 0.1), 2); changed = True
    if not changed:
        break
for i, a in enumerate(labels):
    for b in labels[i + 1:]:
        if a[0] == b[0] and abs(a[2] - b[2]) <= max(a[3], b[3]) and \
           abs(a[1] - b[1]) < (width(a[4], a[3]) + width(b[4], b[3])) / 2 + GAP:
            err.append(f"Nhãn '{a[4]}' và '{b[4]}' (vách {a[0]}) vẫn chồng nhau ở cỡ chữ {MIN_SIZE} → rút gọn nhãn")
for l in labels:
    lo, hi = l[1] - width(l[4], l[3]) / 2, l[1] + width(l[4], l[3]) / 2
    if lo < -1.5 or hi > 101.5:
        err.append(f"Nhãn '{l[4]}' (vách {l[0]}) tràn ra ngoài vách ({lo:.1f}..{hi:.1f} mm) → rút gọn nhãn")
if err:
    sys.exit("LỖI nhãn:\n  " + "\n  ".join(err))
def f(v):
    return json.dumps(v, ensure_ascii=False)

# 3b. Chữ NỔI trên nắp lõi / nắp relay và tên từng kênh relay (tự chọn cỡ chữ cho vừa)
def fit_lines(lines, maxw, sizes):
    rows = []
    for t, smax in zip(lines, sizes):
        s = smax
        while width(t, s) > maxw and s > 2.4:
            s = round(s - 0.1, 2)
        if width(t, s) > maxw:
            err.append(f"Chữ nắp '{t}' quá dài (> {maxw} mm ở cỡ 2.4) → rút gọn")
        rows.append([t, s])
    gap = 0.75 * max(r[1] for r in rows)      # chừa chỗ cho dấu tiếng Việt
    total = sum(r[1] for r in rows) + gap * (len(rows) - 1)
    y = total / 2
    out = []
    for t, s in rows:
        out.append([t, s, round(y - s / 2, 2)]); y -= s + gap
    return out

lid = P.get("lid") or [P["name"]]
lid_rows = fit_lines(lid[:3], 88, P.get("lid_sizes", [6.0, 5.0, 4.4])[:len(lid[:3])])
rl = P.get("relay_lid", ["RELAY", "220V"])
relay_rows = fit_lines(rl[:3], 70, P.get("relay_lid_sizes", [6.0, 5.0, 4.4])[:len(rl[:3])])

BOXW = 15.0
def splits(words, k):
    if k == 1:
        yield [" ".join(words)]; return
    for i in range(1, len(words) - k + 2):
        for rest in splits(words[i:], k - 1):
            yield [" ".join(words[:i])] + rest

def best_relay(name):
    words = name.split()
    best = None
    for k in range(1, min(3, len(words)) + 1):
        for lines in splits(words, k):
            s = min(2.6, BOXW / max(width(l, 1) for l in lines))
            if not best or s > best[1] + 0.05:
                best = (lines, s)
    return best

relay_labels = []
for p in P["ports"]:
    if p["port"].startswith("RLY"):
        n = int(p["port"][3:]) - 1
        if n // 8 >= P.get("relay_modules", 1):
            continue
        lines, s = best_relay(p["label"])
        relay_labels.append([n // 8, n % 8, str(n + 1), lines, s])
# cùng một cỡ chữ cho mọi kênh để nắp trông đều
if relay_labels:
    su = round(int(min(l[4] for l in relay_labels) * 10) / 10, 1)
    if su < 1.8:
        bad = [l for l in relay_labels if l[4] < 1.8]
        err += [f"Tên relay '{' '.join(l[3])}' quá dài cho ô 15 mm → rút gọn" for l in bad]
    for l in relay_labels:
        l[4] = su
if err:
    sys.exit("LỖI chữ:\n  " + "\n  ".join(err))
tail = re.sub(r"lid_texts = .*?;\n", "lid_texts = " + f(lid_rows) + ";\n", tail, count=1)
tail = re.sub(r"relay_lid_texts = .*?;\n", "relay_lid_texts = " + f(relay_rows) + ";\n", tail, count=1)
tail = re.sub(r"n_relay_mod = .*?;\n", f"n_relay_mod = {P.get('relay_modules', 1)};\n", tail, count=1)
tail = re.sub(r"relay_labels = .*?;\n", "relay_labels = " + f(relay_labels) + ";\n", tail, count=1)
open(layout, "w").write(head + "labels = [\n" + ",\n".join("  [" + ", ".join(f(v) for v in l) + "]" for l in labels) + "\n];" + tail)
json.dump([{"vach": l[0], "nhan": l[4], "co_chu": l[3], "rong_mm": round(width(l[4], l[3]), 1)} for l in labels],
          open(os.path.join(enc, "labels_check.json"), "w"), ensure_ascii=False, indent=1)

# 4. Vỏ hộp: lấy file chung, đổi include + chữ nắp
src = open(os.path.join(HW, "enclosure-generic", "kdgw_enclosure.scad")).read()
src = src.replace("include <kdgw_layout.scad>", "include <layout.scad>")
open(os.path.join(enc, "enclosure.scad"), "w").write(src)

if "--no-stl" not in sys.argv:
    jobs = [("core_base", 0, "core_base"), ("core_lid", 0, "core_lid"), ("relay_base", 0, "relay_base")]
    for m in range(P.get("relay_modules", 1)):
        jobs.append(("relay_lid", m, "relay_lid" + ("_A" if m == 0 else "_B")))
    procs = []
    for part, m, name in jobs:
        out = os.path.join(enc, "stl", f"{P['project']}_{name}.stl")
        procs.append((name, subprocess.Popen(["openscad", "-q", "-o", out, "-D", f'part="{part}"', "-D", f"relay_mod={m}",
                                              os.path.join(enc, "enclosure.scad")])))
    for name, pr in procs:
        if pr.wait():
            sys.exit("LỖI openscad " + name)
        print("stl", name)

json.dump({"nap_loi": lid_rows, "nap_relay": relay_rows, "ten_relay": relay_labels},
          open(os.path.join(enc, "chu_noi.json"), "w"), ensure_ascii=False, indent=1)

# 5. Bảng cổng của dự án
zones = P.get("zones", {})
rows = ["| Cổng | Loại | Nhãn trên vỏ | Khu | Thiết bị | Nguồn | Ghi chú |", "|---|---|---|---|---|---|---|"]
for p in P["ports"]:
    rows.append(f"| {p['port']} | {known[p['port']]['type']} | {p['label']} | {zones.get(p.get('zone',''), '—')} | "
                f"{p.get('device','')} | {p.get('power','') or '—'} | {p.get('note','')} |")
unused = [k for k in known if k not in seen and not known[k].get("optional")]
md = [f"# {P['name']} — bảng cổng KD-GW", "",
      f"Phần cứng: **{P['hardware']}** (không sửa). Dự án: `{P['project']}`. Trạng thái profile: **{P.get('status','')}**.", "",
      *rows, "",
      "Cổng chưa dùng: " + (", ".join(unused) if unused else "không có"), ""]
if P.get("network"):
    md += ["## Mạng, camera, nguồn", ""] + [f"- **{k}:** {v}" for k, v in P["network"].items()] + [""]
if warn:
    md += ["## Cảnh báo nhãn", ""] + [f"- {w}" for w in warn]
open(os.path.join(pdir, "PORTS.md"), "w").write("\n".join(md))
print("ok", P["project"], len(P["ports"]), "cổng,", len(warn), "cảnh báo")
