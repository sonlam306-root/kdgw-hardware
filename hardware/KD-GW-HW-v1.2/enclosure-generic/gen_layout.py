"""Sinh kdgw_layout.scad từ vị trí cổng thật trên PCB (main_ports.json, relay_ports.json)."""
import json, sys

m = json.load(open(sys.argv[1]))
PROFILE = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
OUT = sys.argv[4] if len(sys.argv) > 4 else "kdgw_layout.scad"
RENAME = {p["port"]: p["label"] for p in PROFILE["ports"]} if PROFILE else {}
r = json.load(open(sys.argv[2]))

Z = {  # cửa sổ theo loại footprint: (z0, cao)
    "PhoenixContact_MC": (-0.5, 10.5),
    "PinHeader": (-0.5, 6.0),
    "JST_SH": (-0.5, 5.0),
    "BarrelJack": (-0.5, 12.0),
}
win, lab = [], []
for h in m["headers"]:
    z0, hh = next(v for k, v in Z.items() if h["fp"].startswith(k))
    win.append((h["side"], round(h["from"] + 0.6, 2), round(h["to"] - h["from"] - 1.2, 2), z0, hh))
# USB DevKit (giữa 2 hàng chân), RJ45 module W5500, dây bẹ sang relay
j4, j5 = m["parts"]["J4"], m["parts"]["J5"]
usb_c = (j4[0] + j5[2]) / 2
win.append(("B", round(usb_c - 7, 2), 14, 8.5, 9))
j6 = m["parts"]["J6"]
rj_c = (j6[0] + j6[2]) / 2
win.append(("B", round(rj_c - 8.5, 2), 17, 11.0, 16))
win.append(("R", 10.0, 57.0, 12.0, 10.0))

short = {"3V3 5V G": "3V3 5V G", "RS485": "485", "PWR1": "P1", "PWR2": "P2", "DI-F": "DI-F"}
for l in m["labels"]:
    t = l["text"]
    size = 2.4 if len(t) <= 4 else 1.7
    if t.startswith("DI") and t != "DI-F":
        t, size = t[2:], 2.4          # 1..8, chữ "DI" in riêng phía trên
    if t == "G":
        size = 2.4
    if (t in RENAME and not t.startswith("DI") and t not in ("RS485", "I2C")) or t == "DI-F":
        t = RENAME.get("DI-F" if t == "DI-F" else t, t)
        size = 2.0 if len(t) <= 5 else 1.5
    tops = [w[3] + w[4] for w in win if w[0] == l["side"] and w[1] - 0.5 <= l["at"] <= w[1] + w[2] + 0.5 and w[3] < 0]
    zl = (max(tops) if tops else 10.0) + 1.2
    lab.append((l["side"], round(l["at"], 2), round(zl, 2), size, short.get(t, t)))
di = next(h for h in m["headers"] if h["ref"] == "J10")
lab.append(("L", round((di["from"] + di["to"]) / 2, 2), 15.5, 2.6, "DI"))
lab.append(("B", round(usb_c, 2), 18.8, 2.4, "USB"))
lab.append(("B", round(rj_c, 2), 7.4, 2.4, "LAN"))
pw = next(h for h in m["headers"] if h["ref"] == "J15")
fuse_x = round((pw["from"] + pw["to"]) / 2, 2)
lab.append(("B", fuse_x, 26.8, 2.0, "FUSE 5A"))

def arr(name, rows):
    def f(v):
        return f'"{v}"' if isinstance(v, str) else str(v)
    return f"{name} = [\n" + ",\n".join("  [" + ", ".join(f(v) for v in row) + "]" for row in rows) + "\n];\n"

out = ["// SINH TỰ ĐỘNG từ PCB (gen_layout.py) – không sửa tay\n",
       f"pcb_size = [{m['board'][0]}, {m['board'][1]}];\npcb_t = 1.6;\n",
       arr("pcb_holes", [[round(x, 2), round(y, 2)] for x, y in m["holes"]]),
       arr("windows", win), arr("labels", lab),
       f"fuse_hole = [{fuse_x}, 19, 12.5];\n",
       f"rpcb_size = [{r['board'][0]}, {r['board'][1]}];\n",
       arr("rholes", [[round(x, 2), round(y, 2)] for x, y in r["holes"]]),
       "ribbon_win = [10, 57, 12, 10];   // [y bắt đầu, dài, z0, cao] theo toạ độ PCB lõi\n",
       arr("relay_com_x", [[round(l["at"], 2)] for l in r["labels"] if l["side"] == "F" and l["text"].startswith("COM")]).replace("[[", "[").replace("]]", "]").replace("  [", "  ").replace("],\n", ",\n").replace("]\n];", "\n];"),
       '// --- chữ nổi: make_project.py ghi đè theo profile ---\n',
       'lid_texts = [["KD-GW", 7, 4], ["Gateway IoT đa năng", 4.4, -6]];\n',
       'relay_lid_texts = [["RELAY", 6, 4], ["220V", 5, -6]];\n',
       'n_relay_mod = 2;\n',
       "relay_labels = [" + ", ".join(f'[{m}, {c}, "{m*8+c+1}", ["RLY{m*8+c+1}"], 2.2]' for m in (0, 1) for c in range(8)) + "];\n"]
open(OUT, "w").write("".join(out))
print("ok", len(win), "cua so,", len(lab), "nhan")
