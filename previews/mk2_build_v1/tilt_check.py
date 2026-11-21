# Does the wing hinge still need the 10 deg tilt? Hinged header (mk2_hinges_v2.blend) on the Tiger, lifted (V),
# bar strips in their front position (v9), fold swept 0..90 deg with hinge tilt 10 and 0. Nearest-vertex clearance.
# blender -b mk2_hinges_v2.blend -P tilt_check.py -- <tiger_mats.obj> <outdir>
import bpy, sys, math, os
from mathutils import Vector
from mathutils.kdtree import KDTree

tig_src, outdir = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene
for o in [o for o in sc.objects if o.name.startswith(('ramBarrel', 'ramRod'))]: bpy.data.objects.remove(o)

def parent_keep(child, parent):
    bpy.context.view_layer.update(); mw = child.matrix_world.copy()
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw

# strips to the front of their wing (unfolded frame), as in v9
for tag in ('R', 'L'):
    s = bpy.data.objects['wing%s_strip' % tag]; s.location.y -= 3.65

mount = bpy.data.objects.new('headerMount', None); sc.collection.objects.link(mount)
for o in list(sc.objects):
    if o.parent is None and o not in (mount,) and o.type in ('MESH', 'EMPTY') and o.name not in ('ground',) and not o.name.startswith('ramLug'):
        parent_keep(o, mount)
mount.location = (0, -(6.396 + 1.662), (1.328 - 0.863) + 0.57)    # on the Tiger's front hitch, lifted 0.57 m
mount.rotation_euler.x = math.radians(-10)                          # nose up 10 deg when lifted

before = set(bpy.data.objects)
bpy.ops.wm.obj_import(filepath=tig_src, global_scale=0.01)
new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); tiger = bpy.context.view_layer.objects.active
tiger.name = 'tiger'
bpy.context.view_layer.update()
tv = [tiger.matrix_world @ v.co for v in tiger.data.vertices]
kd = KDTree(len(tv))
for i, p in enumerate(tv): kd.insert(p, i)
kd.balance()

piv = {t: bpy.data.objects['wingHinge' + t] for t in ('R', 'L')}
side = {'R': 1, 'L': -1}
moving = [o for o in sc.objects if o.type == 'MESH' and o.parent and o.parent.name.startswith('wingHinge')]
samples = {o.name: (list(o.data.vertices)[::3] if len(o.data.vertices) > 3000 else list(o.data.vertices)) for o in moving}

def set_fold(deg, tilt):
    ax = Vector((0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))))
    for t, p in piv.items(): p.rotation_axis_angle = (-side[t] * math.radians(deg), *ax)
    bpy.context.view_layer.update()

results = {}
for tilt in (10, 0):
    for deg in range(0, 91, 10):
        set_fold(deg, tilt)
        best = (9e9, None, None); n5 = 0
        for o in moving:
            mw = o.matrix_world
            for v in samples[o.name]:
                p = mw @ v.co; co, i, d = kd.find(p)
                if d < 0.05: n5 += 1
                if d < best[0]: best = (d, o.name, p)
        results[(tilt, deg)] = best
        print('RES tilt %2d fold %2d: closest to Tiger %.3f m (%s at z %.2f), points within 5 cm: %d' % (tilt, deg, best[0], best[1], best[2].z, n5))
    zs = [(o.matrix_world @ v.co).z for o in moving for v in samples[o.name]]
    print('RES tilt %2d folded: top of wings %.2f m' % (tilt, max(zs)))
    # pictures of the folded pose
    cam = sc.camera; cam.data.type = 'PERSP'; cam.data.lens = 35
    for name, pos, tgt in (('side', (-17, -7.0, 3.2), (0, -7.0, 3.2)), ('frontleft34', (-11, -21, 6.5), (0, -6.5, 2.8))):
        cam.location = pos; cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(outdir, 'tiltcheck_%s_tilt%02d_v1.png' % (name, tilt)); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_tiltcheck_v1.blend'))
