# RR-XL 9x45 ProEdition header (HDR)
The header's data in `rrXL9/rrXL9.xml` and `rrXL9/rrXL9.i3d`: the base-game RR-XL 9x45 beet harvester header, which
here harvests every root crop and vegetable of the base game and sugar cane, tops the crops that can be topped, and
shows the game's cane cutting effects.

## Body and hitch
- **HDR-010** The header is a cutter (map hotspot and schema overlay `CUTTER`) of the type `ropaHeaderPro`, built from
  `rrXL9/rrXL9.i3d`: one component of 2,500 kg, 4.75 m wide, 4.95 m long and 1.7 m high (length offset 0.47 m),
  working at up to 15 km/h.
- **HDR-020** It attaches to a `cutter` attacher joint (lowered 1.14 m, raised 1.5 m above the ground, not following
  the crop's cut height), with the support animation `moveSupport` and the lowering animation `lowerAnimation`.
- **HDR-030** It connects two hydraulic inputs and one output (1.5 m each) and draws power through a power consumer
  with 540 rpm and a needed max. power of 150.
- **HDR-040** It has two front lights, six working lights (light type 2) and front turn lights.

## Harvesting
- ~~**HDR-100** The header harvests sugar beet, beetroot, potatoes, carrots, parsnips, green beans, peas, spinach,
  onions and sugar cane (cutter fruit types `sugarBeet beetroot potato carrot parsnip greenBean pea spinach onion
  sugarCane`).~~ Retired in 1.4.0.0, replaced by HDR-101.
- **HDR-101** The header harvests the existing ten crops plus field peas (`peas`, map fill type `PEAS`): cutter fruit types `sugarBeet beetroot potato carrot parsnip greenBean pea spinach onion sugarCane peas`. Field peas are cut directly, without adding them to the fruit preparer.
- **HDR-110** It tops sugar beet, beetroot, potatoes and sugar cane before cutting them (fruit preparer fruit types).
- **HDR-120** It has three work areas over the same ground: the fruit preparer (`processFruitPreparerArea`, also
  driving backwards) and the cutter (`processCutterArea`), which work only unfolded (folding 0 to 0.1) and with ground
  contact (ground reference node, threshold 0.4), and the haulm drop (`processHaulmDropArea`), which needs neither
  ground contact, nor turning on, nor owned farmland.
- **HDR-130** For sugar cane it shows the game's cane effects, two of each across its width: cane cutter effects
  (`SUGARCANE_CUTTER`, `$data/effects/sugarcane/arrays/cutterArray1x14.dds`, 1 row of 14) on
  `sugarcaneCutterEffectLeft` and `sugarcaneCutterEffectRight`, and topping effects (`SUGARCANE_PREPARE_FRUIT`,
  `$data/effects/sugarcane/arrays/prepareFruitArray12x32.dds`, 12 rows of 32) on `sugarcanePrepareEffectLeft` and
  `sugarcanePrepareEffectRight`.
- **HDR-140** While cutting it shows the crop on its belt (belt material `belt_cropDirt`, BELT) with chaff
  (`PREPARE_FRUIT`) and soil (`SOIL_HARVESTING`) particles, and plays the game's `cropCutting` sound.
- **HDR-150** It is turned on by the Tiger it hangs on, turns off when harvesting isn't allowed, and plays the game's
  Ropa header start, work and stop sounds at volume scale 1.3.
- ~~**HDR-160** Harvesting each of the ten crops with the header on the Tiger fills the Tiger's tank with that crop,
  and sugar cane shows the cane effects. [manual]~~ Retired in 1.4.0.0, replaced by HDR-161.
- **HDR-161** Harvesting each of the eleven crops with the header on the Tiger fills its tank with that crop; field peas unload as `PEAS` and show on the belts. Sugar cane shows its existing effects. [manual]

## Folding
- **HDR-200** One folding configuration with the animation `folding`: the row detector arms swing up and the lifting
  unit turns 90 degrees; the header can be turned on only unfolded (folding 0 to 0.1).
- **HDR-210** Its depth wheel (`grabbingWheel`, radius 0.421 m) rolls with the ground while the header is unfolded
  (folding 0 to 0.1), and its five lifting units (`cutter12RefRot`, `cutter34RefRot`, `cutter56RefRot`,
  `cutter78RefRot` and `cutter09RefRot`) shake by up to 2 degrees, faster with speed.

## AI helper
- **HDR-300** An AI helper can work with it: left, right and back area and size markers, a collision trigger 6.1 m
  wide and 1.8 m high, no overlap, and an agent attachment 4.7 m wide, 3.4 m high and 3.2 m long.

## Wear and dirt
- **HDR-400** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x6, field x2); a
  wash takes duration 1.

## Data integrity
- **HDR-900** Every node name the header XML uses has an i3d mapping.
- **HDR-910** Every i3d mapping points to the node of the same name in `rrXL9/rrXL9.i3d`.
