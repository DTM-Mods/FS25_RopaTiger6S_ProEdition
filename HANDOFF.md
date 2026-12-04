# RRXL9 MK2 handoff

Updated 2026-11-21 by Codex. All paths below are relative to this project unless stated otherwise.

## Start here

**Update 2026-12-04 (1.3.1.1, SDD review):** the MK2 now has specs (`docs/specs/mk2.md`, MK2-) and so does the save compatibility script (`docs/specs/save.md`, SAVE-); tests cover both. Changes to know before the next build:
- The folder is now `rrXL9MK2/` (was `RRXL9 MK2/`): GIANTS TestRunner can't follow paths with spaces and failed the build on the shop image. Local work files that git ignores (`*.blend`, inspection dumps) stay in the old folder on your machine; move them over.
- The zip is `FS25_Ropa_Tiger6S_PRX.zip` (spec MOD-201, 2026-12-04): that is the name the DTM server has run since 2026-11-22, so savegames know it; `build.yml` sets `zip-name: FS25_Ropa_Tiger6S_PRX`. The compatibility script moves machines saved under the old name `FS25_RopaTiger6S_ProEdition` into it.
- The server ran 1.3.1.0 (zip `FS25_Ropa_Tiger6S_PRX.zip`, MK2 in `RRXL9 MK2/`) from 2026-11-22. Since 1.3.1.1 the MK2 is in `rrXL9MK2/`; the compatibility script loads MK2s saved under the old folder from the new one (SAVE-070).
- The zip leaves out the MK2 folder's copies of the game's textures and `store_rrXL9.dds` (TestRunner: unused files). The description puts the MK2 block right after the trailer's, with the Tiger's block titled by its shop name again.

**Local package installed 2026-11-21, version 1.3.1.0:** `FS25_Ropa_Tiger6S_PRX.zip` / **Ropa Tiger S PRX** installed into `mods` ONLY, including **RRXL9 MK2** as a separate shop item. 52 runtime files, SHA-256 `c2e5b995e4a1200109726d9725205a2f64d02c596bf5817f608e619e88bf3de6`. CRC/root/slashes/source hashes/XML/references/Lua passed. Old ZIP untouched. Step 6 gameplay validation remains. This version is delivered; bump before any later changed build.

**Combined 1.3.1.0 fix (2026-11-21):** installed into mods ONLY. Both wing crop effects now feed inward (+X on the negative-X wing, -X on the positive-X wing), and the center still feeds back into the harvester (-Z). Only the two wing crop-effect meshes were reoriented; UVs/fade move with the crop, speed is retimed to about1.308m/s and outlets overlap the tapered center surface. Structural meshes, mechanical animations, nodes, skin bindings, materials, collision and harvesting areas remain unchanged. The hydraulic correction is retained:1704 actual visible ram checks pass. Six native compiled mesh/UV/shader/center-handoff flow cases and full header/schema/reference/package checks pass. Actual game appearance still needs confirmation after reload. Current artifact SHA256 `c2e5b995e4a1200109726d9725205a2f64d02c596bf5817f608e619e88bf3de6`. See `source/wing_infeed/README.md`. This supersedes the hydraulic-only pending artifact.

**Hydraulic fix 1.3.1.0 (2026-11-21):** verified replacement ready, installation BLOCKED by the open game ZIP lock. Two folding ram controls previously tracked their pins while the actual Y-axis barrel/rod meshes were rotated obliquely to the controls' Z axes. Native geometry regression reproduces old barrel-base error0.266890m. Corrected six aim/barrel/rod transforms and two mesh-length scale references; compiled geometry, hinges, other parts, mappings and save paths unchanged. Step5 builder retains the fix through `source/hydraulic_fix/ram_alignment.py`. Actual compiled mesh-endpoint/axis/overlap checks PASS:1704 ram checks/852 fold samples across3 root poses and both server/client paths, max error0.000172676m. Full native motion/physics/work/material, schemas, references and52file package verification PASS. Game confirmation remains pending. Read `source/hydraulic_fix/README.md`. Artifact SHA256 `44e91551173817e53b072a49d2632e0dc7469d3891841aba53c269c8c7373bf5`.

**Local package installed 2026-11-21, version 1.3.0.0:** `FS25_Ropa_Tiger6S_PRX.zip` / **Ropa Tiger S PRX** installed into `mods` ONLY, including **RRXL9 MK2** as a separate shop item. 52 runtime files, SHA-256 `402488954711192e94e389a75cb8fe454e2da611ac19b2b88ce2020862744abb`. CRC/root/slashes/source hashes/XML/references/Lua passed. Old ZIP untouched. Step 6 gameplay validation remains. This version is delivered; bump before any later changed build.

**Step 5 is complete and installed. Next: Step 6 validation/gameplay tests.** The mod now has a separate **RRXL9 MK2** shop entry in `beetHarvesterCutters`, the same category as the regular Ropa header. Price **$139,000**, working width **9.45 m**, working speed **15 kph**, ten cutter crops and four preparer crops. Original tractor/header/trailer remain registered.

Current mod title is **Ropa Tiger S PRX**, spelled PRX. Installed ZIP is `mods/FS25_Ropa_Tiger6S_PRX.zip` **1.3.0.0**, 52 runtime files, SHA-256 `402488954711192e94e389a75cb8fe454e2da611ac19b2b88ce2020862744abb`. This build successfully replaced the previously locked ZIP. Old pending 1.2.3.0/name-fix and MK2-excluded packaging notes are superseded. No Local_testing/FTP upload, commit/push or save edits. The game must load the updated build to show the new store item.

The full vehicle XML is **`rrXL9MK2/rrXL9_MK2.xml`**, not the intermediate `_motion.xml`. Shop DDS is `rrXL9MK2/store_rrXL9_MK2.dds`. Start with `source/mk2_step5/README.md`. Preserve the restored five native light entities/mappings when rebuilding; Step 5 must follow any older model build/publisher.

The rename compatibility script still maps only the three original vehicle XML paths from the old mod name; regular headers are not converted into MK2s. Native/offline checks passed. **Actual in-game purchase/loading/attachment/harvesting/AI/save-reload/multiplayer are UNTESTED**; this is Step 6. Version1.3.0.0 has been delivered locally, so bump before a later changed build.

## Current authoritative files

| File | Purpose |
|---|---|
| `rrXL9MK2/rrXL9_MK2.xml` | Complete authoritative shop vehicle XML, registered in modDesc. |
| `rrXL9MK2/store_rrXL9_MK2.dds` | Native 512×512 DXT5 shop image, no mipmaps. |
| `source/mk2_step5/README.md` | Current integration/build/check instructions and Step 6 limits. |
| `rrXL9MK2/rrXL9_MK2.i3d` | Current game model with rig, physics, working/effect nodes and AI markers. |
| `rrXL9MK2/rrXL9_MK2.i3d.shapes` | Current compiled geometry. Keep paired with the I3D. |
| `rrXL9MK2/rrXL9_MK2_motion.xml` | Combined steps 2–4 configuration, including harvesting/preparing, crop effects/materials, AI and all prior physics/motion. Merge complete sections into the full vehicle XML. |
| `source/mk2_step4/README.md` | Current build, crop-source provenance, native checks and gameplay limitations. Read first. |
| `source/mk2_step4/build/published_working_receipt.json` | Hashes of current runtime assets and unchanged regular-header sources. |
| `source/mk2_step4/build/rrXL9_MK2_working_raw.i3d` | Current editable ASCII model, including working/effect/AI nodes. |
| `source/mk2_step3/README.md` | Current physics build, checks and gameplay limitations. Read before rebuilding/publishing. |
| `source/mk2_step3/build/published_physics_receipt.json` | Historical step-three hashes, matching the preserved step-three baseline. |
| `source/mk2_step3/build/rrXL9_MK2_physics_raw.i3d` | Editable/generated ASCII rig plus authored convex collision geometry. |
| `source/mk2_step2/build/rrXL9_MK2_rig_raw.i3d` | Editable/generated ASCII rig source, before binary conversion. |
| `source/mk2_step2/README.md` | Rig build and validation instructions, limitations and source provenance. |
| `source/mk2_step2/build/published_rig_receipt.json` | Historical step-two hashes, matching the preserved step-two baseline. |
| `source/mk2_step2/build/motion_editor_log.txt` | Successful native motion checks. |
| `source/mk2_step2/build/rig_report.json` | Binding transfer, fold-axis, ram, head and skin-batch data. |
| `source/mk2_step2/build/geometry_validation.json` | Triangle/normal/UV/material preservation checks. |

Current SHA-256 identities:

```text
rrXL9_MK2.i3d
0b0714fa2996988fb23a24100e38b9538939f2d78a5e561fc81ca4c2b56a31e1

rrXL9_MK2.i3d.shapes
49b198a6735fb89599eb0f54dd775803ee37f758d026d0a8f294727adfdd7457

rrXL9_MK2_motion.xml
b5c1a808540c29071c2b240a9f7c98c5c217b7178b100c3506f50d8649bcb91f
```

The existing `rrXL9MK2/rrXL9.xml`, `rrXL9.i3d` and `rrXL9.i3d.shapes` are original reference copies. They are **not** the finished MK2. The original XML still points to the original game model. `modDesc.xml` does not register MK2 in the shop.

## Approved geometry and design

- Shop name must be **RRXL9 MK2**, without a ProEdition suffix.
- Eleven topper units: five in the middle and three on each wing. Intended 21 rows at 45 cm, about 9.4 m working width. The exported unfolded model measures 10.12576 m across its geometry.
- Wings fold up 90 degrees on the approved gooseneck hinges. Axes are tilted 10 degrees and turned 5 degrees. Preserve their placement and orientation.
- The previous whole-header tip-up arrangement and its cylinders were removed. Do not restore that fold behavior.
- The middle section has the approved cut-out ends above the lower seven-tube/bracket area. The user explicitly rejected views/work based on the closed wing outer end when working on this middle section.
- Only the seven tubes and bracket were mirrored from the right side onto the viewed left side. **The whole side was not mirrored.**
- The user then deleted the little shadow-casting piece and its nearby short plate. Exactly 6 + 41 vertices were removed from the middle's `centre` mesh; other geometry was preserved.

Saved approved geometry:

| File | Contents |
|---|---|
| `rrXL9MK2/RRXL9_MK2_header_v1.blend` | Approved complete header with both wings and the changed middle. |
| `rrXL9MK2/RRXL9_MK2_middle_v1.blend` | Isolated approved middle, containing `centre` and `centre_seven_tubes_mirrored`. |
| `rrXL9MK2/saved_header_v1.json` | Saved geometry identities. |
| `previews/mk2_build_v1/mk2_gooseneck_arch_v23.blend` | Preview ancestor of those approved saves. |
| `rrXL9MK2/RRXL9_MK2_game_ready_v1.blend` | Step-one material/UV source. This predates the completed native step-two rig. |

The middle meshes have 169046 and 1726 vertices respectively. The step-two rig is authoritative in the native I3D and build source; do not replace it with an older Blender export. Versions v19-v21 were wing-end experiments preceding the user's correction and are not the approved middle baseline.

## Step 1 completed: game-model asset

- Official GIANTS Blender exporter 10.0.2 and its binary converter produced a native asset using original vehicleShader materials and game textures referenced through `$data` paths.
- Paint `colorScale` values remain compatible with the existing ProPaint approach. Paint, scratches, dirt and wetness parameters are available.
- Restored missing UVs on the rebuilt middle tube assembly from the original v15 donor geometry. Added metric UVs to fabricated plates and converted the two hoop curves to meshes.
- Corrected the mock-up's broad yellow-material fallback, restoring original metal, rubber, paint and chrome finishes without changing geometry.
- Preserved step-one runtime snapshot: `source/mk2_step2/build/step1_baseline/`.

**Material correction discovered in step 2:** the original body has 11 material slots but 17 disconnected OBJ vertex ranges. The six isolated triangles near the end belong to the preceding painted-metal subset, not chrome. Correct final OBJ subset counts are 546 painted-metal triangles and 176 chrome triangles. The actual native ASCII Subsets verified this. `source/mk2_step1/prepare_material_reference.py` is corrected; older notes calling those six triangles chrome are superseded.

Do not copy raw Blender exporter material IDs into a model using compiled material definitions. Their IDs differ. Translate by material name. Otherwise the converter can silently drop all materials without emitting an `Error:` message. The rig builder and finish checks handle this.

## Step 2 completed: moving parts and folding

- Original 77 bone bindings were recovered using GIANTS Editor's supported ASCII save and the existing legitimate OBJ rest-pose export. No tool reads or decodes protected game shape files directly.
- Restored original topper-arm, rotor, roller and two-weight hose bindings onto the approved widened geometry. Source-to-rest agreement is within 0.00001261 m; all target binding surface matches are below 0.2 mm.
- There are 11 complete topper units. Small adjacent-unit fragments at section cuts retain their donor bindings; they are not additional complete units.
- Native fold joints `mk2FoldJointL/R` operate inside fixed oriented frames. The folding animation retracts the central feelers first, then folds the wings through 90 degrees over five seconds. The animation lasts seven seconds overall.
- Native Cylindered parts `mk2RamAimL/R` and `mk2RamRodStretchL/R` track the flange pins. Only the non-skinned exposed rod length is scaled, matching the approved mock-up. Skin bones are not nonuniformly scaled.
- One shared `moveSupport` animation contains 10 tracks across all five source sections. The single native attachment-support event references this shared animation. Do not revert to separate wing support animations that the attachment event never calls.
- Five distance-driven grabbing-wheel controls, 80 powered rotor animation nodes, and native randomly moving reference controls are retained.
- Current totals: 55 visible shapes, 11 skinned shapes, 16 materials, 107 material slots, 961 nodes/mappings, 27 moving tools, 184 moving parts and two named animations.
- Skin batches stay at or below the engine's 60-bone per-shape performance-warning threshold. The center uses three batches, left body three and right body two. This preserves all visible geometry.

The motion file deliberately excludes the old whole-header tip-up animation and removed tip-cylinder dependencies. Step 3 has since added physics and complete attachment configuration to this fragment; harvesting configuration and shop integration remain pending.

## Step 3 completed: attachment, mass and collisions

- One dynamic compound root, `rrXL9MK2_main_component1`, with 15 authored eight-corner convex collision hulls. Center/rear bodies follow the wing hierarchy; front cases follow defoliator controls and skids follow support/lifting frames. All original geometry, materials, bindings and sibling indices remain unchanged. The `rrXL9MK2` mapping alias remains valid.
- Original Tiger cutter attachment transform and lower-arm references are retained, with explicit root component. Lower-arm reference span is 0.82122 m. The original reference's absent `lowerAnimation` is deliberately omitted.
- **Estimated** mass 6,200 kg: original 2,500 kg scaled from 9 to 21 rows plus added frame steel. Working distribution is 2,800 kg center and 1,700 kg per wing. This needs in-game handling/balance validation.
- Twenty native folding-animation COM segments raise the estimated center of gravity from `(0, 0.65, -0.7)` unfolded to `(0, 2.212786, -0.468172)` folded. Preserve these component tracks during full vehicle integration; no new runtime Lua is required.
- Native folding interlock requires raising the header. Detachment is limited to the unfolded state. The original shop item/Tiger XML remain unchanged.
- Current totals: 55 visible shapes plus 15 collision shapes, 11 skinned shapes, 16 materials and 976 mapping aliases. Step 2 rollback assets are in `source/mk2_step3/build/step2_baseline/`.
- Native Editor physics mass/COM readback, 135 compound collision queries and existing 142 motion samples pass. The synchronous collision harness reinserts the actor between query poses; it does not test continuous physics. Static checks include all original mesh data, node references, installed schemas and a 101-position fold sweep in three support states. See `static_validation.json` for geometric lift-clearance results and limits.

The combined motion/configuration file is still a fragment, not a standalone shop vehicle. Runtime attachment solving, stability, terrain contact and settling remain **UNTESTED in game** until the complete vehicle is integrated.

## Step 4 completed: harvesting, effects and AI

- Crop source is exactly the regular **Pro Edition** header `rrXL9/rrXL9.xml`: cutter `sugarBeet beetroot potato carrot parsnip greenBean pea spinach onion sugarCane`; preparer `sugarBeet beetroot potato sugarCane`. All six custom belt-material entries are copied unchanged; the existing ProBeltMaterials script and regular header are unchanged. Do not replace this with the base-game sugar-beet-only setup.
- Three adjoining work sections total **9.45 m** (21 rows × 45 cm), centered at x=0.03 m. Left `-4.695..-1.995`, center `-1.995..2.055`, right `2.055..4.755`. Each has preparer, cutter and haulm-drop areas. Three section ground references also drive the five distance/random-motion controls.
- All nine work areas require fully unfolded/lowered state. Preparing/cutting require ground contact; haulm-drop retains the regular header's no-ground/ownership/on-off behavior while adding the fold/lower gates. Turning on/lowering are limited to fold time zero.
- Nine native effect meshes: three morph crop belts and six particle emitters, restored from supported native ASCII donor geometry and adapted to each section. Twelve cane links repeat the regular header's two cutter/two topper pattern on each section. Effect material carriers are added; original visual/skin/physics meshes and 976 prior aliases are unchanged.
- AI area markers span 9.45 m; size markers cover the visible model and the collision/agent envelope is conservatively 10.7 m wide and 5.6 m high. Runtime AI behavior remains untested.
- **Native coordinate correction:** Step 4's new markers/effect adaptation use GIANTS `Rz*Ry*Rx` Euler order (SciPy extrinsic `xyz`). The initial intrinsic `XYZ` attempt displaced a left section seam by about 0.039 m and tilted its ground plane; the final native seam/ground/wing-following checks pass after correction. Earlier Step 3 analytic sweep figures used intrinsic `XYZ`; treat those numeric analytic figures as superseded by `source/mk2_step4/build/ai_envelope_validation.json`. Step 3 collision/rig geometry is preserved, and native collision/motion regressions pass.
- Current totals: 79 shapes (55 original visual, 15 collisions, three crop belts, six emitters), 11 skinned shapes, 18 materials, 1007 mapping aliases. Step 3 rollback is `source/mk2_step4/build/step3_baseline/`.
- Verified original-mesh/material/binding/physics preservation, exact regular-header crop parity, references, schema checks (including a scratch schema extension for the unchanged ProBeltMaterials fields), 108 native work-area fold/lower gate cases, correct native marker seams/9.45 m width/wing following, 10/4 crop loader parsing and 60 native belt-material swaps. Prior motion/physics checks also pass.

The crop loaders were tested with explicit fruit-manager fixtures; density-map harvesting, real growth states, particles/cane appearance, inherited direct onion behavior, AI and multiplayer remain **UNTESTED in game**. The full game effect manager is unavailable in the supplied game-source ZIP; native material/mesh tests are not a claim that all effects were run in game.

## What was actually verified

- Official exporter and converter completed successfully.
- I3D and motion XML checks against the installed schemas report zero problems.
- Game-file references exist, paths use forward slashes, and saved source files match the published hashes.
- Triangle signatures prove all 331872 triangles from the original 50 approved parts retain identical positions, normals, UVs and material assignments through skin batching.
- Native GIANTS Editor loaded all 55 shapes and 184 moving-part definitions with the expected materials, UVs and bone bindings, without asset warnings/errors.
- The actual locally supplied game `Cylindered.updateMovingPart` implementation ran 142 fold/unfold samples. Both rams shorten monotonically during folding and extend during unfolding.
- Maximum ram endpoint error: 0.000000169 m. Left ram: 1.507608 m open to 0.947862 m folded. Right: 1.484039 m to 0.941922 m.
- All 10 support-animation tracks were exercised. Eleven head controls were addressable, and the cleaning roller was confirmed skin-bound.

**Not verified in game:** full vehicle purchase/loading, attachment and ground-contact physics, head terrain response, harvesting, save/reload of fold state, AI, Courseplay/AutoDrive, or multiplayer. Native Editor tests are not a claim that those gameplay tests passed.

## Remaining work

1. **Step 6:** appropriate TestRunner checks and actual in-game purchase/loading, Tiger attachment/handling/ground contact, folding, all ten crops and effects, AI, save/reload, rename migration and multiplayer. Keep native/offline results distinct from gameplay verification.

All implementation steps 1–5 are complete. Current package/version details are at the top. Original regular Ropa vehicles and saved paths remain intact.

## Build and Editor notes

- Start with `source/mk2_step5/README.md`. Rebuild Step 5 after older stages to restore the full XML and five native light nodes/mappings. Older publishers alone would invalidate the latest configuration.
- `source/mk2_step1/README.md` documents the geometry/material export. Rerunning only step one over the current runtime files would remove the step-two rig.
- Successful original binding source: `source/mk2_step2/build/native_bones_moved.obj.i3d`. Despite its historical name this is an ASCII I3D from the native Editor. Its altered probe pose is discarded; bindings/subsets are combined with separately recorded original rest transforms and OBJ positions.
- **Do not use** `source/mk2_step2/build/native_skin_reference.i3d`: that subsequent scratch save was empty and unsuccessful.
- Hidden/minimized GIANTS Editor startup stalled on this PC. A normal scratch Editor window with `D3D_12` worked and exited automatically. Use `run_motion_check.py`; preserve the user's work and keep one Editor instance. Do not interpret stalled runs as validation.
- Installed tools: Blender `C:/Program Files/Blender Foundation/Blender 5.2/blender.exe`; GIANTS Editor `C:/Program Files/GIANTS Software/GIANTS_Editor_10.0.14/editor.exe`; game `G:/SteamLibrary/steamapps/common/Farming Simulator 25/`.
- `.modignore` excludes `source/**`, `previews/**`, Blender files and MK2 developer metadata. Keep original reference exports, test code and reports out of any future ZIP.

## User preferences that matter here

- Read Part 1 and the relevant topic in `../Library/_FS25Knowledge/FS25_Universal_Knowledge.md`, plus `../Library/_CodexKnowledge/README.md`. Shared knowledge updates belong in the universal file, dated and signed `(Codex)`.
- Make only the requested changes, on the named parts. The user emphatically limited the mirror operation to the seven tubes and bracket.
- Pictures open automatically in the existing VS Code editor's main pane, above the terminal. Do not present pictures inline in chat or provide only a link.
- Preserve the camera angle unless the user authorizes changing it. Zooming/centring was authorized for the seven-tube close-up; switching to the opposite side was authorized for the earlier opposite-bracket request. These are not blanket camera-change permissions.
- When asked for front and rear pictures, show both visibly side by side, not merely as tabs with one hidden. An example is `previews/mk2_fold90_mockup_v1/fully_folded_front_and_rear_v1.png`.
- Those earlier folded mock-ups predate native rigging. They are design previews, not proof of native gameplay behavior. The approved middle close-up after removing the two pieces is `previews/mk2_build_v1/centre_seven_tubes_shadow_parts_removed_v1.png`.
- Preserve earlier models and previews. Announce Blender/Editor use. Never close the user's game. Packaging, installation and upload require their own request.
- Every finished response ends with the exact last line: `Awaiting command.`
