import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from build_pcb import PCB
from place_main import layout
p = PCB("main/kdgw_main.net", 100, 100)
layout(p)
F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
texts = [("Arden", 88.0, 3.0, 1.5, B, 0)]
board = p.build("main/kdgw_main.kicad_pcb", None, texts, None)
pcbnew.ExportSpecctraDSN(board, "main/kdgw_main.dsn")
json.dump({r: p.world_bbox(r) for r in p.place}, open("main/placement.json", "w"))
print("saved")
