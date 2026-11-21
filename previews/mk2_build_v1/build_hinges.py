# Step 2b: wing hinges, arms and lift rams on the built wings (mk2_wings_build_v2.blend), working pose + fold check.
# blender -b mk2_wings_build_v2.blend -P build_hinges.py -- <outdir>
# Hinge axis per wing: through P (0.5 m up / 0.5 m in from the up-and-in pin), direction fore-aft tilted 10 deg.
# Two hinges per wing on that axis: front lane y -1.75, rear lane y +1.15 (free lanes in the centre's end hardware).
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

outdir = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
HZ, D, TILT = 1.676, 1.668, math.radians(10)
AX = Vector((0, math.cos(TILT), math.sin(TILT)))
LANES = (-1.75, 1.15)

def mat(name, rgb, metal=0.0, rough=0.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    return m
M_Y = mat('mk2_yellow', (0.85, 0.42, 0.0)); M_D = mat('mk2_dark', (0.03, 0.03, 0.035), 0.3)
M_C = mat('mk2_chrome', (0.8, 0.8, 0.82), 1.0, 0.15)

def box_between(name, a, b, w, h, m):
    """box from point a to b (centre line), w across (along hinge axis), h thick"""
    d = b - a; L = d.length
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name; o.scale = (L, w, h)
    bpy.ops.object.transform_apply(scale=True)
    xa = d.normalized(); ya = AX.cross(xa).cross(xa).normalized() * -1
    za = xa.cross(ya)
    o.matrix_world = Matrix((xa, ya, za)).transposed().to_4x4()
    o.location = (a + b) / 2; o.data.materials.append(m); return o

def cyl_between(name, a, b, r, m, verts=20):
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return o

def pin(name, c, r, length, m):
    return cyl_between(name, c - AX * length / 2, c + AX * length / 2, r, m)

def parent_keep(child, parent):
    bpy.context.view_layer.update(); mw = child.matrix_world.copy()
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw

centre = bpy.data.objects['centre']
cv = [centre.matrix_world @ v.co for v in centre.data.vertices]
kd = KDTree(len(cv))
for i, p in enumerate(cv): kd.insert(p, i)
kd.balance()

pivots, rams, report = {}, [], []
for side, x0, tag in ((1, 2.28, 'R'), (-1, -2.22, 'L')):
    P0 = Vector((x0 - side * (D / 2 + 0.5), 0.0, HZ - D / 2 + 0.5))
    wing = [bpy.data.objects['wing%s_body' % tag], bpy.data.objects['wing%s_strip' % tag]]
    piv = bpy.data.objects.new('wingHinge%s' % tag, None); sc.collection.objects.link(piv)
    piv.location = P0; piv.rotation_mode = 'AXIS_ANGLE'; piv.rotation_axis_angle = (0, *AX)
    pivots[tag] = (piv, side)
    for w in wing: parent_keep(w, piv)
    for y in LANES:
        c = P0 + AX * (y / AX.y)                                  # pin centre on the tilted axis at this lane
        # bracket on the centre: two plates either side of the pin + base block down to the frame
        for s in (-1, 1):
            box_between('hingeBracket%s_%+.0f_%d' % (tag, y, s), c + AX * s * 0.07 + Vector((0, 0, -0.32)), c + AX * s * 0.07 + Vector((0, 0, 0.06)), 0.025, 0.22, M_Y)
        box_between('hingeBase%s_%+.0f' % (tag, y), c + Vector((-side * 0.18, 0, -0.34)), c + Vector((side * 0.18, 0, -0.34)), 0.22, 0.08, M_Y)
        pin('hingePin%s_%+.0f' % (tag, y), c, 0.045, 0.2, M_C)
        # wing arm: from the pin out to the wing's inner end (cranked: out level, then down onto the wing)
        knee = c + Vector((side * (abs(x0 - c.x) - 0.15), 0, 0.12))
        foot = Vector((x0 + side * 0.08, knee.y, knee.z - 0.35))
        arms = [box_between('wingArm%s_%+.0f_a' % (tag, y), c, knee, 0.1, 0.14, M_Y),
                box_between('wingArm%s_%+.0f_b' % (tag, y), knee, foot, 0.1, 0.14, M_Y),
                pin('wingArmEye%s_%+.0f' % (tag, y), c, 0.08, 0.1, M_Y)]
        for a in arms: parent_keep(a, piv)
        # lift ram: barrel anchored low on the centre, rod onto a lug on the arm 0.45 m out from the pin
        lug = c + Vector((side * 0.45 * math.cos(math.radians(15)), 0, -0.45 * math.sin(math.radians(15))))
        anchor = c + Vector((0, 0, -0.75))   # straight below the pin: ram only extends, 0.77 -> 1.19 m
        lugo = bpy.data.objects.new('ramLug%s_%+.0f' % (tag, y), None); sc.collection.objects.link(lugo); lugo.location = lug
        parent_keep(lugo, piv)
        rams.append((tag, y, anchor, lugo, side))

def ram_len(anchor, lugo):
    bpy.context.view_layer.update(); return (lugo.matrix_world.translation - anchor).length

def set_fold(deg):
    for tag, (piv, side) in pivots.items():
        piv.rotation_axis_angle = (-side * math.radians(deg), *AX)
    bpy.context.view_layer.update()

# ram stroke and fold sweep (wings + arms vs centre)
lens = {}
for deg in range(0, 91, 10):
    set_fold(deg)
    for tag, y, anchor, lugo, side in rams:
        lens.setdefault((tag, y), []).append(ram_len(anchor, lugo))
    worst = 9e9
    for o in sc.objects:
        if o.type == 'MESH' and o.parent and o.parent.name.startswith('wingHinge') and not o.name.startswith('wingArmEye'):
            vs = list(o.data.vertices)[::6] if len(o.data.vertices) > 500 else list(o.data.vertices)
            for v in vs:
                d = kd.find(o.matrix_world @ v.co)[2]
                if d < worst: worst = d
    rw = 9e9
    for tag, y, anchor, lugo, side in rams:
        e = lugo.matrix_world.translation
        for t in (0.35, 0.5, 0.65, 0.8, 0.95):
            rw = min(rw, kd.find(anchor + (e - anchor) * t)[2])
    report.append('fold %2d deg: closest moving part to centre %.3f m, ram body to centre %.3f m' % (deg, worst, rw))
for (tag, y), L in lens.items():
    report.append('ram %s lane %+.2f: %.2f m at 0 deg, %.2f m at 90 deg (min %.2f, max %.2f, ratio %.2f)' % (tag, y, L[0], L[-1], min(L), max(L), max(L) / min(L)))

# draw rams for a given pose
def draw_rams():
    for o in [o for o in sc.objects if o.name.startswith(('ramBarrel', 'ramRod'))]: bpy.data.objects.remove(o)
    for tag, y, anchor, lugo, side in rams:
        e = lugo.matrix_world.translation; L = (e - anchor).length; mid = anchor + (e - anchor) * 0.55
        cyl_between('ramBarrel%s_%+.0f' % (tag, y), anchor, mid, 0.06, M_Y)
        cyl_between('ramRod%s_%+.0f' % (tag, y), anchor + (e - anchor) * 0.45, e, 0.03, M_C)

# render
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.name = 'ground'
gm = mat('ground', (0.3, 0.31, 0.28)); bpy.context.object.data.materials.append(gm)
if not any(o.type == 'LIGHT' for o in sc.objects):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-35)))
    bpy.context.object.data.energy = 4.5
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45; sc.world = w
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = 'AgX'
cam = sc.camera or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
sc.camera = cam
def shoot(pos, tgt, name, lens=35):
    cam.data.lens = lens; cam.location = pos
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)
for deg in (0, 45, 90):
    set_fold(deg); draw_rams()
    shoot((-8, -12, 7), (0, 0, 1.2), 'hinges_fold%02d_v2.png' % deg)
set_fold(0); draw_rams()
shoot((-0.6, -3.6, 2.6), (-1.9, -1.75, 1.2), 'hinges_closeup_front_L_v2.png', 32)
shoot((4.8, 3.6, 2.4), (1.9, 1.15, 1.3), 'hinges_closeup_rear_R_v2.png', 32)
for r in report: print('REPORT', r)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_hinges_v2.blend'))
