# RR-XL MK2 folding header: status (2026-11-21)

Goal: a wider RR-XL header for the Tiger 6S, built from the base-game rrXL9 (copy in `RRXL9 MK2\`, untouched so far).

## Decided
- 11 topper units (5 centre + 3 per wing), 21 rows at 45 cm, about 9.4 m working width, about 10.1 m wide.
- Wings fold UP AND IN (stand on the ends of the centre section). Folded width 4.5 m.
- The header does NOT tip up against the cab like the base game; for the road it is only lifted (V).
- Wing hinge tilted 10 deg: wings lean forward with the header down and stand plumb when the header is lifted.
- The rear bar strip of each wing folds separately so it can't hit the cab.
  Latest mockup (v9): strip ends across the front face of its own wing: 4.5 m wide, 32 cm clear of the Tiger.

## Done
- Step 1, wings built in the working position: `mk2_build_v1\build_wings.py` -> `mk2_wings_build_v2.blend`
  (5 parts: centre, wingR/L_body, wingR/L_strip). Sheet: `mk2_build_v1\mk2_wings_build_sheet_v2.png`.

## Next
1. Hinges and brackets (fit to the built wings), swing arms for the strips, hydraulic rams.
2. Folding animation, collision check at every step.
3. Open question: wing fold on the header's fold key or its own key.

## Files
- `mk2_source\`: GIANTS Editor OBJ exports of the base header and Tiger (`*_mats.obj` = split by material). Not in git.
- `mk2_wings_v1\`: fold mockup scripts and renders (`out_tiger\` v2..v9). Blender files are not in git.
- Clearance checks: KDTree nearest-vertex (see the knowledge index, Ropa MK2 notes).
