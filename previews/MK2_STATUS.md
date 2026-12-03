# RR-XL MK2 folding header: status (2026-11-21)

## Step 5 completed — vehicle XML and shop (2026-11-21, Codex)

- RRXL9 MK2 is now a separate registered store item: $139000,9.45m,15kph,10cutter/4preparer crops. Full XML `RRXL9 MK2/rrXL9_MK2.xml`; actual-model shop image `store_rrXL9_MK2.dds`. Regular tractor/header/trailer retained.
- Five original native light nodes restored without changing old model nodes/meshes/bindings/physics;1012aliases,79shapes,18materials. Full-XML native work/motion/physics/material tests and schemas pass. Package explicitly includes the four MK2 runtime files and modDesc store entry.
- Installed mods-only FS25_Ropa_Tiger6S_PRX.zip1.3.0.0,52files,SHA256402488954711192e94e389a75cb8fe454e2da611ac19b2b88ce2020862744abb. Current mod-selection title Ropa Tiger S PRX. Prior locked/name-fix/excluded-MK2 notes are historical.
- Step6(TestRunner+actual gameplay) remains; no in-game purchase/harvest/MP verification claimed. See source/mk2_step5/README.md and HANDOFF.md.

## Step 4 completed — harvesting, effects and AI (2026-11-21, Codex)

- Current source model/configuration: `RRXL9 MK2/rrXL9_MK2.i3d`, `.i3d.shapes`, `_motion.xml`. The fragment combines steps 2–4; it is not a shop vehicle. Start with `HANDOFF.md` and `source/mk2_step4/README.md`. Current hashes: `source/mk2_step4/build/published_working_receipt.json`.
- Crop support comes exactly from the regular Pro Edition `rrXL9/rrXL9.xml`, as explicitly requested: 10 cutter crops, four preparer crops and all six custom belt-material entries. The regular header and existing runtime Lua are unchanged.
- Three adjoining sections (9 + 6 + 6 rows) total9.45m, with nine work areas and three ground references. Work requires fully unfolded/lowered state. Section markers follow the wings; AI area markers span9.45m and agent/collision dimensions cover the inherited fold envelope.
- Three crop-belt meshes, six particle emitters and twelve cane links cover the wider layout. All prior visual geometry, skin bindings, collision meshes/properties and976 aliases remain; now79shapes,18materials,1007aliases.
- VERIFIED native Editor: exact section seams/width/ground plane and wing-following markers;108 fold/lower gate cases;10/4 native crop-loader parsing;60 actual belt-material swaps using the unchanged Pro Edition script; all prior motion/physics checks. XML/custom-specialization schema, references, source hashes and preservation checks PASS. Real harvesting/growth states, effect appearance, AI and multiplayer remain UNTESTED in game.
- Native transform correction: use Rz*Ry*Rx (SciPy extrinsic xyz), not intrinsic XYZ, when placing nodes under the tilted hinge frames. The rejected initial attempt displaced a left work seam by~39mm. Final marker coordinates pass. Step4 ai_envelope_validation.json supersedes Step3's older analytical numbers; hypothetical height/pitch sweeps do not solve the real attachment constraints.
- Next is Step5 full vehicle XML/shop integration when authorized, then Step6 TestRunner/gameplay. No ZIP/install/upload/commit/push or release-version bump.

## Step 3 completed — attachment and physics (2026-11-21, Codex)

- Current model/configuration: `RRXL9 MK2/rrXL9_MK2.i3d`, `.i3d.shapes` and `_motion.xml`. The fragment now combines steps 2/3, including base/component, full attachment and animated COM. It is not a standalone shop vehicle. Read `HANDOFF.md` and `source/mk2_step3/README.md` first.
- Added one dynamic compound root and 15 authored convex hulls following centre/wing/support controls. Original visual meshes, materials, bindings and sibling indices preserved. Retained all 961 old mapping aliases; now 976 aliases.
- Original Tiger input joint and 0.82122 m lower-arm references retained. Engineering-estimate mass 6,200 kg, with native folding COM tracks from `(0, .65, -.7)` to `(0, 2.212786, -.468172)`. Raise before folding; unfold before detaching.
- VERIFIED native Editor: 135 compound collision queries, mass/COM readback, 1515 collider transform samples and all prior motion regressions. Static checks: installed schemas, references, mesh/binding preservation and 101 fold positions across three support states/2124 lift scenarios. Minimum proxy ground clearance in that geometric sweep: 0.050066 m. This is not runtime attachment/stability validation; gameplay remains UNTESTED.
- Step 2 rollback is in `source/mk2_step3/build/step2_baseline/`; current publication hashes are in `published_physics_receipt.json`. Run Step 3's publisher, not Step 2's, for the current source state. No ZIP/install/upload/commit/push; active release version unchanged.
- Next is step 4: harvesting, effects and AI markers, when authorized. Older sections below describe historical checkpoints.

## Step 2 completed — motion rig (2026-11-21, Codex)

- Current runtime asset remains `RRXL9 MK2/rrXL9_MK2.i3d` + `.i3d.shapes`, now rigged. Motion configuration: `RRXL9 MK2/rrXL9_MK2_motion.xml` (merge into the vehicle XML in step 5; not a standalone shop vehicle). Source: `source/mk2_step2/README.md`. Step 1 asset snapshot preserved in `source/mk2_step2/build/step1_baseline/`; approved Blender design saves unchanged.
- Recovered original 77 bone bindings through GIANTS Editor's supported ASCII save and existing legitimate OBJ rest-pose export. No protected shape file was read/decoded directly. Native rest-coordinate agreement max 1.261e-5 m; all new mesh binding surface matches below 0.2 mm.
- Preserves all 11 complete topper units, native arm linkages, roller controls, random ground-following reference controls and original two-weight hose influences. Source section cuts retain some small adjacent-unit fragments with their actual donor bindings; these are not extra complete topper units.
- Both wings use single-axis fold joints on the approved 10-degree tilted / 5-degree turned axes. Native folding sequence retracts the central feelers then folds both wings through 90 degrees over five seconds. Old lift-the-header tip-up animation/cylinder logic omitted. Native Cylindered aim/scale controls track both ram rods to flange pins, matching the approved mock-up's changing exposed rod lengths.
- 55 visible shapes, 11 skinned shapes, 16 materials, 107 material slots; palettes limited to 60 bones to remove native performance warnings. 961 transform/shape nodes and mappings, 27 moving tools, 184 native moving-part definitions, 80 powered rotor nodes, five distance-driven grabbing-wheel controls, two named animations. The shared `moveSupport` animation includes all five source sections (10 tracks) and the native attachment support event points to it.
- VERIFIED native GIANTS Editor: all definitions loaded; 142 fold/unfold samples using the actual game Cylindered update function; 11 head controls and cleaning-roller skin binding; max ram endpoint error 1.69e-7 m. Left ram 1.507608 -> 0.947862 m; right 1.484039 -> 0.941922 m; both shorten monotonically while folding. Native log: `source/mk2_step2/build/motion_editor_log.txt`.
- VERIFIED every triangle (331872 across the original 50 parts) retains identical positions, normals, UVs and material assignments through skin batching. Both I3D and motion XML schemas report zero problems. All native shader/UV checks pass. Ground-contact behaviour, whole-vehicle loading/save/reload and multiplayer remain untested until later integration.
- CORRECTION to step 1's material-range inference: native ASCII Subsets prove the six isolated triangles are painted metal, not chrome. Updated source preparation: final painted-metal group 546 OBJ triangles, chrome 176. This small finish correction is included in the rigged asset.
- Next is step 3: attachment, mass and collision setup. Harvesting/effects/AI and shop/full vehicle XML integration remain steps 4/5. No ZIP, install, upload or active release-version change.

## Step 1 completed — game-model asset (2026-11-21, Codex)

- Runtime model: `RRXL9 MK2/rrXL9_MK2.i3d` + `rrXL9_MK2.i3d.shapes`; material/UV source `RRXL9_MK2_game_ready_v1.blend`. Approved original header/middle saves unchanged.
- 50 shapes, 16 distinct native vehicleShader materials, 102 material slots. Model width 10.12576 m. Original paint colorScale values retained for ProPaint; native shader paint and scratches/dirt/snow/wetness controls exposed. No debug red materials, cameras or preview ground in exported asset.
- Restored 63,472 body-face material assignments from original GE OBJ; exact counts are in `source/mk2_step1/build/geometry_report.json`. Earlier OBJ splitter saw 17 disconnected vertex ranges for 11 body materials and fell back to yellow. Recovered first 10 native ranges plus final chrome range (six isolated triangles +176 triangles). Three additional original materials recovered. All approved mesh vertex hashes unchanged.
- Restored mirrored centre tube assembly UV0 from v15 source triangles (max surface error 2.962e-7 m); projected UVs on new fabrication plates. Two curve hoops converted to meshes. Original body/wing UV0 retained.
- VERIFIED official Blender exporter and GIANTS binary converter, I3D XSD 0 problems, all game references exist (30 source references, 26 retained by converter; actual DDS paths), native GIANTS Editor 10.0.14 load/shaders/UVs/paint/dirt/wear/hierarchy. Engine bounds x -5.064760..5.061000, y 0.007950..2.064550, z -1.976610..2.904140. Editor log in `source/mk2_step1/build/engine/editor_check_log.txt`.
- Build tools: `source/mk2_step1/README.md`. Hidden/minimized Editor startup stalled; normal scratch window completed in ~5 seconds and closed normally. Do not claim those earlier stalled attempts were validation.
- Step 2 animation/moving-tool rigging, step 3 physics/attachment, step 4 harvesting, step 5 shop/XML integration, and in-game/MP testing remain pending. No ZIP/install/upload or release-version bump; this asset is not registered in the shop yet.

- USER SAVED BASELINE (2026-11-21, Codex): user approved saving header with changed centre tube/bracket sides and both small pieces removed. Full working design: `RRXL9 MK2/RRXL9_MK2_header_v1.blend`; isolated middle: `RRXL9 MK2/RRXL9_MK2_middle_v1.blend`. Based on v23; middle contains ONLY `centre` (169046 vertices) and `centre_seven_tubes_mirrored` (1726 vertices). VERIFIED both saves reopen; isolated-middle mesh SHA-256 matches full-header mesh geometry. Full save restores visibility for complete header. No runtime integration/export, ZIP, install or upload. Save manifest `RRXL9 MK2/saved_header_v1.json`.

- CURRENT WORKING PREVIEW (2026-11-21, Codex): `mk2_build_v1/mk2_gooseneck_arch_v23.blend`, based on v22. User explicitly requested deletion of the small shadow-casting piece and the nearby short plate just highlighted red. Removed only their 6 + 41 = 47 vertices from `centre`. All remaining centre vertices and all other meshes verified unchanged. Same close-up/camera as `centre_seven_tubes_closeup_v1.png`; result `centre_seven_tubes_shadow_parts_removed_v1.png` opened in editor. v22 preserved. Reproducer `remove_shadow_piece_and_plate.py`, report `removed_shadow_parts_v1.json`. VERIFIED headless Blender geometry; runtime integration/gameplay UNTESTED.

- CURRENT WORKING PREVIEW (2026-11-21, Codex): `mk2_build_v1/mk2_gooseneck_arch_v22.blend`, based directly on cut-out v15. User specified ONLY seven tubes and bracket, right mirrored to viewed left, not whole side. Extracted components wholly within y 0.40..1.59 m / z 0.14..0.37 m from centre; mirrored right portion about row-layout plane x=0.03 m into left. New object `centre_seven_tubes_mirrored` (1726 vertices, 1434 faces). All 169093 unselected centre vertices unchanged; max reflected vertex error 5.78e-8 m. No other existing object edited. Same exact camera as `centre_left_now_v1.png`; result `centre_left_seven_tubes_mirrored_v1.png` opened in editor. Earlier v19-v21 wing experiments NOT included. VERIFIED headless Blender geometry; runtime integration/gameplay UNTESTED.

- CURRENT USER DIRECTION (2026-11-21): user rejected the closed-end view shown for the copied bracket. Work must use the previously opened/cut-out end above the lower bracket. Opened existing `mk2_build_v1/centre_left_now_v1.png` in editor; this is the cleaned centre section described in v15 notes. Do not treat v21's closed wing outer end as the requested part or approved baseline. Preserve later tube/bracket experiments separately; do not transfer them without resolving the correct section.

- 2026-11-21 (Codex): Latest preview model `mk2_build_v1/mk2_gooseneck_arch_v21.blend` adds `wingL_tubeBracket_outer`, mirrored copy of the left inner bracket at the opposite seven tube ends, x=-4.744950295 m. Original meshes' vertex hashes unchanged; copy has same 86 vertices/93 faces. v20 was an intermediate placement at an unrelated nearby fitting, corrected in v21. User explicitly requested switching camera to a close-up from the copied bracket's side; image `mk2_build_v1/wing_opposite_tube_bracket_closeup_red_v2.png`, red highlight is preview-only. VERIFIED geometry assertions; gameplay UNTESTED.

- 2026-11-21 (Codex): Latest preview model is `mk2_build_v1/mk2_gooseneck_arch_v19.blend`, based on v18 (v15 reference below is historical). User requested seventh lower tube on LEFT wing aligned with the other six. Moved only its 66 vertices in `wingL_strip`: y +0.027769923 m, z +0.035297036 m. Tube pitch now matches adjacent tubes: y 0.172739983 m, z -0.003014982 m. Verified geometry assertions and distinct before/after renders; earlier models preserved. Comparison: `mk2_build_v1/wing_seventh_tube_comparison_v1.png`. Preview model only; runtime integration/gameplay UNTESTED.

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
