// Adapter case: a printed case for the DFRobot SEN0189 adapter board.
//
// The board sits on four standoffs in the base, with its PCB recessed in a pocket. The lid closes
// over it, and four M3 screws pass down through the lid, the board's own mounting holes and the
// standoffs into hex nuts trapped in the floor. Pillars under the lid clamp the board on its hole
// pads. Both connectors stay reachable through windows in the end walls, and the A/D switch
// through a recessed slot in the lid that a pick reaches but a finger does not.
//
// Frame: the board's (../adapter/adapter.scad): origin on the PCB centre, z = 0 at the PCB
// underside, +y toward the output connector, -y toward the probe connector. The base sits below
// z = split_z (the PCB top face), the lid above.
//
// Export both parts with `just adapter-case`.

use <../adapter/adapter.scad>

/* [Output] */

// which part(s) to render; "none" renders nothing, for files that include this one
part = "assembly"; // [assembly, base, lid, none]
// print: lay base or lid flat side down at z = 0 (ignored for the assembly)
orient = "assembly"; // [assembly, print]

/* [Fit] */
// clearance around the board and its components, per side
clr = 0.4; // [0:0.05:1]
// clearance hole for the M3 screws
screw_d = 3.4;
// M3 screw length, under the head. It sets the floor: the bottom face sits at the screw tip, so
// the screw engages the whole nut and does not stick out
screw_len = 18;
// M3 hex nut across flats, plus its fit allowance
nut_af = 5.5 + 0.3;
// M3 hex nut thickness, plus its fit allowance
nut_h = 2.4 + 0.2;
// Number of facets for circular features (higher = smoother)
facets = 64; // [24:8:192]

/* [Case] */
// side and end walls
wall = 2.0;
// roof
roof_t = 2.0;
// standoff diameter: it bears on the hole pad, so no wider than the pad less 2 * clr
standoff_d = 5.2;
// extra room above the tallest component, on top of clr; it makes the lid taller, and needs a
// screw that much longer
headroom_extra = 0; // [0:0.5:10]
// lid pillar diameter: the pillars clamp the board on its hole pads
pillar_d = 5.2;
// switch slot: width (x) and how far it extends beyond the lever travel at each end (y)
slot_w = 2.6;
slot_end = 1.5;
// pin holes over the PWR and Dout LEDs
led_hole_d = 1.5;

/* [Mounting] */
// side flanges on the base: zip-tie slots, screw ears, or neither
mount = "ties"; // [ties, ears, none]
// how far each flange reaches out from the side wall (x)
flange_out = 8.0;
// flange length along the side (y)
flange_l = 14.0;
// flange thickness
flange_t = 3.0;
// zip-tie slot: along y and across x (fits ties up to 4.8 wide)
tie_l = 5.2;
tie_w = 2.0;
// screw ear hole (3.4 for M3, 4.5 for M4)
ear_hole_d = 3.4;

/* [Hidden] */
eps = 0.01;
// thinnest wall the asserts below accept
min_wall = 0.8;

pcb = adapter_pcb();
pcb_t = pcb[2];
split_z = pcb_t;
case_w = pcb[0] + 2 * (clr + wall);
case_l = pcb[1] + 2 * (clr + wall);
case_r = pcb[3] + clr + wall;
holes = adapter_holes();
out = adapter_output();
probe = adapter_probe();
lever = adapter_lever();
// Heights, from the board: the standoffs clear the solder tails by clr, and the roof clears the
// tallest component by clr + headroom_extra. The floor takes what the screw length leaves.
standoff_h = adapter_tails() + clr;
headroom = max(out[4], probe[4], adapter_pot()[4], lever[2]) - pcb_t + clr + headroom_extra;
standoff_z = -standoff_h; // floor top
ceil_z = pcb_t + headroom;
top_z = ceil_z + roof_t;
bot_z = top_z - screw_len; // the screw tip
floor_t = standoff_z - bot_z;
// the nut sits at the top of its trap
nut_top = bot_z + nut_h;

assert(min(wall, roof_t) >= min_wall, "wall, roof_t: thinner than min_wall");
assert(floor_t - nut_h >= min_wall, str("screw_len: too short, it leaves ", floor_t - nut_h,
  " of floor over the nuts; the shortest that works is ", ceil(screw_len - (floor_t - nut_h) + min_wall)));
assert(standoff_d <= adapter_pad_d() - 2 * clr, "standoff_d: wider than the hole pad");
assert(pillar_d <= adapter_pad_d() - 2 * clr, "pillar_d: wider than the hole pad");
assert((standoff_d - screw_d) / 2 >= min_wall, "standoff_d: the screw hole leaves too thin a wall");
echo(str("adapter case: ", case_w, " x ", case_l, " x ", top_z - bot_z, " mm; 4 x M3 x ", screw_len,
  " screws; floor ", floor_t, ", standoffs ", standoff_h, ", headroom ", headroom));

module box(p0, p1) {
  translate(p0) cube(p1 - p0);
}

// The case outline (2D), grown by c.
module outline(c = 0) {
  offset(r=case_r + c) square([case_w - 2 * case_r, case_l - 2 * case_r], center=true);
}

module slab(z0, z1) {
  translate([0, 0, z0]) linear_extrude(z1 - z0) outline();
}

module pose(lift, flip = false) {
  if (orient == "print")
    translate([0, 0, lift]) rotate([flip ? 180 : 0, 0, 0]) children();
  else
    children();
}

// The screw path, top to bottom, at every hole.
module screw_holes() {
  for (h = holes) translate([h[0], h[1], bot_z - 1]) cylinder(d=screw_d, h=top_z - bot_z + 2, $fn=facets);
}

module nut_traps() {
  for (h = holes) translate([h[0], h[1], bot_z - 1])
    cylinder(d=nut_af / cos(30), h=nut_h + 1, $fn=6);
}

// The side flanges, at the floor: a rounded tab on each side wall, with a tie slot or a screw hole.
module flanges() {
  if (mount != "none")
    for (s = [-1, 1]) difference() {
      hull() {
        translate([s * (case_w / 2 - wall), -flange_l / 2, bot_z]) cube([eps, flange_l, flange_t]);
        translate([s * (case_w / 2 + flange_out / 2), 0, bot_z]) cylinder(d=flange_out, h=flange_t, $fn=facets);
      }
      translate([s * (case_w / 2 + flange_out / 2), 0, bot_z - 1])
        if (mount == "ties")
          box([-tie_w / 2, -tie_l / 2, 0], [tie_w / 2, tie_l / 2, flange_t + 2]);
        else
          cylinder(d=ear_hole_d, h=flange_t + 2, $fn=facets);
    }
}

module base() {
  difference() {
    union() {
      difference() {
        slab(bot_z, split_z);
        // the cavity under the board and the PCB pocket, open to the parting plane
        translate([0, 0, standoff_z]) linear_extrude(split_z - standoff_z + 1) adapter_outline(clr);
      }
      for (h = holes) translate([h[0], h[1], standoff_z - eps]) cylinder(d=standoff_d, h=standoff_h + eps, $fn=facets);
      flanges();
    }
    screw_holes();
    nut_traps();
  }
}

module lid() {
  difference() {
    union() {
      difference() {
        slab(split_z, top_z);
        translate([0, 0, split_z - 1]) linear_extrude(ceil_z - split_z + 1) adapter_outline(clr);
        adapter(clr);
      }
      // the pillars go on after the board is cut, so they reach down to the PCB top face
      for (h = holes) translate([h[0], h[1], split_z]) cylinder(d=pillar_d, h=ceil_z - split_z + eps, $fn=facets);
    }
    screw_holes();
    // connector windows through the end walls, open to the parting plane
    box([out[0] - clr, out[3] - 1, split_z - 1], [out[1] + clr, case_l / 2 + 1, out[4] + clr]);
    box([probe[0] - clr, -case_l / 2 - 1, split_z - 1], [probe[1] + clr, probe[2] + 1, probe[4] + clr]);
    // the switch slot, through the roof over the lever
    box([lever[0] - slot_w / 2, lever[1] - lever[3] / 2 - slot_end, ceil_z - 1],
        [lever[0] + slot_w / 2, lever[1] + lever[3] / 2 + slot_end, top_z + 1]);
    // the letters A and D past the ends of the slot
    for (l = [["A", 1], ["D", -1]])
      translate([lever[0], lever[1] + l[1] * (lever[3] / 2 + slot_end + 2.2), top_z - 0.6])
        linear_extrude(1) text(l[0], size=2.6, halign="center", valign="center");
    for (p = adapter_leds()) translate([p[0], p[1], ceil_z - 1]) cylinder(d=led_hole_d, h=roof_t + 2, $fn=24);
  }
}

if (part == "base") {
  pose(-bot_z) base();
} else if (part == "lid") {
  pose(top_z, flip=true) lid();
} else if (part == "none") {
  // include <adapter_case.scad> for the modules and dimensions without geometry
} else {
  color("dimgray") base();
  color("gray", 0.5) lid();
  %adapter();
}
