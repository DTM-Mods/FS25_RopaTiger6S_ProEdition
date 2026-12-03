# Shop entries (STORE)
What the shop lists for the three machines. The values live in the `<storeData>` of `tiger6S.xml`,
`rrXL9/rrXL9.xml` and `rrXLTrailer/rrXLTrailer.xml`. All three keep the base-game brand and categories, so the shop
lists them next to the originals.

## Tiger 6S ProEdition
- **STORE-010** The shop lists the Tiger as "Tiger 6S ProEdition", brand ROPA, in the category Beet Harvesters
  (`beetHarvesters`), with the game's combine function texts (`$l10n_function_combine`,
  `$l10n_function_combineNeedsCutter`) and the game's harvester type name (`$l10n_typeDesc_harvester`).
- **STORE-020** The Tiger costs 699,000 (with the Normal tank, the Tiger 6 XL engine and clear glass), has the lifetime
  600 and shows power 796 hp and max. speed 40 km/h; the shop suggests the header and the header trailer as
  combinations.

## RR-XL 9x45 ProEdition
- **STORE-030** The shop lists the header as "RR-XL 9x45 ProEdition", brand ROPA, in the category Beet Harvester
  Headers (`beetHarvesterCutters`), with the game's cutter function text (`$l10n_function_cutter`) and type name
  (`$l10n_typeDesc_cutter`).
- **STORE-040** The header costs 79,000 (every option costs 0), has the lifetime 600 and shows the working width
  5.5 m; the shop suggests the Tiger and the header trailer as combinations.

## RR-XL 9x45 header trailer ProEdition
- **STORE-050** The shop lists the trailer as "RR-XL 9x45 %s ProEdition" filled with the game's "header trailer"
  text (`$l10n_storeItem_headerTrailer`), brand ROPA, in the category Beet Harvester Headers
  (`beetHarvesterCutters`), with the game's cutter trailer function text and type name
  (`$l10n_function_cutterTrailer`, `$l10n_typeDesc_cutterTrailer`).
- **STORE-060** The trailer costs 9,000 (every option costs 0), has the lifetime 600, and the shop suggests the
  header as a combination.

## Images and placement
- **STORE-070** The shop images are `store_tiger6S`, `rrXL9/store_rrXL9` and `rrXLTrailer/store_rrXLTrailer`: the
  XML names the `.png`, the mod ships the `.dds` the game loads in its place, 512x512, DXT5, without mipmaps.
- **STORE-080** The shop shows each machine at rotation 0 with these offsets: the Tiger translation `0 -0.05 0`,
  rotation `-0.113 0 0` and the bunker folded (shop folding state 1); the header `0 -0.207 0` and `1.043 0 0`; the
  trailer `0 -0.018 0` and `0.006 0 0`, loaded after a delay of 0.4 s.
- **STORE-090** The shop images show the machines as they look in the shop, on a clear background. [manual]
