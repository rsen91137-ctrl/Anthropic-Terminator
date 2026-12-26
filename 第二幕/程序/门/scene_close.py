# telephoto view, the camera square on to the seam: same set-up as the film's plate shot
M1=steel('plate',(.56,.60,.66),.25,.50,1.); M2=steel('slab',(.30,.325,.385),.30,.5,1.,1.,(.31,.17)); M3=steel('wall',(.70,.74,.80),.20,.2,.4,1.,(.1,.4)); LL=door('L',M1,M2,M3); RR=door('R',M1,M2,M3)
DST=46.; cam(((960-1058)/100,0,DST),19.2,DST)
def card(name,st,polys,z=15.,rot=(0,math.pi,0),loc=(0,0),col=(.80,.92,1.)):
    m=emit(name,col,st); c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'
    for q in polys:
        s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        for i,(x,y) in enumerate(q): s.points[i].co=(-x,y,0,1)
    o=bpy.data.objects.new(name,c); o.location=(*loc,z); o.rotation_euler=rot; c.materials.append(m); o.visible_camera=False; C.objects.link(o); return o
card('fill',.17,[[(-22,-15),(-22,15),(22,15),(22,-15)]],15.5)
BAND=card('band1',3.0,[[(-19,-9.2),(-19,-3.9),(17,9.0),(17,6.3)]]); B2=card('band2',.95,[[(3.2,10),(5.2,10),(-9.4,-13),(-12.0,-13)]],15.1)
R_=(0,-math.pi/2,0)
for y0,y1,st in ((-15,-8,2.2),(-8,-2.5,4.6),(-2.5,3,2.1),(3,8,1.15),(8,14,2.4)): card('right',st,[[(-3.4,y0),(3.4,y0),(3.4,y1),(-3.4,y1)]],8.6,R_,(21,0))
T_=(math.pi/2,0,0)
for x0,x1,st in ((-15,-6,1.3),(-6,-1,3.6),(-1,4,1.9),(4,9,3.0),(9,15,1.2)): card('topc',st,[[(-x0,-3),(-x1,-3),(-x1,3),(-x0,3)]],7.6,T_,(0,18))
area((26,22,15),(0,0,0),3.2,5200,(.93,.97,1.)); area((-34,-14,9),(-3,0,0),6,420,(.40,.56,1.))
back=bpy.data.objects.new('b',bpy.data.meshes.new('b')); back.data.from_pydata([(-12,-6,-9),(12,-6,-9),(12,6,-9),(-12,6,-9)],[],[(0,1,2,3)]); back.data.materials.append(emit('back',(.35,.55,1.),1.6)); back.visible_camera=False; C.objects.link(back)
REDM=emit('red',(1.,1.,1.),1.); RED_=curve('redfloor',[SL],.002,0,0,.006,REDM); RED_.parent=RR; RED_.hide_render=True
def setup(gap,band=0.,only='',**k):
    g=gap/200; LL.location.x=-g; RR.location.x=g; back.hide_render=gap<4 or bool(only); BAND.location.x=float(band); RED_.hide_render=only!='red'
    for o in C.objects:
        if (o.type=='LIGHT') or (o.type=='CURVE' and o.name.split('.')[0] in('fill','band1','band2','right','topc')): o.hide_render=bool(only)
    w.node_tree.nodes['Background'].inputs[1].default_value=0 if only else .16
    for e_,m_ in GL: e_.inputs[1].default_value=3.0 if only=='text' else 0. if only=='red' else .03
    REDM.node_tree.nodes['Emission'].inputs[1].default_value=3.0
