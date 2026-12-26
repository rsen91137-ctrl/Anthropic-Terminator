# The promise on steel: two leaves held apart by two amber keys. usage: plate.py SCALE SPP pass:frame[,frame...] ...   passes: S steel (lights coded by channel), L lamps (coded by channel), G flying glass (own colours)
import warnings; warnings.filterwarnings('ignore')
import bpy,bmesh,math,sys,os,time,json,numpy as np
from mathutils import Vector,Euler,Matrix
SC,SPP=float(sys.argv[1]),int(sys.argv[2]); JOBS=sys.argv[3:]; D=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,D)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
from state import *                                                         # EM, GAP0, SX (seam), leaf text layout, camera path, lamp timing: shared with the compositor
# ---------- materials
TEX=bpy.data.images.load(D+'steel.png'); TEX.colorspace_settings.name='Non-Color'
def math_(N,L,op,a,b_):
    k=N.new('ShaderNodeMath'); k.operation=op
    for i,v in enumerate((a,b_)):
        if isinstance(v,(int,float)): k.inputs[i].default_value=v
        else: L.new(v,k.inputs[i])
    return k.outputs[0]
def steel(name,base,rough,an=.6,streak=1.,scale=1.,off=(0,0),vert=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Anisotropic'].default_value=an
    tg=N.new('ShaderNodeCombineXYZ'); tg.inputs[1 if vert else 0].default_value=1; L.new(tg.outputs[0],b.inputs['Tangent']); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/20/scale,1/10/scale,1); mp.inputs['Location'].default_value=(.5+off[0],.5+off[1],0)
    if vert: mp.inputs['Rotation'].default_value=(0,0,math.pi/2)
    L.new(tc.outputs['Object'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=TEX; L.new(mp.outputs[0],t.inputs[0]); sp=N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],sp.inputs[0])
    L.new(math_(N,L,'ADD',math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',sp.outputs[1],.5),.5*streak),rough),b.inputs['Roughness'])
    tn=math_(N,L,'ADD',math_(N,L,'MULTIPLY',math_(N,L,'SUBTRACT',math_(N,L,'MULTIPLY',sp.outputs[0],2.),1.),streak),1.); mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=(base,)*3; L.new(tn,mx.inputs['Scale']); L.new(mx.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12*streak; bp.inputs['Distance'].default_value=.02*scale; L.new(sp.outputs[2],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def emitm(name,col=(1,1,1),st=1.,tex=None,ch=2,k=1.,two=False):                  # lamp material; tex: picture whose blue channel is the light coming through
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; o=N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0],o.inputs[0]); return m
def objmesh(name,V,F_,mat,smooth=False,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F_); me.update(); [me.materials.append(m) for m in (mat if isinstance(mat,(list,tuple)) else [mat])]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.parent=parent; return o
def curve(name,polys,ext,bev,res,z,mat,off=None,parent=None,smooth=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=res; c.offset=-bev if off is None else off
    for q in polys:
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; s.use_smooth=smooth
        for i,(x,y) in enumerate(q): s.points[i].co=(x,y,0,1)
    o=bpy.data.objects.new(name,c); o.location.z=z; c.materials.append(mat); C.objects.link(o); o.parent=parent; return o
def rect(a,b,c,d): return [(a,c),(b,c),(b,d),(a,d)]
def rrect(a,b,c,d,r,n=7):
    P=[]
    for cx,cy,a0 in ((b-r,d-r,0),(a+r,d-r,90),(a+r,c+r,180),(b-r,c+r,270)): P+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cy+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return P
def ring(cx,cy,r,n,a0=0.): return [(cx+r*math.cos(2*math.pi*i/n+a0),cy+r*math.sin(2*math.pi*i/n+a0)) for i in range(n)]
FACE=steel('face',.60,.27,.55,1.); RAISE=steel('raise',.66,.22,.55,.9,1.,(.31,.17)); WALL=steel('wall',.72,.24,.2,.4,1.,(.1,.4)); DARK=steel('dark',.20,.42,.4,1.,1.,(.2,.6)); EDGE=steel('edge',.62,.26,.6,.9,.7,(.4,.2),True); BOLT=steel('bolt',.70,.20,.2,.5,.5,(.6,.3)); BADGE=steel('badge',.92,.17,.3,.5,.8,(.7,.1)); PIT=steel('pit',.10,.5,0.,.5)
BLACK=bpy.data.materials.new('black'); BLACK.use_nodes=True; BLACK.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.012,.012,.014,1); BLACK.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
# ---------- one leaf; its closing edge is at x = 0
GL=json.load(open(D+'glyphs.json')); LAMPS={}; BOLTS=[]
def bolt(x,y,z,r,parent):
    a=(x*7.3+y*3.1)%1.05; curve('bolt',[ring(x,y,r,32),ring(x,y,r*.46,6,a)],.050,.030,3,z+.085,BOLT,parent=parent,smooth=False); curve('washer',[ring(x,y,r*1.36,32)],.006,.012,2,z+.014,WALL,parent=parent); objmesh('hole',[(*p,z+.05) for p in ring(x,y,r*.6,12)],[tuple(range(12))],PIT,parent=parent)
def leaf(side):
    e=bpy.data.objects.new('leaf'+side,None); C.objects.link(e); L=side=='L'; far=15.; sg=-1 if L else 1; q=lambda a,b,c,d: rect(-b,-a,c,d) if L else rect(a,b,c,d)
    holes=[]
    for ch,x0 in layout(side):
        g=GL[ch]; holes+=[[(x0+x*EM,y*EM) for x,y in p] for p in g['p']]
        xs=[x0+g['x'][0]*EM-.05,x0+g['x'][1]*EM+.05]; ob=objmesh('lamp'+side+ch,[(xs[0],-.68*EM,-.205),(xs[1],-.68*EM,-.205),(xs[1],.68*EM,-.205),(xs[0],.68*EM,-.205)],[(0,1,2,3)],emitm('lamp'+side+ch,(0,0,1),0.),parent=e); LAMPS[side+ch]=ob
    curve('sheet'+side,[q(.02,far,-BAND,BAND)]+holes,.085,.008,1,-.094,FACE,0.,parent=e)                       # front sheet with the letters cut right through
    curve('slab'+side,[q(.0,far,-6.5,6.5)],.50,.05,3,-.765,EDGE,parent=e)                                       # heavy body behind it
    for y0,y1 in ((BAND,6.5),(-6.5,-BAND)):                                                                    # thicker cheeks above and below, sloped towards the band
        a,b=(y0-.0,y1); curve('cheek'+side,[q(.0,far,a,b)],.05,.10,4,.02,RAISE,parent=e)
        yb=BAND+.42 if y0>0 else -BAND-.42
        for k in range(10): bolt(sg*(.55+k*1.55),yb,.17,.155,e)
    curve('lip'+side,[q(.0,.10,-BAND,BAND)],.05,.045,3,-.045,RAISE,parent=e)                                   # the closing edge itself
    for y in (BAND+.86,-BAND-.86): curve('groove'+side,[q(.3,far,y-.02,y+.02)],.004,0,0,.176,PIT,0.,parent=e)
    if L:                                                                                                      # maker's badge: the A\ of the gate in act two, small
        u=.0475; P=lambda p:(BX+p[0]*u,BY-(p[1]-3.541)*u); sx=5.45; A_out=[P(p) for p in [(6.6959,3.541),(0,20.459),(3.7442,20.459),(5.1135,16.9063),(12.1187,16.9063),(13.488,20.459),(17.2322,20.459),(10.5363,3.541)]]; A_in=[P(p) for p in [(6.3247,13.7642),(8.6161,7.8186),(10.9075,13.7642)]]; SL=[P(p) for p in [(13.6323+sx,3.541),(17.3041+sx,3.541),(24+sx,20.459),(20.3283+sx,20.459)]]
        curve('badge',[A_out,A_in],.055,.022,3,.075,BADGE,parent=e); curve('badge2',[SL],.055,.022,3,.075,BADGE,parent=e)
    return e
LL,RR=leaf('L'),leaf('R')
# ---------- the channel between them
curve('floor',[rect(-16,16,-7,7)],.05,0,0,-2.4,DARK,0.)
CAS=bpy.data.objects.new('cassette',None); C.objects.link(CAS); CAS.location.x=SX
for i in range(-9,10): curve('rib',[rect(-3.2,3.2,i*.62-.05,i*.62+.05)],.03,.03,2,-2.25,DARK,parent=CAS)
KX=(-(KW+KG)/2,(KW+KG)/2)
curve('tray',[rrect(-2.36,2.36,-KH/2-.42,KH/2+.42,.16)]+[rrect(x-KW/2-.03,x+KW/2+.03,-KH/2-.03,KH/2+.03,.15) for x in KX],.10,.035,3,-1.55,RAISE,parent=CAS)
for x in KX: curve('bezel',[rrect(x-KW/2-.12,x+KW/2+.12,-KH/2-.12,KH/2+.12,.20),rrect(x-KW/2-.015,x+KW/2+.015,-KH/2-.015,KH/2+.015,.13)],.10,.03,3,-1.33,WALL,parent=CAS)
for x in (-2.14,0,2.14):
    for y in (KH/2+.26,-KH/2-.26): bolt(x,y,-1.42,.09,CAS)
# ---------- the two keys: thick moulded lenses with a painted character
def lens(name,png):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/KW,1/KH,1); mp.inputs['Location'].default_value=(.5,.5,0); L.new(tc.outputs['Object'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+png); t.image.colorspace_settings.name='Non-Color'; t.extension='EXTEND'; L.new(mp.outputs[0],t.inputs[0]); sp=N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],sp.inputs[0])
    b.inputs['Base Color'].default_value=(.05,.05,.05,1); b.inputs['Roughness'].default_value=.10; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.04; b.inputs['IOR'].default_value=1.55
    L.new(math_(N,L,'ADD',math_(N,L,'MULTIPLY',sp.outputs[2],.25),.10),b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.03; L.new(sp.outputs[1],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Emission Color'].default_value=(0,0,0,1); mu=N.new('ShaderNodeVectorMath'); mu.operation='SCALE'; mu.inputs[0].default_value=(0,0,0); L.new(sp.outputs[0],mu.inputs['Scale']); L.new(mu.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.; return m,mu
KEYS=[]
for i,x in enumerate(KX):
    m,mu=lens(f'K{i+1}',f'K{i+1}.png'); o=curve(f'key{i+1}',[rrect(-KW/2,KW/2,-KH/2,KH/2,.13)],.74,.075,5,-.49,m,parent=CAS); o.location.x=x; KEYS.append((o,mu))
# ---------- light: cards behind the camera, coded by channel for the steel pass: red = standing light, green = the moving band, blue = gun flash
CARDS=[]; CODE={}
def card(name,st,polys,z,ch,rot=(0,math.pi,0),loc=(0,0)):
    col=[0,0,0]; col[ch]=1; m=emitm(name,col,st); c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'
    for q in polys:
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        for i,(x,y) in enumerate(q): s.points[i].co=(-x,y,0,1)
    o=bpy.data.objects.new(name,c); o.location=(*loc,z); o.rotation_euler=rot; c.materials.append(m); o.visible_camera=False; C.objects.link(o); CARDS.append(o); return o
card('fill',.16,[rect(-24,24,-16,16)],16.5,0)
card('streak',2.1,[[(-19,-9.2),(-19,-5.4),(17,8.4),(17,6.3)]],16.0,0); card('streak2',.8,[[(3.2,12),(5.2,12),(-9.4,-14),(-12.0,-14)]],16.1,0)
BND=card('band',4.2,[[(-1.3,-16),(1.9,-16),(4.4,16),(1.2,16)],[(2.6,-16),(3.1,-16),(5.6,16),(5.1,16)]],15.6,1)
R_=(0,-math.pi/2,0)
for y0,y1,st in ((-15,-8,2.0),(-8,-2.5,4.2),(-2.5,3,1.9),(3,8,1.05),(8,14,2.2)): card('right',st,[[(-3.4,y0),(3.4,y0),(3.4,y1),(-3.4,y1)]],9.0,0,R_,(21,0))
T_=(math.pi/2,0,0)
for x0,x1,st in ((-17,-6,1.6),(-6,-1,4.2),(-1,4,2.2),(4,9,3.4),(9,17,1.5)): card('top',st,[[(-x0,-3),(-x1,-3),(-x1,3),(-x0,3)]],7.6,0,T_,(0,18))
def area(loc,to,sz,pw,ch):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=l.size_y=sz; l.energy=pw; c=[0,0,0]; c[ch]=1; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); CARDS.append(o); return o
area((26,22,15),(0,0,0),3.2,5200,0); area((-34,-14,9),(-3,0,0),6,420,0); FLASH=area((9.5,-6.5,17),(SX,0,0),1.6,5200,2)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']
c=bpy.data.cameras.new('c'); c.sensor_width=36; CAM=bpy.data.objects.new('c',c); C.objects.link(CAM); S.camera=CAM; c.clip_end=500; TGT=bpy.data.objects.new('t',None); C.objects.link(TGT)
# ---------- render settings
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.06; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=4; S.cycles.glossy_bounces=3; S.cycles.diffuse_bounces=1; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.render.resolution_x=int(1920*SC); S.render.resolution_y=int(802*SC); S.render.resolution_percentage=100; S.render.film_transparent=True; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'; S.render.use_persistent_data=True
if os.environ.get('THREADS'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['THREADS'])
if os.path.exists(D+'glass.py'): exec(open(D+'glass.py').read())
def pose(t):
    loc,to,wid=camera(t); CAM.location=loc; d=(Vector(to)-Vector(loc)); z=(-d).normalized(); x=Vector((0,1,0)).cross(z).normalized(); y=z.cross(x); CAM.rotation_euler=Matrix((x,y,z)).transposed().to_euler(); c.lens=36*d.length/wid; BND.location.x=band(t); mv=136<=t<144
    for o,sg in ((LL,-1),(RR,1)):
        o.animation_data_clear(); o.location.x=SX+sg*gap(t)/2
        if mv:
            for q,fr in ((max(t-.35,136),0),(t+.35,2)): o.location.x=SX+sg*gap(q)/2; o.keyframe_insert('location',frame=fr)
    S.render.use_motion_blur=mv; S.render.motion_blur_shutter=1.
def setup(p,t):
    S.cycles.samples=SPP*(2 if 136<=t<144 else 1); S.cycles.max_bounces,S.cycles.glossy_bounces,S.cycles.transmission_bounces=(8,4,8) if p=='G' else (4,3,0); pose(t); k1,k2=keys_there(t)
    for (o,mu),k in zip(KEYS,(k1,k2)): o.hide_render=not k
    ext=p in('S','G'); [setattr(o,'hide_render',not ext) for o in CARDS]; BG.inputs[0].default_value=(1,0,0,1) if p=='S' else (.10,.16,.34,1); BG.inputs[1].default_value={'S':.035,'L':0.,'G':.16}[p]
    tx=letters(t) if p=='L' else {}
    for n,o in LAMPS.items(): o.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value=3.*tx.get(n,0.)
    for i,(o,mu) in enumerate(KEYS): mu.inputs[0].default_value=((3.2,0,0) if i==0 else (0,3.2,0)) if p=='L' else (0,0,0)
    for o in CARDS:                                                          # channel-coded light for the steel pass, plain white light for the glass
        if o.name not in CODE: CODE[o.name]=tuple(o.data.color) if o.type=='LIGHT' else tuple(o.data.materials[0].node_tree.nodes['Emission'].inputs[0].default_value)
        c_=CODE[o.name] if p!='G' else ((.80,.92,1.,1) if o.type!='LIGHT' else (.93,.97,1.)); k=1. if p!='G' or CODE[o.name][2]<.5 else .35
        if o.type=='LIGHT': o.data.color=tuple(x*k for x in c_[:3])
        else: o.data.materials[0].node_tree.nodes['Emission'].inputs[0].default_value=c_
    if 'glass_setup' in globals(): glass_setup(p,t)
for j in JOBS:
    p,fr=j.split(':')
    for t in fr.split(','):
        t0=time.time(); setup(p,float(t)); n=f'{p}{float(t):05.1f}'.replace('.0',''); S.render.filepath=D+'out/'+n+'.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(S.render.filepath,check_existing=False); a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); np.save(D+'out/'+n+'.npy',a.reshape(im.size[1],im.size[0],4)[::-1].astype(np.float16)); bpy.data.images.remove(im); os.remove(S.render.filepath); print('RENDERED',n,round(time.time()-t0,1),'s',flush=True)
