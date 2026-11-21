# Close-up of where the wing hits the centre with the TIGHT pin (short arms): 0.83 m in / 0.83 m down from the
# centre's top outer corner, axis tilted 10 deg. Contacts (wing points within 3 cm of the centre) marked red.
# blender -b mk2_wings_build_v2.blend -P contact_closeup.py -- <outdir>
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

outdir = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
HZ, D, TILT = 1.676, 1.668, math.radians(10)
AX = Vector((0, math.cos(TILT), math.sin(TILT)))
centre = bpy.data.objects['centre']
cv = [centre.matrix_world @ v.co for v in centre.data.vertices]
kd = KDTree(len(cv))
for i, p in enumerate(cv): kd.insert(p, i)
kd.balance()

def parent_keep(child, parent):
    bpy.context.view_layer.update(); mw = child.matrix_world.copy()
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw

red = bpy.data.materials.new('contact'); red.use_nodes = True
b = red.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 0.02, 0.02, 1)
b.inputs['Emission Color'].default_value = (1, 0, 0, 1); b.inputs['Emission Strength'].default_value = 3
blue = bpy.data.materials.new('wingtint'); blue.use_nodes = True
blue.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.1, 0.35, 0.9, 1)

piv = {}
for side, x0, tag in ((1, 2.28, 'R'), (-1, -2.22, 'L')):
    P = Vector((x0 - side * D / 2, 0, HZ - D / 2))
    e = bpy.data.objects.new('pin' + tag, None); sc.collection.objects.link(e)
    e.location = P; e.rotation_mode = 'AXIS_ANGLE'; e.rotation_axis_angle = (0, *AX)
    for n in ('wing%s_body' % tag, 'wing%s_strip' % tag):
        o = bpy.data.objects[n]; parent_keep(o, e)
        o.data.materials.clear(); o.data.materials.append(blue)    # wing tinted blue so it stands apart from the centre
    piv[tag] = (e, side)

def contacts(tag, deg):
    e, side = piv[tag]; e.rotation_axis_angle = (-side * math.radians(deg), *AX); bpy.context.view_layer.update()
    pts = []
    for n in ('wing%s_body' % tag, 'wing%s_strip' % tag):
        o = bpy.data.objects[n]; mw = o.matrix_world
        for v in list(o.data.vertices)[::2]:
            p = mw @ v.co; co, i, d = kd.find(p)
            if d < 0.03: pts.append(co)
    return pts

report = []
worst = {}
for tag in ('L', 'R'):
    for deg in range(10, 91, 10):
        n = len(contacts(tag, deg)); report.append('%s %2d deg: %d contact points' % (tag, deg, n))
        if n > worst.get(tag, (0, 0))[1]: worst[tag] = (deg, n)

def mark(pts, name):
    bm = bmesh.new()
    for p in pts[::max(1, len(pts) // 400)]:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.025, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(red); return o

# scene
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.3, 0.31, 0.28, 1); g.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-35))); bpy.context.object.data.energy = 4.5
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6; sc.world = w
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = 'AgX'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def shoot(pos, tgt, name, lens=30):
    cam.data.lens = lens; cam.location = pos
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)

for tag in ('L', 'R'):
    other = 'R' if tag == 'L' else 'L'
    for o in bpy.data.objects:
        if o.name.startswith('wing' + other): o.hide_render = True
        if o.name.startswith('wing' + tag): o.hide_render = False
    for deg, label in ((worst[tag][0], 'worst'), (90, 'folded')):
        pts = contacts(tag, deg)
        m = mark(pts, 'contacts_%s_%d' % (tag, deg))
        c = sum(pts, Vector()) / len(pts) if pts else Vector((piv[tag][0].location))
        zs = [p.z for p in pts] or [0]; ys = [p.y for p in pts] or [0]
        report.append('%s %s (%d deg): %d points, centre of contact x %.2f y %.2f z %.2f, spread y %.2f..%.2f z %.2f..%.2f' % (tag, label, deg, len(pts), c.x, c.y, c.z, min(ys), max(ys), min(zs), max(zs)))
        side = piv[tag][1]
        # looking from the front, a little outboard and above, then from above
        shoot(c + Vector((side * 1.6, -3.4, 1.4)), c, 'contact_%s_%s_front_v1.png' % (tag, label))
        shoot(c + Vector((side * 0.8, -0.6, 3.2)), c, 'contact_%s_%s_top_v1.png' % (tag, label))
        m.hide_render = True
for r in report: print('REPORT', r)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_contact_v1.blend'))
