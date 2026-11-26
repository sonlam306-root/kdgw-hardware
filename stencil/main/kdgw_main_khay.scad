// Khay giữ mạch khi quét kem — KD-GW MAIN v1.2: hốc vừa mạch 100.1 x 100.1 x 1.6 mm + 4 chốt định vị
$fn = 32;
W = 136.100; H = 136.100; BASE = 3.0; PCB_T = 1.6; CLR = 0.15;
pcb = [18.0, 18.0, 100.1, 100.1];
pegs = [[6, 6], [130.1, 6], [130.1, 130.1], [6, 130.1]];
difference() {
  cube([W, H, BASE + PCB_T]);
  translate([pcb[0] - CLR, pcb[1] - CLR, BASE]) cube([pcb[2] + 2 * CLR, pcb[3] + 2 * CLR, PCB_T + 1]);
  // 2 khe ngón tay để lấy mạch ra
  for (x = [pcb[0] + pcb[2] / 2]) for (y = [pcb[1] - 4, pcb[1] + pcb[3] - 4]) translate([x - 9, y, BASE - 1.2]) cube([18, 8, PCB_T + 3]);
}
for (p = pegs) translate([p[0], p[1], BASE + PCB_T]) cylinder(d = 3.0, h = 4.0);
