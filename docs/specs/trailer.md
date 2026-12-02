# RR-XL 9x45 header trailer ProEdition (TRL)
The trailer's data in `rrXLTrailer/rrXLTrailer.xml` and `rrXLTrailer/rrXLTrailer.i3d`: the base-game header trailer
that carries the RR-XL header on the road behind the Tiger.

## Body
- **TRL-010** The trailer is a trailed tool (map hotspot `TOOL_TRAILED`, schema overlay `TOOL`) of the type
  `ropaHeaderTrailerPro`, built from `rrXLTrailer/rrXLTrailer.i3d`, 3.03 m wide, 11.35 m long and 2 m high (length
  offset 1.35 m).
- **TRL-020** It has three components, the main frame of 1,200 kg, the dolly of 500 kg and the drawbar of 500 kg: the
  dolly turns up to 125 degrees each way under the frame, the drawbar tilts up to 20 degrees on the dolly, and the
  frame and the drawbar don't collide.

## Wheels, hitch and lights
- **TRL-100** One wheel configuration (the default, Continental): four Continental CrossTrac HS3 385/65 R22.5 wheels
  that leave tire tracks, with the game's hub `hub_n6_1`, and two wheel chocks parked on the left back wheel.
- **TRL-110** It hitches to a `trailer` joint (attacher height 0.9 m) on its drawbar, with the support animation
  `moveSupport` and brake force 0.45.
- **TRL-120** It connects the red and yellow air brake lines (1.7 m) and an electric line (4.5 m); each shows its
  parked end while not connected.
- **TRL-130** It has four yellow reflectors, two red triangles, two side markers, two rear lights, license plate
  lights, one beacon light, back, brake and turn lights, and a license plate at the back without a frame.

## Carrying the header
- **TRL-200** The trailer carries a header with the game's dynamic mount (trigger `dynamicMountAttacher`, joint
  `cutterJointNode`, mount type `TYPE_AUTO_ATTACH_XYZ`, force acceleration 1,500, the header's mass counts toward the
  trailer) and plays `attachCutter` when it mounts one.
- **TRL-210** The header is locked in place when its file path ends with `rrXL9/rrXL9.xml`, which fits both the mod's
  header and the base-game one.

## AI helper
- **TRL-300** An AI helper can tow it: an agent attachment 3.1 m wide, 2 m high and 9 m long, turning around the back
  wheels, without collision.

## Wear and dirt
- **TRL-400** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x3, field x2); a
  wash takes duration 1.

## Data integrity
- **TRL-900** Every node name the trailer XML uses has an i3d mapping.
- **TRL-910** Every i3d mapping points to the node of the same name in `rrXLTrailer/rrXLTrailer.i3d`.
