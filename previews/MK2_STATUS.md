# RR-XL MK2 folding header: status (2026-11-21)

Goal: a wider RR-XL header for the Tiger 6S, built from the base-game rrXL9 (copy in `RRXL9 MK2\`, untouched so far).

## The chosen version (user, 2026-11-21: "this is the version we're going with")
- 11 topper units (5 centre + 3 per wing), 21 rows at 45 cm, about 9.4 m working width, about 10.1 m wide.
- Both header-tip cylinders and their brackets removed (the header no longer tips up against the cab).
- Each wing folds 90 deg on ONE gooseneck hinge:
  - pin on the centre's top frame beam just in front of the yellow box with the black hoses:
    |x| 1.59, y 0.39 (behind the middle), z 1.60; axis tilted 10 deg + turned 5 deg (up and slightly forward);
  - hoop: one smooth arch (rises 0.43 m), fixed to the wing's top frame ~0.2 m past the join, wraps the pin;
  - flange plate on top of the hoop (rounded lug top r 8.5 cm, bottom corners r 3 cm), rod pin 13 cm above the tube;
  - ram pulls to fold: 1.50 -> 0.93 m (L), 1.47 -> 0.93 m (R), only shortens; anchor on the frame |x| 0.30-0.35.
- Checked through the whole fold: wing clears the centre (8 cm L / 14 cm R), hoop >= 10.7 cm, ram clear of hoop + centre.
- Folded width 6.32 m; with the header lifted the wings lean 5 deg forward (away from the cab).

## Additions after the cleanup (2026-11-21, user approved: "that's how we're going to go with it")
- CURRENT DESIGN FILE: `mk2_build_v1\mk2_gooseneck_arch_v15.blend` (v4..v14 are the steps before it).
- Wings: outer end = copy of the main header's own end section (closed); inner end open. Loose front pegs removed.
- Wing-side bracket for the hoop (`wing_bracket.py`): clamps the wing's main beam (cheeks + 4 bolts), top plate bridges
  the pipes, hoop end welded 1.5 cm into it; front goes up then runs parallel (48 deg) to the topper arm below it,
  9 cm above it; rear block solid to the beam (no gap).
- Centre section ends opened up for the crop coming in from the wings: everything under the side plates above the
  bottom rail/pipes (z > 0.355) between the cleaning wheel and the rear frame removed on both ends (guard plates,
  grilles, posts, flanges, small box + its wires, a loose plate). Bottom rail, rods, side plates, wheels kept.
  A thin sensor wire at the right rear frame is still there (user didn't ask for it).

## Files (everything else was deleted on the user's request)
- `mk2_build_v1\mk2_gooseneck_arch_v3.blend` = THE DESIGN. `mk2_wings_build_v3.blend` = its base (centre + wings).
- Rebuild chain: `split_obj.py` (OBJ by material) -> `build_wings.py` -> `remove_cylinder.py` (`cylinder_remove_ids.txt`,
  found with `cylinder_mark.py`) -> `build_gooseneck_arch.py` -> `finish_flange_round.py` -> `finish_hoop_smooth.py`.
  The last two were run as one-off scripts with fixed paths; check them before re-running. `node_world.py` = i3d node
  world positions. Sheets: `mk2_hoop_smooth_sheet_v1.png`, `mk2_flange_round_sheet_v1.png`.
- `mk2_source\`: GIANTS Editor OBJ exports of the base header and the Tiger (not in git).

## Next: build it in the game
1. DECIDED 2026-11-21: proper build straight away from the game i3d (real materials, shop colours, topper-arm bones),
   no quick test build. Shop name: "RRXL9 MK2" (exactly that, no ProEdition).
2. i3d: centre, wings, hoops, flanges, rams, pin brackets as moving parts; fold animation; remove the old tip-up.
3. XML: work area +/-4.7 m, fold limits, moving parts, AI markers, size, store data. Test in game, version + changelog.
