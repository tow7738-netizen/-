# the red sheep again: same character and poses, real fleece. usage: wool.py POSE PX SPP OUT
import sys
DIR='/tmp/claude-0/s/443593285530/scratchpad/bl/';SV=sys.argv[:];POSE,PX,SP,OP=SV[1],int(SV[2]),int(SV[3]),SV[4]
sys.argv=['film.py','none','100','1','x']
src=open(DIR+'film.py').read().split("TOP=BH+")[0];exec(src)
K=385.;G=lambda x,y,d=0.:Vector((x/K,d,-y/K))
# ellipsoids in sprite pixels: cx,cy,depth, rx,ry,rz, roll(deg)
PZ={
's':dict(body=[(318,440,0,178,142,130,0),(225,450,0,105,128,118,0),(430,430,0,112,135,118,0),(415,330,0,120,110,98,-35)],neck=(478,250,0,92,110,88,-20),head=(590,232),hr=0,cap=(508,138),ear=(455,262),tail=(146,372),legs=[]),
'1':dict(body=[(345,392,0,185,130,126,-14),(245,418,0,112,112,112,0),(455,372,0,118,118,112,0)],neck=(480,270,0,95,100,86,-20),head=(594,272),hr=4,cap=(492,160),ear=(455,300),tail=(122,334),legs=[((505,455,-70),(655,508,-76)),((555,420,60),(690,448,66)),((235,480,-70),(92,548,-76)),((190,440,60),(62,482,66))]),
'0':dict(body=[(345,395,0,182,140,128,10),(240,370,0,112,120,112,0),(455,410,0,116,118,112,0)],neck=(480,285,0,95,105,88,-20),head=(594,272),hr=4,cap=(482,150),ear=(450,296),tail=(124,284),legs=[((250,505,-70),(318,606,-76)),((480,490,-70),(432,566,-76)),((350,510,60),(372,578,66)),((500,480,60),(468,560,66))]),
'2':dict(body=[(322,396,0,188,132,126,-36),(250,455,0,112,110,110,0),(415,305,0,118,118,112,0)],neck=(465,195,0,92,98,86,-35),head=(588,172),hr=-16,cap=(458,98),ear=(430,232),tail=(134,360),legs=[((505,385,-70),(665,350,-76)),((560,345,60),(696,286,66)),((275,535,-70),(202,630,-76)),((215,505,60),(134,568,66))])}
def ell(L):return [((x/K,d/K,-y/K),(rx/K,rz/K,ry/K),(0,r*q,0)) for x,y,d,rx,ry,rz,r in L]
wool=felt('#a8382b','wl',.30);wool.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(1,.66,.54,1);sk=felt('#6e352c','sk',.16);er=felt('#5a2822','er',.16);th=N('th');th.set(Base_Color=hexc('#1a0d0b'),Roughness=.95,Specular_IOR_Level=.05)
hf=N('hf_');hf.set(Base_Color=hexc('#2a1411'),Roughness=.55)
if POSE.startswith('L'):
    i=int(POSE[1]);w0=1-.08*(i%2);o=lathe('leg',[(0,.2),(.082*w0,.2),(.074*w0,-.05),(.062*w0,-.16),(.060*w0,-.24),(.064*w0,-.265),(0,-.267)],None,sk,40);lathe('hoof',[(0,-.255),(.063*w0,-.26),(.071*w0,-.315),(.066*w0,-.338),(.05,-.344),(0,-.344)],None,hf.m,40)
    P,Q=surf(o,26000);strands('lf',P,Q,.026,.0009,None,sk,curl=.8,lay=.8,pts=4);W_,H_=73,150;CX,CZ=0,-.344+71/K
else:
    Z=PZ[POSE];a=Z['hr']*q;hx,hy=Z['head'];SK=24
    base=[(x,y,d,rx-SK,ry-SK,rz-SK,ro) for x,y,d,rx,ry,rz,ro in Z['body']+[Z['neck']]]
    b0=blob('b0',ell(base),None,wool,.03,8);P,Q=surf(b0,420);kp=[]
    for i in range(len(P)):
        if Q[i][1]<.5 and all(np.linalg.norm(P[i]-P[j])>.19 for j in kp):kp.append(i)
    bp=[((P[i]-Q[i]*.045)[0],(P[i]-Q[i]*.045)[1],(P[i]-Q[i]*.045)[2],rng.uniform(.095,.14)) for i in kp];bpy.data.objects.remove(b0)
    body=blob('body',ell(base)+[((x,y,z),(r_,r_,r_),(0,0,0)) for x,y,z,r_ in bp],None,wool,.020,4)
    def clear(P,cap=False):   # keep the face open
        X=P[:,0]*K-hx;Y=-P[:,2]*K-hy;u=X*math.cos(a)+Y*math.sin(a);v=-X*math.sin(a)+Y*math.cos(a)
        return ~((((u-34)/112)**2+((v-4)/96)**2<1)) if not cap else ~((u>-62)&(v>-50))
    P,Q=surf(body,3000);f=(Q[:,1]<.35)&clear(P);locks(P[f],Q[f],None,wool,L=.125,R=.026,turns=1.8,per=40,rad=.0011)
    P,Q=surf(body,90000);f=(Q[:,1]<.4)&clear(P);strands('under',P[f],Q[f],.085,.0009,None,wool,curl=1.2,lay=.5,pts=5)
    def fleece(nm,L,n,l,cp=False):
        t=blob(nm,ell(L),None,wool,.018,5);P,Q=surf(t,n);f=clear(P,cp) if cp else P[:,0]>-9;locks(P[f],Q[f],None,wool,L=l,R=.022,turns=1.7,per=36,rad=.0011);P,Q=surf(t,n*26);f=clear(P,cp) if cp else P[:,0]>-9;strands(nm+'u',P[f],Q[f],.06,.0009,None,wool,curl=1.2,lay=.5,pts=5)
    x,y=Z['tail'];fleece('tail',[(x+2,y,0,42,40,40,0)],200,.085)
    cx,cy=Z['cap']
    R2=lambda u,v:(hx+u*math.cos(a)-v*math.sin(a),hy+u*math.sin(a)+v*math.cos(a))
    fleece('cap',[(cx-2,cy+4,0,56,40,62,Z['hr']-8),(cx+46,cy+12,0,34,28,48,Z['hr']+12),(cx-38,cy+34,0,46,44,58,0)],640,.080,True)
    def he(u,v,rx,ry,rz,ro=0):X_,Y_=R2(u,v);return(X_,Y_,0,rx,ry,rz,Z['hr']+ro)
    hd=blob('head',ell([he(0,0,92,86,84),he(60,-8,54,50,56,14),he(-46,-12,66,70,74)]),None,sk,.012,14);P,Q=surf(hd,60000);strands('hf',P,Q,.032,.0008,None,sk,curl=1.1,lay=.62,pts=4)
    bpy.context.view_layer.update()
    def on(u,v,out=.010):
        X_,Y_=R2(u,v);p0=G(X_,Y_);ok,p,n,_=hd.ray_cast(Vector((p0.x,-2,p0.z)),Vector((0,1,0)));return tuple(p+n*out) if ok else(p0.x,-.1,p0.z)
    tube('eye',[on(-10+22*math.cos(t),-6-25*math.sin(t),.024) for t in np.linspace(math.pi*1.02,-.02*math.pi,14)],.0185,None,th.m)
    tube('mouth',[on(58+u*38,18+13*math.sin(u*math.pi)-u*10,.014) for u in np.linspace(0,1,9)],.0085,None,th.m)
    tube('nose',[on(76+u*22,-28+u*8-4*math.sin(u*3.14),.014) for u in np.linspace(0,1,6)],.0068,None,th.m)
    ex,ey=Z['ear'];e=blob('ear',[((0,0,0),(.098,.036,.172),(0,0,0))],None,er,.010,6);e.location=(ex/K,-.475,-ey/K);e.rotation_euler=(-.10,(42+Z['hr']*.7)*q,0);P,Q=surf(e,14000);g=strands('ef',P,Q,.024,.0009,None,er,curl=.7,lay=.8,pts=4);g.location=e.location;g.rotation_euler=e.rotation_euler
    for (x0,y0,d0),(x1,y1,d1) in Z['legs']:
        x1+=(x1-x0)*.10;y1+=(y1-y0)*.10
        A_,B_=G(x0,y0,d0/K),G(x1,y1,d1/K);n=14;V=(B_-A_);ln=V.length;pr=[(0,-.02)]+[(.080,0),(.068,ln*.35),(.058,ln*.65),(.056,ln-.10),(.060,ln-.07),(0,ln-.068)]
        o=lathe('leg',pr,None,sk,32);o.location=A_;o.rotation_euler=V.to_track_quat('Z','Y').to_euler();h_=lathe('hoof',[(0,ln-.085),(.060,ln-.08),(.066,ln-.03),(.060,ln-.006),(.045,ln),(0,ln)],None,hf.m,32);h_.location=A_;h_.rotation_euler=o.rotation_euler;P,Q=surf(o,26000);g=strands('lf',P,Q,.030,.0009,None,sk,curl=.8,lay=.8,pts=4);g.location=o.location;g.rotation_euler=o.rotation_euler
    W_=H_=768;CX,CZ=384/K,-384/K
def area(loc,tg,sz,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=e;l.color=c;o=add('a',l);o.location=loc;o.rotation_euler=(Vector(loc)-Vector(tg)).to_track_quat('Z','Y').to_euler()
T_=(CX,0,CZ);area((CX-2.6,-3.2,CZ+3.6),T_,1.5,430,(1,.93,.83));area((CX+3.5,-3,CZ+.6),T_,3,85,(1,.80,.68));area((CX+1.5,2.6,CZ+2.6),T_,1.6,190,(1,.86,.70))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.86,.76,1);w.node_tree.nodes['Background'].inputs[1].default_value=.62
c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(W_,H_)/K;o=add('cam',c);o.location=(CX,-8,CZ);o.rotation_euler=(math.pi/2,0,0);S.camera=o
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.samples=SP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.max_bounces=5;S.cycles_curves.shape='RIBBONS';S.render.film_transparent=True
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=int(W_*PX/768),int(H_*PX/768),100
S.view_settings.view_transform='Standard';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=OP;bpy.ops.render.render(write_still=True)
