# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**CFG-012**~~ Retired in 1.3.0.0, replaced by CFG-031.`); its number is never used again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, types, description), the docs' figures, the ModHub upload sheet and what the zip ships | `MOD-` |
| [store.md](store.md) | The shop entries of the three ProEdition machines (the MK2's: MK2): names, brand, categories, prices, specs, images | `STORE-` |
| [configs.md](configs.md) | The shop configurations: tanks, engines, window tint, logos and the colors of all three machines | `CFG-` |
| [tiger.md](tiger.md) | The Tiger 6S ProEdition's vehicle data: body, wheels, steering, hitches, lights, cab, tank, pipe, AI, wear | `TIGER-` |
| [header.md](header.md) | The RR-XL 9x45 ProEdition header: crops, topping, work areas, sugar cane effects, folding, AI, wear | `HDR-` |
| [trailer.md](trailer.md) | The RR-XL 9x45 header trailer ProEdition: body, wheels, hitch, lights, carrying the header | `TRL-` |
| [paint.md](paint.md) | The script `scripts/ProPaint.lua` and the paint groups of the three machines | `PAINT-` |
| [tint.md](tint.md) | The script `scripts/WindowTint.lua` and the tinted glass textures | `TINT-` |
| [belts.md](belts.md) | The script `scripts/ProBeltMaterials.lua`: crop textures on the belts for crops the game has none for | `BELT-` |
| [pipe.md](pipe.md) | The script `scripts/PipeBeltStop.lua`: the unloading belts stop for every player | `PIPE-` |
| [mk2.md](mk2.md) | The RRXL9 MK2 folding header: shop entry, vehicle data, what the zip ships of it | `MK2-` |
| [save.md](save.md) | The extra source file `scripts/RopaLegacySaveCompatibility.lua`: savegame machines under a renamed zip | `SAVE-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
