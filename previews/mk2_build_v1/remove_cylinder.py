import bpy, bmesh, os
out=r"C:\Users\groov\OneDrive\Documents\My Games\FarmingSimulator2025\MOD PROJECTS\FS25_Ropa_Tiger6S_PRX\previews\mk2_build_v1"
ids=set(int(x) for x in open(os.path.join(out,'cylinder_remove_ids.txt')).read().split())
c=bpy.data.objects['centre']; n0=len(c.data.vertices)
bm=bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in ids],context='VERTS'); bm.to_mesh(c.data); bm.free()
print('RES centre verts %d -> %d'%(n0,len(c.data.vertices)))
print('RES objects:',sorted(o.name for o in bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'mk2_wings_build_v3.blend'))
