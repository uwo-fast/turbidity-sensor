// Fit checks for the adapter case. Each check draws the material that should not exist, so this
// file renders empty while every fit holds. `just check-adapter-case` fails on anything it draws.
// `just check-adapter-case` renders it with both flange types, ties and ears.
include <../../hardware/adapter-case/adapter_case.scad>
part = "none";

module parts() { base(); lid(); }

// the board, 0.01 inside its own surface, inside either part: the standoffs and pillars bear on
// its faces and nothing enters it
intersection() { adapter(-0.01); parts(); }
// the components grown by half the clearance, inside the lid: closer than clr / 2
intersection() { adapter_parts(clr / 2); lid(); }
// the PCB lowered 20 straight down into its pocket, inside the base: it cannot go in
intersection() {
  translate([0, 0, 0.01]) linear_extrude(20) adapter_outline();
  base();
}
// the M3 shanks, the full screw length down from the roof, inside either part or the board:
// the holes do not line up
intersection() {
  for (h = holes) translate([h[0], h[1], bot_z]) cylinder(d=3.0, h=screw_len, $fn=24);
  union() { parts(); adapter(); }
}
// the M3 nuts at the top of their traps, inside the base
intersection() {
  for (h = holes) translate([h[0], h[1], nut_top - 2.4]) cylinder(d=5.5 / cos(30), h=2.4 - 0.01, $fn=6);
  base();
}
// each plug's path, from its header face out past the end wall, inside the lid: the window is shut
intersection() {
  union() {
    box([out[0] + 0.01, out[3], split_z + 0.01], [out[1] - 0.01, case_l / 2 + 5, out[4] - 0.01]);
    box([probe[0] + 0.01, -case_l / 2 - 5, split_z + 0.01], [probe[1] - 0.01, probe[2], probe[4] - 0.01]);
  }
  lid();
}
// a 1.2 mm pick from above the roof down to the lever top, at both ends of its travel, inside the
// lid: the switch cannot be set
intersection() {
  for (s = [-1, 1]) translate([lever[0], lever[1] + s * lever[3] / 2, lever[2] + 0.01])
    cylinder(d=1.2, h=top_z - lever[2] + 5, $fn=16);
  lid();
}
// a finger cannot bump the lever: the slot is narrower than a fingertip can enter, and the lever
// sits well below the roof
assert(slot_w <= 3 && top_z - lever[2] >= 3, "slot_w, headroom: a finger can reach the switch lever");
