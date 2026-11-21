import bpy, math, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
sc=bpy.context.scene; out=r"C:\Users\groov\OneDrive\Documents\My Games\FarmingSimulator2025\MOD PROJECTS\FS25_Ropa_Tiger6S_PRX\previews\mk2_build_v1"
def pose(deg):
    for t,sg in (('L',1),('R',-1)):
        pv=bpy.data.objects['gmHinge'+t]; a=list(pv.rotation_axis_angle); a[0]=sg*math.radians(deg); pv.rotation_axis_angle=a
    bpy.context.view_layer.update()
pose(0)
c=bpy.data.objects['centre']; cv=[c.matrix_world@v.co for v in c.data.vertices]; kd=KDTree(len(cv))
for i,p in enumerate(cv): kd.insert(p,i)
kd.balance()
def bez(p0,p1,p2,p3,t): u=1-t; return u**3*p0+3*u*u*t*p1+3*u*t*t*p2+t**3*p3
for t in ('L','R'):
    ho=bpy.data.objects['gmHoop'+t]; mw=ho.matrix_world.copy(); sp=ho.data.splines[0]
    old=[mw@Vector(p.co[:3]) for p in sp.points]; P0=old[0]; P3=old[-1]
    pv=bpy.data.objects['gmHinge'+t]; ax=Vector(pv.rotation_axis_angle[1:]).normalized()
    up=(Vector((0,0,1))-ax*ax.z).normalized()
    rp=bpy.data.objects['gmRodPin'+t].matrix_world.translation
    hp=min(old,key=lambda p:(p-rp).length); peak=max((p-P0).dot(up) for p in old)
    best=None
    for h1 in [x/20 for x in range(6,22)]:
        for h2 in [x/20 for x in range(4,22)]:
            P1=P0+up*h1; P2=P3+up*h2
            pts=[bez(P0,P1,P2,P3,k/60) for k in range(61)]
            dh=min((p-hp).length for p in pts); pk=max((p-P0).dot(up) for p in pts)
            sc_=dh*3+abs(pk-peak)
            if best is None or sc_<best[0]: best=(sc_,h1,h2,pts,dh,pk)
    _,h1,h2,pts,dh,pk=best
    # clearance of the new hoop through the fold (tube r 5 cm, skip the two ends that sit on the pin / in the wing)
    worst=9e9
    for deg in range(0,91,10):
        R=Matrix.Rotation(math.radians(deg)*(1 if t=='L' else -1),3,ax)
        for p in pts:
            if (p-P0).length<0.15 or (p-P3).length<0.12: continue
            worst=min(worst,kd.find(R@(p-P0)+P0)[2])
    inv=mw.inverted(); sp.points.add(len(pts)-len(sp.points)) if len(pts)>len(sp.points) else None
    for k,p in enumerate(pts): sp.points[k].co=(*(inv@p),1)
    # move the flange plate so its foot sits on the new tube
    newfoot=min(pts,key=lambda p:(p-rp).length); fl=bpy.data.objects['gmFlange'+t]
    fl.matrix_world=Matrix.Translation(newfoot-hp)@fl.matrix_world
    print('RES %s: one smooth bend (cubic), passes %.3f m from the old flange foot, peak %.2f m (was %.2f), tube surface to centre >= %.3f m over the fold'%(t,dh,pk,peak,worst-0.05))
for o in [o for o in sc.objects if o.name.startswith(('gmBarrel','gmRod_'))]: bpy.data.objects.remove(o)
M_Y=bpy.data.materials['gm_yellow']; M_C=bpy.data.materials['gm_chrome']
def cyl(name,a,b,r,m):
    d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(m)
def rams():
    for o in [o for o in sc.objects if o.name.startswith(('gmBarrel','gmRod_'))]: bpy.data.objects.remove(o)
    for t in ('L','R'):
        e=bpy.data.objects['gmRodPin'+t].matrix_world.translation; A=bpy.data.objects['gmAnchorPin'+t].matrix_world.translation; dv=(e-A).normalized()
        cyl('gmBarrel'+t,A,A+dv*min(0.62,(e-A).length-0.1),0.06,M_Y); cyl('gmRod_'+t,A+dv*0.5,e,0.035,M_C)
cam=sc.camera
def shoot(pos,tgt,name,lens):
    cam.data.lens=lens; cam.location=pos; cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(out,name); bpy.ops.render.render(write_still=True)
for deg in (0,45):
    pose(deg); rams(); ho=bpy.data.objects['gmHoopL']; sp=ho.data.splines[0]
    mid=ho.matrix_world@Vector(sp.points[len(sp.points)//2].co[:3])
    shoot(mid+Vector((0.15,-2.4,0.25)),mid,'hoop_smooth_fold%02d_v1.png'%deg,35)
pose(0); rams()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'mk2_gooseneck_arch_v3.blend'))
