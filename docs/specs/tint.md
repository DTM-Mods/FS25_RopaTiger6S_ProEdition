# Window tint (TINT)
The specialization `windowTint` in `scripts/WindowTint.lua`, used by the Tiger. The cab glass is alpha blended and how
much it lets through comes from the alpha channel of its diffuse texture, so a tint swaps that texture. The shop
option is CFG-200.

## Specialization
- **TINT-010** The specialization has no prerequisites, listens to `onLoadFinished`, and registers
  `vehicle.windowTint#diffuseMap` (default `window_diffuse`), `#detailDiffuseMap` (default `clear_diffuse`), `#node`
  (a node) and `vehicle.designConfigurations.designConfiguration(?).windowTint#filename`.

## Tinting
- **TINT-100** Without a design configuration, or when the chosen design option has no `windowTint` filename (Clear),
  nothing changes.
- **TINT-110** The chosen option's texture file name is taken relative to the mod's folder.
- **TINT-120** Glass is searched below `vehicle.windowTint#node` when it is set, otherwise below every component.
- **TINT-130** A material is glass when its diffuse map file name contains the `diffuseMap` text and its detail
  diffuse map file name contains the `detailDiffuseMap` text, both compared in lower case; a material without either
  map is not glass. Each material is tested once.
- **TINT-140** Each glass material is copied once with the tint texture as diffuse map
  (`setMaterialDiffuseMapFromFile(material, file, true, true, false)`), and every slot that used it gets the copy;
  the copy itself is never tinted again.
- **TINT-150** When no glass is found, the script logs the XML warning "Window tint: no glass with diffuse map '<text>'
  and detail diffuse map '<text>' found".

## The Tiger's glass
- **TINT-200** The Tiger tints glass with the diffuse map `window_diffuse` and the detail diffuse map
  `clear_diffuse` below its front (cab) component `tiger6_front_component1`: with the real i3d the cab windows
  `windows_interior`, `windowFront_interior`, `rightWindow`, `leftWindow` and `frontWindow` are tinted with one shared
  copy, while the window frame (`backWindows`, painted plastic detail map) and everything on the back component, like
  the oil sight glass `oilWindow`, stay as they are.
- **TINT-210** The three tint textures are 32x32 DXT5, one dark green-gray color (16, 20, 16) whose alpha matches the
  option's name: Light 35% (89 of 255), Medium 60% (153) and Dark 80% (204).
- **TINT-220** In the game the cab glass looks lighter or darker as chosen, from inside and outside. [manual]
