include <kdgw_enclosure.scad>
part = "none";
view = "all";
P = [pcb_off.x, pcb_off.y];                 // gốc PCB trong hộp
module at(x, y, z) translate([P.x + x, P.y + y, z]) children();
// đáy hộp lõi (cắt bớt nửa trên vách trước cho dễ nhìn)
color("#8fa9c4", 0.55) core_base();
// mạch chính
color("#1d6b3a") at(0, 0, pcb_z) cube([100, 100, pcb_t]);
// domino cạnh trước / trái / sau (khối xanh lá đậm)
color("#2e8b57") { at(0.5, 0, pcb_top) cube([96, 10.8, 9]); at(0, 11.2, pcb_top) cube([10.8, 73.2, 9]);
                   at(0.5, 89.2, pcb_top) cube([16.5, 10.8, 9]); }
// IDC
color("#333333") { at(68.1, 11.9, pcb_top) cube([29, 9.9, 9]); at(68.1, 22.6, pcb_top) cube([29, 9.9, 9]); }
// jack DC
color("#222222") at(88.2, 84, pcb_top) cube([11.5, 16, 11]);
// ESP32 DevKit trên socket 8.5 mm
color("#111111") { at(18.5, 40, pcb_top) cube([3.6, 49.3, 8.5]); at(44, 40, pcb_top) cube([3.6, 49.3, 8.5]); }
color("#202020") at(19, 37.5, pcb_top + 8.5) cube([28, 55, 1.6]);
color("#c0c0c0") at(29, 87.5, pcb_top + 10.1) cube([8, 5.5, 3]);          // micro USB
color("#d8d8d8") at(24, 38, pcb_top + 10.1) cube([18, 25, 3.2]);          // ESP32-WROOM
// W5500: socket 2x5 + module xanh 55 x 28, RJ45 quay ra mép sau
color("#111111") at(56.7, 46.4, pcb_top) cube([12.7, 5.2, 8.5]);
color("#f0c419") at(57.4, 47.1, pcb_top + 8.5) cube([11.4, 3.8, 2.5]);   // nhựa hàng chân
color("#1f3fa0") at(49.03, 45.5, pcb_top + 11) cube([28, 55, 1.6]);
color("#b8b8b8") at(55.03, 79.2, pcb_top + 12.6) cube([16, 21.3, 13.5]);  // RJ45 HR911105A
color("#202020") at(57.5, 99.6, pcb_top + 14.0) cube([11, 1.0, 8]);       // miệng RJ45
// cáp LAN cắm từ phía sau
color("#e8a33d") at(57.8, 101.5, pcb_top + 14.5) cube([10.4, 14, 7.5]);
color("#e8a33d") at(61.0, 115.5, pcb_top + 16.5) cube([4, 25, 4]);
