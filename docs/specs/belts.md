# Belt materials (BELT)
The specialization `proBeltMaterials` in `scripts/ProBeltMaterials.lua`, used by the Tiger and the header. The game's
crop belt effects take their look from a material per crop, and the base game has those only for sugar beet,
beetroot, potatoes and onions; for any other crop the belts would stay empty. This script makes the missing materials
from the mod's belt textures.

## Specialization
- **BELT-010** The specialization has no prerequisites, listens to `onLoad`, and registers the XML keys
  `vehicle.proBeltMaterials.fillType(?)` `#name`, `#dirt`, `#clean`, `#normal` and `#specular`.

## Making the materials
- **BELT-100** For each `<fillType>` entry of a vehicle that loads, the crop gets a `BELT_CROPDIRT` material with the
  `dirt` texture and a `BELT_CROPCLEAN` material with the `clean` texture, both with the entry's `normal` and
  `specular` maps; the file names are taken relative to the mod's folder.
- **BELT-110** An entry whose fill type the game doesn't know is skipped with the XML warning "Unknown fill type
  '<name>' in '<key>'".
- **BELT-120** A crop that already has a material of that type (material index 1), from the game, another mod or an
  earlier vehicle, keeps it and nothing is made; an entry without a texture for that type makes nothing.
- **BELT-130** A new material is a copy of the game's own belt material of the same type, taken from the first of
  sugar beet, potatoes, beetroot and onions that has one, with the entry's textures put in: the diffuse map
  (`setMaterialDiffuseMapFromFile(..., true, true, false)`), then the normal map and the specular (gloss) map when
  given (`..., true, false, false`). Without such a game material, the script logs "ProBeltMaterials: no base game
  '<type>' material found to clone" and makes nothing.
- **BELT-140** Every new material is put on a hidden shape, so the engine never frees it while unused: a copy of the
  first shape without children found below the vehicle's root node (or of the first shape, its children removed),
  under one invisible node `proBeltMaterialHolder` in the scene root, made once and made again if it was deleted.
  When the vehicle has no shape, the script logs a warning and the crop gets no material.
- **BELT-145** The shape that will hold a new material is looked for before the material is copied: when the vehicle
  has none, no texture is loaded and no copy is made at all (before 1.3.1.1 the copy was made and left unheld).
- **BELT-150** The new material is registered with the game's material manager for the crop, the type and material
  index 1, so the belts pick it up like a game material, and the script logs which crop, type and texture it
  registered.
- **BELT-160** When a new savegame is loaded (the game's material table is a new one), the script forgets its
  materials and the fixes it logged and deletes its holder node (only a node that still exists and is named
  `proBeltMaterialHolder`).

## Safety net
- **BELT-200** When a belt effect (`MorphPositionEffect.setEffectTypeInfo`) gets a crop this script has a material
  for, of the effect's material type (compared in upper case), and the effect's node exists, the script puts that
  material on the node if it doesn't carry it yet and reports success; the fix is logged once per crop and type.
  Any other effect keeps the game's result unchanged.
- **BELT-210** If the game has no `MorphPositionEffect.setEffectTypeInfo`, the script logs "ProBeltMaterials:
  MorphPositionEffect.setEffectTypeInfo not found, belt safety net not installed" and installs nothing.

## The machines' belt crops
- ~~**BELT-300** The Tiger and the header both list the six crops the game has no belt material for: carrots
  (`CARROT`), parsnips (`PARSNIP`), green beans (`GREENBEAN`), peas (`PEA`), spinach (`SPINACH`) and sugar cane
  (`SUGARCANE`), each with its four textures under `effects/belt/<crop>/`; with the four crops the game has, these are
  exactly the ten crops the Tiger's tank holds.~~ Retired in 1.4.0.0, replaced by BELT-301.
- **BELT-301** The Tiger and both headers list `CARROT`, `PARSNIP`, `GREENBEAN`, `PEA`, `SPINACH`, `SUGARCANE`, and `PEAS` for their belt materials. The existing six crops retain their four textures under `effects/belt/<crop>/`; `PEAS` reuses all four existing `PEA` textures under `effects/belt/pea/`. With the four game belt crops these cover exactly the eleven accepted crops, without new textures or changes to the material script.
- **BELT-310** The 24 belt textures are 512x512 with 8 mipmap levels: the dirt and clean diffuse maps DXT5, the normal
  and specular maps DXT1.
- ~~**BELT-320** Harvesting each of the six crops shows that crop on the header's and the Tiger's belts, also after
  loading another savegame. [manual]~~ Retired in 1.4.0.0, replaced by BELT-321.
- **BELT-321** Harvesting each of the seven configured belt crops shows the crop on both headers and the Tiger, including field peas with the existing pea textures, also after loading another savegame. [manual]
