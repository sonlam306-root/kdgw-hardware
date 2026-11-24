"""Bố trí mạch chính 100 x 100."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from build_pcb import PCB

def layout(p):
    # ---- cạnh trước: AI1-3, AI4-6, OW+LOAD
    p.edge("J12", "F", 0.5)
    p.edge("J13", "F", 34.8)
    p.edge("J14", "F", 69.3)
    # ---- cạnh trái: DI, nguồn/DI-FAST/RS485
    p.edge("J10", "L", 11.2)
    p.edge("J11", "L", 50.4)
    # ---- cạnh sau
    p.edge("J15", "B", 0.5)        # PWR1-2
    p.edge("J16", "B", 22.6)       # SERVO
    p.edge("J7", "B", 34.8)        # I2C-EXT
    p.edge("J1", "B", 88.2)        # jack DC
    p.at("J2", 82.4, 93.2, 180)    # domino tới giá cầu chì (bên trong)
    # ---- ESP32 DevKit (USB ra sau), W5500
    p.anchor("J5", 20.3, 41.78, 180)
    p.anchor("J4", 45.7, 41.78, 180)
    p.at("J6", 63.0, 49.0, 90)
    # ---- lỗ M3
    for r, (x, y) in zip(["H1", "H2", "H3", "H4"], [(14.6, 14.6), (14.6, 85.5), (95.9, 38.0), (95.9, 79.0)]):
        p.anchor(r, x, y)
    # ---- vùng A: MCP, ULN, IDC, HX711
    p.at("U3", 24.6, 21.6, 0)
    p.at("U4", 37.6, 21.6, 0)
    p.at("U5", 50.0, 18.4, 0)
    p.at("U6", 62.0, 18.4, 0)
    p.at("J8", 82.6, 16.9, 90)
    p.at("J9", 82.6, 27.6, 90)
    p.at("U7", 52.0, 30.0, 90)
    p.at("Q1", 60.0, 27.9, 0)
    p.at("R28", 60.0, 31.2, 0); p.at("R29", 63.6, 31.2, 0)
    p.at("C17", 63.8, 27.9, 0); p.at("C18", 60.0, 34.0, 0); p.at("C19", 63.6, 34.0, 0)
    p.at("C20", 66.6, 31.2, 90); p.at("C21", 66.6, 34.6, 0)
    p.at("C7", 21.0, 32.4, 0); p.at("C8", 41.6, 32.4, 0)
    p.at("R2", 26.0, 32.4, 0); p.at("R3", 29.6, 32.4, 0); p.at("R4", 33.2, 32.4, 0)
    p.at("C9", 50.0, 25.3, 0); p.at("C10", 62.0, 25.3, 0)
    # ---- dải trái x 11..18: AI R/C, DI R
    for k in range(6):
        p.at(f"R{21+k}", 12.9, 19.8 + 2.4 * k, 0)
        p.at(f"C{11+k}", 16.6, 19.8 + 2.4 * k, 0)
    for k in range(8):
        p.at(f"R{5+2*k}", 12.9, 35.2 + 1.9 * k, 0)
        p.at(f"R{6+2*k}", 16.6, 35.2 + 1.9 * k, 0)
    # ---- vùng D (dưới DevKit, x 22..44)
    p.at("BZ1", 37.8, 44.5, 0)
    p.at("Q5", 24.8, 41.5, 0); p.at("R41", 28.6, 41.5, 0)
    p.at("R42", 24.8, 45.0, 0); p.at("R43", 28.6, 45.0, 0)
    p.at("Q3", 25.0, 52.0, 0); p.at("D6", 33.0, 52.0, 0); p.at("R36", 25.0, 55.6, 0); p.at("R37", 29.0, 55.6, 0)
    p.at("Q4", 25.0, 60.0, 0); p.at("D7", 33.0, 60.0, 0); p.at("R38", 25.0, 63.6, 0); p.at("R39", 29.0, 63.6, 0)
    p.at("R40", 40.4, 52.0, 0); p.at("R27", 40.4, 56.0, 0)
    p.at("R34", 37.0, 66.0, 0); p.at("R35", 40.8, 66.0, 0); p.at("D5", 38.6, 70.0, 0)
    p.at("U8", 28.4, 75.6, 0); p.at("Q2", 37.0, 74.6, 0); p.at("R30", 37.0, 78.0, 0)
    p.at("R31", 24.6, 69.4, 0); p.at("R32", 28.4, 69.4, 0); p.at("R33", 24.6, 81.8, 0)
    p.at("JP1", 29.0, 81.8, 0); p.at("C22", 37.0, 81.4, 0)
    # ---- vùng E (dưới module W5500)
    p.at("U2", 58.0, 64.0, 0); p.at("C5", 52.0, 58.4, 0); p.at("C6", 64.6, 58.4, 0)
    p.at("R1", 70.0, 64.0, 0); p.at("D4", 73.6, 64.0, 0)
    # ---- vùng B: nguồn
    p.at("U1", 86.0, 48.6, 0)
    p.at("L1", 84.6, 62.2, 0)
    p.at("C1", 83.6, 74.55, 0)
    p.at("C3", 96.2, 62.4, 90)
    p.at("D3", 96.2, 52.4, 90)
    p.at("C2", 92.8, 56.0, 90); p.at("C4", 92.8, 70.6, 90)
    p.at("D2", 95.8, 71.6, 90)
    p.at("D1", 82.6, 83.65, 0)


if __name__ == "__main__":
    p = PCB(sys.argv[1], 100, 100)
    layout(p)
    missing, bad, out = p.check()
    print("THIEU:", missing)
    print("CHONG LAN:", bad)
    print("RA NGOAI MACH:", out)
    json.dump({r: p.world_bbox(r) for r in p.place}, open(sys.argv[2], "w"))
