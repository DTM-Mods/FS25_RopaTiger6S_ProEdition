# Close the wings' OUTER end with the main header's real end (user 2026-11-21): each wing = 2 middle topper sections
# + a copy of the original OUTER section (its outer topper unit + end plates/guards), instead of 3 middle sections +
# a thin cap. Inner end (at the centre) left open, no filler. Applied to the final design, saved as a new version.
# blender -b mk2_gooseneck_arch_v3.blend -P wing_outer_end.py -- <header_mats.obj> <out.blend>
import bpy, bmesh, sys, math
from mathutils import Vector

src, outblend = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene
for t, sg in (('L', 1), ('R', -1)):                      # fold 0 = working position
    pv = bpy.data.objects['gmHinge' + t]; a = list(pv.rotation_axis_angle); a[0] = 0; pv.rotation_axis_angle = a
bpy.context.view_layer.update()

before = set(bpy.data.objects)
bpy.ops.wm.obj_import(filepath=src, global_scale=0.01)
new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); orig = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

XR, XL, PITCH, YS = 2.28, -2.22, 0.9, 0.85
def cut(bm, co, no):
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, clear_outer=True)
def weld_plane(bm, axis, value, tol=1e-3):
    vs = [v for v in bm.verts if abs(v.co[axis] - value) < tol]
    n = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=vs, dist=0.001); return n - len(bm.verts)
def mesh_slice(xmin, xmax, dx):
    bm = bmesh.new(); bm.from_mesh(orig.data)
    if xmin is not None: cut(bm, (xmin, 0, 0), (-1, 0, 0))
    if xmax is not None: cut(bm, (xmax, 0, 0), (1, 0, 0))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(dx, 0, 0)); return bm

for side, x0, sec, outer, tag in ((1, XR, (0.48, 1.38), (1.38, None), 'R'), (-1, XL, (-1.32, -0.42), (None, -1.32), 'L')):
    bm = bmesh.new(); me_t = bpy.data.meshes.new('tmp')
    parts = []
    for k in range(2):                                   # two middle sections next to the centre
        dx = (x0 + k * PITCH) - sec[0] if side > 0 else (x0 - k * PITCH) - sec[1]
        parts.append(mesh_slice(sec[0], sec[1], dx))
    parts.append(mesh_slice(outer[0], outer[1], side * 3 * PITCH))   # original outer section + its closed end (inner edge lands on the 2nd seam)
    for p in parts: p.to_mesh(me_t); bm.from_mesh(me_t); p.free()
    bpy.data.meshes.remove(me_t)
    welded = sum(weld_plane(bm, 0, x0 + side * k * PITCH) for k in (1, 2))   # seams at 0.9 and 1.8 m out
    xs = [v.co.x for v in bm.verts]
    bs = bm.copy(); cut(bm, (0, YS, 0), (0, 1, 0)); cut(bs, (0, YS, 0), (0, -1, 0))
    for nm, b in (('wing%s_body' % tag, bm), ('wing%s_strip' % tag, bs)):
        o = bpy.data.objects[nm]
        me = bpy.data.meshes.new(nm + '_v4'); b.to_mesh(me); b.free()
        for p in me.polygons: p.use_smooth = True
        for m in orig.data.materials: me.materials.append(m)
        me.transform(o.matrix_world.inverted())          # world (fold 0) -> the object's own space
        old = o.data; o.data = me; bpy.data.meshes.remove(old)
    print('RES wing %s: 2 middle sections + original outer end, x %.2f..%.2f, seam verts welded %d, inner end left open' % (tag, min(xs), max(xs), welded))
bpy.data.objects.remove(orig)
bpy.ops.wm.save_as_mainfile(filepath=outblend)
