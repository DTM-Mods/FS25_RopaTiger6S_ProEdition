# MK2 folding-wing mockup from the base-game rrXL9 (GE OBJ export, split by material).
# blender -b -P build_render.py -- <mats.obj> <outdir>
# Centre = the original 5 topper units (ends cut off). Each wing = 3 copies of one 0.9 m topper section + the
# original end cap, on a hinge at the top outer edge of the centre. Renders unfolded (0 deg) and folded (90 deg up).
import bpy, bmesh, sys, math, os
from mathutils import Vector

src, outdir = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=src, global_scale=0.01)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.join()
src_obj = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
src_obj.name = 'orig'
for p in src_obj.data.polygons: p.use_smooth = True

XR, XL, PITCH = 2.28, -2.22, 0.9       # outer edges of the 5-unit centre, topper spacing (m)
SEC_R, SEC_L = (0.48, 1.38), (-1.32, -0.42)   # one clean topper section on each side (unit 4 / unit 2)

def piece(name, xmin, xmax, dx=0.0):
    me = src_obj.data.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    if xmin is not None:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(xmin, 0, 0), plane_no=(-1, 0, 0), clear_outer=True)
    if xmax is not None:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(xmax, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location.x = dx
    return o

centre = piece('centre', XL, XR)
# hinge height = top of the centre near its outer ends
zs = [v.co.z for v in centre.data.vertices if abs(v.co.x) > 1.9]
HZ = max(zs)
print('hinge z', HZ, 'ground', min(v.co.z for v in centre.data.vertices))

hinges = {}
for side, x0, sec, cap in ((1, XR, SEC_R, (XR, None)), (-1, XL, SEC_L, (None, XL))):
    h = bpy.data.objects.new('hinge_%s' % ('R' if side > 0 else 'L'), None)
    bpy.context.scene.collection.objects.link(h); h.location = (x0, 0, HZ)
    parts = []
    for k in range(3):
        if side > 0: dx = (x0 + k * PITCH) - sec[0]
        else:        dx = (x0 - k * PITCH) - sec[1]
        parts.append(piece('wing%d_%d' % (side, k), sec[0], sec[1], dx))
    parts.append(piece('cap%d' % side, cap[0], cap[1], side * 3 * PITCH))
    for p in parts:
        p.parent = h; p.location -= h.location
    hinges[side] = h
bpy.data.objects.remove(src_obj)

# ground, light, world
zmin = min(v.co.z for v in centre.data.vertices)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, zmin - 0.02))
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.3, 1)
bpy.context.object.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-35)))
bpy.context.object.data.energy = 4.5; bpy.context.object.data.angle = math.radians(3)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
bpy.context.scene.world = w
for m in bpy.data.materials:   # slight sheen on the paint
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and m.name != 'ground':
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Roughness'].default_value = 0.4
        if 'yellow' in m.name.lower(): b.inputs['Base Color'].default_value = (0.85, 0.42, 0.0, 1)
        b.inputs['Specular IOR Level'].default_value = 0.6
        if any(k in m.name.lower() for k in ('silver', 'chrome')): b.inputs['Metallic'].default_value = 0.45

sc = bpy.context.scene
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
try: sc.eevee.use_raytracing = True
except Exception: pass
try: sc.eevee.use_shadows = True
except Exception: pass

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 40
target = Vector((0, 0, 1.6))
def shoot(pos, name):
    cam.location = pos
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)

views = {'front': Vector((-6.5, -13.5, 6.0)), 'back': Vector((7.5, 12.5, 6.5))}
for state, ang in (('down', 0), ('folded', 90)):
    hinges[1].rotation_euler.y = math.radians(-ang)
    hinges[-1].rotation_euler.y = math.radians(ang)
    D = HZ - zmin if ang else 0.0   # linkage: folded wing stands on top of the centre's end, not outboard
    hinges[1].location.x = XR - D; hinges[-1].location.x = XL + D
    bpy.context.view_layer.update()
    for vn, pos in views.items():
        shoot(pos, 'mk2_%s_%s_v3.png' % (state, vn))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_wings_v3.blend'))
