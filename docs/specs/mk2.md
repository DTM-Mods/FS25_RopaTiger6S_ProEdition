# RRXL9 MK2 header (MK2)
The RRXL9 MK2 in `rrXL9MK2/`: a wider beet harvester header with folding wings, built by PropaineX from the
base-game RR-XL 9x45 (since 1.3.1.1; built as 1.3.0.0 and 1.3.1.0, never released before). It is a store item of its
own; the regular RR-XL 9x45 ProEdition (HDR) stays as it is.

## Shop
- **MK2-010** The shop lists it as "RRXL9 MK2", brand ROPA, in the category Beet Harvester Headers
  (`beetHarvesterCutters`), with the game's cutter function text (`$l10n_function_cutter`) and type name
  (`$l10n_typeDesc_cutter`); it costs 139,000, has the lifetime 600, shows the working width 9.45 m and suggests the
  Tiger as a combination.
- **MK2-020** Its shop image is `rrXL9MK2/store_rrXL9_MK2.dds`, 512x512, DXT5, without mipmaps, and is shipped.

## Vehicle
- **MK2-030** It is a cutter (map hotspot and schema overlay `CUTTER`) of the type `ropaHeaderPro`, built from
  `rrXL9MK2/rrXL9_MK2.i3d`, working at up to 15 km/h; the i3d names only files of the game (`$data`) and its
  `.shapes` file is shipped.
- ~~**MK2-040** It harvests the same ten crops as the regular header (cutter fruit types `sugarBeet beetroot potato
  carrot parsnip greenBean pea spinach onion sugarCane`) and tops the same four (fruit preparer fruit types
  `sugarBeet beetroot potato sugarCane`).~~ Retired in 1.4.0.0, replaced by MK2-041.
- **MK2-041** It harvests the same eleven crops as the regular header (HDR-101), including field peas (`peas`), and retains exactly the same four topped crops (`sugarBeet beetroot potato sugarCane`).
- **MK2-050** Its colors, paint entries, belt crops, wear, washing and turning on are the regular header's: the
  `baseColorConfigurations`, `designColorConfigurations`, `proPaint`, `proBeltMaterials`, `wearable`, `washable` and
  `turnOnVehicle` blocks hold the same elements and values as in `rrXL9/rrXL9.xml`.
- **MK2-060** One folding configuration with the animation `folding`: it can be turned on and lowered only fully
  unfolded (folding 0) and detached only unfolded (folding 0 to 0.01).
- ~~**MK2-065** Both wing crop-effect meshes (`L1_morphMesh`, `R1_morphMesh`) feed inward toward the center with 1:1
  UV0 texel scale matching `C_morphMesh` (`scrollSpeed="0.8"` on all three `MorphPositionEffect` entries).~~ Retired
  in 1.4.1.0, replaced by MK2-066 and MK2-067.
- **MK2-066** The center and both wing crop belts (`C_morphMesh`, `L1_morphMesh`, `R1_morphMesh`) are
  `MorphPositionEffect` entries with `materialType="belt_cropDirt"` and `scrollSpeed="0.8"`.
- ~~**MK2-067** The crop picture (UV0) on each wing crop belt is turned a quarter turn from 1.4.0.0, the left wing
  (`L1_morphMesh`) and the right wing (`R1_morphMesh`) in opposite directions, at the same size, so that in the game
  the crop on both wings runs from the outer edge to the inner edge toward the center, never front to back. Only
  UV0 of those two meshes differs from 1.4.0.0. [manual]~~ Retired in 1.4.1.1, replaced by MK2-068.
- **MK2-068** The quarter turn of MK2-067 is undone: UV0 of both wing crop belts (`L1_morphMesh`, `R1_morphMesh`)
  is the same as in 1.4.0.0, and `rrXL9_MK2.i3d.shapes` is byte-identical to the 1.4.0.0 file. [manual]

## Package
- **MK2-070** The zip ships only the MK2's vehicle XML, i3d, `.shapes` file and shop image from `rrXL9MK2/`; it leaves
  out the work files kept there: the reference copies `rrXL9.xml`, `rrXL9.i3d` and `rrXL9.i3d.shapes`, the
  intermediate `rrXL9_MK2_motion.xml`, the copies of the game's textures (`rrXL9_normal`, `rrXL9_vmask`,
  `rrXL9Additional_normal`, `rrXL9Additional_vmask`, `rrXL9Decals_diffuse`) and the regular header's shop image
  `store_rrXL9.dds` (GIANTS TestRunner reports them as unused files).
- ~~**MK2-100** In the game the MK2 can be bought, attached to the Tiger, folded and unfolded, and harvests each of the
  ten crops into the Tiger's tank with its wing crop flow feeding inward to the center; it works for AI helpers,
  after a save and reload, and in multiplayer. [manual]~~ Retired in 1.4.0.0, replaced by MK2-101.
- **MK2-101** In game the MK2 can be bought, attached, folded and unfolded, and harvests all eleven crops into the Tiger tank, including field peas (`PEAS`), with wing crop flow feeding inward. Harvesting and unloading work for AI helpers, after save/reload and in multiplayer. [manual]
