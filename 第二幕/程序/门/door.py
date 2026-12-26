# Two real steel doors, modelled and lit like the closing plates in the 1991 teaser. usage: door.py MODE SCALE SPP name:gap[:key=val...] ...
import warnings; warnings.filterwarnings('ignore')
import bpy, math, sys, os, time, numpy as np
MODE,SC,SPP=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); JOBS=sys.argv[4:]; D=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
# ---- letter shapes in picture pixels (1920 x 802), later 100 px = 1 unit, origin at the seam and the middle line
u=28.6; sx=5.45; x0=960-(24+sx)*u/2; y0=(802-16.918*u)/2; SEAM=1058.; P=lambda p:((x0+p[0]*u-SEAM)/100,(401-(y0+(p[1]-3.541)*u))/100)
A_out=[P(p) for p in [(6.6959,3.541),(0,20.459),(3.7442,20.459),(5.1135,16.9063),(12.1187,16.9063),(13.488,20.459),(17.2322,20.459),(10.5363,3.541)]]
A_in=[P(p) for p in [(6.3247,13.7642),(8.6161,7.8186),(10.9075,13.7642)]]
SL=[P(p) for p in [(13.6323+sx,3.541),(17.3041+sx,3.541),(24+sx,20.459),(20.3283+sx,20.459)]]
ES,EY=.80,.92; tr=lambda P_:[(x*ES,y*ES+EY) for x,y in P_]; A_out,A_in,SL=tr(A_out),tr(A_in),tr(SL)
XL,XR,YT,YB=(392-1058)/100*ES,(1528-1058)/100*ES,3.09*ES+EY,-3.09*ES+EY
TS,TY,TG=.56,-3.00,.17
def rect(a,b,c,d): return [(a,c),(b,c),(b,d),(a,d)]
def curve(name,polys,ext,bev,res,z,mat,off=None,flat=False):                      # flat outline with holes, given thickness and a real bevel
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=res; c.offset=-bev if off is None else off
    for q in polys:
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True; s.use_smooth=not flat
        for i,(x,y) in enumerate(q): s.points[i].co=(x,y,0,1)
    o=bpy.data.objects.new(name,c); o.location.z=z; c.materials.append(mat); C.objects.link(o); return o
# ---- steel
TEX=bpy.data.images.load(D+'steel.png'); TEX.colorspace_settings.name='Non-Color'
def steel(name,base,rough,an=.72,streak=1.,scale=1.,off=(0,0)):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Anisotropic'].default_value=an
    tg=N.new('ShaderNodeCombineXYZ'); tg.inputs[0].default_value=1; L.new(tg.outputs[0],b.inputs['Tangent']); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/20/scale,1/10/scale,1); mp.inputs['Location'].default_value=(.5+off[0],.5+off[1],0); L.new(tc.outputs['Object'],mp.inputs[0])
    t=N.new('ShaderNodeTexImage'); t.image=TEX; L.new(mp.outputs[0],t.inputs[0]); sp=N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],sp.inputs[0])
    def mth(op,a,b_):
        k=N.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b_)):
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: L.new(v,k.inputs[i])
        return k.outputs[0]
    L.new(mth('ADD',mth('MULTIPLY',mth('SUBTRACT',sp.outputs[1],.5),.5*streak),rough),b.inputs['Roughness'])
    tn=mth('ADD',mth('MULTIPLY',mth('SUBTRACT',mth('MULTIPLY',sp.outputs[0],2.),1.),streak),1.); mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=base; L.new(tn,mx.inputs['Scale']); L.new(mx.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12*streak; bp.inputs['Distance'].default_value=.02*scale; L.new(sp.outputs[2],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def emit(name,col,st):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; o=N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m
def area(loc,to,sz,pw,col,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sz; l.size_y=sy or sz; l.energy=pw; l.color=col; o=bpy.data.objects.new('a',l); o.location=loc; from mathutils import Vector; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); return o
def cam(loc,lens_w,dist,shift=(0,0),dof=None):
    c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=36*dist/lens_w; c.shift_x,c.shift_y=shift; o=bpy.data.objects.new('c',c); o.location=loc; C.objects.link(o); S.camera=o; c.clip_end=500; return o
GL=[]
def textplate(side,z):                                          # letters cut in the face, light behind them
    A=np.load(D+f'text_{side}.npy'); h,w=A.shape[:2]; im=bpy.data.images.new('tx'+side,w,h,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(A.ravel()); im.update()
    W_,H_=w/200*TS,h/200*TS; pad=40/200*TS; x0=-TG-W_+pad if side=='L' else TG-pad; y0=TY-.38*TS
    me=bpy.data.meshes.new('tx'); me.from_pydata([(x0,y0,z),(x0+W_,y0,z),(x0+W_,y0+H_,z),(x0,y0+H_,z)],[],[(0,1,2,3)]); l=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=q
    m=bpy.data.materials.new('tx'+side); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); t=N.new('ShaderNodeTexImage'); t.image=im; e=N.new('ShaderNodeEmission'); mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(1,1,1,1); L.new(t.outputs[0],mu.inputs[6]); L.new(mu.outputs[2],e.inputs[0]); e.inputs[1].default_value=3.0; tr_=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(t.outputs[1],mx.inputs[0]); L.new(tr_.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L.new(mx.outputs[0],o.inputs[0]); me.materials.append(m); GL.append((e,mu))
    ob=bpy.data.objects.new('tx',me); C.objects.link(ob); return ob
def prism(name,x0,x1,ys,mats):                                  # strip along the closing edge, same slope top and bottom as the plate; ys: list of (y,z) round the section
    n=len(ys); V=[(x,y,z) for x in (x0,x1) for y,z in ys]; Fc=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    import bmesh
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); [me.materials.append(m) for m in mats]
    for p in me.polygons: p.material_index=0 if abs(p.normal.y)>.2 else 1
    o=bpy.data.objects.new(name,me); C.objects.link(o); return o
def door(side,mat,mat2,mat3,ymax=4.6,xo=12.,depth=1.5,wall=.20,text=True):      # one leaf; its closing edge is at x = 0
    e=bpy.data.objects.new('leaf'+side,None); C.objects.link(e); L=side=='L'; a,b=((-xo,0) if L else (0,xo)); r=[]; cut=.012
    r.append(curve('slab'+side,[rect(a,b-cut,ymax,-ymax) if L else rect(cut,b,ymax,-ymax)],depth/2-.03,.03,3,-depth/2,mat2))       # heavy slab, face at z = 0
    if text: r.append(textplate(side,.004))
    sl=.72; ze=.09; hh=(ze+wall)*sl; top=2*hh-.10
    q=[rect(XL,-wall-cut,YT,YB),A_out,A_in] if L else [rect(wall+cut,XR,YT,YB),SL]
    o=curve('wall'+side,q,ze,wall,0,0,mat3,0.,True); o.scale.z=sl; o.location.z=hh-.10; r.append(o)                              # sloping walls of the letters and the plate
    q=[rect(XL,-cut,YT,YB),A_out,A_in] if L else [rect(cut,XR,YT,YB),SL]
    r.append(curve('plate'+side,q,.016,.024,3,top,mat)); zl=top-wall*sl
    x0,x1=(-wall-cut-.05,-cut) if L else (cut,wall+cut+.05)
    r.append(prism('edge'+side,x0,x1,[(YB-wall-.004,-.05),(YB-wall-.004,zl),(YB-.004,top+.002),(YT+.004,top+.002),(YT+wall+.004,zl),(YT+wall+.004,-.05)],(mat3,mat2)))
    for o in r: o.parent=e
    return e
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.04; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=4; S.cycles.glossy_bounces=3; S.cycles.diffuse_bounces=2; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.render.resolution_x=int(1920*SC); S.render.resolution_y=int(802*SC); S.render.resolution_percentage=100; S.render.film_transparent=True; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'; S.render.use_persistent_data=True
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.16,.34,1); w.node_tree.nodes['Background'].inputs[1].default_value=.16
exec(open(D+'scene_'+MODE+'.py').read())
for j in JOBS:
    q=j.split(':'); t0=time.time(); kw=dict(z.split('=') for z in q[2:]); setup(float(q[1]),**kw); S.render.filepath=D+'out/'+q[0]+'.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(S.render.filepath,check_existing=False); a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); np.save(D+'out/'+q[0]+'.npy',a.reshape(im.size[1],im.size[0],4)[::-1].astype(np.float16)); bpy.data.images.remove(im); print('RENDERED',q[0],round(time.time()-t0,1),'s',flush=True)
