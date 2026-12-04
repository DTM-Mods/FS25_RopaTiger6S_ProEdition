# Paint (PAINT)
The specialization `proPaint` in `scripts/ProPaint.lua`, used by all three machines. The models carry no usable
material slot names, so the game's color configurations can't find the paint; this script finds the painted parts by
the `colorScale` their material has in the i3d and gives them the color chosen in the shop. The `<proPaint>` block of
each vehicle XML says which colors go where.

## Specialization
- **PAINT-010** The specialization has no prerequisites, listens to `onLoadFinished`, and registers the XML keys
  `vehicle.proPaint.paint(?)` `#colorScale`, `#skipFirst` (bool), `#colorOnly` (bool), `#configName`, `#nodes`,
  `#excludeNodes` and `#detailMap`.

## Paint entries
- **PAINT-100** A paint entry names a `colorScale` of three numbers and the color configuration it paints with
  (`configName`, default `baseColor`), and uses that configuration's chosen material.
- **PAINT-110** An entry whose `colorScale` has fewer than three numbers, or that has neither a `colorScale` nor
  `nodes`, is skipped with the XML warning "Invalid colorScale '<value>' in '<key>'".
- **PAINT-115** An entry whose `nodes` names no shape (empty or only spaces) is skipped with the XML warning "Empty
  nodes in '<key>'" (before 1.3.1.1 it was taken and silently painted nothing).
- **PAINT-120** An entry with `skipFirst` is skipped while the first option of its configuration is chosen (or none is
  set), so "Stock" keeps the i3d's own shades.
- **PAINT-130** An entry whose configuration has no material is skipped; when no entry is left, nothing is painted.

## Finding and painting the parts
- **PAINT-200** The script walks every component's node tree; a node named `visualWheel` and everything below it is
  left alone, so the rims follow the rim color and not the main color.
- **PAINT-210** On every shape with a `colorScale` shader parameter, each material slot whose material has a
  `colorScale` is matched against the entries in order; the first entry that matches paints it. An entry matches when
  each of red, green and blue is within 0.001 of its `colorScale` (an entry without `colorScale` matches every
  color), the shape's name is in its `nodes` (when given), not in its `excludeNodes` (when given), and the material's
  detail diffuse map file name contains its `detailMap` (when given).
- **PAINT-220** All matching slots are collected first and painted afterwards, each with the entry's material through
  `applyToMaterial(node, slot, colorOnly)`; `colorOnly` (default false) keeps the rest of the i3d material.

## The machines' paint groups
- **PAINT-300** The Tiger's "Mechanical Parts" color (design color, color only, always applied, also for the default)
  paints the black belt paints (`colorScale` 0.0399 and 0.012) on the belt meshes `loadingBelt`, `unloadingBelt`,
  `feederBelt`, `bunkerBelt01`, `bunkerBelt02` and `bunkerBeltGround`, the machine gray (0.15) on the main body mesh
  `ropaTiger6Back_vis` and the ROPA dark gray (0.1027 0.1124 0.1353) on the extra-parts mesh
  `ropaTigerAdditional_vis`.
- **PAINT-310** The Tiger's and the header's "Main Color Theme" (base color, color only, not for "Stock") paints the
  two ROPA yellows (`colorScale` 1.11 0.616 0 and 0.9914 0.687 0) on every part; the trailer's paints the first of
  them.
- **PAINT-320** The header's "Color Group #1" (design color, color only, not for "Stock") paints the blacks 0.012 and
  0.0316 0.0356 0.0461; the trailer's the blacks 0.012 and 0.0399.
- **PAINT-330** Every `colorScale` a paint entry names is a material's `colorScale` in that machine's i3d, and every
  mesh an entry names is a shape in it; with the real i3d each entry paints at least one material slot, and the
  Tiger's "Mechanical Parts" paints only the meshes it names.
- **PAINT-340** In the shop and in the field each color option shows on the parts its name promises. [manual]
