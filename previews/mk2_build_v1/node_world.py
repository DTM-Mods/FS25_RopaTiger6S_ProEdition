# Print world (i3d root) translations of named nodes. usage: python -I node_world.py <file.i3d> name1 name2 ...
import sys, math, xml.etree.ElementTree as ET

def rot(rx, ry, rz):  # GIANTS: R = Rz * Ry * Rx applied to column vectors? use X then Y then Z (intrinsic)
    cx, sx = math.cos(rx), math.sin(rx); cy, sy = math.cos(ry), math.sin(ry); cz, sz = math.cos(rz), math.sin(rz)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]; Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(Ry, Rx), Rz) if False else mul(mul(Rx, Ry), Rz)

def walk(node, R, T, out):
    for c in node:
        if c.tag not in ('Shape', 'TransformGroup', 'Light', 'Camera', 'Dynamic'): continue
        t = [float(v) for v in (c.get('translation') or '0 0 0').split()]
        r = [math.radians(float(v)) for v in (c.get('rotation') or '0 0 0').split()]
        wt = [T[i] + sum(R[i][k] * t[k] for k in range(3)) for i in range(3)]
        lr = rot(*r)
        wr = [[sum(R[i][k] * lr[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        out.setdefault(c.get('name'), []).append(wt)
        walk(c, wr, wt, out)

root = ET.parse(sys.argv[1]).getroot()
out = {}
walk(root.find('Scene'), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0], out)
for n in sys.argv[2:]:
    for p in out.get(n, []):
        print(n, ' '.join('%.3f' % v for v in p))
