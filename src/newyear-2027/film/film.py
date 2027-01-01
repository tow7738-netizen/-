# still-life set: limewashed wall, washed linen, one window. usage: film.py SHOT PCT SPP OUTPREFIX [frames...]
import sys
DIR='/tmp/claude-0/s/443593285530/scratchpad/bl/'
src=open(DIR+'set.py').read().split("exec(open(DIR+'shots.py')")[0].replace("front=white('front.png'),insert=white('insert.png')","front=white('front9.png'),insert=white('insert9.png')")
exec(src)
FR=[float(x) for x in A[4:]] or [0.]
rng=np.random.default_rng(5)
def vnoise(x,y,s,seed):  # smooth value noise on arrays
    r=np.random.default_rng(seed).random((64,64));x=x*s+17.3;y=y*s+9.1;i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:r[a%64,b%64]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v-.5
def linen():
    m=N('linen9');c,_=m.img('linen_c.png',.62);h,_=m.img('linen_h.png',.62);m.l(m.ramp(c,hexc('#7f7464'),hexc('#c3b8a5'),.15,.95),m.b.inputs['Base Color']);m.set(Roughness=.95,Sheen_Weight=.12,Specular_IOR_Level=.15);m.bump(h,.85,.010);return m.m
def lime():
    m=N('lime');tc=m.n('ShaderNodeTexCoord');a=m.n('ShaderNodeTexNoise',Scale=.9,Detail=9,Roughness=.62,Distortion=.9);b=m.n('ShaderNodeTexNoise',Scale=7,Detail=6,Roughness=.7);mp=m.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1.7,1);m.l(tc.outputs['Object'],mp.inputs[0]);m.l(mp.outputs[0],a.inputs[0]);m.l(tc.outputs['Object'],b.inputs[0])
    m.l(m.ramp(a.outputs[0],hexc('#a89f90'),hexc('#c8bfb0'),.3,.72),m.b.inputs['Base Color']);m.set(Roughness=.97,Specular_IOR_Level=.1);x=m.bump(a.outputs[0],.25,.05);m.bump(b.outputs[0],.22,.02,x);return m.m
def table():
    n,k=420,420;X=np.linspace(-7,7,n);Y=np.linspace(-11,4.6,k);x,y=np.meshgrid(X,Y,indexing='ij');w=vnoise(x,y,.6,3)
    z=.055*vnoise(x,y,.55,1)+.020*vnoise(x+w,y*1.3+w,1.7,2)+.007*vnoise(x,y+w,4.2,4)
    for c,ax in[(-2.15,x),(2.05,x),(-1.75,y),(1.9,y),(-5.4,y)]:z+=.018*np.exp(-np.abs(ax-c+.03*vnoise(x,y,1.5,9))/.05)+.02*np.exp(-np.abs(ax-c)/.5)   # creases from the folded cloth
    d=np.maximum(0,np.hypot(np.maximum(0,np.abs(x-.5)-2.0),np.maximum(0,np.abs(y)-1.0)));z=z*np.clip(.16+d*1.1,0,1)
    bm=bmesh.new();V=[[bm.verts.new((X[i],Y[j],z[i,j]-.012)) for j in range(k)] for i in range(n)];L=bm.loops.layers.uv.new()
    for i in range(n-1):
        for j in range(k-1):
            f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]));f.smooth=True
            for l in f.loops:l[L].uv=(l.vert.co.x,l.vert.co.y)
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();add('table',me,None,linen())
# ---------- the sheep: an object, not a character. Madder-dyed curls, charred-oak legs, felt head.
def locks(P,Q,parent,mat,L=.13,R=.021,turns=2.1,per=34,pts=13,rad=.00085):
    n=len(P);a=rng.normal(size=(n,3));t=a-(a*Q).sum(1,keepdims=True)*Q;t/=np.linalg.norm(t,axis=1,keepdims=True);t[:,2]-=.35;t-=(t*Q).sum(1,keepdims=True)*Q;t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(Q,t)
    s=np.linspace(0,1,pts)[None,None,:,None];P,Q,t,b=[v[:,None,None,:] for v in(P,Q,t,b)];l=L*rng.uniform(.7,1.25,(n,1,1,1));ph=rng.uniform(0,6.28,(n,1,1,1));tn=turns*rng.uniform(.75,1.3,(n,1,1,1))*rng.choice([-1,1],(n,1,1,1));rr=R*rng.uniform(.75,1.3,(n,1,1,1))
    ax=P+Q*l*(.62*np.sin(s*1.9))+t*l*(.55*s*s+.12*s);an=ph+tn*6.283*s;off=(t*np.cos(an)+b*np.sin(an))*rr*(.35+.65*s)
    jr=rng.normal(0,1,(n,per,1,3))*R*.36;ja=rng.normal(0,.28,(n,per,1,1));o2=(t*np.cos(an+ja)+b*np.sin(an+ja))*rr*(.35+.65*s)
    out=ax+o2+jr*(.5+.6*s)+rng.normal(0,1,(n,per,pts,3))*.0016;m=n*per
    hc=bpy.data.hair_curves.new('locks');hc.add_curves([pts]*m);hc.attributes['position'].data.foreach_set('vector',out.reshape(-1,3).astype('f4').ravel());ra=hc.attributes.new('radius','FLOAT','POINT') if not hc.attributes.get('radius') else hc.attributes['radius'];ra.data.foreach_set('value',(np.tile(np.linspace(1,.5,pts),m)*rad).astype('f4'));return add('locks',hc,parent,mat)
def oak():
    m=N('oak');tc=m.n('ShaderNodeTexCoord');mp=m.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(14,14,1.6);m.l(tc.outputs['Object'],mp.inputs[0]);a=m.n('ShaderNodeTexNoise',Scale=2.4,Detail=7,Roughness=.65);m.l(mp.outputs[0],a.inputs[0]);m.l(m.ramp(a.outputs[0],hexc('#1d1512'),hexc('#4a3529'),.35,.7),m.b.inputs['Base Color']);m.set(Roughness=.55,Specular_IOR_Level=.35);m.bump(a.outputs[0],.25,.01);return m.m
def lathe(name,prof,parent,mat,seg=48,smooth=True):
    bm=bmesh.new();R=[[bm.verts.new((r*math.cos(6.28318*i/seg),r*math.sin(6.28318*i/seg),z)) for i in range(seg)] for r,z in prof]
    for a,b in zip(R,R[1:]):
        for i in range(seg):bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:f.smooth=smooth
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();return add(name,me,parent,mat)
def ram(loc,yaw,k=1.0,dens=1.0):
    wool=felt('#74261f','w9',.15);wool.node_tree.nodes['Principled BSDF'].inputs['Sheen Tint'].default_value=(1,.62,.52,1);sk=felt('#2b201d','s9',.14);wd=oak();O=empty(None,loc,(0,0,yaw));O.scale=(k,k,k);B=empty(O)
    LEG=.50
    body=blob('body',[((0,0,LEG+.34),(.60,.335,.33),(0,.03,0)),((.30,0,LEG+.42),(.33,.30,.31),(0,0,0)),((-.33,0,LEG+.35),(.31,.32,.32),(0,0,0)),((.47,0,LEG+.56),(.20,.195,.25),(0,.45,0))],B,wool,.03,12)
    P,Q=surf(body,int(2300*dens));locks(P,Q,B,wool)
    P,Q=surf(body,int(60000*dens));strands('under',P,Q,.07,.0008,B,wool,curl=1.1,lay=.6,pts=5)
    tl=blob('tail',[((-.635,0,LEG+.36),(.075,.065,.13),(0,.25,0))],B,wool,.02,4);P,Q=surf(tl,90);locks(P,Q,B,wool,L=.09)
    hx,hz=.60,LEG+.80;HD=empty(B,(hx,0,hz),(0,.50,0))
    hd=blob('head',[((.02,0,.0),(.155,.125,.125),(0,0,0)),((.17,0,-.012),(.135,.088,.088),(0,0,0)),((.265,0,-.018),(.066,.068,.064),(0,0,0))],HD,sk,.011,14);P,Q=surf(hd,int(42000*dens));strands('hf',P,Q,.017,.0008,HD,sk,curl=.7,lay=.82,pts=4)
    P,Q=surf(hd,2600);f=(P[:,0]<.045)&(P[:,2]>-.02)&(P[:,2]>.35*P[:,0]+.01);locks(P[f][:240],Q[f][:240],HD,wool,L=.10)
    nk=blob('neck',[((.53,0,LEG+.70),(.15,.14,.19),(0,.5,0))],B,wool,.02,4);P,Q=surf(nk,330);locks(P,Q,B,wool,L=.11)
    bead=N('bead');bead.set(Base_Color=(.004,.003,.003,1),Roughness=.12)
    bpy.context.view_layer.update()
    for s in(-1,1):
        ok,p,n,_=hd.ray_cast(Vector((.085,s*.5,.022)),Vector((0,-s,0)));bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=.0175);me=bpy.data.meshes.new('eye');bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));e=add('eye',me,HD,bead.m);e.location=p+n*.007
        ear=blob('ear',[((0,s*.115,0),(.050,.135,.016),(0,0,0))],HD,sk,.0075,5);ear.location=(-.035,s*.105,.030);ear.rotation_euler=(-s*.42,.25,-s*.22);P,Q=surf(ear,int(9000*dens));g=strands('ef',P,Q,.016,.0008,HD,sk,curl=.7,lay=.8,pts=4);g.location=ear.location;g.rotation_euler=ear.rotation_euler
    for x,y,tx in[(.30,.165,.05),(.34,-.165,.05),(-.36,.17,-.05),(-.32,-.17,-.05)]:
        l=lathe('leg',[(0,0),(.030,0),(.036,.006),(.037,.03),(.040,.12),(.047,.30),(.052,LEG+.12),(0,LEG+.12)],B,wd,32);l.location=(x+tx,y*1.08,0);l.rotation_euler=(y*.18,-tx*1.5,0)
    return O
# ---------- the jar
def jar(loc,yaw=0,k=1.0):
    J=empty(None,loc,(0,0,yaw));J.scale=(k,k,k);R,H=.50,1.36
    g=N('glass');t=g.t;gb=g.n('ShaderNodeBsdfGlass',IOR=1.47,Roughness=.004);gb.inputs[0].default_value=(.975,.985,.975,1);tr=g.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.94,.93,1);lp=g.n('ShaderNodeLightPath');mx=g.n('ShaderNodeMixShader');ad=g.n('ShaderNodeMath');ad.operation='MAXIMUM';g.l(lp.outputs['Is Shadow Ray'],ad.inputs[0]);g.l(lp.outputs['Is Diffuse Ray'],ad.inputs[1]);g.l(ad.outputs[0],mx.inputs[0]);g.l(gb.outputs[0],mx.inputs[1]);g.l(tr.outputs[0],mx.inputs[2]);g.l(mx.outputs[0],t.nodes['Material Output'].inputs[0])
    o=[(0,0),(R-.09,0),(R-.04,.012),(R-.008,.05),(R,.11),(R,H-.24),(R-.015,H-.16),(R-.05,H-.09),(R-.05,H)];w=.028
    i=[(R-.05-w,H),(R-.05-w,H-.09),(R-.015-w,H-.16),(R-w,H-.24),(R-w,.12),(R-.045,.07),(R-.10,.05),(0,.045)];lathe('glass',o+i,J,g.m,96)
    mk=N('milk');mk.set(Base_Color=hexc('#e9dcc3'),Roughness=.22,Subsurface_Weight=.35,Subsurface_Scale=.08);rr=R-w+.002;lathe('milk',[(0,.047),(R-.10,.052),(R-.045,.072),(rr,.122),(rr,.845),(rr-.012,.838),(0,.838)],J,mk.m,96)
    lb=N('label');im,_=lb.img('label9.png',1,data=False);lb.l(im,lb.b.inputs['Base Color']);lb.set(Roughness=.8,Specular_IOR_Level=.2)
    bm=bmesh.new();L=bm.loops.layers.uv.new();n=40;ra=.62;h0,h1=.20,.66;V=[[bm.verts.new(((R+.004)*math.sin(-ra+2*ra*a/n),-(R+.004)*math.cos(-ra+2*ra*a/n),z)) for z in(h0,h1)] for a in range(n+1)]
    for a in range(n):
        f=bm.faces.new((V[a][0],V[a+1][0],V[a+1][1],V[a][1]));f.smooth=True
        for l,uv in zip(f.loops,[(a/n,0),((a+1)/n,0),((a+1)/n,1),(a/n,1)]):l[L].uv=uv
    me=bpy.data.meshes.new('label');bm.to_mesh(me);bm.free();add('label',me,J,lb.m)
    # paper-cloth cover, pleated under the twine
    cv=N('cover');no=cv.n('ShaderNodeTexNoise',Scale=26,Detail=6);tc=cv.n('ShaderNodeTexCoord');cv.l(tc.outputs['Object'],no.inputs[0]);cv.l(cv.ramp(no.outputs[0],hexc('#d9d3c6'),hexc('#ebe6da'),.3,.7),cv.b.inputs['Base Color']);cv.set(Roughness=.9,Specular_IOR_Level=.15);cv.bump(no.outputs[0],.35,.006)
    Aa,na,nr,rim,dn=.84,420,64,R-.035,.15;rot=.24;pl=rng.uniform(0,6.28,40);amp=rng.uniform(.4,1.2,40);Vv=[]
    th=np.arange(na)/na*2*math.pi;ext=Aa/np.maximum(np.abs(np.cos(th-rot)),np.abs(np.sin(th-rot)))
    fo=np.sum([amp[k]*np.exp(-((((th-pl[k])+math.pi)%(2*math.pi)-math.pi)/.055)**2) for k in range(40)],0)-.55;big=.6*np.sin(3*th+1)+.5*np.sin(5*th+2.2)+.3*np.sin(8*th)
    bm=bmesh.new();rows=[]
    for a in range(nr+1):
        row=[]
        for b in range(na):
            d=a/22*rim if a<=22 else rim+(ext[b]-rim)*(a-22)/(nr-22)
            if d<=rim:r=d;z=H+.018-.02*(1-(d/rim)**2)*.8-.016*(d/rim)**8+.004*math.sin(7*th[b]+d*9)*d
            else:
                e=d-rim
                if e<dn:u=e/dn;r=rim+.022*math.sin(u*3.14)+.014+fo[b]*.013*u;z=H-e
                else:u=e-dn;r=rim+.016+u*.46*(1-.35*u)+fo[b]*(.013+.018*min(1,u/.2))+big[b]*.05*min(1,u/.35);z=H-dn-u*.86+.012*big[b]*min(1,u/.3)
            row.append(bm.verts.new((r*math.sin(th[b]),-r*math.cos(th[b]),z)))
        rows.append(row)
    for a in range(nr):
        for b in range(na):
            try:bm.faces.new((rows[a][b],rows[a+1][b],rows[a+1][(b+1)%na],rows[a][(b+1)%na])).smooth=True
            except ValueError:pass
    bmesh.ops.remove_doubles(bm,verts=rows[0],dist=1e-4);me=bpy.data.meshes.new('cover');bm.to_mesh(me);bm.free();c=add('cover',me,J,cv.m);so=c.modifiers.new('s','SOLIDIFY');so.thickness=.004
    # twine: plied jute with loose fibres
    jt=felt('#9a7a50','jute',.2);PP=[];QQ=[]
    for rd,zz,tl,ph in[(rim+.040,H-dn+.012,.03,0),(rim+.041,H-dn-.018,-.02,2)]:
        for s in range(3):
            T=np.linspace(0,2*math.pi,700);tw=T*62+s*2.094+ph;rr=rd+.0095*np.cos(tw);p=np.c_[rr*np.sin(T),-rr*np.cos(T),zz+.0095*np.sin(tw)+tl*np.sin(T)];tube('ply',[tuple(v) for v in p],.0098,J,jt);PP.append(p);QQ.append(np.c_[np.sin(T),-np.cos(T),0*T])
    P=np.concatenate(PP);Q=np.concatenate(QQ);ix=rng.integers(0,len(P),5200);strands('fz',P[ix],Q[ix],.05,.0006,J,jt,curl=.7,lay=.75,pts=5)
    # kraft tag, symbol in white ink
    tg=N('tag');k_,_=tg.img('kraft.png',.55,coord='Object');sy,_=tg.img('tag9.png',1);mxx=tg.n('ShaderNodeMix');mxx.data_type='RGBA';tg.l(sy,mxx.inputs[0]);tg.l(tg.ramp(k_,hexc('#8a6a48'),hexc('#b8946a'),.3,.7),mxx.inputs[6]);mxx.inputs[7].default_value=hexc('#efe8da');tg.l(mxx.outputs[2],tg.b.inputs['Base Color']);tg.set(Roughness=.85,Specular_IOR_Level=.2);M['tag']=tg.m
    w2,h2=.125,.36;po=rpoly([(-w2,-h2),(w2,-h2),(w2,-.05),(w2-.045,0),(-w2+.045,0),(-w2,-.05)],[.008]*6,3);an=.16;e=empty(J,((rim+.095)*math.sin(an),-(rim+.095)*math.cos(an),H-dn+.035),(math.pi/2-.56,.045,an));sheet('tg',po,e,'tag',(-w2,-h2,2*w2,h2),th=.006,back='kraft')
    hl=[(.012*math.cos(a),.012*math.sin(a)) for a in np.linspace(0,6.283,24,endpoint=False)];bk=N('hole');bk.set(Base_Color=(.02,.014,.01,1));M['hole']=bk.m;x=sheet('hl',hl,e,'hole',th=.001);x.location=(0,-.042,.002);return J
# ---------- light: one window on the left. two light groups, so the sun can move afterwards.
SUN=(28,-64)
def window():
    vl=bpy.context.view_layer
    for g in('sun','sky'):vl.lightgroups.add(name=g)
    l=bpy.data.lights.new('sun','SUN');l.energy=5.2;l.angle=1.1*q;l.color=(1,.87,.70);o=add('sun',l);o.lightgroup='sun';el,az=SUN[0]*q,SUN[1]*q;d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    a=bpy.data.lights.new('win','AREA');a.shape='RECTANGLE';a.size=5;a.size_y=6;a.energy=520;a.color=(.93,.96,1);o=add('win',a);o.lightgroup='sky';o.location=(-7.2,-2.6,4.2);o.rotation_euler=(Vector(o.location)-Vector((.2,0,1.2))).to_track_quat('Z','Y').to_euler()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.86,.88,.92,1);b.inputs[1].default_value=.16;w.lightgroup='sky';vl.use_pass_position=True
TOP=BH+.0005;BY=-16*q
def sc():
    table();w=plane('wall',20,14,lime(),(0,4.6,4.5),(math.pi/2,0,0));window()
anim=lambda f:None
if SHOT in('W','H'):   # wide: the sheep steps up
    sc();box(0,0,0,0,(.30,0,0),BY);O=ram((0,0,0),-24*q,1.12)
    def anim(f):   # f = 0 on the cloth .. 1 on the box. one plain arc, rigid, like an object being moved by hand
        u=min(1,max(0,f));x0,x1=Vector((-1.95,-.35,-.002)),Vector((.26,.02,TOP));p=x0.lerp(x1,u);p.z=x0.z+(x1.z-x0.z)*u+4*u*(1-u)*.98
        tilt=-.26*math.cos(u*math.pi)*min(1,8*u*(1-u)) if 0<u<1 else {-.1:-.07,1.1:.045,1.2:-.018}.get(round(f,2),0)
        if tilt<0 and not 0<u<1:p.z+=.36*1.12*abs(tilt)*.9
        if tilt>0 and not 0<u<1:p.z+=.36*1.12*abs(tilt)*.9
        O.location=p;O.rotation_euler=(0,tilt,(-24+6*u)*q)
    camera((-.15,0,1.92),0,6,24,85,5.6,(.3,-.5,1.9))
if SHOT=='M':   # wool, close
    sc();box(0,0,0,0,(.30,0,0),BY);ram((.26,.02,TOP),-18*q,1.12);camera((.62,-.1,TOP+.98),-10,5,8.2,105,2.8,(.86,-.34,TOP+1.3))
if SHOT=='O':   # the lid
    sc();parts=[]
    def anim(f):
        global parts
        for o in parts:bpy.data.objects.remove(o)
        b4=set(bpy.data.objects);e=lambda a,b:(lambda x:x*x*(3-2*x))(min(1,max(0,(f-a)/(b-a))));box(e(0,.55)*.93,e(.05,.85),e(.35,.95)*.9,e(.42,1)*.96,(0,0,0),8*q);parts=[o for o in bpy.data.objects if o not in b4]
    camera((.0,.12,1.45),0,42,20,85,8,(0,-.3,1.5))
if SHOT=='J':   # the jar
    sc();box(0,0,0,0,(-.95,.75,0),BY);jar((.45,-.35,-.002),.10,1.06);camera((.42,-.35,.86),8,9,9.6,105,2.8,(.45,-.85,.95))
if SHOT=='F':   # together
    sc();box(0,0,0,0,(-.25,0,0),BY);ram((-.29,.02,TOP),-18*q,1.12);jar((1.62,-.42,-.002),.06,1.06);camera((.18,0,1.98),0,6,24,85,5.6,(.2,-.5,1.8))
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.025;cy.use_denoising=False;cy.max_bounces=8;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=8;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4
S.cycles_curves.shape='RIBBONS';S.render.use_persistent_data=True;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,PCT
vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True
S.use_nodes=True;t=S.node_tree;t.nodes.clear();rl=t.nodes.new('CompositorNodeRLayers');fo=t.nodes.new('CompositorNodeOutputFile');fo.format.file_format='OPEN_EXR_MULTILAYER';fo.format.color_depth='16';fo.file_slots.clear() if hasattr(fo,'file_slots') else None
def slot(n):fo.layer_slots.new(n);return fo.inputs[n]
fo.layer_slots.clear()
for g in('sun','sky'):
    dn=t.nodes.new('CompositorNodeDenoise');t.links.new(rl.outputs['Combined_'+g],dn.inputs[0]);t.links.new(rl.outputs['Denoising Normal'],dn.inputs[1]);t.links.new(rl.outputs['Denoising Albedo'],dn.inputs[2]);t.links.new(dn.outputs[0],slot(g))
t.links.new(rl.outputs['Position'],slot('pos'));cp=t.nodes.new('CompositorNodeComposite');t.links.new(rl.outputs[0],cp.inputs[0])
import os
for i,f in enumerate(FR):
    anim(f);S.frame_set(i);fo.base_path=f'{OUT}{f:.3f}_';bpy.ops.render.render()
