// Cây gạt kem hàn (squeegee) cho khuôn dán thiếc KD-GW — tay cầm kẹp lưỡi thay được
// Lưỡi rộng 125 mm: gạt 1 lần phủ hết mạch 100 mm (mạch chính) và 75 mm (mạch relay).
// part: "tay" (tay cầm) | "luoi" (lưỡi in TPU/PETG) | "assembly"
part = "assembly";
$fn = 40;
L = 125;            // bề rộng lưỡi
blade_t = 1.2;      // dày lưỡi (TPU 95A khuyên dùng; PETG được)
blade_h = 32;       // cao lưỡi (10 mm kẹp trong tay + 22 mm thò ra)
slot = blade_t + 0.25;
grip_w = 16;        // dày tay cầm
grip_h = 30;
screw_x = [-45, 0, 45];
label = "NEXUS BOX";

module tay() {
  difference() {
    union() {
      // thân kẹp
      translate([-L/2, -grip_w/2, 0]) cube([L, grip_w, 16]);
      // tay nắm bo tròn phía trên
      hull() {
        translate([-L/2 + 8, 0, 16]) rotate([0, 90, 0]) cylinder(d = grip_w, h = L - 16);
        translate([-L/2 + 14, 0, grip_h - 5]) rotate([0, 90, 0]) cylinder(d = 10, h = L - 28);
      }
    }
    // khe kẹp lưỡi (mở phía dưới, sâu 10 mm)
    translate([-L/2 - 1, -slot/2, -1]) cube([L + 2, slot, 11]);
    // 3 lỗ vít M3 xuyên ngang + hốc đai ốc
    for (x = screw_x) translate([x, 0, 5.5]) rotate([90, 0, 0]) {
      cylinder(d = 3.4, h = grip_w + 2, center = true);
      translate([0, 0, grip_w/2 - 2.4]) cylinder(d = 6.4, h = 3, $fn = 6);
      translate([0, 0, -grip_w/2 - 0.6]) cylinder(d = 6, h = 3);
    }
    // rãnh bám ngón cái
    for (i = [-3:3]) translate([i * 6, 0, grip_h - 0.6]) cube([2, 12, 2], center = true);
  }
  // chữ nổi hai bên tay nắm
  for (s = [-1, 1]) translate([0, s * (grip_w/2 - 0.01), 12.4]) rotate([90, 0, s > 0 ? 180 : 0])
    linear_extrude(0.6) text(label, size = 4.0, font = "DejaVu Sans:style=Bold", halign = "center", valign = "center");
}

module luoi() {
  difference() {
    // lưỡi, mép gạt vát 45° một bên (mép dưới)
    hull() {
      translate([-L/2, 0, 2]) cube([L, blade_t, blade_h - 2]);
      translate([-L/2, 0, 0]) cube([L, 0.45, 2]);
    }
    for (x = screw_x) translate([x, blade_t / 2, blade_h - 4.5]) rotate([90, 0, 0]) cylinder(d = 3.4, h = 4, center = true);
  }
}

if (part == "tay") translate([0, 0, 0]) tay();
if (part == "luoi") rotate([90, 0, 0]) luoi();          // in nằm phẳng
if (part == "assembly") {
  color("#2f5d8a") translate([0, 0, blade_h - 10]) tay();
  color("#f2c14e") translate([0, -blade_t/2, 0]) luoi();
}
