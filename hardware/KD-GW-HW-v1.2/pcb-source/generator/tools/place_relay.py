"""Bố trí mạch relay 75 x 100."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from build_pcb import PCB

XK = [17.125, 33.375, 49.625, 65.875]

def layout(p):
    for i in range(4):
        p.edge(f"J{3+i}", "F", 9.0 + 16.25 * i)       # RLY1-4 phía trước
        p.edge(f"J{7+i}", "B", 9.0 + 16.25 * i)       # RLY5-8 phía sau
    for k in range(1, 9):
        i = (k - 1) % 4
        x = XK[i]
        up = k <= 4
        Y = (lambda y: y) if up else (lambda y: 100 - y)
        p.at(f"K{k}", x, Y(21.3), 270 if up else 90)
        p.at(f"U{k}", x, Y(34.6), 0 if up else 180)
        r0 = 2 + 5 * (k - 1)
        for j, dx in enumerate((-5.4, -1.8, 1.8, 5.4)):
            p.at(f"R{r0+j}", x + dx, Y(39.0), 90 if False else 0)
        p.at(f"Q{k}", x - 4.6, Y(42.6), 0 if up else 180)
        p.at(f"D{2+2*(k-1)}", x + 2.8, Y(42.0), 0)
        p.at(f"R{r0+4}", x + 2.0, Y(44.6), 0)
        p.at(f"D{3+2*(k-1)}", x + 5.6, Y(44.6), 0)
    p.at("J1", 5.05, 50.0, 0)
    p.at("J2", 15.9, 50.0, 0)
    p.at("JP1", 25.9, 50.0, 90)
    p.at("C1", 36.0, 50.0, 0)
    p.at("R1", 51.2, 50.0, 0)
    p.at("D1", 55.2, 50.0, 0)
    for r, (x, y) in zip(["H1", "H2", "H3", "H4"], [(5, 20), (5, 80), (44.5, 50), (66.5, 50)]):
        p.anchor(r, x, y)


if __name__ == "__main__":
    p = PCB(sys.argv[1], 75, 100)
    layout(p)
    missing, bad, out = p.check()
    print("THIEU:", missing)
    print("CHONG LAN:", bad)
    print("RA NGOAI MACH:", out)
