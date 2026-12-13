# Tiger 6S ProEdition (TIGER)
The harvester's data in `tiger6S.xml`, `tiger6S.i3d` and `sounds/tiger6S.xml`: a self-propelled, articulated
six-wheel beet harvester that takes the RR-XL header at the front, tows the header trailer at the back and unloads
its tank with a pipe. It is the base-game Ropa Tiger 6S with the ProEdition tank, engine and options (CFG).

## Body
- **TIGER-010** The Tiger is a harvester (map hotspot and schema overlay `HARVESTER`) of the type `ropaTigerPro`,
  built from `tiger6S.i3d`.
- **TIGER-020** It works at up to 15 km/h (speed limit 15); on the road the engine allows 43 km/h forward and 15 km/h
  backward (CFG-110).
- **TIGER-030** It has two physics components, the front of 8,100 kg and the back of 21,435 kg, held by one fixed
  component joint (no rotation or translation limits); its size is 3.15 m wide, 12.3 m long and 4.35 m high, with a
  length offset of 0.97 m.
- **TIGER-040** Its whole-vehicle mass limit is 83,000 kg: enough for the machine (33.6 t empty), the Extreme tank full
  of potatoes, the heaviest crop (63 m³ at 0.75 t/m³ = 47.25 t), and 1.4 t of diesel and DEF, 82.25 t in all.
- **TIGER-050** It drives its header through a power consumer with 350 rpm and a needed max. power of 10.

## Wheels and steering
- **TIGER-100** One wheel configuration (the default, tire categories HARVESTER and TRACTOR, Trelleborg TM3000): two
  front wheels 800/70R38 and four middle and back wheels 1050/50R32; all six leave tire tracks and particles.
- **TIGER-110** All six wheels carry the game's hub `hub_n10_19` at scale 0.45, in `ROPA_GRAY1`.
- **TIGER-120** It steers with an articulated joint between its two components (component joint 1, up to 30 degrees
  each way) and Ackermann steering around `steeringCenterNode`.
- **TIGER-130** It has four steering modes: all-wheel steering, turn steering (key `CRABSTEERING_ALLWHEEL`), crab
  left (`CRABSTEERING_CRABLEFT`) and crab right (`CRABSTEERING_CRABRIGHT`). The crab modes turn the middle and back
  wheels 15 degrees, swing the left or right safety bar out (`safetyBarLeft`, `safetyBarRight`) and are only
  available with the bunker unfolded (folding 0 to 0); the AI helper drives in mode 2.
- **TIGER-140** Slope compensation levels each of the three axles by up to 8 degrees.
- **TIGER-150** It carries four of the game's wheel chocks (`wheelChock03`) in four chock supports
  (`wheelChockSupport01`), all on its back component.

## Hitches and hoses
- **TIGER-200** At the front it has one attacher joint of the type `cutter` (lowered 0.91 m, raised 1.48 m above the
  ground, 2.5 s to move) for the header; the light bar hides while a header is attached.
- **TIGER-210** At the back it has a trailer hitch (joint type `trailer`) on the back component for the header
  trailer, which doesn't lower and can't turn the trailer on.
- **TIGER-220** At the trailer hitch it offers an electric line and the red and yellow air brake lines.

## Lights
- **TIGER-300** The Tiger has 25 shared lights: front lights, side markers, Hella rear lights, license plate lights,
  eleven square and six oval working lights; three blinking beacon lights; turn, brake and reverse lights.
- **TIGER-310** The light key cycles through four states: lights 0; 0 and 1; 0, 1 and 2; 0, 1, 2 and 4.
- **TIGER-320** It has a license plate at the front and one at the back.

## Cab
- **TIGER-400** The cab has an outdoor camera (8.5 to 40 m away) and an indoor camera with mirrors, five mirrors and
  an exit point; the wiper has three speeds.
- **TIGER-410** The ladder folds up with the bunker (ladder animation `ladderAnimation`, run in reverse, at folding 0.99
  to 1).
- **TIGER-420** The engine sounds come from `sounds/tiger6S.xml`, whose engine loop is the mod's
  `sounds/tiger6S_loop.gls` (template `engineLarge`, volume scale 1.5).
- **TIGER-440** At full lock the steering wheel is turned 540 degrees in the cab view (30 in the outside view), the
  gas and brake pedals move with the driver's input, and the seat and the driver's upper body are suspended.
- **TIGER-430** In the game the Tiger looks, sounds and drives like the base-game Ropa Tiger 6S. [manual]

## Engine and brakes
- **TIGER-500** It brakes with force 18.5 (max. 32 at 79,000 kg) and the engine takes 4.1 s to start; engine options
  are CFG-100.

## Tank, bunker and pipe
- ~~**TIGER-600** The tank (fill unit 1) holds sugar beet, beetroot, potatoes, carrots, parsnips, green beans, peas,
  spinach, onions and sugar cane, the same ten crops the header harvests (HDR-100); its load counts toward the mass
  of the back component.~~ Retired in 1.4.0.0, replaced by TIGER-601.
- **TIGER-601** Every tank configuration accepts the eleven crops harvested by both headers (HDR-101, MK2-041), including field peas (`peas` / `PEAS`) separately from standard peas (`pea` / `PEA`). The load counts toward the back component mass and uses the existing fill volume and pipe to unload without crop conversion.
- **TIGER-610** The bunker folds with the animation `foldBunker` (speed scale 0.7); the harvester can be turned on
  only while the bunker is unfolded (folding 0 to 0.02).
- **TIGER-620** The pipe has two states, unloads in state 2 and moves only with the bunker unfolded; it unloads into
  vehicles in its `trailerTrigger`.
- **TIGER-630** The pipe arm (axis `AXIS_PIPE2`, -80 to -40 degrees) and the pipe end (axis `AXIS_PIPE`, -70 to 0
  degrees) can be moved by the player only with the pipe out (frozen in pipe states 0 and 1) and the bunker
  unfolded.
- **TIGER-640** It unloads 1,720 l/s up to 6 m away from fill unit 1; while it unloads, the unloading belt and the two
  bunker belts scroll (they stop for every player when unloading ends, PIPE).
- **TIGER-650** It has no chopper and no swath, harvests in the rain, and its loading belts show the crop with the
  belt materials `belt_cropDirt` and `belt_cropClean` (BELT).
- **TIGER-660** The tank shows its load as a heap (fill volume on fill unit 1, heap angle up to 25 degrees), filled
  at two load points and emptied from three unload areas.

## AI helper
- **TIGER-700** An AI helper can drive it: front wheels as agent front wheels, a collision trigger 3.2 m wide and
  5.2 m high, and headland tail avoidance on.

## Wear and dirt
- **TIGER-800** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x4, field x2); a
  wash takes duration 1.

## Data integrity
- **TIGER-900** Every node name the Tiger XML uses (node, linkNode, repr, driveNode, rootNode, rotCenterNode and the
  other node attributes) has an i3d mapping.
- **TIGER-910** Every i3d mapping points to the node of the same name in `tiger6S.i3d`, except `decals01Back`, which
  points to the side logo decal mesh `decals01` on the back component.
