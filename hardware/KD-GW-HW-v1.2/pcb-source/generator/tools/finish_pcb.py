"""Nhập kết quả đi dây (.ses) vào .kicad_pcb, đổ đồng GND 2 lớp, chạy DRC.
Dùng: /usr/bin/python3 finish_pcb.py board.kicad_pcb board.ses out.kicad_pcb drc.txt [zone_nets]
"""
import re, sys
import pcbnew

src, ses, out, drc = sys.argv[1:5]
board = pcbnew.LoadBoard(src)
t = open(ses).read()
res = re.search(r'\(routes\s*\(resolution um (\d+)\)', t)
scale = 1.0 / int(res.group(1)) / 1000.0 if res else 1e-4   # -> mm
FM = pcbnew.FromMM

def P(x, y):
    return pcbnew.VECTOR2I(FM(float(x) * scale), FM(-float(y) * scale))

layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
routes = t[t.find("(network_out"):]
ntr = nvia = 0
for m in re.finditer(r'\(net\s+("?)(.*?)\1\s*\n(.*?)(?=\n\s*\(net\s|\Z)', routes, re.S):
    name, body = m.group(2), m.group(3)
    net = board.FindNet(name)
    if net is None:
        print("khong tim thay net", name)
        continue
    for lay, w, pts in re.findall(r'\(path\s+(\S+)\s+(\d+)\s+([-\d\s]+)\)', body):
        nums = pts.split()
        xy = [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
        for a, b in zip(xy, xy[1:]):
            tr = pcbnew.PCB_TRACK(board)
            tr.SetStart(P(*a)); tr.SetEnd(P(*b))
            tr.SetWidth(FM(int(w) * scale))
            tr.SetLayer(layers[lay]); tr.SetNet(net)
            board.Add(tr); ntr += 1
    for x, y in re.findall(r'\(via\s+"?[^"\s]+"?\s+([-\d]+)\s+([-\d]+)', body):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(P(x, y))
        v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(net)
        board.Add(v); nvia += 1
print("tracks", ntr, "vias", nvia)

# đổ đồng GND hai mặt
gnd = board.FindNet("GND")
bb = board.GetBoardEdgesBoundingBox()
POUR = (len(sys.argv) < 6 or sys.argv[5] != "nopour")
for layer in ((pcbnew.F_Cu, pcbnew.B_Cu) if POUR else ()):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(gnd)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()),
                 (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
        ol.Append(x, y)
    z.SetLocalClearance(FM(0.3))
    z.SetMinThickness(FM(0.25))
    z.SetThermalReliefGap(FM(0.4))
    z.SetThermalReliefSpokeWidth(FM(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.Save(out)
pcbnew.WriteDRCReport(board, drc, pcbnew.EDA_UNITS_MILLIMETRES, True)
r = open(drc).read()
print(re.findall(r'\*\* Found \d+ [^\n]*', r))
