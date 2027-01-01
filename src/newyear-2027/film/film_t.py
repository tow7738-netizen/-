# still-life set: limewashed wall, washed linen, one window. usage: film.py SHOT PCT SPP OUTPREFIX [frames...]
import sys,os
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
    n,k=420,640;X=np.linspace(-7,7,n);Y=np.linspace(-19.5,4.6,k);x,y=np.meshgrid(X,Y,indexing='ij');w=vnoise(x,y,.6,3)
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
    g=N('glass');t=g.t;gb=g.n('ShaderNodeBsdfGlass',IOR=1.47,Roughness=.004);gb.inputs[0].default_value=(.992,.996,.992,1);tr=g.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.965,.97,.965,1);lp=g.n('ShaderNodeLightPath');mx=g.n('ShaderNodeMixShader');ad=g.n('ShaderNodeMath');ad.operation='MAXIMUM';g.l(lp.outputs['Is Shadow Ray'],ad.inputs[0]);g.l(lp.outputs['Is Diffuse Ray'],ad.inputs[1]);g.l(ad.outputs[0],mx.inputs[0]);g.l(gb.outputs[0],mx.inputs[1]);g.l(tr.outputs[0],mx.inputs[2]);g.l(mx.outputs[0],t.nodes['Material Output'].inputs[0])
    # clear, empty, wide-mouthed; a thick foot and a pushed-up base that gather the light
    o=[(0,.030),(.20,.024),(.33,.010),(.385,0),(R-.06,0),(R-.022,.014),(R-.004,.05),(R,.10),(R,H-.20),(R-.006,H-.165),(R-.022,H-.135),(R-.024,H-.05),(R-.014,H-.035),(R-.014,H-.012),(R-.024,H)];w=.020
    i=[(R-.030-w,H),(R-.034-w,H-.02),(R-.024-w,H-.135),(R-.008-w,H-.17),(R-w,H-.21),(R-w,.13),(R-.030,.085),(R-.075,.062),(.30,.066),(.15,.078),(0,.082)];lathe('glass',o+i,J,g.m,160)
    lb=N('label');im,_=lb.img('label9.png',1,data=False);lb.l(im,lb.b.inputs['Base Color']);lb.set(Roughness=.8,Specular_IOR_Level=.2)
    bm=bmesh.new();L=bm.loops.layers.uv.new();n=40;ra=.66;h0,h1=.27,.74;V=[[bm.verts.new(((R+.004)*math.sin(-ra+2*ra*a/n),-(R+.004)*math.cos(-ra+2*ra*a/n),z)) for z in(h0,h1)] for a in range(n+1)]
    for a in range(n):
        f=bm.faces.new((V[a][0],V[a+1][0],V[a+1][1],V[a][1]));f.smooth=True
        for l,uv in zip(f.loops,[(a/n,0),((a+1)/n,0),((a+1)/n,1),(a/n,1)]):l[L].uv=uv
    me=bpy.data.meshes.new('label');bm.to_mesh(me);bm.free();add('label',me,J,lb.m)
    # paper-cloth cover, pleated under the twine
    cv=N('cover');no=cv.n('ShaderNodeTexNoise',Scale=26,Detail=6);tc=cv.n('ShaderNodeTexCoord');cv.l(tc.outputs['Object'],no.inputs[0]);cv.l(cv.ramp(no.outputs[0],hexc('#e2dccf'),hexc('#f0ebe0'),.3,.7),cv.b.inputs['Base Color']);cv.set(Roughness=.9,Specular_IOR_Level=.15,Transmission_Weight=0,Subsurface_Weight=.25,Subsurface_Scale=.02);cv.bump(no.outputs[0],.35,.006)
    rim,dn=R-.012,.135;Z=np.load(DIR+'drape.npz');me=bpy.data.meshes.new('cover');me.from_pydata([tuple(v) for v in Z['P']],[],[tuple(int(k) for k in f) for f in Z['F']]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));c=add('cover',me,J,cv.m)
    c.modifiers.new('u','SUBSURF').render_levels=2;so=c.modifiers.new('s','SOLIDIFY');so.thickness=.0035;so.offset=1
    # twine: thin two-ply jute, wound three times, tied off beside the tag, loose fibres
    jt=felt('#b3925f','jute',.15);jd=felt('#97774a','jute2',.15);PP=[];QQ=[];rt=rim+.0485
    def cord(C,n,r=.0042,turn=150.,fuzz=True):   # C: centre line; lay two plies round it
        C=np.asarray(C,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];u=np.linspace(0,L[-1],n);c=np.stack([np.interp(u,L,C[:,k]) for k in range(3)],1)
        if len(C)<200:c=np.stack([np.convolve(np.r_[[c[0,k]]*9,c[:,k],[c[-1,k]]*9],np.hanning(21)[1:-1]/np.hanning(21).sum(),'valid') for k in range(3)],1)
        d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);a=np.cross(d,[.13,.21,.97]);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(d,a);ir=1+.13*np.sin(u*31+rng.uniform(0,6))+.09*np.sin(u*83+rng.uniform(0,6))
        for s in range(2):
            w=u*turn+s*math.pi+.5*np.sin(u*9);o=(a*np.cos(w)[:,None]+b*np.sin(w)[:,None]);p=c+o*(r*.86*ir)[:,None];tube('ply',[tuple(v) for v in p],r,J,jt if s else jd)
            if fuzz:PP.append(p);QQ.append(o)
    T=np.linspace(0,6*math.pi,1400);ph=.62;wr=T/(2*math.pi);zz=H-dn+.014-.0135*wr+.004*np.sin(T*1.0+wr*2.1)+.0016*np.sin(T*3.7);rr=rt+.0035+.0012*np.sin(T*5.3)+.006*np.clip(-np.sin(T+ph),0,1);cord(np.c_[rr*np.sin(T+ph),-rr*np.cos(T+ph),zz],5200)
    at=lambda an,o,z:(( rt+o)*math.sin(an),-(rt+o)*math.cos(an),H-dn+z)
    cord([at(ph-.030,.010,.018),at(ph-.012,.017,.006),at(ph+.012,.018,-.012),at(ph+.030,.010,-.026)],130);cord([at(ph+.030,.010,.016),at(ph+.006,.021,.004),at(ph-.016,.019,-.014),at(ph-.032,.010,-.024)],130)
    cord([at(ph-.006,.018,-.006),at(ph-.040,.040,-.040),at(ph-.055,.062,-.105),at(ph-.045,.075,-.185),at(ph-.060,.082,-.245)],420);cord([at(ph+.006,.018,-.006),at(ph+.050,.042,-.030),at(ph+.085,.066,-.085),at(ph+.090,.080,-.150),at(ph+.110,.088,-.190)],360)
    P=np.concatenate(PP);Q=np.concatenate(QQ);ix=rng.integers(0,len(P),7000);strands('fz',P[ix],Q[ix],.022,.00042,J,jt,curl=.8,lay=.8,pts=5)
    # kraft tag, symbol in white ink
    tg=N('tag');k_,_=tg.img('kraft.png',.55,coord='Object');sy,_=tg.img('tag9.png',1);mxx=tg.n('ShaderNodeMix');mxx.data_type='RGBA';tg.l(sy,mxx.inputs[0]);tg.l(tg.ramp(k_,hexc('#8a6a48'),hexc('#b8946a'),.3,.7),mxx.inputs[6]);mxx.inputs[7].default_value=hexc('#efe8da');tg.l(mxx.outputs[2],tg.b.inputs['Base Color']);tg.set(Roughness=.85,Specular_IOR_Level=.2);M['tag']=tg.m
    w2,h2=.125,.36;po=rpoly([(-w2,-h2),(w2,-h2),(w2,-.05),(w2-.045,0),(-w2+.045,0),(-w2,-.05)],[.008]*6,3);an=.16;e=empty(J,((rim+.10)*math.sin(an),-(rim+.10)*math.cos(an),H-dn+.035),(math.pi/2-.56,.045,an));sheet('tg',po,e,'tag',(-w2,-h2,2*w2,h2),th=.006,back='kraft')
    Mx=Matrix.LocRotScale(e.location,e.rotation_euler,None);hp=Mx@Vector((0,-.042,.004));hb=Mx@Vector((0,.004,.010));cord([tuple(hp-Vector((.004,0,.004))),tuple(Mx@Vector((-.007,-.02,.012))),tuple(hb),at(an-.01,.012,.030),at(an,.002,.024)],120,r=.0026,turn=230,fuzz=False);cord([tuple(hp+Vector((.004,0,.002))),tuple(Mx@Vector((.008,-.02,.012))),tuple(hb+Vector((.008,0,0))),at(an+.03,.012,.030),at(an+.03,.002,.024)],120,r=.0026,turn=230,fuzz=False)
    hl=[(.012*math.cos(a),.012*math.sin(a)) for a in np.linspace(0,6.283,24,endpoint=False)];bk=N('hole');bk.set(Base_Color=(.02,.014,.01,1));M['hole']=bk.m;x=sheet('hl',hl,e,'hole',th=.001);x.location=(0,-.042,.002);return J
# ---------- light: one window on the left. two light groups, so the sun can move afterwards.
SUN=(28,-64)
def window():
    vl=bpy.context.view_layer
    for g in('sun','sky'):vl.lightgroups.add(name=g)
    l=bpy.data.lights.new('sun','SUN');l.energy=5.2;l.angle=1.1*q;l.color=(1,.87,.70);o=add('sun',l);o.lightgroup='sun';el,az=SUN[0]*q,SUN[1]*q;d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    a=bpy.data.lights.new('win','AREA');a.shape='RECTANGLE';a.size=5;a.size_y=6;a.energy=520;a.color=(.93,.96,1);o=add('win',a);o.lightgroup='sky';o.location=(-7.2,-2.6,4.2);o.rotation_euler=(Vector(o.location)-Vector((.2,0,1.2))).to_track_quat('Z','Y').to_euler()
    o.visible_glossy=False;em=N('pane');e_=em.n('ShaderNodeEmission');e_.inputs[0].default_value=(1,.95,.86,1);e_.inputs[1].default_value=5;em.l(e_.outputs[0],em.t.nodes['Material Output'].inputs[0])
    bpy.data.objects['table'].visible_glossy=False;wn=empty(None,(-6.6,-3.4,.6),(0,math.pi/2,.45));
    for a_ in range(3):
        for b_ in range(3):
            bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=.5);me=bpy.data.meshes.new('pane');bm.to_mesh(me);bm.free();p=add('pane',me,wn,em.m);p.scale=(2.1,1.05,1);p.location=((a_-1)*2.3,(b_-1)*1.2,0);p.visible_diffuse=p.visible_shadow=p.visible_camera=False;p.lightgroup='sky'
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.86,.88,.92,1);b.inputs[1].default_value=.16;w.lightgroup='sky';vl.use_pass_position=True
TOP=BH+.0005;BY=-16*q
def sc():
    table();w=plane('wall',20,14,lime(),(0,4.6,4.5),(math.pi/2,0,0));window()
anim=lambda f:None
SPOS=(-2.5,-.45,-.002);SYAW=-14*q
if SHOT=='W':   # the sheep stands on the cloth beside the box, and stays there
    sc();box(0,0,0,0,(0,0,0),BY);ram(SPOS,SYAW,1.12);camera((-.80,0,1.75),0,7,27,85,5.6,(-1.5,-.5,1.0))
if SHOT=='M':   # wool, close
    sc();box(0,0,0,0,(0,0,0),BY);ram(SPOS,SYAW,1.12);camera((SPOS[0]+.42,SPOS[1]-.1,1.06),-8,6,8.8,105,2.8,(SPOS[0]+.6,SPOS[1]-.34,1.3))
if SHOT[0]=='T':
    k={'1':(.42,.72,10.6),'2':(.16,1.10,11.6)}[SHOT[1]];sc();box(0,0,0,0,(0,0,0),BY);ram(SPOS,SYAW,1.12);camera((SPOS[0]+k[0],SPOS[1]-.1,k[1]),-8,6,k[2],105,2.8,(SPOS[0]+.6,SPOS[1]-.34,1.3))
if SHOT=='U1':   # side by side, near
    sc();box(0,0,0,0,(0,0,0),BY);ram((-2.42,-.45,-.002),SYAW,1.12);camera((-.80,0,1.60),0,7,23,85,5.6,(-1.3,-.5,1.0))
if SHOT=='U2':   # the sheep stands before the box, the jar on the other side
    sc();box(0,0,0,0,(0,.35,0),BY);ram((1.42,-1.70,-.002),198*q,1.0);jar((-2.12,-.45,-.002),.10,1.06);camera((-.10,0,1.50),0,8,22,85,5.6,(.6,-1.6,1.0))
if SHOT=='U3':   # open box, the jar inside, the sheep looking on
    sc();box(.93,1,.9,.96,(0,0,0),BY)
    for o in [o for o in bpy.data.objects if o.name.startswith('ins')]:bpy.data.objects.remove(o)
    jar((0,.02,.95),BY+.3,1.06);ram((-2.42,-.45,-.002),SYAW,1.12);camera((-.80,.1,1.95),0,24,24,85,8,(-.6,-.3,1.3))
KS=float(os.environ.get('KS','1.5')) if 'os' in globals() else 1.5
def big(k):return ((-1.42-.895*k)-.20,-.45,-.002)
if SHOT[0]=='B':   # the kit wrapped in a madder-red cloth; the knot falls like two ears
    sc();YW=12*q;A_,B_,H_=1.24,.94,1.66
    mt=N('bojagi');c,_=mt.img('linen_c.png',1.7,coord='UV');h,_=mt.img('linen_h.png',1.7,coord='UV');mt.l(mt.ramp(c,hexc('#55120f'),hexc('#86271e'),.1,.95),mt.b.inputs['Base Color']);mt.set(Roughness=.82,Sheen_Weight=.35,Sheen_Roughness=.4,Specular_IOR_Level=.2);mt.b.inputs['Sheen Tint'].default_value=hexc('#e08a72');mt.bump(h,.45,.004)
    J=empty(None,(0,0,0),(0,0,YW))
    def grid(name,P,cyc=True,uv=(6,3),thick=.008,sub=1):
        n,k=P.shape[:2];bm=bmesh.new();V=[[bm.verts.new(tuple(P[i,j])) for j in range(k)] for i in range(n)];L=bm.loops.layers.uv.new()
        for i in range(n if cyc else n-1):
            for j in range(k-1):
                try:f=bm.faces.new((V[i][j],V[(i+1)%n][j],V[(i+1)%n][j+1],V[i][j+1]))
                except ValueError:continue
                f.smooth=True
                for l,(x,y) in zip(f.loops,[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]):l[L].uv=(x/n*uv[0],y/k*uv[1])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=add(name,me,J,mt.m)
        if thick:m=o.modifiers.new('s','SOLIDIFY');m.thickness=thick;m.offset=0
        if sub:o.modifiers.new('u','SUBSURF').render_levels=sub
        return o
    n,k=900,260;th=np.linspace(0,2*np.pi,n,endpoint=False);R0=np.random.default_rng(11)
    def rect(t,a,b,e):return (np.abs(np.cos(t)/a)**e+np.abs(np.sin(t)/b)**e)**(-1/e)
    def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
    # pleats: sharp ridges, bunched toward the four corners of the cloth, running out from the knot
    pl=np.zeros(n);pw=np.zeros(n)
    for i in range(30):
        c0=(R0.integers(0,4)*np.pi/2+np.pi/4+R0.normal(0,.36)) if i<22 else R0.uniform(0,6.28);w0=R0.uniform(.035,.10);d=np.abs((th-c0+np.pi)%(2*np.pi)-np.pi);am=R0.uniform(.4,1);pl+=am*np.exp(-(d/w0)**1.5);pw+=am*np.exp(-(d/(w0*1.6))**1.5)*R0.uniform(.1,1)
    pl-=pl.mean();P=np.zeros((n,k,3));xy=np.stack([np.cos(th),np.sin(th)],1);rr=rect(th,A_,B_,16);hN=H_+.16
    for j,s_ in enumerate(np.linspace(0,1,k)):
        if s_<.45:u=s_/.45;r=rr*(1+.012*math.sin(u*3.14));z=np.full(n,u*(H_-.05));f=.002+.026*u**7
        else:
            u=(s_-.45)/.55;e=sm(u);r=rr*(1-u)**1.0+.125*u;r=np.where(u<.06,rr*(1-.02*(u/.06)**2)-(u*.3),r);z=np.full(n,H_-.05+.05*min(1,u/.07)**.5+.005*math.sin(u*9)+(hN-H_)*max(0,(u-.55)/.45)**2.2);f=.036*(1-u*.35)
        slack=.035*vnoise(np.cos(th)*1.5+s_*2.2,np.sin(th)*1.5+3,1.3,4)+.018*vnoise(np.cos(th)*4+s_*5,np.sin(th)*4,1.6,6);slack=slack-.02
        if s_<.45:r=r+f*pl+slack*(.3+s_*1.4);z=z+.0
        else:z=z+f*pl*(1-.2*u)+slack*.6*(1-u);r=r+.012*pl*(u>.85)
        if s_<.47:   # two corners of the cloth cross over the front: a soft edge running from each foot to the knot
            X=xy[:,0]*r;h_=min(1,s_/.45);lim=A_*1.02*(1-h_)**.86+.03;wv=.022*np.sin(h_*9+1);fr_=np.abs(xy[:,1])*r>B_*.93
            g1=1/(1+np.exp(-(X-lim+wv)/.007));g2=1/(1+np.exp(-(-X-lim*.97+wv)/.007));st=(g1*.030+g2*.022)*np.minimum(1,h_*9+.15);ed=.016*np.exp(-((X-lim+wv-.03)/.035)**2)+.013*np.exp(-((-X-lim*.97+wv-.03)/.035)**2);fd=.010*np.cos((np.abs(X)-lim)*34)*np.exp(-np.maximum(np.abs(X)-lim,0)/.16)*(np.abs(X)>lim)*(.3+h_)
            r=r+(st+ed+fd)*np.exp(-np.maximum(0,B_*.97-np.abs(xy[:,1])*r)/.03)
        P[:,j]=np.c_[xy*np.maximum(r,.05)[:,None],np.maximum(z,-.004)]
    from scipy.ndimage import gaussian_filter as GF
    P=np.stack([GF(P[...,i],(1.2,1.6),mode=('wrap','nearest')) for i in range(3)],-1);grid('wrap',P,uv=(7,3.2),thick=0)
    # the knot
    def roll(C,rad,seed,fl=.8,np_=9):
        C=np.asarray(C,float);u=np.linspace(0,1,120);t=np.linspace(0,1,len(C));from_=lambda k:np.interp(u,t,C[:,k]);c=np.stack([GF(from_(k),7,mode='nearest') for k in range(3)],1);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);b=np.cross(d,[0,0,1.]);b/=np.linalg.norm(b,axis=1,keepdims=True);g=np.cross(b,d);ph=np.linspace(0,6.283,96,endpoint=False);r2=np.random.default_rng(seed);rd=1+sum(r2.uniform(.03,.07)*np.cos(m*ph[:,None]+r2.uniform(0,6)+u[None]*r2.uniform(-3,3)) for m in(3,5,7,9,13));R_=rad*rd*(.55+.45*np.sin(np.pi*np.clip(u*.94+.03,0,1))**.5)[None]
        Q=c[None]+(np.cos(ph)[:,None]*R_)[...,None]*b[None]+(np.sin(ph)[:,None]*R_*fl)[...,None]*g[None];grid('knot',Q,uv=(.8,1.2),thick=0)
    roll([(-.17,.10,hN-.06),(-.20,-.08,hN+.03),(-.07,-.21,hN+.09),(.09,-.19,hN+.12),(.20,-.03,hN+.10),(.15,.12,hN+.0)],.105,1);roll([(.16,-.14,hN-.07),(.06,-.20,hN+.02),(-.05,-.10,hN+.19),(-.06,.08,hN+.17),(-.02,.16,hN+.02)],.105,2)
    # the two free ends
    def ear(C,wd,seed,side):
        C=np.asarray(C,float);nu,nv=170,120;u=np.linspace(0,1,nu);t=np.linspace(0,1,len(C));c=np.stack([GF(np.interp(u,t,C[:,k]),15,mode='nearest') for k in range(3)],1);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);b=np.cross(d,[0,1.,.25]);b/=np.linalg.norm(b,axis=1,keepdims=True);g=np.cross(b,d);v=np.linspace(-1,1,nv);r2=np.random.default_rng(seed)
        W=wd*(.20+.80*np.sin(np.pi*np.clip(u,0,1)**1.05)**.8)*np.clip((1-u)/.30,0,1)**.75+.004;fo=sum(r2.uniform(.5,1)*np.cos(v*m+r2.uniform(0,6)) for m in(5,9,14,19))/3
        off=(.075*(1-u)[:,None]**1.3+.018)*fo[None]+(.16*(v**2)[None]*np.sin(np.pi*u)[:,None]*wd/.4)+.03*np.sin(u*7+seed)[:,None]*v[None]
        Q=c[:,None]+(W[:,None]*v[None])[...,None]*b[:,None]+off[...,None]*g[:,None];grid('ear',Q,cyc=False,uv=(1.6,1.1),thick=.010)
    ear([(-.06,-.08,hN+.09),(-.36,-.20,hN+.20),(-.76,-.48,hN+.16),(-1.10,-.80,hN-.06),(-1.32,-1.02,hN-.42)],.30,3,-1);ear([(.06,-.08,hN+.09),(.36,-.20,hN+.22),(.76,-.50,hN+.13),(1.06,-.84,hN-.12),(1.22,-1.04,hN-.52)],.30,5,1)
    tg=N('tag');k_,_=tg.img('kraft.png',.55,coord='Object');sy,_=tg.img('tag9.png',1);mxx=tg.n('ShaderNodeMix');mxx.data_type='RGBA';tg.l(sy,mxx.inputs[0]);tg.l(tg.ramp(k_,hexc('#8a6a48'),hexc('#b8946a'),.3,.7),mxx.inputs[6]);mxx.inputs[7].default_value=hexc('#efe8da');tg.l(mxx.outputs[2],tg.b.inputs['Base Color']);tg.set(Roughness=.85,Specular_IOR_Level=.2);M['tag']=tg.m
    w2,h2=.125,.36;po=rpoly([(-w2,-h2),(w2,-h2),(w2,-.05),(w2-.045,0),(-w2+.045,0),(-w2,-.05)],[.008]*6,3);e=empty(J,(.06,-1.035,H_-.20),(math.pi/2-.06,.05,.02));sheet('tg',po,e,'tag',(-w2,-h2,2*w2,h2),th=.006,back='kraft')
    jt=felt('#b3925f','jute',.15)
    for dx in(-.006,.006):tube('ply',[(.06+dx,-1.045,H_-.235),(.06+dx,-1.05,H_-.17),(.05+dx,-1.03,H_-.02),(.04+dx,-.90,H_+.075),(.03+dx,-.5,H_+.12),(.02+dx,-.2,hN+.02)],.0045,J,jt)
    camera((.0,0,1.62),0,10,19.5,85,6.3,(0,-.9,1.3))
if SHOT=='V1':
    sc();box(0,0,0,0,(0,0,0),BY);ram(big(KS),SYAW,KS);camera((-1.42*.5-.895*KS+.72,0,1.75),0,7,20.6+4.2*KS-1.2,85,5.6,(-1.3,-.5,1.0))
if SHOT=='V2':
    sc();box(0,0,0,0,(0,.35,0),BY);ram((1.95,-1.75,-.002),198*q,1.45);jar((-2.12,-.45,-.002),.10,1.06);camera((.22,0,1.60),0,8,26,85,5.6,(1.2,-1.6,1.0))
if SHOT=='V3':
    sc();box(.93,1,.9,.96,(0,0,0),BY)
    for o in [o for o in bpy.data.objects if o.name.startswith('ins')]:bpy.data.objects.remove(o)
    jar((0,.02,.95),BY+.3,1.06);ram(big(KS),SYAW,KS);camera((-.71-.895*KS+.72,.1,2.0),0,24,20.6+4.2*KS-1.0,85,8,(-.6,-.3,1.3))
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
    sc();box(0,0,0,0,(0,0,0),BY);ram(SPOS,SYAW,1.12);jar((1.88,-.42,-.002),.06,1.06);camera((-.48,0,1.75),0,7,30,85,5.6,(-.4,-.5,1.0))
if SHOT=='R':   # the lid opens on the jar; the jar is drawn up, slowly and straight. f = frame number
    sc();parts=[];JR9=jar((0,.02,.03),BY+.3,1.06);ram(SPOS,SYAW,1.12)
    def anim(f):
        global parts
        for o in parts:bpy.data.objects.remove(o)
        b4=set(bpy.data.objects);u=(f-5)/29;e=lambda a,b:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,(u-a)/(b-a))))
        box(e(0,.60)*.93,e(.04,.92),e(.32,.98)*.9,e(.40,1.04)*.96,(0,0,0),BY)
        for o in [o for o in bpy.data.objects if o.name.startswith('ins')]:bpy.data.objects.remove(o)
        parts=[o for o in bpy.data.objects if o not in b4];x=min(1,max(0,(f-25)/66));JR9.location.z=.03+1.46*x*x*(3-2*x)
    camera((-.95,.12,1.35),0,31,25,85,8,(-.6,-.3,1.3))
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.025;cy.use_denoising=False;cy.max_bounces=8;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=8;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4
S.cycles_curves.shape='RIBBONS';S.render.use_persistent_data=True;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,PCT
vl=bpy.context.view_layer;vl.cycles.denoising_store_passes=True
import os
if os.environ.get('BD'):
    S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=[float(v) for v in os.environ['BD'].split(',')]
S.use_nodes=True;t=S.node_tree;t.nodes.clear();rl=t.nodes.new('CompositorNodeRLayers');fo=t.nodes.new('CompositorNodeOutputFile');fo.format.file_format='OPEN_EXR_MULTILAYER';fo.format.color_depth='16';fo.file_slots.clear() if hasattr(fo,'file_slots') else None
def slot(n):fo.layer_slots.new(n);return fo.inputs[n]
fo.layer_slots.clear()
for g in('sun','sky'):
    dn=t.nodes.new('CompositorNodeDenoise');t.links.new(rl.outputs['Combined_'+g],dn.inputs[0]);t.links.new(rl.outputs['Denoising Normal'],dn.inputs[1]);t.links.new(rl.outputs['Denoising Albedo'],dn.inputs[2]);t.links.new(dn.outputs[0],slot(g))
t.links.new(rl.outputs['Position'],slot('pos'));cp=t.nodes.new('CompositorNodeComposite');t.links.new(rl.outputs[0],cp.inputs[0])
import os
for i,f in enumerate(FR):
    anim(f);S.frame_set(i);fo.base_path=f'{OUT}{f:.3f}_';bpy.ops.render.render()
