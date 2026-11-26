#!/usr/bin/env python3
"""Sinh khuôn dán thiếc (stencil) IN 3D + khay giữ mạch từ file KiCad.
Chạy bằng /usr/bin/python3 (cần pcbnew):
    make_stencil.py <board.kicad_pcb> <thư mục ra> <tên> ["Chữ nổi trên khung"]
Ra: <tên>_stencil.scad / .stl (tấm khuôn) + <tên>_khay.scad / .stl (khay giữ mạch) + <tên>_bao-cao.txt

Nguyên tắc:
- Lỗ khuôn = pad trên lớp F.Paste, nới thêm COMP mỗi bên vì máy in 3D làm lỗ nhỏ hơn thiết kế.
- Hai lỗ trong cùng linh kiện cách nhau < MIN_WEB (vách nhựa quá mảnh) -> bỏ cả linh kiện khỏi khuôn, ghi "hàn tay".
- Tấm khuôn dày T (in lớp 0.1 mm), có gờ cứng quanh mép + 4 lỗ chốt; khay có hốc vừa khít mạch + 4 chốt định vị.
"""
import os, subprocess, sys
import pcbnew

pcb_path, out, name = sys.argv[1], sys.argv[2], sys.argv[3]
label = sys.argv[4] if len(sys.argv) > 4 else name
os.makedirs(out, exist_ok=True)

T = 0.30          # độ dày tấm khuôn (3 lớp x 0.1 mm)
COMP = 0.05       # nới lỗ mỗi bên (mm)
MIN_WEB = 0.45    # vách nhựa nhỏ nhất giữa 2 lỗ
MARGIN = 18.0     # viền quanh mạch
PCB_T = 1.6
CLR = 0.15        # khe hở hốc khay
PEG_D = 3.0
RIM_W, RIM_H = 6.0, 2.0
TOL = pcbnew.FromMM(0.01)

b = pcbnew.LoadBoard(pcb_path)
bb = b.GetBoardEdgesBoundingBox()
x0, y0 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop())
bw, bh = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
W, H = bw + 2 * MARGIN, bh + 2 * MARGIN


def pt(x, y):  # KiCad (y xuống) -> OpenSCAD (y lên), gốc = góc dưới-trái tấm khuôn
    return [round(pcbnew.ToMM(x) - x0 + MARGIN, 4), round(bh - (pcbnew.ToMM(y) - y0) + MARGIN, 4)]


polys, skipped, kept = [], [], 0
for fp in b.GetFootprints():
    if fp.GetLayer() != pcbnew.F_Cu:
        continue
    groups = {}
    for p in fp.Pads():
        if not p.IsOnLayer(pcbnew.F_Paste):
            continue
        sp = pcbnew.SHAPE_POLY_SET()
        pm = p.GetSolderPasteMargin()
        margin = min(pm.x, pm.y) + pcbnew.FromMM(COMP)
        p.TransformShapeToPolygon(sp, pcbnew.F_Paste, int(margin), pcbnew.FromMM(0.01))
        key = p.GetNumber() or id(p)
        if key in groups:                      # pad cùng số (VD chân + tấm tản nhiệt) -> gộp
            groups[key].BooleanAdd(sp, pcbnew.SHAPE_POLY_SET.PM_FAST)
        else:
            groups[key] = sp
    shapes = list(groups.values())
    if not shapes:
        continue
    # kiểm tra vách giữa các lỗ của cùng linh kiện
    thin = False
    for i in range(len(shapes)):
        for j in range(i + 1, len(shapes)):
            a = pcbnew.SHAPE_POLY_SET(shapes[i]); a.Inflate(pcbnew.FromMM(MIN_WEB / 2), 8)
            c = pcbnew.SHAPE_POLY_SET(shapes[j]); c.Inflate(pcbnew.FromMM(MIN_WEB / 2), 8)
            a.BooleanIntersection(c, pcbnew.SHAPE_POLY_SET.PM_FAST)
            if a.OutlineCount() > 0:
                thin = True; break
        if thin:
            break
    if thin:
        skipped.append(f"{fp.GetReference()} ({fp.GetFPIDAsString().split(':')[-1]})")
        continue
    for sp in shapes:
        for k in range(sp.OutlineCount()):
            ol = sp.Outline(k)
            polys.append([pt(ol.CPoint(i).x, ol.CPoint(i).y) for i in range(ol.PointCount())])
    kept += 1

pegs = [(6, 6), (W - 6, 6), (W - 6, H - 6), (6, H - 6)]
pcb_rect = [MARGIN, MARGIN, bw, bh]

stencil = f"""// Khuôn dán thiếc in 3D — {label}
// In: PETG/PLA, đầu 0.4, lớp 0.1 mm, KHÔNG support, đặt phẳng (mặt dưới = mặt áp vào mạch). Độ dày {T} mm.
$fn = 32;
W = {W:.3f}; H = {H:.3f}; T = {T}; RIM_W = {RIM_W}; RIM_H = {RIM_H};
pcb = {pcb_rect};
pegs = {[list(p) for p in pegs]};
apertures = {polys};
difference() {{
  union() {{
    cube([W, H, T]);
    // gờ cứng quanh mép (nằm ngoài vùng mạch)
    difference() {{
      cube([W, H, T + RIM_H]);
      translate([RIM_W, RIM_W, -1]) cube([W - 2 * RIM_W, H - 2 * RIM_W, T + RIM_H + 2]);
    }}
    // chữ nổi trên gờ
    translate([W / 2, H - RIM_W / 2, T + RIM_H - 0.01]) linear_extrude(0.6)
      text("{label}", size = 3.2, font = "DejaVu Sans:style=Bold", halign = "center", valign = "center");
  }}
  for (a = apertures) translate([0, 0, -1]) linear_extrude(T + 2) polygon(a);
  for (p = pegs) translate([p[0], p[1], -1]) cylinder(d = {PEG_D + 0.3}, h = T + RIM_H + 2);
  // vạch canh góc mạch (nhìn xuyên để kiểm tra trước khi quét)
  for (c = [[pcb[0], pcb[1]], [pcb[0] + pcb[2], pcb[1] + pcb[3]]]) translate([c[0] - 0.3, c[1] - 0.3, T - 0.1]) cube([0.6, 0.6, 1]);
}}
"""
khay = f"""// Khay giữ mạch khi quét kem — {label}: hốc vừa mạch {bw:.1f} x {bh:.1f} x {PCB_T} mm + 4 chốt định vị
$fn = 32;
W = {W:.3f}; H = {H:.3f}; BASE = 3.0; PCB_T = {PCB_T}; CLR = {CLR};
pcb = {pcb_rect};
pegs = {[list(p) for p in pegs]};
difference() {{
  cube([W, H, BASE + PCB_T]);
  translate([pcb[0] - CLR, pcb[1] - CLR, BASE]) cube([pcb[2] + 2 * CLR, pcb[3] + 2 * CLR, PCB_T + 1]);
  // 2 khe ngón tay để lấy mạch ra
  for (x = [pcb[0] + pcb[2] / 2]) for (y = [pcb[1] - 4, pcb[1] + pcb[3] - 4]) translate([x - 9, y, BASE - 1.2]) cube([18, 8, PCB_T + 3]);
}}
for (p = pegs) translate([p[0], p[1], BASE + PCB_T]) cylinder(d = {PEG_D}, h = 4.0);
"""
open(f"{out}/{name}_stencil.scad", "w").write(stencil)
open(f"{out}/{name}_khay.scad", "w").write(khay)
rep = [f"Khuôn dán thiếc {label}", f"Mạch {bw:.1f} x {bh:.1f} mm · tấm khuôn {W:.1f} x {H:.1f} x {T} mm",
       f"Linh kiện có lỗ khuôn: {kept} · số lỗ: {len(polys)}",
       "Hàn tay (vách giữa pad < %.2f mm, không in được): %s" % (MIN_WEB, ", ".join(skipped) if skipped else "không có")]
open(f"{out}/{name}_bao-cao.txt", "w").write("\n".join(rep) + "\n")
print("\n".join(rep))
if "--no-stl" not in sys.argv:
    ps = [subprocess.Popen(["openscad", "-q", "-o", f"{out}/{name}_{k}.stl", f"{out}/{name}_{k}.scad"]) for k in ("stencil", "khay")]
    for p in ps:
        p.wait()
    print("stl ok")
