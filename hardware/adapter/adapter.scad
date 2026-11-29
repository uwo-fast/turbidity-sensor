// Library model of the DFRobot SEN0189 adapter board ("Turbidity sensor V1.0"), for building cases
// around. It draws nothing itself.
//
// The board: a black 28 x 39 PCB with four plated M3 holes, a right-angle 3-pin JST PH output
// connector (Gravity: -, +, D/A) on one short edge, a right-angle 3-pin JST XH probe connector on
// the other, the A/D slide switch on the long edge to the left of the probe connector, and the
// blue 3362 threshold pot on the right.
//
// Frame: origin on the PCB centre, z = 0 at the PCB underside, +y toward the output connector,
// -y toward the probe connector, whose plug enters from -y. The switch is at -x, the pot at +x.
//
// The dimensions come from photographs of one board on 5 mm dot-grid paper, rectified to the
// grid (residual 0.09 mm rms), not from calipers. Sizes are read from the top face, which sits
// above the paper, so they read slightly large; the outline and hole pattern are taken as the
// round numbers they fit (28 x 39, holes 4 from each edge). Component envelopes are rounded up.
// DFRobot gives only "38 x 28 x 10 mm" for the adapter. Remeasure with calipers and change the
// numbers here; every case follows.
//
// Use it with `use <adapter.scad>`:
//   adapter(c)            the board and its components grown by c on every side
//   adapter_parts(c)      the components alone, grown by c, without the PCB or the tails
//   adapter_pcb()         [width, length, thickness, corner radius]
//   adapter_holes()       list of [x, y] mounting-hole centres
//   adapter_pad_d()       outside diameter of the gold ring around each hole
//   adapter_output()      [x0, x1, y0, y1, z1] box of the PH output header; the plug enters from +y
//   adapter_probe()       [x0, x1, y0, y1, z1] box of the XH probe header; the plug enters from -y
//   adapter_switch()      [x0, x1, y0, y1, z1] box of the slide switch body
//   adapter_lever()       [x, y, z1, travel]: lever centre, top of the lever and its travel along y
//   adapter_pot()         [x0, x1, y0, y1, z1] box of the threshold pot
//   adapter_leds()        [[x, y], [x, y]]: the PWR and Dout LEDs
//   adapter_tails()       depth of the through-hole solder tails below the PCB

// PCB width (x)
pcb_w = 28.0;
// PCB length (y)
pcb_l = 39.0;
// PCB thickness
pcb_t = 1.6;
// PCB corner radius
pcb_r = 2.0;
// mounting holes, inset from each edge to their centres
hole_inset = 4.0;
// plated mounting hole diameter
hole_d = 3.1;
// gold ring around each hole
pad_d = 6.0;

// JST PH 3-pin side-entry header (output): body width, depth from the PCB edge, height above the PCB
out_w = 10.5;
out_d = 7.8;
out_h = 6.0;
// JST XH 3-pin side-entry header (probe), across its side flanges; it overhangs the -y edge
probe_w = 13.4;
probe_d = 11.8;
probe_h = 7.5;
probe_over = 0.5;

// slide switch body: centre and size; the lever slides along y (A toward +y, D toward -y)
sw_x = -9.55;
sw_y = -4.6;
sw_w = 3.8;
sw_l = 9.6;
sw_h = 3.8;
// lever, on the switch centreline: width, top above the PCB top face, and travel between its two
// positions
lever_w = 1.5;
lever_h = 5.5;
lever_travel = 2.0;

// 3362 trimmer: centre and size (it reaches the +x edge)
pot_x = 10.4;
pot_y = -4.7;
pot_w = 7.6;
pot_l = 7.2;
pot_h = 5.0;

// LEDs, beside the output header
led_pwr = [-3.2, 6.4];
led_dout = [3.0, 6.5];

// through-hole solder tails below the PCB
tails = 2.0;

function adapter_pcb() = [pcb_w, pcb_l, pcb_t, pcb_r];
function adapter_holes() =
  [for (sx = [-1, 1], sy = [-1, 1]) [sx * (pcb_w / 2 - hole_inset), sy * (pcb_l / 2 - hole_inset)]];
function adapter_pad_d() = pad_d;
function adapter_output() = [-out_w / 2, out_w / 2, pcb_l / 2 - out_d, pcb_l / 2, pcb_t + out_h];
function adapter_probe() =
  [-probe_w / 2, probe_w / 2, -pcb_l / 2 - probe_over, -pcb_l / 2 - probe_over + probe_d, pcb_t + probe_h];
function adapter_switch() =
  [sw_x - sw_w / 2, sw_x + sw_w / 2, sw_y - sw_l / 2, sw_y + sw_l / 2, pcb_t + sw_h];
function adapter_lever() = [sw_x, sw_y, pcb_t + lever_h, lever_travel];
function adapter_pot() =
  [pot_x - pot_w / 2, pot_x + pot_w / 2, pot_y - pot_l / 2, pot_y + pot_l / 2, pcb_t + pot_h];
function adapter_leds() = [led_pwr, led_dout];
function adapter_tails() = tails;

// The PCB outline (2D), grown by c.
module adapter_outline(c = 0) {
  offset(r=pcb_r + c) square([pcb_w - 2 * pcb_r, pcb_l - 2 * pcb_r], center=true);
}

module adapter_box(b, c, z0 = 0) {
  translate([b[0] - c, b[2] - c, z0 - c]) cube([b[1] - b[0] + 2 * c, b[3] - b[2] + 2 * c, b[4] - z0 + 2 * c]);
}

// The components on the top face, grown by c.
module adapter_parts(c = 0) {
  adapter_box(adapter_output(), c, pcb_t);
  adapter_box(adapter_probe(), c, pcb_t);
  adapter_box(adapter_switch(), c, pcb_t);
  adapter_box(adapter_pot(), c, pcb_t);
  // the lever, across its whole travel
  lv = adapter_lever();
  translate([lv[0] - lever_w / 2 - c, lv[1] - lv[3] / 2 - lever_w / 2 - c, pcb_t])
    cube([lever_w + 2 * c, lv[3] + lever_w + 2 * c, lv[2] - pcb_t + c]);
}

// The board and its components grown by c, with its mounting holes. The tails are a slab under
// the whole board, the space the case must leave free below it.
module adapter(c = 0) {
  difference() {
    translate([0, 0, -c]) linear_extrude(pcb_t + 2 * c) adapter_outline(c);
    for (h = adapter_holes()) translate([h[0], h[1], -1]) cylinder(d=hole_d - 2 * c, h=pcb_t + 2, $fn=48);
  }
  adapter_parts(c);
  translate([0, 0, -tails - c]) linear_extrude(tails + c + 0.01)
    difference() {
      adapter_outline(c);
      // the hole pads carry no tails, which is where the case supports the board
      for (h = adapter_holes()) translate(h) circle(d=pad_d - 2 * c, $fn=48);
    }
}
