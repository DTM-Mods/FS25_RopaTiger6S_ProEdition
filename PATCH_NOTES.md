<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/patch-notes.jpg" alt="Patch notes" width="100%">
</p>

# Patch notes

## 1.4.1.1 - 2026-12-13 - MK2 wing crop turn undone

- RRXL9 MK2: the quarter turn of the wing belts' crop picture from 1.4.1.0 is undone; `rrXL9_MK2.i3d.shapes` is back to the 1.4.0.0 file (`MK2-068`, retires `MK2-067`). Belt settings unchanged (`MK2-066`).

## 1.4.1.0 - 2026-12-13 - MK2 wing crop direction

- RRXL9 MK2: in the game the crop on both wing belts ran front to back (seen on the server, 1.4.0.0). The crop picture on each wing belt is turned a quarter turn, the left and right wings in opposite directions, so it runs from the outer edge to the inner edge toward the center (`MK2-067`). Only the two wing belt meshes changed, in `rrXL9_MK2.i3d.shapes`; belt settings unchanged (`MK2-066`, retires `MK2-065`).
- Untested in game.

## 1.4.0.0 - 2026-12-12 - Field peas

- Both headers harvest field peas (`PEAS`), separately from standard peas (`PEA`), on maps that supply the crop.
- All three Tiger tanks accept and unload field peas. Header and Tiger belts use the existing pea textures for them.
- RRXL9 MK2: fixed the wing crop-effect UV scale (`MK2-065`) so both wings match the center's 1:1 texel scale and scroll inward at `scrollSpeed="0.8"`.
- Untested in game.

## 1.3.1.3 - 2026-12-04 - released

- The server ran 1.3.1.0 with the MK2 in the folder `RRXL9 MK2/`; since 1.3.1.1 it is in `rrXL9MK2/`. An MK2 saved
  under the old folder now loads from the new one (SAVE-070), so it stays in the savegame.

## 1.3.1.2 - 2026-12-04 - not released (pre-release only)

- The zip is `FS25_Ropa_Tiger6S_PRX.zip` again, the name the DTM server has run since 2026-11-22 (MOD-201); 1.3.1.1
  had gone back to `FS25_RopaTiger6S_ProEdition.zip`, which savegames on the server no longer know. Machines saved
  under the old name load into the PRX zip (save compatibility, SAVE-030).

## 1.3.1.1 - 2026-12-04 - RRXL9 MK2 test build

The first build with the RRXL9 MK2 that goes out (1.2.2.0 to 1.3.1.0 below were local builds only). Untested in game.

- New: **RRXL9 MK2**, a 9.45 m header with folding wings and 21 rows, as its own shop item next to the RR-XL 9x45 ProEdition ($139,000, 15 kph, the same ten crops and colors). Its folder is now `rrXL9MK2/` (GIANTS TestRunner can't follow paths with spaces), and the zip leaves out the work copies of the game's textures kept there.
- The mod list shows the title **Ropa Tiger S PRX**.
- The zip keeps its released name, `FS25_RopaTiger6S_ProEdition.zip`: savegames know the mod by its zip name, so the rename to `FS25_Ropa_Tiger6S_PRX.zip` planned in 1.2.2.0 is not part of this build. The save compatibility script from 1.2.2.0 ships, but does nothing while the zip has its released name.
- Belt crops: when a machine has no part to hold a belt texture, no texture copy is made at all.
- Paint: a paint entry with an empty node list now gives an XML warning instead of silently painting nothing.
- The description lists the RRXL9 MK2 in GIANTS' ModHub layout, its German price in euros.

## 1.3.1.0 - 2026-11-21 - MK2 hydraulics and inward crop flow

- Changed both wing crop effects to carry the crop inward to the center header, while the center continues feeding into the harvester. Crop fade and travel direction follow that path; structural header parts are unchanged. Untested in game.
- Fixed both folding hydraulic cylinders separating from their mounts: barrels and rods now follow the pin-to-pin axis and stay joined through folding and lifting.
- Kept cylinder sizes, hinge placement, other header parts and saved vehicle paths. Existing MK2 headers can use the fix after reloading.
- Reproduced the old visible barrel error in GIANTS Editor; 1,704 actual barrel/rod checks passed after the fix, including rotated/translated attachment poses. Untested in game.

## 1.3.0.0 — 2026-11-21 — RRXL9 MK2 shop integration

- Added **RRXL9 MK2** as a separate Ropa header in the same shop category as the regular header: **$139,000**, **9.45 m** working width, **15 kph**, 21 rows and folding wings.
- Uses the regular Pro Edition header's ten crops, topping support and crop belt materials. Includes its own shop image, paint options, attachment, lights and working configuration.
- Keeps the original tractor, regular header and trailer available, with renamed-ZIP save compatibility. Mod-selection title is **Ropa Tiger S PRX**.
- XML, references, native motion/physics/work-area/material and package-registration checks passed. **Untested in game**; Step 6 gameplay validation remains.

## 1.2.3.0 — 2026-11-21 — Display name correction

- Changed the mod-selection name to **Ropa Tiger S PRX**. Kept the ZIP filename and existing-save compatibility. Untested in game.

## 1.2.2.0 — 2026-11-21 — Renamed ZIP compatibility (Unreleased)

- The next ZIP is named `FS25_Ropa_Tiger6S_PRX.zip`. Enable this renamed mod when loading an existing save.
- Added compatibility for tractors, regular headers and header trailers previously bought from `FS25_RopaTiger6S_ProEdition`. Their saved vehicle data stays intact while the old mod paths redirect to the renamed mod; regular headers remain regular headers.
- Passed 32 offline load/save checks, including eight existing Ropa save entries. Untested in game. No save files were edited.

## Unreleased RRXL9 MK2 — 2026-11-21

- Added 9.45 m harvesting/topping coverage, crop effects across the center and wings, and wider AI markers. Harvesting requires the header to be lowered and fully unfolded. Untested in game.
- Matched the regular Pro Edition header's crop support exactly: sugar beet, beetroot, potatoes, carrots, parsnips, green beans, peas, spinach, onions and sugar cane, with its existing topping setup and crop belt materials. Untested in game.
- Added the Tiger attachment and header physics: 15 convex collision shapes follow the center, wings and support frames. Set an estimated 6,200 kg mass with the center of gravity moving as the wings fold. Raise the header before folding; unfold before detaching. Native collision/motion and file checks passed; handling and attachment remain untested in game.
- Added the native wing-folding and moving-part rig: both wings fold together, the hydraulic rods follow their pins, and the original topper-arm and cleaning-roller bindings are restored. Engine motion checks passed; untested in game.
- Corrected the finish on a few small metal faces using the original model's material subsets.
- Completed the game-model asset: approved center and wings exported as a compiled I3D, with original metal, rubber and paint materials restored. Added UV mapping for the rebuilt tube assembly and fabricated hinge parts, with paint, dirt and wear shader controls. Untested in game; full vehicle/shop integration remains pending.
- Removed the small loose piece and nearby short plate above the center section's seven-tube bracket. Preview model only; untested in game.
- Current center-section preview: mirrored the right-hand seven-tube assembly and its bracket onto the left. Kept the cut-out area. Untested in game.
- Added a matching bracket at the opposite end of the left wing's seven lower tubes. Preview model only; untested in game.
- Centered the seventh lower tube in the left wing's end brackets to match the other six. Updated preview model only; untested in game.

## 1.2.1.4

- Description in GIANTS' ModHub layout (category, price, upkeep or hotkeys at the top).
- Shop images without mipmaps, as ModHub wants.

## 1.2.1.3

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

## 1.2.1.2
- Meets the GIANTS ModHub checks (TestRunner): textures, icon and modDesc brought up to date.
- Smaller download: textures that are identical to the game's own are no longer shipped; the machines load them from the game.

## 1.2.1.1

- The author now shows as **DTM Mods, PropaineX** in the mod list.
- The shop description lists all three tank sizes: Normal 43, Boosted 57.5 and Extreme 63 m³.

## 1.2.1.0
- Fixed the unloading and bunker belts sometimes running forever on a server after unloading ended (tank empty, engine off or getting out).

## 1.2.0.0
- Third tank option. The tanks are now called Normal (43 m³), Boosted (57.5 m³) and Extreme (63 m³). The weight limit was raised so the Extreme tank can be filled with potatoes.
- Includes the carrot / parsnip belt fixes from 1.1.3.0.

## 1.1.3.0
- More belt fixes for carrots and parsnips, including after loading a different savegame.

## 1.1.2.0
- The RR XL 9 header now tops potatoes as well.

## 1.1.1.0
- Fixed empty-looking belts when harvesting carrots.
