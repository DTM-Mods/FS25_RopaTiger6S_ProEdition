# Wing-side hoop bracket (user 2026-11-21): saddle clamped on the wing's main beam near its inner end + a stiffened
# plate reaching back to the hoop line; the hoop end is welded onto it. Hoop re-aimed (one smooth cubic arch), flange
# foot follows; ram rod pin unchanged. Whole fold re-checked vs the centre (wings now have the closed outer end).
# blender -b mk2_gooseneck_arch_v4.blend -P wing_bracket.py -- <out.blend> <outdir>
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

outblend, outdir = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene
def pose(deg):
    for t, sg in (('L', 1), ('R', -1)):
        pv = bpy.data.objects['gmHinge' + t]; a = list(pv.rotation_axis_angle); a[0] = sg * math.radians(deg); pv.rotation_axis_angle = a
    bpy.context.view_layer.update()
pose(0)
M_Y = bpy.data.materials['gm_yellow']; M_C = bpy.data.materials['gm_chrome']

def parent_keep(child, parent):
    bpy.context.view_layer.update(); mw = child.matrix_world.copy(); child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw

def plate(name, lo, hi, round_r=0.0, round_axis=None):
    """axis-aligned slab between corners lo/hi; optional rounding of the edges running along round_axis"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)))
    if round_r > 0:
        edges = [e for e in bm.edges if abs((e.verts[1].co - e.verts[0].co).normalized()[round_axis]) > 0.9]
        bmesh.ops.bevel(bm, geom=edges, offset=round_r, segments=6, affect='EDGES', profile=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(M_Y)
    for p in me.polygons: p.use_smooth = False
    return o

def bez(p0, p1, p2, p3, t): u = 1 - t; return u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3

c = bpy.data.objects['centre']; cv = [c.matrix_world @ v.co for v in c.data.vertices]
kd = KDTree(len(cv))
for i, p in enumerate(cv): kd.insert(p, i)
kd.balance()
report = []
for tag, s in (('L', -1), ('R', 1)):
    piv = bpy.data.objects['gmHinge' + tag]; ax = Vector(piv.rotation_axis_angle[1:]).normalized()
    up = (Vector((0, 0, 1)) - ax * ax.z).normalized()
    ho = bpy.data.objects['gmHoop' + tag]; sp = ho.data.splines[0]; hmw = ho.matrix_world.copy()
    old = [hmw @ Vector(p.co[:3]) for p in sp.points]; P0 = old[0]; Eold = old[-1]
    # the wing's main beam near its inner end (box section ~0.39 x 0.27, top ~1.37)
    w = bpy.data.objects['wing%s_body' % tag]; wm = w.matrix_world
    bv = [wm @ v.co for v in w.data.vertices]
    bv = [p for p in bv if 2.30 < abs(p.x) < 2.62 and -0.36 < p.y < 0.15 and 1.05 < p.z < 1.42]
    hy = Eold.y                                                   # the hoop's line (behind the beam)
    x0, x1 = sorted((s * 2.32, s * 2.62))                         # 30 cm long saddle along the beam
    allw = [o.matrix_world @ v.co for o in (w, bpy.data.objects['wing%s_strip' % tag]) for v in o.data.vertices]
    foot = [p for p in allw if x0 - 0.01 < p.x < x1 + 0.01 and -0.40 < p.y < hy + 0.12]
    btop = max(p.z for p in foot if p.z < 1.6) + 0.008             # top plate bridges OVER the pipes/fittings on the beam
    bfront = min(p.y for p in bv)
    BEAMTOP = 1.37
    BEAMREAR = max(p.y for p in bv if p.z < BEAMTOP)
    _a = math.radians(48); _L0 = Vector((0, -0.31, 1.29)) + Vector((0, -math.sin(_a), math.cos(_a))) * 0.09
    FRONT_TOP_Y = _L0.y + math.cos(_a) * (((btop + 0.03) - _L0.z) / math.sin(_a))                                                 # the main beam (box 1.10..1.37): cheeks clamp its sides
    brear = max(p.y for p in foot if BEAMTOP - 0.18 < p.z < btop) + 0.008   # rear cheek behind everything on the beam's back face
    T = 0.03
    parts = [
        plate('wbTop%s' % tag, (x0, FRONT_TOP_Y, btop), (x1, hy + 0.10, btop + T), 0.0, 2),                 # top plate, reaches back past the hoop line

        plate('wbCheekR%s' % tag, (x0, BEAMREAR, BEAMTOP - 0.16), (x1, brear + T, btop + T * 0.5), 0.0, 1),                # rear block: solid from the beam's back face to the reach-back (no gap)
        plate('wbGusset%s' % tag, (s * 2.40 - 0.015, brear, BEAMTOP - 0.14), (s * 2.40 + 0.015, hy + 0.06, btop), 0.03, 0),  # gusset under the reach-back
    ]
    # angled front plate (user's green line): from the top plate ~12 cm back, sloping down and forward onto the beam front
    ARM_A = math.radians(48); ARM_P = Vector((0, -0.31, 1.29)); GAP = 0.09   # the sloped topper arm under the plate (measured side-on)
    ad = Vector((0, math.cos(ARM_A), math.sin(ARM_A))); an = Vector((0, -math.sin(ARM_A), math.cos(ARM_A))); L0 = ARM_P + an * GAP
    KNEE = L0 + ad * (((bfront - 0.02) - L0.y) / ad.y)            # plate runs PARALLEL to that arm, GAP above it           # bottom part straight up the beam front, then bends back along the user's line
    vp = plate('wbFrontLow%s' % tag, (x0, bfront - 0.02 - T, BEAMTOP - 0.16), (x1, bfront - 0.02, KNEE.z + 0.015), 0.0, 1); parts.append(vp)
    A_top = L0 + ad * (((btop + T) - L0.z) / ad.z); A_bot = KNEE; dv = A_bot - A_top
    bpy.ops.mesh.primitive_cube_add(size=1); fp = bpy.context.object; fp.name = 'wbFrontAngle%s' % tag
    yv = dv.normalized(); nv = Vector((0, -yv.z, yv.y)) if yv.z < 0 else Vector((0, yv.z, -yv.y))
    fp.matrix_world = Matrix((Vector((x1 - x0, 0, 0)), yv * dv.length, nv * T)).transposed().to_4x4()
    fp.location = Vector(((x0 + x1) / 2, 0, 0)) + (A_top + A_bot) / 2 + nv * (T / 2); fp.data.materials.append(M_Y); parts.append(fp)
    for o in parts: parent_keep(o, piv)
    # bolts across the cheeks (clamp look)
    for xb in (x0 + 0.06, x1 - 0.06):
        for zb in (BEAMTOP - 0.05, BEAMTOP - 0.12):   # bolts through the beam's sides
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=(brear + T) - (bfront - 0.05) + 0.02, location=(xb, (bfront - 0.05 + brear + T) / 2, zb), rotation=(math.radians(90), 0, 0))
            bo = bpy.context.object; bo.name = 'wbBolt%s' % tag; bo.data.materials.append(M_C); parent_keep(bo, piv)
    # new hoop end: welded onto the reach-back plate, on the hoop line
    E = Vector((s * 2.47, hy, btop + T - 0.015))                  # tube end sunk 1.5 cm into the plate (welded)
    rp = bpy.data.objects['gmRodPin' + tag].matrix_world.translation
    hp = min(old, key=lambda p: (p - rp).length); peak = max((p - P0).dot(up) for p in old)
    best = None
    for h1 in [x / 20 for x in range(4, 22)]:
        for h2 in [x / 20 for x in range(2, 22)]:
            pts = [bez(P0, P0 + up * h1, E + up * h2, E, k / 60) for k in range(61)]
            dh = min((p - hp).length for p in pts); pk = max((p - P0).dot(up) for p in pts)
            sc_ = dh * 3 + abs(pk - peak)
            if best is None or sc_ < best[0]: best = (sc_, pts, dh, pk)
    _, pts, dh, pk = best
    inv = hmw.inverted()
    if len(pts) > len(sp.points): sp.points.add(len(pts) - len(sp.points))
    for k, p in enumerate(pts): sp.points[k].co = (*(inv @ p), 1)
    foot = min(pts, key=lambda p: (p - rp).length); fl = bpy.data.objects['gmFlange' + tag]
    fl.matrix_world = Matrix.Translation(foot - hp) @ fl.matrix_world
    bpy.ops.mesh.primitive_torus_add(major_radius=0.058, minor_radius=0.012, location=(E.x, E.y, btop + T + 0.006)); wc = bpy.context.object; wc.name = 'wbWeld%s' % tag; wc.data.materials.append(M_Y); parent_keep(wc, piv)
    parts.append(wc)
    report.append('%s: wing beam top %.2f, faces y %.2f..%.2f; hoop end moved %.3f m onto the bracket; arch peak %.2f m; flange foot moved %.3f m' % (tag, btop, bfront, brear, (E - Eold).length, pk, (foot - hp).length))
    # fold check: wing (with its new outer end), hoop, bracket vs the centre
    moving = [bpy.data.objects[n] for n in ('wing%s_body' % tag, 'wing%s_strip' % tag)] + parts
    worst = {}
    for deg in range(10, 91, 10):
        R = Matrix.Rotation(math.radians(deg) * (1 if tag == 'L' else -1), 3, ax)
        for o in moving:
            vs = [o.matrix_world @ v.co for v in (list(o.data.vertices)[::5] if len(o.data.vertices) > 2000 else o.data.vertices)]
            d = min(kd.find(R @ (p - P0) + P0)[2] for p in vs)
            key = 'wing' if o.name.startswith('wing') else 'bracket'
            worst[key] = min(worst.get(key, 9), d)
        d = min(kd.find(R @ (p - P0) + P0)[2] for p in pts if (p - P0).length > 0.15) - 0.05
        worst['hoop'] = min(worst.get('hoop', 9), d)
    report.append('%s fold 10..90 deg, closest to the centre: wing %.3f m, bracket %.3f m, hoop surface %.3f m' % (tag, worst['wing'], worst['bracket'], worst['hoop']))

for r in report: print('REPORT', r)
bpy.ops.wm.save_as_mainfile(filepath=outblend)
