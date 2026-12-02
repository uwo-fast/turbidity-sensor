// Fit checks for the Nano shield tray. Each check draws the material that should not exist, so
// this file renders empty while every fit holds. `just check-nano-shield-case` fails on anything it
// draws, and renders it with both flange types, ties and ears.
include <../../hardware/nano-shield-case/nano_shield_case.scad>
part = "none";

// the board, 0.01 inside its own surface, inside the tray: the standoffs bear on its underside
// and nothing enters it
intersection() { shield(-0.01); tray(); }
// the PCB and each edge part lowered 40 straight down into place, inside the tray: the board
// cannot go in
intersection() {
  union() {
    translate([0, 0, 0.01]) linear_extrude(40) shield_outline();
    for (p = shield_ports()) let(b = p[0])
      translate([b[0] + 0.01, b[2] + 0.01, b[4] + 0.01]) cube([b[1] - b[0] - 0.02, b[3] - b[2] - 0.02, 40]);
  }
  tray();
}
// the M3 shanks, the full screw length down from the PCB top face, inside the tray or the board:
// the holes do not line up
intersection() {
  for (h = holes) translate([h[0], h[1], bot_z]) cylinder(d=3.0, h=screw_len, $fn=24);
  union() { tray(); shield(); }
}
// the screw heads on the PCB top face, inside the tray: the rim blocks a screw
intersection() {
  for (h = holes) translate([h[0], h[1], pcb_t + 0.01]) cylinder(d=head_d, h=3.0, $fn=24);
  tray();
}
// the M3 nuts at the top of their traps, inside the tray
intersection() {
  for (h = holes) translate([h[0], h[1], nut_top - 2.4]) cylinder(d=5.5 / cos(30), h=2.4 - 0.01, $fn=6);
  tray();
}
// each plug's or wire's path, from its part out past the end wall, inside the tray: the notch is shut
intersection() {
  for (p = shield_ports()) let(b = p[0], d = p[1])
    translate([d < 0 ? x0 - 5 : b[0] + 0.01, b[2] + 0.01, b[4] + 0.01])
      cube([d < 0 ? b[1] - x0 + 5 - 0.01 : x1 + 5 - b[0], b[3] - b[2] - 0.02, b[5] - b[4] - 0.02]);
  tray();
}
