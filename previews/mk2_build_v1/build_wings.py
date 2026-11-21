# MK2 wings as proper parts (step 1 of the build): from the base-game rrXL9 mesh (GE OBJ export, split by material).
# blender -b -P build_wings.py -- <header_mats.obj> <outdir>
# Result (working pose, header-local Blender coords): centre (5 units, ends closed), and per side a wing BODY (3 topper
# sections + end cap, welded, inner end closed) and a wing STRIP (rear bar strip, local y > 0.85, cut face closed).
import bpy, bmesh, sys, math, os
from mathutils import Vector

src, outdir = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.obj_import(filepath=src, global_scale=0.01)
objs = [o for o in sc.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.join(); src_obj = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); src_obj.name = 'orig'

XR, XL, PITCH, YS = 2.28, -2.22, 0.9, 0.85
SEC_R, SEC_L = (0.48, 1.38), (-1.32, -0.42)
cap_mat = None

def cut(bm, co, no):
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, clear_outer=True)

def weld_plane(bm, axis, value, tol=1e-3):
    vs = [v for v in bm.verts if abs(v.co[axis] - value) < tol]
    n = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=vs, dist=0.001); return n - len(bm.verts)

def close_plane(bm, axis, value, tol=1e-3):
    """Fill the open holes a cut left on the plane coord[axis] == value."""
    weld_plane(bm, axis, value, tol)
    edges = [e for e in bm.edges if e.is_boundary and all(abs(v.co[axis] - value) < tol for v in e.verts)]
    if not edges: return 0
    res = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    faces = res['faces']
    if faces:
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        for f in faces: f.smooth = False
    return len(faces)

def mesh_slice(xmin, xmax, dx=0.0):
    bm = bmesh.new(); bm.from_mesh(src_obj.data)
    if xmin is not None: cut(bm, (xmin, 0, 0), (-1, 0, 0))
    if xmax is not None: cut(bm, (xmax, 0, 0), (1, 0, 0))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(dx, 0, 0))
    return bm

def to_obj(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for m in src_obj.data.materials: o.data.materials.append(m)
    return o

report = []
# centre: 5 units, both ends closed
bm = mesh_slice(XL, XR)
n = close_plane(bm, 0, XL) + close_plane(bm, 0, XR)
report.append('centre: %d fill faces on its two ends' % n)
centre = to_obj(bm, 'centre')

for side, x0, sec, cap in ((1, XR, SEC_R, (XR, None)), (-1, XL, SEC_L, (None, XL))):
    tag = 'R' if side > 0 else 'L'
    bm = bmesh.new()
    parts = []
    for k in range(3):
        dx = (x0 + k * PITCH) - sec[0] if side > 0 else (x0 - k * PITCH) - sec[1]
        parts.append(mesh_slice(sec[0], sec[1], dx))
    parts.append(mesh_slice(cap[0], cap[1], side * 3 * PITCH))
    me = bpy.data.meshes.new('tmp')
    for p in parts:
        p.to_mesh(me); bm.from_mesh(me); p.free()
    bpy.data.meshes.remove(me)
    welded = 0   # weld ONLY the seam planes between sections (the game mesh has duplicate verts everywhere else)
    for k in range(1, 4): welded += weld_plane(bm, 0, x0 + side * k * PITCH)
    nin = close_plane(bm, 0, x0)                                 # inner end plate (meets the centre / hinge side)
    # split body / strip at local y = YS, close both cut faces
    bs = bm.copy()
    cut(bm, (0, YS, 0), (0, 1, 0)); nb = close_plane(bm, 1, YS)
    cut(bs, (0, YS, 0), (0, -1, 0)); ns = close_plane(bs, 1, YS)
    to_obj(bm, 'wing%s_body' % tag); to_obj(bs, 'wing%s_strip' % tag)
    report.append('wing %s: welded %d seam verts, inner end %d fill faces, body cut %d, strip cut %d' % (tag, welded, nin, nb, ns))
bpy.data.objects.remove(src_obj)

# materials, light, render
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        b = m.node_tree.nodes['Principled BSDF']; nme = m.name.lower()
        b.inputs['Roughness'].default_value = 0.4
        if 'yellow' in nme: b.inputs['Base Color'].default_value = (0.85, 0.42, 0.0, 1)
        if any(k in nme for k in ('silver', 'chrome')): b.inputs['Metallic'].default_value = 0.9
strip_m = bpy.data.materials.new('strip_highlight'); strip_m.use_nodes = True
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.3, 0.31, 0.28, 1)
bpy.context.object.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-35)))
bpy.context.object.data.energy = 4.5; bpy.context.object.data.angle = math.radians(3)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
sc.world = w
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
def shoot(pos, tgt, name, lens=35):
    cam.data.lens = lens; cam.location = pos
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)

shoot((-7, -11, 6), (0, 0, 0.7), 'wings_frontleft_v2.png')
shoot((7, 9, 6), (0, 0, 0.7), 'wings_backright_v2.png')
shoot((-2.2, -3.4, 2.2), (-2.6, 0, 0.6), 'wings_join_closeup_v2.png', 30)    # left wing meets centre
# exploded view: pull the parts apart so each piece and its closed faces show
for o in sc.objects:
    if o.name.startswith('wingR'): o.location.x += 0.8
    if o.name.startswith('wingL'): o.location.x -= 0.8
    if o.name.endswith('_strip'): o.location.y += 0.8
shoot((-8, -12, 7), (0, 0.4, 0.7), 'wings_exploded_v2.png')
for o in sc.objects:
    if o.name.startswith('wingR'): o.location.x -= 0.8
    if o.name.startswith('wingL'): o.location.x += 0.8
    if o.name.endswith('_strip'): o.location.y -= 0.8
for r in report: print('REPORT', r)
for o in sc.objects:
    if o.type == 'MESH' and o.name != 'Plane':
        xs = [v.co.x + o.location.x for v in o.data.vertices]
        print('REPORT %s: %d verts, x %.2f..%.2f' % (o.name, len(o.data.vertices), min(xs), max(xs)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_wings_build_v2.blend'))
