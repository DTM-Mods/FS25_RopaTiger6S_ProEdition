# Mid-wing gooseneck, lowest layout within 4.75 m (gooseneck_mid_goose.py): pin |x| 1.10, z 1.20, y = wing mid-length,
# axis tilt 10 / twist 5. Lowest hoop that clears; ram rod pin on a flange on the TOP side of the hoop tube; anchor on
# the frame kept at the old relative spot (0.7 in, 0.3 down from the pin). Checks the whole fold, renders 0/45/90.
# blender -b mk2_wings_build_v3.blend -P build_gooseneck_mid.py -- <outdir>
import bpy, sys, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

outdir = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
PX, PZ, TILT, TWIST, TUBE_R, ROD_R, BARREL_R = 1.59, 1.60, 10.0, 5.0, 0.05, 0.035, 0.06

centre = bpy.data.objects['centre']; cv = [centre.matrix_world @ v.co for v in centre.data.vertices]
kd = KDTree(len(cv))
for i, p in enumerate(cv): kd.insert(p, i)
kd.balance()
wl = [o.matrix_world @ v.co for n in ('wingL_body', 'wingL_strip') for o in [bpy.data.objects[n]] for v in o.data.vertices]
YMID = 0.39   # user's marked pin spot, in front of the box
# pick the hinge tilt/twist for this pin: narrowest fold that clears, wing not leaning back when lifted
_LIFT = Matrix.Rotation(math.radians(-10), 3, 'X'); _wl = wl[::10]
def _try(tilt, twist):
    P = Vector((-PX, YMID, PZ)); ax = (Matrix.Rotation(math.radians(tilt), 3, 'X') @ (Matrix.Rotation(math.radians(twist), 3, 'Z') @ Vector((0, 1, 0)))).normalized()
    for d in range(10, 91, 10):
        R = Matrix.Rotation(math.radians(d), 3, ax)
        if min(kd.find(R @ (p - P) + P)[2] for p in _wl) < 0.04: return None
    R = Matrix.Rotation(math.radians(90), 3, ax); fin = [R @ (p - P) + P for p in _wl]
    t = _LIFT @ ((R @ (Vector((-5.0, YMID, 0.8)) - P) + P) - (R @ (Vector((-2.3, YMID, 0.8)) - P) + P))
    return (2 * max(abs(min(q.x for q in fin)), 2.25), min(q.z for q in fin), math.degrees(math.atan2(-t.y, t.z)))
_c = []
for tl_ in (6, 8, 10, 12):
    for tw_ in (0, 5):
        r = _try(tl_, -tw_)
        if r and r[2] >= -1: _c.append((r[0], r[1], tl_, tw_, r[2]))
_c.sort()
print('AXIS options (width, wing bottom z, tilt, twist, lifted lean):', [tuple(round(x, 2) for x in c) for c in _c])
if _c: TILT, TWIST = float(_c[0][2]), float(_c[0][3])

def mat(name, rgb, metal=0.0, rough=0.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; return m
M_Y = mat('gm_yellow', (0.85, 0.42, 0.0)); M_C = mat('gm_chrome', (0.8, 0.8, 0.82), 1.0, 0.15)
for m in bpy.data.materials:
    if 'yellow' in m.name.lower() and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.85, 0.42, 0.0, 1)

def catmull(pts, n=12):
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1]); return out

def frame_for(s):
    P = Vector((s * PX, YMID, PZ))
    ax = (Matrix.Rotation(math.radians(TILT), 3, 'X') @ (Matrix.Rotation(math.radians(-s * TWIST), 3, 'Z') @ Vector((0, 1, 0)))).normalized()
    up = (Vector((0, 0, 1)) - ax * ax.z).normalized(); u = up.cross(ax).normalized()
    if u.dot(Vector((s, 0, 0))) < 0: u = -u           # u = outward in the hinge plane, up = up in the hinge plane
    return P, ax, u, up

def rotm(s, ax, deg): return Matrix.Rotation(math.radians(deg) * (1 if s < 0 else -1), 3, ax)
DEGS = list(range(0, 91, 10))

def mindist(points):
    return min(kd.find(p)[2] for p in points)

report = []; built = {}
for s, tag in ((-1, 'L'), (1, 'R')):
    P, ax, u, up = frame_for(s)
    wing = [o.matrix_world @ v.co for n in ('wing%s_body' % tag, 'wing%s_strip' % tag) for o in [bpy.data.objects[n]] for v in o.data.vertices]
    cand = [p for p in wing if abs(p.y - YMID) < 0.25 and 2.30 < abs(p.x) < 2.75 and p.z > 1.0]
    zt = max(p.z for p in cand)
    root = min((p for p in cand if p.z > zt - 0.12), key=lambda p: abs(abs(p.x) - 2.45))   # land on the wing's top frame ~0.2 m past the join
    root = root + Vector((0, 0, -0.04))                                                    # sink the tube end 4 cm into it
    ru, rv = (root - P).dot(u), (root - P).dot(up)
    def plane(a, b): return P + u * a + up * b
    A = plane(-0.70, -0.30)                            # ram anchor on the frame (kept: 0.7 in, 0.3 down)
    # 1) lowest hoop arch that clears the centre through the fold (tube surface >= 3 cm)
    hoop = None
    for apex in (0.50, 0.60, 0.75, 0.90):          # a real arch (user: put the arch back in)
        us = max(0.15, (2.26 - PX) / max(abs(u.x), 0.5))          # in-plane distance to just past the centre's end plate
        ctrl = [plane(0, 0), plane(0.12 * ru, 0.55 * apex), plane(0.45 * ru, apex), plane(0.8 * ru, 0.75 * apex + 0.25 * rv), plane(ru, rv)]   # arch: up off the pin, over, down onto the wing
        pts = catmull(ctrl)
        ok = True
        for d in DEGS:
            R = rotm(s, ax, d)
            q = [R @ (p - P) + P for p in pts if (p - P).length > 0.15]
            md = min((kd.find(p)[2], p) for p in q)
            if md[0] < TUBE_R + 0.03:
                ok = False; print('DIAG %s apex %.2f fails at %d deg: %.3f m at x %.2f y %.2f z %.2f' % (tag, apex, d, md[0], md[1].x, md[1].y, md[1].z)); break
        if ok: hoop = (apex, pts); break
    if not hoop: report.append('%s: no hoop height up to 1.0 m clears' % tag); continue
    apex, hpts = hoop
    # 2) flange on the top side of the tube: rod pin offset from the tube along the arch's upper normal
    best = None
    anchors = [plane(-a / 20, b / 20) for a in range(8, 27) for b in range(-10, 3)]
    anchors = [Aa for Aa in anchors if kd.find(Aa)[2] < 0.15]       # on solid frame (within 15 cm of it)
    for A in anchors[::2]:
     for k in range(2, len(hpts) - 4, 2):
      if True:
        t = (hpts[k + 1] - hpts[k - 1]).normalized(); n = ax.cross(t).normalized()
        if n.dot(up) < 0: n = -n
        for off in (0.13, 0.16, 0.20, 0.25):
            rp = hpts[k] + n * off; Ls = []; bad = False
            for d in DEGS:
                R = rotm(s, ax, d); r = R @ (rp - P) + P; hc = [R @ (p - P) + P for p in hpts]
                v = r - A; L = v.length; Ls.append(L)
                if L < 0.5: bad = True; break
                seg = [A + v * (f / 20) for f in range(1, 20) if L * (1 - f / 20) > 0.12]
                if min((a - b).length for a in seg for b in hc) < TUBE_R + BARREL_R + 0.02: bad = True; break
                if mindist(seg[2:]) < BARREL_R + 0.02: bad = True; break
            if bad or not all(Ls[i + 1] < Ls[i] - 0.004 for i in range(len(Ls) - 1)): continue
            ratio = Ls[0] / Ls[-1]
            if 1.3 < ratio < 1.95 and Ls[-1] > 0.7:
                score = abs(ratio - 1.6) + off
                if best is None or score < best[0]: best = (score, k, off, rp, Ls[0], Ls[-1], ratio, A)
    # wing vs centre through the fold
    wd = 9e9
    for d in DEGS[1:]:
        R = rotm(s, ax, d); wd = min(wd, mindist([R @ (p - P) + P for p in wing[::9] if abs(p.x) < 3.0]))
    report.append('%s: tilt %.0f twist %.0f; pin %s,' % (tag, TILT, TWIST, tuple(round(t, 2) for t in P)) + ' (pin) %s,' % '' if False else '%s: pin %s, hoop rises %.2f m above the pin, reach %.2f m; wing min clearance %.3f m' % (tag, tuple(round(t, 2) for t in P), apex, (root - P).length, wd))
    if not best: report.append('%s: NO flange position meets the rules with the anchor kept where it is' % tag)
    else: report.append('%s: flange at %.0f%% along the hoop, rod pin %.2f m off the tube; ram %.2f -> %.2f m (ratio %.2f), clears tube and centre' % (tag, 100 * best[1] / len(hpts), best[2], best[4], best[5], best[6]))
    if best: A = best[7]; report.append('%s: ram anchor on the frame at %s' % (tag, tuple(round(t, 2) for t in A)))
    built[tag] = dict(P=P, ax=ax, hpts=hpts, A=A, best=best, s=s)

# build objects
def cyl(name, a, b, r, m, v=20):
    d = b - a; bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return o
def parent_keep(child, parent):
    bpy.context.view_layer.update(); mw = child.matrix_world.copy(); child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted(); child.matrix_world = mw
for tag, b in built.items():
    P, ax = b['P'], b['ax']
    piv = bpy.data.objects.new('gmHinge' + tag, None); sc.collection.objects.link(piv); piv.location = P
    piv.rotation_mode = 'AXIS_ANGLE'; piv.rotation_axis_angle = (0, *ax); b['piv'] = piv
    for n in ('wing%s_body' % tag, 'wing%s_strip' % tag): parent_keep(bpy.data.objects[n], piv)
    cu = bpy.data.curves.new('gmHoop' + tag, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = TUBE_R; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(b['hpts']) - 1)
    for pt, p in zip(sp.points, b['hpts']): pt.co = (*p, 1)
    ho = bpy.data.objects.new('gmHoop' + tag, cu); sc.collection.objects.link(ho); cu.materials.append(M_Y); parent_keep(ho, piv)
    parent_keep(cyl('gmHoopEye' + tag, P - ax * 0.10, P + ax * 0.10, 0.09, M_Y), piv)
    for k in (-1, 1): cyl('gmPinCheek%s%d' % (tag, k), P + ax * k * 0.14 + Vector((0, 0, -0.28)), P + ax * k * 0.14 + Vector((0, 0, 0.07)), 0.045, M_Y)
    cyl('gmPin' + tag, P - ax * 0.18, P + ax * 0.18, 0.035, M_C)
    A = b['A']; cyl('gmAnchorPin' + tag, A - ax * 0.11, A + ax * 0.11, 0.03, M_C)
    for k in (-1, 1): cyl('gmAnchorCheek%s%d' % (tag, k), A + ax * k * 0.08 + Vector((0, 0, -0.2)), A + ax * k * 0.08 + Vector((0, 0, 0.05)), 0.04, M_Y)
    if b['best']:
        _, k, off, rp, *_ = b['best']; hp = b['hpts'][k]
        tdir = (b['hpts'][k + 1] - b['hpts'][k - 1]).normalized(); hgt = (rp - hp).length + 0.07
        bpy.ops.mesh.primitive_cube_add(size=1); fl = bpy.context.object; fl.name = 'gmFlange' + tag
        nrm = (rp - hp).normalized(); side = ax.normalized(); along = nrm.cross(side).normalized()
        fl.matrix_world = Matrix((along * 0.20, side * 0.03, nrm * hgt)).transposed().to_4x4(); fl.location = hp + nrm * (hgt / 2 - 0.03)
        fl.data.materials.append(M_Y); parent_keep(fl, piv)                       # welded plate on top of the tube
        parent_keep(cyl('gmRodLug' + tag, rp - ax * 0.06, rp + ax * 0.06, 0.055, M_Y), piv)
        e = bpy.data.objects.new('gmRodPin' + tag, None); sc.collection.objects.link(e); e.location = rp; parent_keep(e, piv); b['rpo'] = e

def set_fold(deg):
    for tag, b in built.items(): b['piv'].rotation_axis_angle = (math.radians(deg) * (1 if b['s'] < 0 else -1), *b['ax'])
    bpy.context.view_layer.update()
    for o in [o for o in sc.objects if o.name.startswith(('gmBarrel', 'gmRod_'))]: bpy.data.objects.remove(o)
    for tag, b in built.items():
        if 'rpo' not in b: continue
        e = b['rpo'].matrix_world.translation; A = b['A']; dv = (e - A).normalized()
        cyl('gmBarrel' + tag, A, A + dv * min(0.62, (e - A).length - 0.1), BARREL_R, M_Y); cyl('gmRod_' + tag, A + dv * 0.5, e, ROD_R, M_C)

for o in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(45), 0, math.radians(-30))); bpy.context.object.data.energy = 4
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6; sc.world = w
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.view_settings.view_transform = 'AgX'
cam = sc.camera
def shoot(pos, tgt, name, lens=35):
    cam.data.lens = lens; cam.location = pos
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outdir, name); bpy.ops.render.render(write_still=True)
for d in (0, 45, 90):
    set_fold(d)
    shoot((0, -12.5, 5), (0, 0, 2.0), 'garch_fold%02d_front_v1.png' % d)
    shoot((-9.5, -9.5, 7.5), (0, 0, 1.6), 'garch_fold%02d_frontleft_v1.png' % d, 33)
    shoot((-1.2, -3.6, 2.9), (-1.95, YMID, 1.75), 'garch_fold%02d_closeL_v1.png' % d, 28)
for r in report: print('REPORT', r)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'mk2_gooseneck_arch_v1.blend'))
