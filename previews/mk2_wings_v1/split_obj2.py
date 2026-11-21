# Split the GIANTS Editor OBJ export of the base-game rrXL9 into per-material blocks (GIANTS keeps each material's
# faces as one contiguous block, in the order of the shape's materialIds) and write an OBJ + MTL Blender can import.
# usage: python -I split_obj.py <export.obj> <rrXL9.i3d> <out.obj>
import sys, re, xml.etree.ElementTree as ET

src, i3d, out = sys.argv[1:4]
root = ET.parse(i3d).getroot()
mats = {}
for m in root.iter('Material'):
    cs = None
    for p in m.findall('CustomParameter'):
        if p.get('name') == 'colorScale':
            cs = [float(v) for v in p.get('value').split()[:3]]
    mats[m.get('materialId')] = (m.get('name'), cs)
shapes = [(s.get('name'), s.get('materialIds').split(',')) for s in root.find('Scene').iter('Shape')]

SKIP = {'rrXL9_main_component1', 'colPart', 'colPart01', 'chaffEmitter', 'soilEmitter', 'morphMesh',
        'bolt_decals', 'bolt_decals13', 'sticker_decals', 'ropa_decals'}

verts, groups, cur = [], [], None
with open(src) as f:
    for line in f:
        if line.startswith(('v ', 'vt ', 'vn ')):
            verts.append(line)
        elif line.startswith('g '):
            name = line[2:].strip()
            cur = None if name == 'default' else [name, []]
            if cur: groups.append(cur)
        elif line.startswith('f ') and cur is not None:
            idx = [tuple(int(x) if x else 0 for x in t.split('/')) for t in line.split()[1:]]
            cur[1].append(idx)

groups = [g for g in groups if g[1]]
print('groups', len(groups), 'shapes', len(shapes))
j = 0; pairs = []
for g in groups:
    k = next((i for i in range(j, len(shapes)) if shapes[i][0] == g[0]), None)
    if k is None: pairs.append((g, (g[0], ['__none']))); continue
    pairs.append((g, shapes[k])); j = k + 1
mats['__none'] = ('fallback_yellow', None)

def colour(mid):
    name, cs = mats[mid]
    n = name.lower()
    if 'yellow' in n or n == 'fallback_yellow': return (1.0, 0.55, 0.0)
    if 'glass' in n: return (0.06, 0.07, 0.08)
    if 'gray' in n or 'grey' in n: return (0.25, 0.25, 0.26)
    if 'chrome' in n: return (0.85, 0.85, 0.85)
    if 'silver' in n: return (0.6, 0.6, 0.62)
    if 'rubber' in n or 'black' in n: return (0.02, 0.02, 0.022)
    if cs: return tuple(min(c, 1.0) for c in cs)
    return (0.5, 0.5, 0.5)

used = {}
with open(out, 'w') as o:
    o.write('mtllib ' + out.replace('\\', '/').split('/')[-1][:-4] + '.mtl\n')
    o.writelines(verts)
    for (gname, faces), (sname, mids) in pairs:
        if gname in SKIP or re.search(r'(?i)col|trigger|fillVolume|emitter|decal|exactFill|alpha|sticker|rectangle|plane$|effect|shadow|component|wheelChock|chockSupport', gname): continue
        # contiguous blocks: split where running max vertex index < min of all later faces
        mins = [min(t[0] for t in fc) for fc in faces]
        suffix_min = mins[:]
        for i in range(len(faces) - 2, -1, -1):
            suffix_min[i] = min(mins[i], suffix_min[i + 1])
        blocks, start, runmax = [], 0, 0
        for i, fc in enumerate(faces):
            runmax = max(runmax, max(t[0] for t in fc))
            if i + 1 < len(faces) and runmax < suffix_min[i + 1]:
                blocks.append(faces[start:i + 1]); start = i + 1
        blocks.append(faces[start:])
        if len(blocks) != len(mids):
            print('WARN', gname, len(blocks), 'blocks for', len(mids), 'materials; using first material')
            yel = [m for m in mids if 'yellow' in mats[m][0].lower()]
            blocks, mids = [faces], (yel or mids)[:1]
        o.write('o %s\n' % gname)
        for b, mid in zip(blocks, mids):
            mname = mats[mid][0]; used[mname] = colour(mid)
            o.write('usemtl %s\n' % mname)
            for fc in b:
                o.write('f ' + ' '.join('/'.join(str(x) if x else '' for x in t) for t in fc) + '\n')
        print(gname, len(blocks), 'blocks')
with open(out[:-4] + '.mtl', 'w') as m:
    for n, c in used.items():
        m.write('newmtl %s\nKd %.4f %.4f %.4f\n\n' % (n, *c))
