import bpy, bmesh, math, os
from mathutils import Vector
sc=bpy.context.scene; out=r"C:\Users\groov\OneDrive\Documents\My Games\FarmingSimulator2025\MOD PROJECTS\FS25_Ropa_Tiger6S_PRX\previews\mk2_build_v1"
for t,sg in (('L',1),('R',-1)):
    pv=bpy.data.objects['gmHinge'+t]; a=list(pv.rotation_axis_angle); a[0]=0; pv.rotation_axis_angle=a
bpy.context.view_layer.update()
for t in ('L','R'):
    fl=bpy.data.objects['gmFlange'+t]; par=fl.parent; mpi=fl.matrix_parent_inverse.copy()
    # bake the world shape into the mesh (in world space at fold 0), round the plate's outline corners, put it back
    mw=fl.matrix_world.copy(); me=fl.data; me.transform(fl.matrix_basis); fl.matrix_basis.identity(); bpy.context.view_layer.update()
    mw2=fl.matrix_world.copy()
    bm=bmesh.new(); bm.from_mesh(me)
    ax=bpy.data.objects['gmPin'+t].matrix_world.to_3x3()@Vector((0,0,1)); ax=(mw2.to_3x3().inverted()@ax).normalized()
    cen=sum((v.co for v in bm.verts),Vector())/len(bm.verts)
    thick=[e for e in bm.edges if abs((e.verts[1].co-e.verts[0].co).normalized().dot(ax))>0.9]   # edges through the plate thickness = outline corners
    rp=bpy.data.objects['gmRodPin'+t].matrix_world.translation; rp_l=mw2.inverted()@rp
    top=[e for e in thick if ((e.verts[0].co+e.verts[1].co)/2-cen).dot(rp_l-cen)>0]
    bot=[e for e in thick if e not in top]
    bmesh.ops.bevel(bm,geom=top,offset=0.085,segments=10,affect='EDGES',profile=0.5)    # round, lug-style top
    bmesh.ops.bevel(bm,geom=bot,offset=0.03,segments=6,affect='EDGES',profile=0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=False
    print('RES flange %s rounded: top corners r 8.5 cm, bottom r 3 cm, %d verts'%(t,len(me.vertices)))
for o in [o for o in sc.objects if o.name.startswith(('gmBarrel','gmRod_'))]: bpy.data.objects.remove(o)
M_Y=bpy.data.materials['gm_yellow']; M_C=bpy.data.materials['gm_chrome']
def cyl(name,a,b,r,m):
    d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m)
def pose(deg):
    for t,sg in (('L',1),('R',-1)):
        pv=bpy.data.objects['gmHinge'+t]; a=list(pv.rotation_axis_angle); a[0]=sg*math.radians(deg); pv.rotation_axis_angle=a
    bpy.context.view_layer.update()
    for o in [o for o in sc.objects if o.name.startswith(('gmBarrel','gmRod_'))]: bpy.data.objects.remove(o)
    for t in ('L','R'):
        e=bpy.data.objects['gmRodPin'+t].matrix_world.translation; A=bpy.data.objects['gmAnchorPin'+t].matrix_world.translation; dv=(e-A).normalized()
        cyl('gmBarrel'+t,A,A+dv*min(0.62,(e-A).length-0.1),0.06,M_Y); cyl('gmRod_'+t,A+dv*0.5,e,0.035,M_C)
cam=sc.camera
def shoot(pos,tgt,name,lens):
    cam.data.lens=lens; cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(out,name); bpy.ops.render.render(write_still=True)
for deg in (0,45):
    pose(deg); f=bpy.data.objects['gmRodPinL'].matrix_world.translation
    shoot(f+Vector((-0.3,-1.3,0.35)),f,'flange_round_fold%02d_v1.png'%deg,35)
pose(0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'mk2_gooseneck_arch_v2.blend'))
