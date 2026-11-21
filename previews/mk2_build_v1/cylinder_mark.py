# Mark the header-tip cylinders (exact verts from the bone-move diff) and their end brackets on the centre, render.
# blender -b mk2_wings_build_v2.blend -P cylinder_mark.py -- <full.obj> <moved_idx.txt> <outdir>
import bpy, bmesh, sys, math, os
from mathutils import Vector
from mathutils.kdtree import KDTree

full, idxf, outdir = sys.argv[sys.argv.index('--') + 1:][:3]
sc = bpy.context.scene
allv = []
for line in open(full):
    if line.startswith('v '):
        x, y, z = (float(t) / 100 for t in line.split()[1:4]); allv.append(Vector((x, -z, y)))   # GIANTS -> Blender
cyl = [allv[int(i)] for i in open(idxf).read().split()]
kc = KDTree(len(cyl))
for i, p in enumerate(cyl): kc.insert(p, i)
kc.balance()

c = bpy.data.objects['centre']; bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
is_cyl = set(v.index for v in bm.verts if kc.find(v.co)[2] < 0.001)
print('REPORT cylinder verts matched in centre: %d of %d' % (len(is_cyl), len(cyl)))

# cylinder ends per side (along its own length)
ends = []
for s in (-1, 1):
    pts = [p for p in cyl if p.x * s > 0]
    a = min(pts, key=lambda p: p.y); b = max(pts, key=lambda p: p.y)
    ends += [a, b]
    print('REPORT side %+d cylinder from %s to %s, length %.2f m' % (s, tuple(round(t, 2) for t in a), tuple(round(t, 2) for t in b), (b - a).length))

# brackets: small connected pieces (not cylinder) with verts within 6 cm of the cylinder, whose centre is within
# 0.25 m of a cylinder end, and no bigger than 0.35 m across (so the frame they bolt to is left alone)
def island(v0):
    st = [v0]; comp = {v0.index}
    while st:
        x = st.pop()
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in comp: comp.add(o.index); st.append(o)
    return comp
near = [v for v in bm.verts if v.index not in is_cyl and kc.find(v.co)[2] < 0.06]
seen = set(); brackets = set(); rejected = []
for v in near:
    if v.index in seen: continue
    comp = island(v); seen |= comp
    if comp & is_cyl: continue
    ps = [bm.verts[i].co for i in comp]
    ctr = sum(ps, Vector()) / len(ps)
    size = max((Vector((max(p[k] for p in ps) - min(p[k] for p in ps) for k in range(3)))))
    dend = min((ctr - e).length for e in ends)
    if dend < 0.25 and size < 0.35: brackets |= comp
    else: rejected.append((len(comp), round(size, 2), round(dend, 2)))
print('REPORT bracket verts: %d; near pieces left alone (verts, size m, dist to end m): %s' % (len(brackets), rejected[:12]))

def make(name, ids, rgb):
    bm2 = bmesh.new(); vm = {}
    for f in bm.faces:
        if all(v.index in ids for v in f.verts):
            for v in f.verts:
                if v.index not in vm: vm[v.index] = bm2.verts.new(v.co)
            try: bm2.faces.new([vm[v.index] for v in f.verts])
            except ValueError: pass
    me = bpy.data.meshes.new(name); bm2.to_mesh(me); bm2.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.scale = (1.003, 1.003, 1.003)
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = 1.2
    me.materials.append(m); return o
make('mark_cylinder', is_cyl, (1, 0.02, 0.02)); make('mark_brackets', brackets, (1, 0.45, 0))
with open(os.path.join(outdir, 'cylinder_remove_ids.txt'), 'w') as f: f.write(' '.join(map(str, sorted(is_cyl | brackets))))

for o in bpy.data.objects:
    if o.name.startswith('wing'): o.hide_render = True
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), 0, math.radians(150))); bpy.context.object.data.energy = 4
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7; sc.world = w
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def shoot(pos, tgt, name, lens=30):
    cam.data.lens = lens; cam.location = pos
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)
shoot((4.8, 4.2, 3.6), (0.6, 0.7, 1.4), 'cyl_mark_backright_v1.png', 28)
shoot((3.6, 0.8, 2.6), (1.6, 0.75, 1.6), 'cyl_mark_closeR_v1.png', 32)
shoot((0, 0.75, 6.5), (0, 0.74, 1.0), 'cyl_mark_top_v1.png', 26)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_cylmark_v1.blend'))
