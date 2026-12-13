# Shop configurations (CFG)
The options the shop offers when buying the machines. The Tiger has a tank, an engine, a window tint, two logos and
three colors; the header and the trailer have the same main color theme and black color group as the Tiger, and the
trailer a rim color. All of them are the game's own configurations, so the savegame keeps the choice and every player
in multiplayer sees the same. How the colors reach the machines' parts is PAINT.

## Tiger: tank
- **CFG-010** The Tiger offers three tanks, in this order: "Normal" 43,000 l (the default, no extra cost), "Boosted"
  57,500 l (15,000) and "Extreme" 63,000 l (20,000).
- ~~**CFG-020** Every tank is fill unit 1, holds the same ten crops (see TIGER-600), shows its size in cubic meters in
  the shop, and comes with the same 1,320 l diesel tank and 95 l DEF tank, which the shop and the
  HUD don't list.~~ Retired in 1.4.0.0, replaced by CFG-021.
- **CFG-021** Every tank is fill unit 1, holds the same eleven crops (TIGER-601), shows cubic meters in the shop, and retains its existing capacity, price, mass behavior, 1,320 l diesel tank and 95 l DEF tank; fuel tanks stay hidden from shop and HUD.

## Tiger: engine
- **CFG-100** The Tiger offers two engines: "Tiger 6 XL", 796 hp, no extra cost (the default), and "Tiger
  ProEdition", 996 hp, 25,000.
- **CFG-110** Both engines have the same torque curve, rpm range (850 to 2,200), max. speed (43 km/h forward, 15 km/h
  backward), brakes and CVT transmission. The ProEdition engine's torque scale 4.2016 (3.359 for the Tiger 6 XL)
  gives 996 hp at the curve's power peak (normRpm 0.86, torque 0.88), and its damping rate scale 5.63 is the Tiger 6
  XL's 4.5 scaled by 996 / 796.
- **CFG-120** Each engine has its own fuel use at max. load and rpm: the Tiger 6 XL 384 l/h diesel and 27 l/h DEF,
  the ProEdition 480 l/h diesel and 33.8 l/h DEF (the Tiger 6 XL's use scaled by 996 / 796).

## Tiger: window tint and logos
- **CFG-200** The Tiger offers a configuration titled "Window Tint" with four options: "Clear" (the default, no extra
  cost), "Light (35%)", "Medium (60%)" and "Dark (80%)", 1,500 each, which name the textures
  `textures/windowTintLight_diffuse.dds`, `textures/windowTintMedium_diffuse.dds` and
  `textures/windowTintDark_diffuse.dds`; how they reach the glass is TINT.
- **CFG-210** The Tiger offers "Rear Logo" with "On" (the default) and "Off", both at no cost: On shows the tiger
  graphics on the rear engine housing (decal meshes `decals02` and `decals09`), Off hides them.
- **CFG-220** The Tiger offers "Side Logo" with "On" (the default) and "Off", both at no cost: On shows the tiger,
  stripes and 6s on the sides of the hopper (decal mesh `decals01Back`), Off hides it.

## Colors
- **CFG-300** The Tiger, the header and the trailer offer "Main Color Theme": the game's full default palette plus,
  first, "Stock" (`ROPA_YELLOW`, the default), then `ROPA_BLUE`, `ROPA_GRAY`, `ROPA_GRAY1`, `ROPA_DARKGRAY`,
  `ROPA_BLACK1` and `ROPA_BLACK2`, all at no cost and painted with the `calibratedPaint` material template.
- **CFG-310** The Tiger offers "Mechanical Parts" (its design color) with the full default palette plus `ROPA_BLACK1`
  (the default), `ROPA_YELLOW`, `ROPA_BLUE`, `ROPA_GRAY`, `ROPA_GRAY1`, `ROPA_DARKGRAY` and `ROPA_BLACK2`, all at no
  cost.
- **CFG-320** The header and the trailer offer "Color Group #1" (their design color) with the full default palette
  plus "Stock" (`ROPA_BLACK1`, the default), `ROPA_YELLOW`, `ROPA_BLUE`, `ROPA_GRAY`, `ROPA_GRAY1`, `ROPA_DARKGRAY`
  and `ROPA_BLACK2`, all at no cost.
- **CFG-330** The Tiger's rim color offers the full default palette plus `ROPA_YELLOW` (the default), `ROPA_BLUE`,
  `ROPA_GRAY`, `ROPA_GRAY1`, `ROPA_DARKGRAY`, `ROPA_BLACK1` and `ROPA_BLACK2`, at no cost; its wheel hubs stay
  `ROPA_GRAY1`.
- **CFG-340** The trailer's rim color offers the full default palette plus the game's rim finish (`RIM_DEFAULT`, the
  default) and the seven ROPA colors, at no cost; its hubs follow the rim color (hub material `ROPA_YELLOW` with
  `useRimColor`).
- **CFG-350** The header has no rim color and the header and the trailer offer no tank, engine, window tint or logo
  options.
