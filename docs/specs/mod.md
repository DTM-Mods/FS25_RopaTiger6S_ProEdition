# Mod package (MOD)
What modDesc.xml tells the game about the mod, what the docs promise and what the built zip contains. The mod adds
ProEdition copies of three base-game machines, the Ropa Tiger 6S beet harvester, its RR-XL 9x45 header and the
header trailer, plus the RRXL9 MK2 folding header (MK2), with four small specializations and a save compatibility
script (SAVE) of its own.

## modDesc
- **MOD-010** The mod list shows the title "Ropa Tiger S PRX" (since 1.3.1.1; "Ropa Tiger 6S ProEdition" before) and
  the author "DTM Mods, PropaineX".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_tiger6S.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod adds four store items, in this order: `tiger6S.xml`, `rrXL9/rrXL9.xml`,
  `rrXLTrailer/rrXLTrailer.xml` and `rrXL9MK2/rrXL9_MK2.xml` (the RRXL9 MK2, since 1.3.1.1).
- **MOD-060** The mod registers four specializations, each from its own script: `windowTint` (class `WindowTint`,
  `scripts/WindowTint.lua`), `proPaint` (`ProPaint`, `scripts/ProPaint.lua`), `proBeltMaterials`
  (`ProBeltMaterials`, `scripts/ProBeltMaterials.lua`) and `pipeBeltStop` (`PipeBeltStop`,
  `scripts/PipeBeltStop.lua`).
- **MOD-070** The mod registers three vehicle types, each with the class `Vehicle` from
  `$dataS/scripts/vehicles/Vehicle.lua`: `ropaTigerPro` (the game's `combineDrivable` plus windowTint, proPaint,
  proBeltMaterials and pipeBeltStop), `ropaHeaderPro` (`cutterFruitPreparer` plus proPaint and proBeltMaterials) and
  `ropaHeaderTrailerPro` (`dynamicMountAttacherTrailer` plus proPaint). The Tiger, header and trailer XML use these
  types.
- **MOD-080** The mod has no l10n files and no input bindings, its scripts add no console commands or key actions, and
  its only extra source file is `scripts/RopaLegacySaveCompatibility.lua` (SAVE).
- **MOD-090** The scripts send no network events and write nothing to the savegame of their own: every choice is one
  of the game's shop configurations, which the game saves and syncs.

## Description
- **MOD-100** The English description starts with GIANTS' vehicle template for each machine, in this order: the Tiger
  ("Tiger 6S ProEdition": category, price, power, max. speed, working speed, capacity), the header ("RR-XL 9x45
  ProEdition": category, price, working width, working speed) and the trailer ("RR-XL 9x45 header trailer
  ProEdition": category, price), then the RRXL9 MK2 ("RRXL9 MK2": category, price, working width, working speed).
  The German description has the same blocks and lines. Each block's first line is the machine's shop name.
- **MOD-110** The template's figures match the vehicle data: Tiger "Beet Harvesters", "$699,000", "796 hp (996 hp
  with the Tiger ProEdition engine)", "40 kph", "15 kph", "43,000 l (Boosted tank 57,500 l, Extreme tank 63,000 l)";
  header "Beet Harvester Headers", "$79,000", "5.5 m", "15 kph"; trailer "Beet Harvester Headers", "$9,000"; RRXL9 MK2
  "Beet Harvester Headers", "$139,000", "9.45 m", "15 kph". The German figures are the same numbers in German
  notation ("699.000 €", "796 PS", "5,5 m", "40 km/h"), every price in euros.
- ~~**MOD-120** The English description names the ten crops (sugar beet, beetroot, potatoes, carrots, parsnips, green
  beans, peas, spinach, onions and sugar cane), the three tanks with their sizes (Normal 43 m³, Boosted 57.5 m³,
  Extreme 63 m³), the 996 hp Tiger ProEdition engine, the window tint (Light, Medium or Dark), the side and rear
  logo, the three Tiger colors (main color theme, mechanical parts, rim color), the header's and trailer's main
  color theme and black color group (#1), the trailer's rim color, the RRXL9 MK2's folding wings and its 21 rows over
  9.45 m, and that every player needs the mod.~~ Retired in 1.4.0.0, replaced by MOD-121.
- **MOD-121** The English description retains all information from MOD-120 and adds field peas (`PEAS`) supplied by the map, separately from standard peas. Both descriptions and the README describe both headers as supporting eleven crops; the ModHub sheet mirrors the descriptions (MOD-170).
- **MOD-130** Both descriptions end with the changelog of the current version: the last paragraph starts with
  "Changelog" and the version in modDesc.xml.

## Docs
- **MOD-150** PATCH_NOTES.md lists the current version first.
- **MOD-160** The README's figures match the vehicle data: the three tanks with their sizes (Normal 43 m³, Boosted
  57.5 m³, Extreme 63 m³; before 1.3.1.1 it named only the 57.5 m³ tank), the 996 hp Tiger ProEdition engine and the
  window tints Light, Medium and Dark.
- **MOD-170** The ModHub upload sheet `modhub/README.md` gives modDesc's English title (for English, German and
  French), its author and its version (one box per digit), and the English and German descriptions of modDesc.xml
  without the changelog, word for word; its icon `modhub/icon_512.png` is 512x512 and its six screenshots
  `modhub/screenshots/1.jpg` to `6.jpg` are 1600x900.
- **MOD-180** The ModHub sheet's title line and its "Before uploading" notes name the mod by modDesc's title, and the
  notes describe the current build: the textures identical to the game's are loaded from the game (`$data`), not
  copied into the mod, and the RRXL9 MK2 is a model of its own.

## The zip
- ~~**MOD-200** The build's zip is named after the repository, `FS25_RopaTiger6S_ProEdition.zip` (build.yml sets no
  `zip-name`), also with the title "Ropa Tiger S PRX": savegames know the mod by its zip name, so a renamed zip
  would be another mod to them (DTM-Mods/.github `ci/README.md`: never change it for a released mod).~~ Replaced by
  MOD-201 (2026-12-04): the server has run the mod as `FS25_Ropa_Tiger6S_PRX.zip` since 2026-11-22, so that is the
  name the savegames know.
- **MOD-201** The build's zip is `FS25_Ropa_Tiger6S_PRX.zip` (build.yml `zip-name: FS25_Ropa_Tiger6S_PRX`), the name
  the DTM server has run since 2026-11-22: savegames know the mod by its zip name, so it doesn't change again. The
  repository keeps its name.
- **MOD-210** The zip leaves out the 46 textures that are identical to the game's own (listed in `.modignore`); the
  i3d files load each of them from the game, `$data/vehicles/ropa/tiger6S/`, `$data/vehicles/ropa/rrXL9/` or
  `$data/vehicles/ropa/rrXLTrailer/`, and from nowhere in the mod.
- **MOD-220** The zip also leaves out the three unused textures `tiger6DecalsInterior_normal.dds`,
  `tiger6DecalsInterior_vmask.dds` and `tiger6Decals_vmask.dds`; no i3d or XML names them.
- **MOD-230** Every file the mod's XML and i3d files name without `$data` exists in the mod and is shipped: the
  three machines' i3d files and their `.shapes` files, their three shop images, `sounds/tiger6S.xml` and
  `sounds/tiger6S_loop.gls`, the three window tint textures, the 24 belt textures and the five scripts (the four
  specializations and the extra source file). The i3d files themselves name only files of the game.
- **MOD-240** No shipped file has a space in its path: GIANTS TestRunner doesn't follow paths with spaces and reports
  their files as unused, so the RRXL9 MK2's folder is `rrXL9MK2/` (it was `RRXL9 MK2/` before any release).
