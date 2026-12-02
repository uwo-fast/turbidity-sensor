// Nano shield tray: an open printed tray for the DFRobot Gravity Nano I/O Shield (DFR0012) with
// its Arduino Nano.
//
// The board sits on three standoffs with its PCB in a pocket, and a rim stands rim_h above its top
// face. Three M3 screws pass down through the board's own mounting holes and the standoffs into hex
// nuts trapped in the floor. The top stays open for the Gravity header field. The barrel jack and
// both screw terminals pass through notches in the end walls, and the Nano's USB plug through a
// notch whenever the rim reaches it.
//
// Frame: the board's (../nano-shield/nano_shield.scad): origin at the bottom-left corner of the
// PCB, z = 0 at the PCB underside, the jack and USB toward -x.
//
// Export it with `just nano-shield-case`.

use <../nano-shield/nano_shield.scad>

/* [Output] */

// what to render; "none" renders nothing, for files that include this one
part = "assembly"; // [assembly, tray, none]
// print: lay the tray flat side down at z = 0 (ignored for the assembly)
orient = "assembly"; // [assembly, print]

/* [Fit] */
// clearance around the board and its parts, per side
clr = 0.4; // [0:0.05:1]
// clearance hole for the M3 screws
screw_d = 3.4;
// M3 screw length, under the head. The head bears on the board, and the floor's bottom face sits
// at the screw tip, so the screw engages the whole nut and does not stick out
screw_len = 10;
// M3 screw head diameter (5.5 socket head, up to 6.0 pan head); the rim clears it by clr
head_d = 6.0;
// M3 hex nut across flats, plus its fit allowance
nut_af = 5.5 + 0.3;
// M3 hex nut thickness, plus its fit allowance
nut_h = 2.4 + 0.2;
// Number of facets for circular features (higher = smoother)
facets = 64; // [24:8:192]

/* [Case] */
// side and end walls
wall = 2.0;
// rim height above the PCB top face
rim_h = 4.0; // [0:0.5:20]
// outside corner radius
case_r = 3.0;
// standoff diameter: no wider than the hole surround less 2 * clr
standoff_d = 5.2;

/* [Mounting] */
// flanges on the long sides: zip-tie slots, screw ears, or neither
mount = "ties"; // [ties, ears, none]
// how far each flange reaches out from the side wall (y)
flange_out = 8.0;
// flange length along the side (x)
flange_l = 14.0;
// flange thickness
flange_t = 3.0;
// zip-tie slot: along x and across y (fits ties up to 4.8 wide)
tie_l = 5.2;
tie_w = 2.0;
// screw ear hole (3.4 for M3, 4.5 for M4)
ear_hole_d = 3.4;

/* [Hidden] */
eps = 0.01;
// thinnest wall the asserts below accept
min_wall = 0.8;

pcb = shield_pcb();
pcb_t = pcb[2];
holes = shield_holes();
x0 = -clr - wall;
x1 = pcb[0] + clr + wall;
y0 = -clr - wall;
y1 = pcb[1] + clr + wall;
// Heights, from the board: the standoffs clear the solder tails by clr, and the screw head bears
// on the PCB top face, so the screw length sets the floor.
standoff_h = shield_tails() + clr;
standoff_z = -standoff_h; // floor top
top_z = pcb_t + rim_h;
bot_z = pcb_t - screw_len; // the screw tip
floor_t = standoff_z - bot_z;
// the nut sits at the top of its trap
nut_top = bot_z + nut_h;

assert(wall >= min_wall, "wall: thinner than min_wall");
assert(floor_t - nut_h >= min_wall, str("screw_len: too short, it leaves ", floor_t - nut_h,
  " of floor over the nuts; the shortest that works is ", ceil(screw_len - (floor_t - nut_h) + min_wall)));
assert(standoff_d <= shield_pad_d() - 2 * clr, "standoff_d: wider than the hole surround");
assert((standoff_d - screw_d) / 2 >= min_wall, "standoff_d: the screw hole leaves too thin a wall");
echo(str("nano shield tray: ", x1 - x0, " x ", y1 - y0, " x ", top_z - bot_z, " mm; ", len(holes),
  " x M3 x ", screw_len, " screws; floor ", floor_t, ", standoffs ", standoff_h, ", rim ", rim_h));

module box(p0, p1) {
  translate(p0) cube(p1 - p0);
}

module pose(lift) {
  if (orient == "print") translate([0, 0, lift]) children();
  else children();
}

// The flanges, at the floor: a rounded tab on each long side, with a tie slot or a screw hole.
module flanges() {
  xm = pcb[0] / 2;
  if (mount != "none")
    for (s = [-1, 1]) let(edge = s < 0 ? y0 : y1, yc = edge + s * flange_out / 2) difference() {
      hull() {
        translate([xm - flange_l / 2, edge - s * wall - (s < 0 ? 0 : eps), bot_z]) cube([flange_l, eps, flange_t]);
        translate([xm, yc, bot_z]) cylinder(d=flange_out, h=flange_t, $fn=facets);
      }
      translate([xm, yc, bot_z - 1])
        if (mount == "ties")
          box([-tie_l / 2, -tie_w / 2, 0], [tie_l / 2, tie_w / 2, flange_t + 2]);
        else
          cylinder(d=ear_hole_d, h=flange_t + 2, $fn=facets);
    }
}

module tray() {
  difference() {
    union() {
      // the walls and floor, every cut from the floor top up
      difference() {
        translate([0, 0, bot_z]) linear_extrude(top_z - bot_z)
          translate([x0 + case_r, y0 + case_r]) offset(r=case_r) square([x1 - x0 - 2 * case_r, y1 - y0 - 2 * case_r]);
        translate([0, 0, standoff_z]) linear_extrude(top_z - standoff_z + 1) shield_outline(clr);
        // each edge part the wall reaches, with its plug or wires, out through the wall
        for (p = shield_ports()) let(b = p[0], d = p[1]) if (b[4] - clr < top_z)
          box([d < 0 ? x0 - 1 : b[0] - clr, b[2] - clr, standoff_z],
              [d < 0 ? b[1] + clr : x1 + 1, b[3] + clr, top_z + 1]);
        // room for each screw head
        for (h = holes) translate([h[0], h[1], standoff_z]) cylinder(d=head_d + 2 * clr, h=top_z - standoff_z + 1, $fn=facets);
      }
      // the standoffs go on after the cuts
      for (h = holes) translate([h[0], h[1], standoff_z - eps]) cylinder(d=standoff_d, h=standoff_h + eps, $fn=facets);
      flanges();
    }
    for (h = holes) {
      translate([h[0], h[1], bot_z - 1]) cylinder(d=screw_d, h=top_z - bot_z + 2, $fn=facets);
      translate([h[0], h[1], bot_z - 1]) cylinder(d=nut_af / cos(30), h=nut_h + 1, $fn=6);
    }
  }
}

if (part == "tray") {
  pose(-bot_z) tray();
} else if (part == "none") {
  // include <nano_shield_case.scad> for the modules and dimensions without geometry
} else {
  color("dimgray") tray();
  %shield();
}
