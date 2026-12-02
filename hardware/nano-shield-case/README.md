# Nano shield tray

An open printed tray for the DFRobot Gravity Nano I/O Shield
([DFR0012](https://www.dfrobot.com/product-68.html)) with its Arduino Nano plugged in. The board
sits on three standoffs in a pocket, and three M3 screws pass through its own mounting holes and
the standoffs into nuts trapped in the floor. The top stays open, so Gravity cables plug in from
above. The barrel jack and both screw terminals pass through notches in the end walls.

| File | Contents |
| --- | --- |
| `nano_shield_case.scad` | Parametric source, with the tray parameters |
| `../nano-shield/nano_shield.scad` | The board model: its outline, holes, edge parts and the Nano |
| `tray.stl` | Print-ready export, floor down |

After changing the source, regenerate the STL with `just nano-shield-case`, and check the fits with
`just check-nano-shield-case`.

## Parts

- 3 x M3 x 10 screws (pan or socket head) and 3 x M3 hex nuts. The heads bear on the board.
  `screw_len` sets the length the tray is built for: the bottom face sits at the screw tip, so a
  longer screw makes a thicker floor. The build stops if the screw is too short to leave a floor
  over the nuts, and names the shortest that works.

## How the tray follows the board

The tray takes every board dimension from `../nano-shield/nano_shield.scad`; change the board
there and the tray follows. The pocket is the PCB outline grown by `clr`, and the outside is its
bounding box grown by `clr` and `wall`. The standoffs sit on the holes and clear the solder tails
by `clr`. Each part that crosses the board edge (the jack, the two terminals and the Nano's USB)
has a notch from the floor up, out through the wall and open at the top, wide enough for its
plug or wires, wherever the wall reaches it.

`rim_h` sets how far the walls stand above the PCB top face (4 by default). At that height the
USB plug passes over the wall. Raised past about 10, the wall reaches the plug and the USB notch
opens in it.

The barrel jack overhangs the board edge by about 2 mm, as on an Arduino Uno, so the wall cannot
close in front of it: its notch is always there.

## Mounting

`mount` selects the flanges on the long sides:

- `ties` (default): a slot in a tab on each side, for cable ties up to 4.8 mm wide.
- `ears`: a screw hole in each tab instead, `ear_hole_d` across (3.4 for M3, 4.5 for M4).
- `none`: a plain tray.

## Printing and assembly

1. Print the tray as exported, floor down. The nut traps open on the bed. It needs no supports.
2. Press a nut into each trap.
3. Drop the board in, the jack and the Nano's USB toward the end with two notches, and drive the
   three screws.

## Status

- Printed and fitted to a real board at the default parameters. The first print showed two
  misfits, both fixed: the head of the screw at [66.04, 35.56] hit the rim, which now clears
  every head (`head_d`), and the jack sat about 2.5 further from the bottom edge than the
  photograph gave (now `jack_y = 9.0`).
- The outline and the three holes are the Arduino Uno's (68.58 x 53.34; holes
  3.2 across at [15.24, 50.8], [66.04, 35.56] and [66.04, 7.62]). DFRobot's product photograph
  matches them to within its resolution, and DFRobot gives only "69 x 54 mm". The Uno's fourth
  hole, at [13.97, 2.54], would sit under the electrolytic capacitor by the jack; the photograph
  shows none there.
- The jack, terminal and Nano positions come from the same photograph (360 x 240, about
  3.1 px/mm); their sizes and heights are those of the standard parts (2.1 mm barrel jack,
  5.08 mm 2-way terminal, mini-B USB on a Nano in 8.5 mm sockets), rounded up. The solder tails
  are taken as 3.0 below the PCB. `just check-nano-shield-case` checks the tray against these, not
  against the board.
