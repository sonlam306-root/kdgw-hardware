"""Dựng PCB từ netlist + bảng vị trí (chạy bằng /usr/bin/python3 có pcbnew).
Toạ độ bố trí (lx, ly): gốc góc trước-trái, lx sang phải, ly ra sau (mm).
KiCad: X = OX + lx, Y = OY + H - ly.
"""
import re, json, math, sys, os
import pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from fpgeo import geo

FPDIR = "/usr/share/kicad/footprints/"
OX, OY = 50.0, 50.0


def parse_net(path):
    t = open(path).read()
    comps = re.findall(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "([^"]*)"\)', t)
    pinnet = {}
    for name, body in re.findall(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)(?=\(net \(code|\Z)', t, re.S):
        nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body)
        if name.startswith("unconnected-"):
            continue
        for r, p in nodes:
            pinnet[(r, p)] = name.lstrip("/")
    return comps, pinnet


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def rbbox(fpid, deg):
    (x0, y0, x1, y1), pads = geo(fpid)
    pts = [rot(x, y, deg) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def opening_rot(fpid, side):
    """Chọn góc xoay để miệng cắm (phía thân nhô xa nhất khỏi chân) hướng ra cạnh."""
    (x0, y0, x1, y1), pads = geo(fpid)
    pxs = [p[1] for p in pads]; pys = [p[2] for p in pads]
    ext = {(-1, 0): min(pxs) - x0, (1, 0): x1 - max(pxs), (0, -1): min(pys) - y0, (0, 1): y1 - max(pys)}
    d = max(ext, key=ext.get)
    want = {"F": (0, 1), "B": (0, -1), "L": (-1, 0), "R": (1, 0)}[side]
    for deg in (0, 90, 180, 270):
        v = rot(d[0], d[1], deg)
        if round(v[0]) == want[0] and round(v[1]) == want[1]:
            return deg
    raise RuntimeError(fpid)


class PCB:
    def __init__(self, netfile, W, H):
        self.W, self.H = W, H
        self.comps, self.pinnet = parse_net(netfile)
        self.fp = {r: f for r, v, f in self.comps}
        self.val = {r: v for r, v, f in self.comps}
        self.place = {}   # ref -> (anchor_x, anchor_y, deg)  (KiCad mm)

    def K(self, lx, ly):
        return OX + lx, OY + self.H - ly

    # tâm courtyard tại (lx, ly)
    def at(self, ref, lx, ly, deg=0):
        bx0, by0, bx1, by1 = rbbox(self.fp[ref], deg)
        X, Y = self.K(lx, ly)
        self.place[ref] = (X - (bx0 + bx1) / 2, Y - (by0 + by1) / 2, deg)

    # điểm gốc footprint (chân 1 / tâm lỗ) tại (lx, ly)
    def anchor(self, ref, lx, ly, deg=0):
        X, Y = self.K(lx, ly)
        self.place[ref] = (X, Y, deg)

    # sát cạnh, miệng cắm hướng ra ngoài; start = toạ độ dọc cạnh nơi courtyard bắt đầu
    def edge(self, ref, side, start, overhang=0.0):
        deg = opening_rot(self.fp[ref], side)
        bx0, by0, bx1, by1 = rbbox(self.fp[ref], deg)
        if side == "F":
            X = OX + start - bx0; Y = OY + self.H + overhang - by1
        elif side == "B":
            X = OX + start - bx0; Y = OY - overhang - by0
        elif side == "L":
            Y = OY + self.H - start - by1; X = OX - overhang - bx0
        else:
            Y = OY + self.H - start - by1; X = OX + self.W + overhang - bx1
        self.place[ref] = (X, Y, deg)

    def grid(self, refs, lx0, ly0, dx, dy, cols, deg=0):
        for i, r in enumerate(refs):
            self.at(r, lx0 + (i % cols) * dx, ly0 - (i // cols) * dy, deg)

    def world_bbox(self, ref):
        X, Y, deg = self.place[ref]
        bx0, by0, bx1, by1 = rbbox(self.fp[ref], deg)
        return X + bx0, Y + by0, X + bx1, Y + by1

    def check(self):
        missing = [r for r, v, f in self.comps if r not in self.place]
        refs = list(self.place)
        bad = []
        for i in range(len(refs)):
            a = self.world_bbox(refs[i])
            for j in range(i + 1, len(refs)):
                b = self.world_bbox(refs[j])
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 0.05 and oy > 0.05:
                    bad.append((refs[i], refs[j], round(ox, 2), round(oy, 2)))
        out = []
        for r in refs:
            x0, y0, x1, y1 = self.world_bbox(r)
            if x0 < OX - 0.01 or y0 < OY - 0.01 or x1 > OX + self.W + 0.01 or y1 > OY + self.H + 0.01:
                out.append((r, round(x0 - OX, 2), round(OY + self.H - y1, 2), round(x1 - OX, 2), round(OY + self.H - y0, 2)))
        return missing, bad, out

    # ------------------------------------------------------------------
    def build(self, path, netclasses, texts, rules):
        board = pcbnew.BOARD()
        ds = board.GetDesignSettings()
        ds.SetCopperLayerCount(2)
        nets = {}
        for (r, p), n in self.pinnet.items():
            if n not in nets:
                ni = pcbnew.NETINFO_ITEM(board, n)
                board.Add(ni)
                nets[n] = ni
        for ref, val, fpid in self.comps:
            lib, name = fpid.split(":")
            fp = pcbnew.FootprintLoad(FPDIR + lib + ".pretty", name)
            fp.SetFPID(pcbnew.LIB_ID(lib, name))
            fp.SetReference(ref)
            fp.SetValue(val)
            fp.Value().SetVisible(False)
            fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
            fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
            X, Y, deg = self.place[ref]
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(X), pcbnew.FromMM(Y)))
            fp.SetOrientationDegrees(deg)
            for pad in fp.Pads():
                n = self.pinnet.get((ref, pad.GetNumber()))
                if n:
                    pad.SetNet(nets[n])
            board.Add(fp)
        # viền mạch
        pts = [(0, 0), (self.W, 0), (self.W, self.H), (0, self.H)]
        for i in range(4):
            s = pcbnew.PCB_SHAPE(board)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            a, b = pts[i], pts[(i + 1) % 4]
            s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(OX + a[0]), pcbnew.FromMM(OY + a[1])))
            s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(OX + b[0]), pcbnew.FromMM(OY + b[1])))
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(pcbnew.FromMM(0.1))
            board.Add(s)
        # chữ silkscreen
        for (txt, lx, ly, size, layer, deg) in texts:
            t = pcbnew.PCB_TEXT(board)
            t.SetText(txt)
            X, Y = self.K(lx, ly)
            t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(X), pcbnew.FromMM(Y)))
            t.SetLayer(layer)
            t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
            t.SetTextThickness(pcbnew.FromMM(max(0.12, size * 0.15)))
            t.SetTextAngleDegrees(deg)
            if layer == pcbnew.B_SilkS:
                t.SetMirrored(True)
            board.Add(t)
        board.SetFileName(path)
        pcbnew.SaveBoard(path, board)
        return board
