# Adapter case

A printed case for the DFRobot SEN0189 adapter board (the black "Turbidity sensor V1.0" board
between the probe and the Arduino). The board sits on four standoffs in the base. The lid closes
over it, and four M3 screws pass through the lid, the board's own mounting holes and the standoffs
into nuts trapped in the floor. Both connectors stay reachable through windows in the end walls.
The A/D switch sits under a slot in the lid: a pick or small screwdriver can set it, but a finger
cannot bump it. The letters A and D beside the slot mark the two positions. Leave it at `A`
([`docs/hardware.md`](../../docs/hardware.md#default-path-dfrobot-sen0189-adapter)).

| File | Contents |
| --- | --- |
| `adapter_case.scad` | Parametric source for both parts, with the case parameters |
| `../adapter/adapter.scad` | The board model: its outline, holes, connectors, switch and pot |
| `base.stl`, `lid.stl` | Print-ready exports, flat side down |

After changing the source, regenerate the STLs with `just adapter-case`, and check the fits with
`just check-adapter-case`.

## Parts

- 4 x M3 x 18 screws (pan or socket head) and 4 x M3 hex nuts. `screw_len` sets the length the case
  is built for: the bottom face sits at the screw tip, so a longer screw makes a thicker floor. The
  build stops if the screw is too short to leave a floor over the nuts, and names the shortest
  that works.

## How the case follows the board

The case takes every board dimension from `../adapter/adapter.scad`; change the board there and
the case follows. The pocket and outside size are the PCB outline grown by `clr` and `wall`. The
standoffs and pillars sit on the holes, and the windows, switch slot and LED holes on their
parts. The standoffs clear the solder tails by `clr`, and the roof clears the tallest component by
`clr`. The floor takes the height that `screw_len` leaves.

For more room over the components, set `headroom_extra`: it raises the roof by that much, and the
screws must be that much longer (`screw_len`).

## Mounting

`mount` selects the flanges on the base:

- `ties` (default): a slot in a tab on each side, for cable ties up to 4.8 mm wide.
- `ears`: a screw hole in each tab instead, `ear_hole_d` across (3.4 for M3, 4.5 for M4).
- `none`: a plain box.

## Printing

- Print the base as exported, floor down. The nut traps open on the bed.
- Print the lid as exported, roof down. Neither part needs supports.
- Print the base first and drop the board in: it should sit flat on the four standoffs with each
  standoff under a hole. If it does not, see [Status](#status) before printing the lid.

## Assembly

1. Press a nut into each trap in the floor.
2. Set the switch to `A`.
3. Drop the board into the base, component side up. The pocket is symmetric, so check the way
   round: the switch goes on the side under the lid's slot, and the output connector (`- + D/A`)
   at the end with the narrower window.
4. Put the lid on and drive the four screws into the nuts. Snug is enough; the pillars clamp the
   board on its hole pads.

## Status

- Printed and fitted to a real board, at the default parameters and at `headroom_extra = 10`
  (with M3 x 30 screws). The mounting holes are measured with calipers: 3.2 across,
  20 x 30 between centres. The rest of `../adapter/adapter.scad` comes from photographs of one
  board on 5 mm dot-grid paper, rectified to the grid: the outline is taken as 28 x 39, and the
  component envelopes are rounded up. DFRobot gives the adapter as 38 x 28 x 10 mm.
- The component envelopes are rounded up from the same photographs, and the heights are
  estimates: the output header (JST PH) 6.0, the probe header (JST XH) 7.5, the switch lever 5.5
  and the pot 5.0 above the PCB, with 2.0 of solder tails below it. `just check-adapter-case`
  checks the case against these, not against the board.
- The clearance (`clr`, 0.4) is looser than the tube case's 0.2 to absorb that uncertainty.
