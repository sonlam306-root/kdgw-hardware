import pcbnew, re
F = pcbnew.FromMM
b = pcbnew.LoadBoard("main/kdgw_main_routed.kicad_pcb")
fp = [f for f in b.GetFootprints() if f.GetReference() == "J6"][0]
for p in fp.Pads():
    p.SetShape(pcbnew.PAD_SHAPE_RECT if p.GetNumber() == "2" else pcbnew.PAD_SHAPE_CIRCLE)
# nhãn chân giống mặt sau module (nhìn từ trên xuống)
lab = {}
for p in fp.Pads():
    lab[p.GetNumber()] = (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
names = {"2": "GND", "4": "INT", "6": "RST", "8": "GND", "10": "5V",
         "1": "SCK", "3": "CS", "5": "MOSI", "7": "MISO", "9": "3V3"}
for n, t in names.items():
    x, y = lab[n]
    front = int(n) % 2 == 0
    tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetLayer(pcbnew.F_SilkS)
    tx.SetTextSize(pcbnew.VECTOR2I(F(0.7), F(0.7))); tx.SetTextThickness(F(0.12))
    tx.SetTextAngleDegrees(90)
    tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT if front else pcbnew.GR_TEXT_H_ALIGN_LEFT)
    tx.SetPosition(pcbnew.VECTOR2I(F(x), F(y + 1.3 if front else y - 1.3)))
    b.Add(tx)
# hướng dẫn chiều cắm
x6, y6 = lab["5"]
for txt, dy in (("W5500: RJ45 quay ra mep sau  ^", -6.3),):
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(F(0.8), F(0.8))); t.SetTextThickness(F(0.13))
    t.SetPosition(pcbnew.VECTOR2I(F(x6), F(y6 + dy))); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save("main/kdgw_main_routed.kicad_pcb")
pcbnew.WriteDRCReport(b, "main/drc_main.txt", pcbnew.EDA_UNITS_MILLIMETRES, True)
print(re.findall(r"\*\* Found \d+ [^\n]*", open("main/drc_main.txt").read()))
for p in sorted(fp.Pads(), key=lambda p: int(p.GetNumber())):
    print(p.GetNumber(), "VUONG" if p.GetShape() == pcbnew.PAD_SHAPE_RECT else "tron",
          round(pcbnew.ToMM(p.GetPosition().x) - 50, 2), round(150 - pcbnew.ToMM(p.GetPosition().y), 2), p.GetNetname())
