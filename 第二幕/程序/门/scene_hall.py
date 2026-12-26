# the same doors as a real gate: floor, frame, walls, the machine hall behind; 1 unit = half a metre
M1=steel('plate',(.56,.60,.66),.24,.45,.9); M2=steel('slab',(.30,.325,.385),.30,.45,1.,1.,(.31,.17)); M3=steel('wall',(.70,.74,.80),.20,.2,.4,1.,(.1,.4)); LL=door('L',M1,M2,M3,4.45,12.6,1.0); RR=door('R',M1,M2,M3,4.45,12.6,1.0)
FL=-4.35; JX=10.6
CAM=cam((0,-1.2,24),26.4,24.,(0,.0))
import bmesh
def solid(name,x0,x1,y0,y1,z0,z1,mat,bev=.06):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts: v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
    bm.to_mesh(me); o=bpy.data.objects.new(name,me); me.materials.append(mat); C.objects.link(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
MF=steel('frame',(.26,.28,.33),.34,.3,1.2,1.,(.6,.2)); MW=steel('wallp',(.13,.14,.165),.46,.1,1.4,1.3,(.2,.7))
m=bpy.data.materials.new('floor'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.030,.034,.042,1); tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.55; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.62; L.new(tc.outputs['Object'],n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.36; r.inputs[2].default_value=.66; r.inputs[3].default_value=.09; r.inputs[4].default_value=.30; L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
solid('floor',-40,40,FL-1,FL,-1.05,40,m,0)
for q in (.66,.86): solid('rail',-JX,JX,FL,FL+.035,q-.03,q+.03,M3,.01)
for sg in (-1,1):
    a=lambda p,q:(min(sg*p,sg*q),max(sg*p,sg*q))
    solid('jamb',*a(JX,JX+1.15),FL,5.2,-.2,1.55,MF,.12); solid('rib',*a(JX+1.15,JX+1.42),FL,5.2,-.2,1.15,M2,.05)
    for k in range(4): solid('wp',*a(JX+1.46+k*2.6,JX+3.96+k*2.6),FL,5.2,-.2,.95,MW,.10)
    for k in range(7): solid('bolt',*a(JX+.44,JX+.70),-3.6+k*1.25,-3.34+k*1.25,1.5,1.66,M3,.05)
solid('lintel',-JX-1.05,JX+1.05,4.42,6,-.2,1.6,MF,.12)
strip=solid('lamp',-JX+.4,JX-.4,4.30,4.40,.95,1.25,emit('lamp',(.80,.91,1.),5.5),0)                                                # work light under the lintel, washes down the faces of the doors
ph=bpy.data.images.load(os.path.abspath(D+'../../../第一幕/画面/机房_2026.jpg')); PW=22.6; k=PW/ph.size[0]; mt=bpy.data.materials.new('hall'); mt.use_nodes=True; N,L=mt.node_tree.nodes,mt.node_tree.links; N.clear(); ti=N.new('ShaderNodeTexImage'); ti.image=ph; em=N.new('ShaderNodeEmission'); em.inputs[1].default_value=2.4; ot=N.new('ShaderNodeOutputMaterial'); L.new(ti.outputs[0],em.inputs[0]); L.new(em.outputs[0],ot.inputs[0]); uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],ti.inputs[0])
x0_,x1_=-1373*k,(ph.size[0]-1373)*k; y1_,y0_=-1.2+753*k,-1.2-(ph.size[1]-753)*k; me=bpy.data.meshes.new('hall'); me.from_pydata([(x0_,y0_,-1.1),(x1_,y0_,-1.1),(x1_,y1_,-1.1),(x0_,y1_,-1.1)],[],[(0,1,2,3)]); l=me.uv_layers.new()
for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=q
me.materials.append(mt); hall=bpy.data.objects.new('hall',me); C.objects.link(hall)
HL=area((0,3.4,-1.0),(0,-4.2,10),8,3000,(.86,.94,1.),1.4); HL.visible_glossy=False; hall.visible_shadow=False
KEY=area((9,17,22),(0,-1,0),6,4200,(.84,.93,1.)); area((-24,3,16),(-4,-1,0),7,900,(.35,.52,1.)); w.node_tree.nodes['Background'].inputs[1].default_value=.08
def card(st,polys,z,loc=(0,0)):
    m=emit('cd',(.78,.90,1.),st); c=bpy.data.curves.new('cd','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'
    for q in polys:
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        for i,(x,y) in enumerate(q): s.points[i].co=(-x,y,0,1)
    o=bpy.data.objects.new('cd',c); o.location=(*loc,z); o.rotation_euler=(0,math.pi,0); c.materials.append(m); o.visible_camera=False; C.objects.link(o)
card(2.1,[[(-26,1.5),(-26,6.4),(26,7.6),(26,1.1)]],13.); card(.10,[[(-30,-4),(-30,17),(30,17),(30,-4)]],14.)
def setup(gap,push=0.,only='',**k_):
    g=gap/200; LL.location.x=-g; RR.location.x=g; off=bool(only); hall.hide_render=gap<2 or off; HL.data.energy=3000*min(1.,gap/900.); CAM.location.z=24-float(push)
    for o in C.objects:
        if o.type=='LIGHT' or o.name.split('.')[0] in('cd','lamp'): o.hide_render=off or (o is HL and gap<2)
    w.node_tree.nodes['Background'].inputs[1].default_value=0 if off else .08
    for e_,m_ in GL: e_.inputs[1].default_value=2.2 if only=='text' else .03
