# Step 2a: find the single hinge pin for each wing and sweep the fold 0..90 deg, checking wing vs centre.
# blender -b mk2_wings_build_v2.blend -P hinge_sweep.py -- <outdir>
# Pin: the fold "rotate 90 about the top outer corner, then slide in by D" is one rotation about P = H + (-D/2, -D/2)
# in the (x, z) plane (H = top outer corner of the centre, D = header height at the end). Axis = fore-aft Y, tilted
# 10 deg (top leaning back) so the folded wing leans 10 deg forward with the header down = plumb when lifted.
import bpy, sys, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

outdir = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
centre = bpy.data.objects['centre']
cv = [centre.matrix_world @ v.co for v in centre.data.vertices]
HZ = max(p.z for p in cv if abs(p.x) > 1.9)
ZMIN = min(p.z for p in cv)
D = HZ - ZMIN
kd = KDTree(len(cv))
for i, p in enumerate(cv): kd.insert(p, i)
kd.balance()
TILT = math.radians(10)
print('RES HZ %.3f ZMIN %.3f D %.3f' % (HZ, ZMIN, D))

for side, x0, tag in ((1, 2.28, 'R'), (-1, -2.22, 'L')):
    P = Vector((x0 - side * D / 2, 0.0, HZ - D / 2))
    axis = Vector((0, math.cos(TILT), math.sin(TILT)))
    sign = -side            # right wing rotates -90 about +Y (x -> z), left +90
    parts = [bpy.data.objects['wing%s_body' % tag], bpy.data.objects['wing%s_strip' % tag]]
    base = [[p.matrix_world @ v.co for v in list(p.data.vertices)[::4]] for p in parts]
    print('RES wing %s pin at x %.3f z %.3f (%.2f m in from the centre end, %.2f m below its top)' % (tag, P.x, P.z, D / 2, D / 2))
    for deg in range(0, 91, 10):
        R = Matrix.Rotation(sign * math.radians(deg), 3, axis)
        worst = 9e9; hits = 0
        for pts in base:
            for p in pts:
                q = R @ (p - P) + P
                d = kd.find(q)[2]
                if d < worst: worst = d
                if d < 0.03: hits += 1
        print('RES wing %s %3d deg: closest to centre %.3f m, points within 3 cm: %d' % (tag, deg, worst, hits))
    # final pose check: where does the wing end up
    R = Matrix.Rotation(sign * math.radians(90), 3, axis)
    fin = [R @ (p - P) + P for pts in base for p in pts]
    print('RES wing %s at 90: x %.2f..%.2f, z %.2f..%.2f, lean fwd y-range %.2f..%.2f' % (tag, min(q.x for q in fin), max(q.x for q in fin), min(q.z for q in fin), max(q.z for q in fin), min(q.y for q in fin), max(q.y for q in fin)))
