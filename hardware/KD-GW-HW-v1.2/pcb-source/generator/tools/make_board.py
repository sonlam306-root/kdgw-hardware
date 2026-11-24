"""Dựng .kicad_pcb + nhãn silkscreen + DSN; xuất JSON vị trí cổng cho vỏ hộp.
Dùng: /usr/bin/python3 make_board.py main|relay
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from build_pcb import PCB, OX, OY

which = sys.argv[1]
F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
if which == "main":
    import place_main as pl
    W, H = 100, 100
    net, out = "main/kdgw_main.net", "main/kdgw_main"
    groups = {
        "J12": [(1, 3, "AI1"), (4, 6, "AI2"), (7, 9, "AI3")],
        "J13": [(1, 3, "AI4"), (4, 6, "AI5"), (7, 9, "AI6")],
        "J14": [(1, 3, "OW"), (4, 7, "LOAD")],
        "J10": [(1, 1, "DI1"), (2, 2, "DI2"), (3, 3, "DI3"), (4, 4, "DI4"), (5, 5, "G"),
                (6, 6, "DI5"), (7, 7, "DI6"), (8, 8, "DI7"), (9, 9, "DI8"), (10, 10, "G")],
        "J11": [(1, 3, "3V3 5V G"), (4, 6, "DI-F"), (7, 9, "RS485")],
        "J15": [(1, 2, "PWR1"), (3, 4, "PWR2")],
        "J16": [(1, 3, "SERVO")],
        "J7": [(1, 4, "I2C")],
        "J1": [(1, 1, "12V")],
    }
    extra = [("RELAY-A", "J8"), ("RELAY-B", "J9"), ("W5500", "J6"), ("FUSE", "J2")]
    arden = ("Arden", 6.5, 2.0)
else:
    import place_relay as pl
    W, H = 75, 100
    net, out = "relay/kdgw_relay.net", "relay/kdgw_relay"
    groups = {f"J{3+i}": [(1, 1, "NC"), (2, 2, f"COM{1+i}"), (3, 3, "NO")] for i in range(4)}
    groups.update({f"J{7+i}": [(1, 1, "NC"), (2, 2, f"COM{5+i}"), (3, 3, "NO")] for i in range(4)})
    extra = [("IDC", "J1"), ("JD-VCC", "J2")]
    arden = ("Arden", 5.0, 2.0)

p = PCB(net, W, H)
pl.layout(p)
texts = [(arden[0], arden[1], arden[2], 1.5, B, 0)]
board = p.build(out + ".kicad_pcb", None, texts, None)

def L(X, Y):
    return X - OX, OY + H - Y

fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
encl = {"board": [W, H], "headers": [], "labels": [], "holes": []}
for ref, grp in groups.items():
    fp = fps[ref]
    x0, y0, x1, y1 = p.world_bbox(ref)
    lx0, ly1 = L(x0, y0); lx1, ly0 = L(x1, y1)
    side = "F" if ly0 < 0.6 else "B" if ly1 > H - 0.6 else "L" if lx0 < 0.6 else "R"
    along = (lx0, lx1) if side in "FB" else (ly0, ly1)
    encl["headers"].append({"ref": ref, "side": side, "from": along[0], "to": along[1],
                            "fp": p.fp[ref].split(":")[1]})
    for a, b, txt in grp:
        pts = [fp.FindPadByNumber(str(n)).GetPosition() for n in range(a, b + 1)]
        cx = sum(pcbnew.ToMM(q.x) for q in pts) / len(pts)
        cy = sum(pcbnew.ToMM(q.y) for q in pts) / len(pts)
        lx, ly = L(cx, cy)
        c = lx if side in "FB" else ly
        encl["labels"].append({"side": side, "at": c, "text": txt})
        # nhãn trên mạch, ngay sau thân cổng
        if side == "F":
            tx, ty, ang = lx, ly1 + 1.1, 0
        elif side == "B":
            tx, ty, ang = lx, ly0 - 1.1, 0
        elif side == "L":
            tx, ty, ang = lx1 + 1.1, ly, 90
        else:
            tx, ty, ang = lx0 - 1.1, ly, 90
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        X, Y = p.K(tx, ty)
        t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(X), pcbnew.FromMM(Y)))
        t.SetLayer(F)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        t.SetTextThickness(pcbnew.FromMM(0.15))
        t.SetTextAngleDegrees(ang)
        board.Add(t)
for txt, ref in extra:
    x0, y0, x1, y1 = p.world_bbox(ref)
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM((x0 + x1) / 2), pcbnew.FromMM(y0 - 0.9)))
    t.SetLayer(F)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
    t.SetTextThickness(pcbnew.FromMM(0.15))
    board.Add(t)
# ẩn ký hiệu linh kiện nhỏ cho silkscreen gọn
for ref, fp in fps.items():
    if ref[0] in "RCQ" or (ref[0] == "D" and ref not in ("D1",)) or ref.startswith("JP"):
        fp.Reference().SetVisible(False)
for ref in fps:
    if ref.startswith("H"):
        X, Y, _ = p.place[ref]
        encl["holes"].append(list(L(X, Y)))
for ref in ("J4", "J5", "J6", "J8", "J9", "J1"):
    if ref in p.place:
        x0, y0, x1, y1 = p.world_bbox(ref)
        encl.setdefault("parts", {})[ref] = [*L(x0, y1), *L(x1, y0)]
pcbnew.SaveBoard(out + ".kicad_pcb", board)
pcbnew.ExportSpecctraDSN(board, out + ".dsn")
json.dump(encl, open(out + "_ports.json", "w"), indent=1)
print("saved", out)
