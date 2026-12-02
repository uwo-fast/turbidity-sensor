// Library model of the DFRobot Gravity Nano I/O Shield (DFR0012, "DFRduino Nano Expansion V1.1")
// with an Arduino Nano plugged in, for building cases around. It draws nothing itself.
//
// The board: a black PCB on the Arduino Uno outline (68.58 x 53.34, the right edge stepped in at
// the top) with three of the Uno's mounting holes; the fourth would sit under the electrolytic
// capacitor by the barrel jack. The Nano sits in two 15-pin sockets along the middle, its USB end
// at the left edge. A 2.1 mm barrel jack (PWRIN) overhangs the left edge at the bottom, the
// Servo_PWR screw terminal the left edge at the top, and the VIN/GND screw terminal the right edge.
// Everything else on top is the Gravity header field, reached from above.
//
// Frame: the Uno drawing's: origin at the bottom-left corner of the PCB, x along the long edge
// toward the right, z = 0 at the PCB underside. The jack and the Nano's USB face -x.
//
// The outline and holes are the Arduino Uno's, which a product photograph matches to within its
// resolution. The part positions come from that photograph (DFRobot's, 360 x 240, about
// 3.1 px/mm); their sizes are those of the standard parts, rounded up. DFRobot gives only
// "69 x 54 mm". Remeasure with calipers and change the numbers here; every case follows.
//
// Use it with `use <nano_shield.scad>`:
//   shield(c)            the board, the Nano and the edge parts grown by c on every side
//   shield_outline(c)    the PCB outline (2D), grown by c
//   shield_pcb()         [length (x), width (y), thickness]
//   shield_holes()       list of [x, y] mounting-hole centres
//   shield_pad_d()       diameter around each hole kept free of solder tails
//   shield_ports()       list of [box, dir]: each part reached through the case side, box as
//                        [x0, x1, y0, y1, z0, z1] of what goes in or out there, dir -1 for -x,
//                        +1 for +x
//   shield_tails()       depth of the through-hole solder tails below the PCB

// PCB length (x), width (y) and thickness: the Arduino Uno's 2.7 x 2.1 in
pcb_l = 68.58;
pcb_w = 53.34;
pcb_t = 1.6;
// the Uno outline, counterclockwise from the bottom-left corner
outline_pts = [[0, 0], [66.04, 0], [66.04, 1.27], [68.58, 3.81], [68.58, 38.1], [66.04, 40.64],
  [66.04, 51.82], [64.52, 53.34], [0, 53.34]];
// mounting holes: the Uno's, less the one at [13.97, 2.54] under the capacitor
holes = [[15.24, 50.8], [66.04, 35.56], [66.04, 7.62]];
hole_d = 3.2;
pad_d = 6.0;

// 2.1 mm barrel jack: centre along y, overhang past the left edge, body length (x), width (y)
// and height above the PCB
jack_y = 9.0;
jack_over = 2.0;
jack_l = 14.4;
jack_w = 9.0;
jack_h = 11.0;

// 2-way 5.08 mm screw terminals, wires entering from outside the board edge: centre along y,
// overhang past the edge, depth (x), length (y), height
servo_y = 42.6;
vin_y = 28.0;
term_over = 2.0;
term_d = 8.0;
term_l = 10.2;
term_h = 10.0;

// Arduino Nano: USB end of its PCB (x), centreline (y), size, and the height of its PCB underside
// above the shield's top face (8.5 mm sockets plus the 2.5 mm header spacer)
nano_x0 = 0.5;
nano_y = 24.0;
nano_l = 43.2;
nano_w = 18.0;
nano_t = 1.6;
nano_lift = 11.0;
// mini-B USB on top of the Nano: shell width, length, height, overhang past the Nano PCB end
usb_w = 7.8;
usb_l = 9.2;
usb_h = 4.0;
usb_over = 1.0;
// mini-B plug body, the room it needs outside the shell: width and height
plug_w = 12.0;
plug_h = 9.0;

// through-hole solder tails below the PCB
tails = 3.0;

nano_z0 = pcb_t + nano_lift;
usb_z = nano_z0 + nano_t + usb_h / 2;

function shield_pcb() = [pcb_l, pcb_w, pcb_t];
function shield_holes() = holes;
function shield_pad_d() = pad_d;
function shield_tails() = tails;

jack = [-jack_over, jack_l - jack_over, jack_y - jack_w / 2, jack_y + jack_w / 2, pcb_t, pcb_t + jack_h];
servo = [-term_over, term_d - term_over, servo_y - term_l / 2, servo_y + term_l / 2, pcb_t, pcb_t + term_h];
vin = [pcb_l + term_over - term_d, pcb_l + term_over, vin_y - term_l / 2, vin_y + term_l / 2, pcb_t, pcb_t + term_h];
usb = [nano_x0 - usb_over, nano_x0 - usb_over + usb_l, nano_y - usb_w / 2, nano_y + usb_w / 2,
  usb_z - usb_h / 2, usb_z + usb_h / 2];
nano = [nano_x0, nano_x0 + nano_l, nano_y - nano_w / 2, nano_y + nano_w / 2, nano_z0, nano_z0 + nano_t];
// the USB port as the plug sees it: the plug body around the shell
usb_plug = [usb[0], usb[1], nano_y - plug_w / 2, nano_y + plug_w / 2, usb_z - plug_h / 2, usb_z + plug_h / 2];

function shield_ports() = [[jack, -1], [servo, -1], [usb_plug, -1], [vin, 1]];

module shield_outline(c = 0) {
  offset(delta=c) polygon(outline_pts);
}

module box6(b, c = 0) {
  translate([b[0] - c, b[2] - c, b[4] - c]) cube([b[1] - b[0] + 2 * c, b[3] - b[2] + 2 * c, b[5] - b[4] + 2 * c]);
}

// The board, the Nano and the edge parts grown by c, with the mounting holes. The tails are a
// slab under the whole board, the space the case must leave free below it.
module shield(c = 0) {
  difference() {
    translate([0, 0, -c]) linear_extrude(pcb_t + 2 * c) shield_outline(c);
    for (h = holes) translate([h[0], h[1], -1]) cylinder(d=hole_d - 2 * c, h=pcb_t + 2, $fn=48);
  }
  for (b = [jack, servo, vin, usb, nano]) box6(b, c);
  translate([0, 0, -tails - c]) linear_extrude(tails + c + 0.01)
    difference() {
      shield_outline(c);
      // the hole surrounds carry no tails, which is where the case supports the board
      for (h = holes) translate(h) circle(d=pad_d - 2 * c, $fn=48);
    }
}
