# MK2 header (11 units, plain top-edge wing hinges) on the base-game Tiger 6S, "wrap-around" road fold.
# blender -b -P build_tiger_wrap.py -- <header_mats.obj> <tiger_mats.obj> <outdir>
# States: 1 working (wings out), 2 wings folded straight up, 3 header tipped back against the cab (wings wrap the cab).
# Coordinates: OBJ import maps GIANTS (x, y, z) -> Blender (x, -z, y). Tiger front = Blender -Y.
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix

hdr_src, tig_src, outdir = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def import_joined(path, name):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, global_scale=0.01)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = name
    for p in o.data.polygons: p.use_smooth = True
    return o

src_obj = import_joined(hdr_src, 'orig')
XR, XL, PITCH = 2.28, -2.22, 0.9
SEC_R, SEC_L = (0.48, 1.38), (-1.32, -0.42)

def piece(name, xmin, xmax, dx=0.0):
    me = src_obj.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
    for co, no, val in ((xmin, (-1, 0, 0), xmin), (xmax, (1, 0, 0), xmax)):
        if val is None: continue
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=(co, 0, 0), plane_no=no, clear_outer=True)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location.x = dx
    return o

def parent_keep(child, parent):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy(); child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw

centre = piece('centre', XL, XR)
HZ = max(v.co.z for v in centre.data.vertices if abs(v.co.x) > 1.9)
ZMIN = min(v.co.z for v in centre.data.vertices)

# header-local: tip pivot = liftingUnit (GIANTS 0 1.423 -0.139 -> Blender 0 0.139 1.423)
tip = bpy.data.objects.new('tipPivot', None); sc.collection.objects.link(tip); tip.location = (0, 0.139, 1.423)
hinges = {}; flaps = {}; FLAP_Y0 = {}; YS = 0.85   # rear bar strip (local y 0.85..1.8) folds forward under the wing
for side, x0, sec, cap in ((1, XR, SEC_R, (XR, None)), (-1, XL, SEC_L, (None, XL))):
    h = bpy.data.objects.new('hinge_%s' % ('R' if side > 0 else 'L'), None); sc.collection.objects.link(h)
    h.location = (x0, 0, HZ)
    flap = bpy.data.objects.new('flap_%s' % ('R' if side > 0 else 'L'), None); sc.collection.objects.link(flap)
    flap.location = (x0 + side * 1.4, YS, 0.16)
    def add(o):
        rear = bpy.data.objects.new(o.name + '_rear', o.data.copy()); sc.collection.objects.link(rear); rear.location = o.location
        for ob, keep_rear in ((o, False), (rear, True)):
            bm = bmesh.new(); bm.from_mesh(ob.data); g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, YS, 0), plane_no=(0, -1 if keep_rear else 1, 0), clear_outer=True)
            bm.to_mesh(ob.data); bm.free()
        parent_keep(o, h); parent_keep(rear, flap)
    for k in range(3):
        dx = (x0 + k * PITCH) - sec[0] if side > 0 else (x0 - k * PITCH) - sec[1]
        add(piece('wing%d_%d' % (side, k), sec[0], sec[1], dx))
    add(piece('cap%d' % side, cap[0], cap[1], side * 3 * PITCH))
    parent_keep(flap, h); flaps[side] = flap; FLAP_Y0[flap.name] = flap.location.y
    parent_keep(h, tip); hinges[side] = h
parent_keep(centre, tip)
bpy.data.objects.remove(src_obj)

# mount the header on the Tiger: header attacherJoint (GIANTS 0 0.863 -1.662) onto Tiger attacherJoint (0 1.328 6.396)
mount = bpy.data.objects.new('headerMount', None); sc.collection.objects.link(mount)
parent_keep(tip, mount)
mount.location = (0, -(6.396 - -1.662), 1.328 - 0.863)

tiger = import_joined(tig_src, 'tiger')

# tyres (loaded from shared wheel files in game, so not in the Tiger i3d): simple tyre + rim
tyre_m = bpy.data.materials.new('tyre'); tyre_m.use_nodes = True
tb = tyre_m.node_tree.nodes['Principled BSDF']; tb.inputs['Base Color'].default_value = (0.025, 0.025, 0.025, 1); tb.inputs['Roughness'].default_value = 0.85
rim_m = bpy.data.materials.new('rim'); rim_m.use_nodes = True
rim_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.08, 0.35, 1)
for gx, gy, gz, r, w in ((0.936, 1.050, 5.278, 1.04, 0.80), (0.857, 0.969, -0.514, 0.93, 1.05), (0.857, 0.969, -2.568, 0.93, 1.05)):
    for s in (1, -1):
        cx = s * (gx + w * 0.35)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=w, location=(cx, -gz, gy), rotation=(0, math.radians(90), 0))
        t = bpy.context.object; t.data.materials.append(tyre_m)
        bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and abs(e.calc_face_angle()) > 1.2], offset=0.12, segments=3, affect='EDGES'); bm.to_mesh(t.data); bm.free()
        for p in t.data.polygons: p.use_smooth = True
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r * 0.55, depth=w + 0.02, location=(cx, -gz, gy), rotation=(0, math.radians(90), 0))
        bpy.context.object.data.materials.append(rim_m)

# ground, light, world, render
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, -4, 0))
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.3, 0.31, 0.28, 1)
bpy.context.object.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-35)))
bpy.context.object.data.energy = 4.5; bpy.context.object.data.angle = math.radians(3)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
sc.world = w
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and m.name not in ('ground', 'tyre', 'rim'):
        b = m.node_tree.nodes['Principled BSDF']; n = m.name.lower()
        b.inputs['Roughness'].default_value = 0.4
        if 'yellow' in n: b.inputs['Base Color'].default_value = (0.85, 0.42, 0.0, 1)
        if any(k in n for k in ('silver', 'chrome')): b.inputs['Metallic'].default_value = 0.9
        if 'glass' in n:
            b.inputs['Roughness'].default_value = 0.05; b.inputs['Base Color'].default_value = (0.05, 0.06, 0.07, 1)
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
try: sc.eevee.use_raytracing = True
except Exception: pass

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 35
def shoot(pos, target, name):
    cam.location = pos
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)

views = {'frontleft': ((-15, -24, 9), (0, -5, 2)), 'front': ((0, -27, 6.5), (0, -6, 2.2)), 'top': ((-9, -14, 20), (0, -4, 0))}
states = (('4lifted', 90, 0),)
# header raised like pressing V: Tiger distanceToGround 0.91 -> 1.48 (+0.57 m), nose up ~10 deg (20 vehicle - 10 tool offset)
mount.location.z += 0.57; mount.rotation_euler.x = math.radians(-10)
views = {'front': ((0, -24, 4.0), (0, -6.5, 2.6)), 'frontleft34': ((-11, -21, 6.5), (0, -6.5, 2.4)), 'side': ((-18, -6.5, 2.8), (0, -6.5, 2.8)), 'top': ((0, -7.5, 24), (0, -7.49, 0))}
for st, wing, tilt in states:
    hinges[1].rotation_euler.y = math.radians(-wing); hinges[-1].rotation_euler.y = math.radians(wing)
    D = (HZ - ZMIN) if wing else 0.0   # up-and-in linkage: wing stands on top of the centre's ends
    hinges[1].location.x = XR - D; hinges[-1].location.x = XL + D
    FWD = 0.0
    for ff in flaps.values():   # v9: bar strip ends up across the FRONT face of its wing (local y 0.85..1.8 -> -2.80..-1.85)
        if not hasattr(ff, '_y0'): pass
        ff.location.y = FLAP_Y0[ff.name] + (-3.65 if wing else 0.0)
    for hh in hinges.values(): hh.rotation_mode = 'YXZ'; hh.rotation_euler.x = math.radians(10 if wing else 0)   # hinge axis tilted: wings plumb when header lifted 10 deg nose-up
    hinges[1].location.y = -FWD; hinges[-1].location.y = -FWD
    tip.rotation_euler.x = math.radians(-tilt)
    bpy.context.view_layer.update()
    for vn, (pos, tgt) in views.items():
        shoot(pos, tgt, 'tiger_%s_%s_v9.png' % (st, vn))
    # report extents for this state
    xs = []; zs = []
    for o in sc.objects:
        if o.type == 'MESH' and o.name not in ('Plane',) and (o.parent or o.name == 'centre') and o.name != 'tiger':
            for v in o.data.vertices[:]:
                p = o.matrix_world @ v.co; xs.append(p.x); zs.append(p.z)
    wx = [ (o.matrix_world @ v.co).x for o in sc.objects if o.type=='MESH' and o.name.startswith(('wing','cap')) for v in o.data.vertices[:] ]
    print('WINGS inner edge %.2f m from middle' % min(abs(x) for x in wx))
    print('STATE %s header width %.2f m (x %.2f..%.2f), top %.2f m' % (st, max(xs) - min(xs), min(xs), max(xs), max(zs)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'tiger_upin_flapfront_v9.blend'))
