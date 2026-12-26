# the two keys when they are shot: each block is cut into real pieces (Voronoi cells), every piece flies on its own path
GSEED=(11,23)
def cells(seed):
    r=np.random.default_rng(seed); n=46; hw,hh,z0,z1=KW/2,KH/2,-1.3,.325; pts=[]
    while len(pts)<n:                                                         # small pieces round the hole, long ones further out
        y=r.normal(0,.42) if len(pts)<26 else r.uniform(-hh,hh); x=r.uniform(-hw,hw); z=z1-abs(r.normal(0,.55)); 
        if abs(y)<hh and z>z0 and all((x-a)**2+(y-b)**2+(z-c_)**2>.028 for a,b,c_ in pts): pts.append((x,y,z))
    out=[]
    for i,p in enumerate(pts):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.scale(bm,vec=(KW,KH,z1-z0),verts=bm.verts); bmesh.ops.translate(bm,vec=(0,0,(z0+z1)/2),verts=bm.verts)
        for q in sorted((q for j,q in enumerate(pts) if j!=i),key=lambda q:sum((a-b)**2 for a,b in zip(p,q)))[:26]:
            P,Q=Vector(p),Vector(q); no=(Q-P).normalized(); co=(P+Q)/2; bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True); ed=[e for e in bm.edges if e.is_boundary]
            if ed: bmesh.ops.holes_fill(bm,edges=ed)
        if len(bm.verts)<4: bm.free(); continue
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.012,segments=1,affect='EDGES'); bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); ce=sum((v.co for v in bm.verts),Vector())/len(bm.verts); bmesh.ops.translate(bm,vec=-ce,verts=bm.verts); me=bpy.data.meshes.new('shard'); bm.to_mesh(me); bm.free(); out.append((me,ce))
    return out
GM=bpy.data.materials.new('amber'); GM.use_nodes=True; gn=GM.node_tree.nodes; gl=GM.node_tree.links; gb=gn['Principled BSDF']; gb.inputs['Base Color'].default_value=(1.,.50,.10,1); gb.inputs['Transmission Weight'].default_value=.93; gb.inputs['Roughness'].default_value=.05; gb.inputs['IOR'].default_value=1.5; gb.inputs['Emission Color'].default_value=(1.,.33,.03,1)
SH=[]
for i,x in enumerate(KX):
    r=np.random.default_rng(100+i)
    for me,ce in cells(GSEED[i]):
        me.materials.append(GM); o=bpy.data.objects.new('shard',me); C.objects.link(o); o.hide_render=True; d=Vector((ce.x,ce.y*.8,.35+ce.z*.35)); rr=d.length; stay=abs(ce.y)>1.62 and ce.z<-.25
        v=d.normalized()*float(r.uniform(5,12)/(0.55+rr*.9)); v.z=abs(v.z)*.6+float(r.uniform(5,15)/(0.6+rr*.9)); v.z*=3.2 if r.random()<.16 else 1.
        SH.append((i,o,Vector((SX+x,0,0))+ce,v,Vector(r.normal(0,1,3)).normalized(),float(r.uniform(4,22)/(0.6+rr)),stay))
def when(t,t0):                                                               # fast for one frame, then the pieces hang in the air (speed ramp), then fall
    q=t-t0; K_=((0,.028),(1,.070),(2,.098),(3,.118),(4,.136),(5,.155),(6,.180),(8,.250),(10,.340),(16,.62))
    for (a,b),(c_,d) in zip(K_,K_[1:]):
        if q<=c_: return b+(d-b)*max(q-a,0)/(c_-a)
    return .62
from mathutils import Quaternion
def glass_setup(p,t):
    for i,o,c0,v,ax,sp,stay in SH:
        t0=(120,128)[i]; on=t>=t0 and t<136 and (p=='G' or (stay and p=='S')); o.hide_render=not on
        if not on: continue
        for f,k in ((t-.5,'a'),(t+.5,'b')):
            u=when(f,t0) if not stay else .0; o.location=c0+v*u+Vector((0,-9.8*.5*u*u*1.6,0)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Quaternion(ax,sp*u); fr=0 if k=='a' else 2; o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion',frame=fr)
    S.frame_set(1)
    if p=='G': S.render.use_motion_blur=120<=t<136; S.render.motion_blur_shutter=.8
    g=p=='G'
    for o in C.objects:
        if o.type in('MESH','CURVE') and not o.name.startswith('shard'): o.is_holdout=g and o not in CARDS
    gb.inputs['Emission Strength'].default_value=.10 if g else 0.

BL=[]
for x in KX:
    l=bpy.data.lights.new('bl','AREA'); l.shape='RECTANGLE'; l.size=1.3; l.size_y=3.4; l.energy=0; l.color=(1.,.50,.12); o=bpy.data.objects.new('bl',l); o.location=(SX+x,0,-1.25); o.rotation_euler=(math.pi,0,0); C.objects.link(o); o.visible_camera=False; BL.append(o)
_gs=glass_setup
def glass_setup(p,t):
    _gs(p,t)
    for i,o in enumerate(BL):
        q=t-(120,128)[i]; o.hide_render=p!='G' or q<0; o.data.energy=900*max(.25,1.6-.28*q) if q>=0 else 0
