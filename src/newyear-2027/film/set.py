import bpy,bmesh,sys,math,numpy as np
from mathutils import Vector,Matrix,Euler
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
SHOT=A[0];PCT=int(A[1]);SPP=int(A[2]);OUT=A[3];DIR='/tmp/claude-0/s/443593285530/scratchpad/bl/'
rng=np.random.default_rng(11);q=math.pi/180
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def hexc(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in v)+(1,)
class N:  # tiny node helper
    def __init__(s,name):s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes['Principled BSDF']
    def n(s,ty,**k):
        x=s.t.nodes.new(ty)
        for a,v in k.items():
            if a in x.bl_rna.properties:setattr(x,a,v)
            else:x.inputs[a.replace('_',' ')].default_value=v
        return x
    def l(s,a,b):s.t.links.new(a,b)
    def img(s,f,sc,coord='UV',data=True,rot=0):
        tc=s.n('ShaderNodeTexCoord');mp=s.n('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sc,sc,sc) if not isinstance(sc,tuple) else sc;mp.inputs['Rotation'].default_value=(0,0,rot);s.l(tc.outputs[coord],mp.inputs[0])
        i=s.n('ShaderNodeTexImage');i.image=bpy.data.images.load(DIR+f,check_existing=True)
        if data:i.image.colorspace_settings.name='Non-Color'
        s.l(mp.outputs[0],i.inputs[0]);return i.outputs[0],mp
    def ramp(s,src,a,b,p0=0,p1=1):
        r=s.n('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=p0;e[1].position=p1;e[0].color=a;e[1].color=b;s.l(src,r.inputs[0]);return r.outputs[0]
    def bump(s,src,st,d,prev=None):
        b=s.n('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=d;s.l(src,b.inputs['Height'])
        if prev:s.l(prev,b.inputs['Normal'])
        s.l(b.outputs[0],s.b.inputs['Normal']);return b.outputs[0]
    def set(s,**k):
        for a,v in k.items():s.b.inputs[a.replace('_',' ')].default_value=v
def add(name,me,parent=None,mat=None):
    o=bpy.data.objects.new(name,me);C.objects.link(o);o.parent=parent
    if mat and me:me.materials.append(mat)
    return o
def empty(p=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new('e',None);C.objects.link(o);o.parent=p;o.location=loc;o.rotation_euler=rot;return o
# ---------- materials
def cloth():
    m=N('linen');c,_=m.img('linen_c.png',.62);h,_=m.img('linen_h.png',.62)
    m.l(m.ramp(c,hexc('#4a1f1f'),hexc('#8e4640'),.15,.95),m.b.inputs['Base Color']);m.set(Roughness=.92,Sheen_Weight=.25,Sheen_Roughness=.5);m.b.inputs['Sheen Tint'].default_value=hexc('#c98a7c')
    no=m.n('ShaderNodeTexNoise',Scale=.9,Detail=3);tc=m.n('ShaderNodeTexCoord');m.l(tc.outputs['Object'],no.inputs[0]);b=m.bump(h,.9,.012);return m.m
def hanji(c0,c1,sc=.45,tr=0,name='hanji'):
    m=N(name);h,_=m.img('hanji.png',sc);m.l(m.ramp(h,hexc(c0),hexc(c1),.25,.8),m.b.inputs['Base Color']);m.set(Roughness=.86,Sheen_Weight=.1);m.bump(h,.55,.012)
    if tr:m.set(Transmission_Weight=0,Subsurface_Weight=tr,Subsurface_Scale=.05)
    return m.m
def white(tex=None):
    m=N('coat');P=hexc('#efe9dd')
    if tex:
        i,_=m.img(tex,1,data=False);m.l(i,m.b.inputs['Base Color'])
    else:m.set(Base_Color=P)
    no=m.n('ShaderNodeTexNoise',Scale=55,Detail=4);tc=m.n('ShaderNodeTexCoord');m.l(tc.outputs['Object'],no.inputs[0])
    wv=m.n('ShaderNodeTexWave',Scale=5.2,Distortion=.25);wv.bands_direction='X';m.l(tc.outputs['Object'],wv.inputs[0]);b=m.bump(wv.outputs[1],.05,.004);m.bump(no.outputs[0],.10,.004,b);m.set(Roughness=.5,Specular_IOR_Level=.35);return m.m
def kraft():
    m=N('kraft');k,_=m.img('kraft.png',.55,coord='Object');tc=m.n('ShaderNodeTexCoord');wv=m.n('ShaderNodeTexWave',Scale=9.5,Distortion=.5,Detail=1);wv.bands_direction='Y';m.l(tc.outputs['Object'],wv.inputs[0])
    mx=m.n('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[0].default_value=.05;c=m.ramp(k,hexc('#7d6348'),hexc('#c6a684'),.30,.70);m.l(c,mx.inputs[6]);m.l(m.ramp(wv.outputs[1],hexc('#7a5a3a'),hexc('#c9a47a')),mx.inputs[7]);m.l(mx.outputs[2],m.b.inputs['Base Color'])
    b=m.bump(wv.outputs[1],.06,.004);m.bump(k,.25,.005,b);m.set(Roughness=.88,Specular_IOR_Level=.2);return m.m
def edge():
    m=N('edge');tc=m.n('ShaderNodeTexCoord');wv=m.n('ShaderNodeTexWave',Scale=10,Distortion=3.5,Detail=4);wv.bands_direction='X';m.l(tc.outputs['Object'],wv.inputs[0]);m.l(m.ramp(wv.outputs[1],hexc('#a98a69'),hexc('#d9c3a3'),.1,.8),m.b.inputs['Base Color']);m.set(Roughness=.9);return m.m
def felt(c,name,fac=.18):
    m=N(name);hi=m.n('ShaderNodeObjectInfo');ci=m.n('ShaderNodeHairInfo');hs=m.n('ShaderNodeHueSaturation');hs.inputs['Color'].default_value=hexc(c);mr=m.n('ShaderNodeMapRange');mr.inputs[3].default_value=1-fac*1.6;mr.inputs[4].default_value=1+fac*1.6;m.l(ci.outputs['Random'],mr.inputs[0]);m.l(mr.outputs[0],hs.inputs['Value']);m.l(hs.outputs[0],m.b.inputs['Base Color'])
    m.set(Roughness=.75,Specular_IOR_Level=.25,Sheen_Weight=.35,Sheen_Roughness=.45);m.b.inputs['Sheen Tint'].default_value=(1,.80,.74,1);return m.m
M=dict(cloth=cloth(),white=white(),front=white('front.png'),insert=white('insert.png'),kraft=kraft(),edge=edge(),wool=felt('#a24846','wool'),skin=felt('#70403a','skin',.12),ear=felt('#5c2f2c','ear',.1),thread=felt('#1d1310','thread',.05))
# ---------- box (die-line, 1 unit = 100 mm; built y-up then turned)
BW,BD,BH,TH,LID,FF,TAB,SF=2.365,1.765,1.62,.017,1.345,.41,.2,.68
def rpoly(p,r,n=5):  # round the corners of a polygon; r per corner
    o=[];k=len(p)
    for i in range(k):
        a,b,c=Vector(p[i-1]),Vector(p[i]),Vector(p[(i+1)%k]);R=r[i] if isinstance(r,(list,tuple)) else r
        if R<=.002:o.append(b);continue
        u,v=(a-b).normalized(),(c-b).normalized();R=min(R,(a-b).length*.49,(c-b).length*.49)
        for j in range(n+1):t=j/n;o.append((b+u*R)*(1-t)**2+b*2*t*(1-t)+(b+v*R)*t*t)
    return o
def sheet(name,poly,parent,face='white',uv=None,th=TH,back='kraft',holes=None):
    bm=bmesh.new();f=[bm.verts.new((x,y,0)) for x,y in poly];b=[bm.verts.new((x,y,-th)) for x,y in poly];n=len(poly)
    F=bm.faces.new(f);B=bm.faces.new(b[::-1]);B.material_index=1
    for i in range(n):bm.faces.new((b[i],b[(i+1)%n],f[(i+1)%n],f[i])).material_index=2
    bm.normal_update()
    if F.normal.z<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    L=bm.loops.layers.uv.new();u=uv or(-2,-2,4,4)
    for fc in bm.faces:
        for l in fc.loops:l[L].uv=((l.vert.co.x-u[0])/u[2],(l.vert.co.y-u[1])/u[3])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=add(name,me,parent)
    for k in(face,back,'edge'):me.materials.append(M[k])
    w=o.modifiers.new('b','BEVEL');w.width=.0035;w.segments=2;w.limit_method='ANGLE';w.angle_limit=60*q;return o
def box(f,l,r,e,loc=(0,0,0),yaw=0,sq=0):
    """f,l,r,e: how far front flap, lid, right and left flap are open (0..1)"""
    top=empty(None,loc,(0,0,yaw));top.scale=(1+sq*.45,1+sq*.45,1-sq);K=empty(top,(0,0,0),(math.pi/2,0,0))
    rect=lambda w,h,rr:rpoly([(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],[0,0,rr,rr])
    def wall(w,ry,x,z,face='white',uv=None):
        p=empty(K,(x,0,z),(0,ry,0));sheet('wall',[(-w/2,0),(w/2,0),(w/2,BH),(-w/2,BH)],p,face,uv);return p
    fr=wall(BW,0,0,BD/2,'front',(-BW/2,0,BW,BH));rt=wall(BD-.012,math.pi/2,BW/2,0);ba=wall(BW,math.pi,0,-BD/2);lf=wall(BD-.012,-math.pi/2,-BW/2,0)
    H=lambda p,y,a,z=0:empty(p,(0,y,z),(a*q,0,0))
    h=H(fr,BH,-90+f*139);sheet('ff',rect(BW-.03,FF,.05),h);t=H(h,FF,-90+f*96);sheet('ft',rect(BW*.67,TAB,.06),t)
    h=H(ba,BH,-90+l*112,);sheet('lid',rect(BW-.01,LID,.05),h);t=H(h,LID,-90+l*80);sheet('lt',rect(BW*.67,TAB,.06),t)
    if l<.02:
        st=rpoly([(.19*math.cos(a),.19*math.sin(a)) for a in np.linspace(0,2*math.pi,64,endpoint=False)],0);g=N('gold');g.set(Base_Color=hexc('#b79b6b'),Roughness=.42,Metallic=.35);M['gold']=g.m;s=sheet('st',st,h,'gold',th=.002);s.location=(0,LID,.003)
    a=BD/2-.03;side=[(-a,0),(-a+.10,SF-.05),(-a+.14,SF),(a*.53,SF),(a*.53,SF-.30),(a*.53+.045,SF-.30),(a*.53+.045,SF),(a-.14,SF),(a-.09,SF-.05),(a-.01,.28),(a,0)];R=[0,.03,.05,.01,.02,.02,.01,.05,.03,.05,0]
    h=H(rt,BH-.03,-90+r*128);sheet('sr',rpoly([(-x,y) for x,y in side][::-1],R[::-1]),h);h=H(lf,BH-.03,-90+e*128);sheet('sl',rpoly(side,R),h)
    iw,id_=BW-.05,BD-.05;arc=lambda sx:[(sx*(iw/2-.17*math.cos(t)),.17*math.sin(t)*sx) for t in np.linspace(-math.pi/2,math.pi/2,24)]
    P=[(-iw/2,-id_/2),(iw/2,-id_/2)]+[(iw/2-.17*math.cos(t),.17*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,24)]+[(iw/2,id_/2),(-iw/2,id_/2)]+[(-iw/2+.17*math.cos(t),-.17*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,24)]
    p=empty(K,(0,BH-.22,0),(-math.pi/2,0,0));sheet('ins',P,p,'insert',(-iw/2,-id_/2,iw,id_))
    bt=empty(K,(0,.02,0),(-math.pi/2,0,0));sheet('bot',[(-BW/2+.01,-BD/2+.01),(BW/2-.01,-BD/2+.01),(BW/2-.01,BD/2-.01),(-BW/2+.01,BD/2-.01)],bt,'kraft');return top
# ---------- fibres
def strands(name,P,Nn,L,rad,parent,mat,curl=.6,pts=6,lay=.55):
    n=len(P);t=rng.normal(size=(n,3));t-=(t*Nn).sum(1,keepdims=True)*Nn;t/=np.linalg.norm(t,axis=1,keepdims=True);bt=np.cross(Nn,t)
    L=L*rng.uniform(.45,1.25,(n,1));a=rng.uniform(0,6.28,(n,1));w=rng.uniform(2,6,(n,1))*rng.choice([-1,1],(n,1));out=np.zeros((n,pts,3))
    for k in range(pts):
        s=k/(pts-1);lift=np.sin(s*math.pi*.62)*(1-lay)+s*.10
        out[:,k]=P+Nn*L*lift+t*L*s*lay+(t*np.cos(a+w*s)+bt*np.sin(a+w*s)-t*np.cos(a)-bt*np.sin(a))*L*curl*.28
    hc=bpy.data.hair_curves.new(name);hc.add_curves([pts]*n);hc.attributes['position'].data.foreach_set('vector',out.astype('f4').ravel())
    rr=np.tile(np.linspace(1,.45,pts),n)*rad;ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',rr.astype('f4'));return add(name,hc,parent,mat)
def surf(o,n):  # area-weighted samples on a mesh in its own space
    me=o.data;me.calc_loop_triangles();V=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);NV=np.empty(len(me.vertices)*3);me.vertices.foreach_get('normal',NV);NV=NV.reshape(-1,3)
    T=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);i=rng.choice(len(T),n,p=ar/ar.sum());u=rng.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];w=np.c_[1-u.sum(1),u]
    nn=(NV[T[i]]*w[:,:,None]).sum(1);return (V[T[i]]*w[:,:,None]).sum(1),nn/np.linalg.norm(nn,axis=1,keepdims=True)
def blob(name,parts,parent,mat,vox=.018,smooth=10):  # fused ellipsoids
    bm=bmesh.new()
    for c,s,rot in parts:
        bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1,matrix=Matrix.LocRotScale(Vector(c),Euler(rot),Vector(s)))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=add(name,me);rm=o.modifiers.new('r','REMESH');rm.mode='VOXEL';rm.voxel_size=vox;sm=o.modifiers.new('s','SMOOTH');sm.iterations=smooth;sm.factor=.6
    bpy.context.view_layer.update();d=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);o=add(name,d,parent);d.materials.clear();d.materials.append(mat);d.polygons.foreach_set('use_smooth',[True]*len(d.polygons));return o
def tube(name,P,r,parent,mat):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(P)-1);s.use_endpoint_u=True;s.order_u=4
    for p,v in zip(s.points,P):p.co=(*v,1)
    return add(name,c,parent,mat)
U=.0025;XY=lambda x,y:((x-340)*U,(430-y)*U)
POM=[(315,205,36),(375,197,32),(270,252,46),(358,262,48),(240,225,32),(190,285,40),(118,330,42),(257,325,56),(337,370,62),(175,365,38),(230,427,56),(420,432,56),(508,380,50),(322,467,52),(148,425,34),(572,405,34),(297,512,50),(405,518,52),(485,475,46),(205,480,38),(440,300,54),(300,290,44),(400,350,50)]
CAP=[(512,160,50),(432,180,46),(472,132,42),(534,116,35),(574,148,33),(430,240,50),(458,192,50),(470,312,46),(510,345,40)]
def sheep(loc,yaw=0,pitch=0,head=0,legs=((20,-62),(28,-58)),pose='leap',dens=1,sq=0):
    O=empty(None,loc,(0,0,yaw));O.scale=(1.2*(1+sq*.5),1.2*(1+sq*.5),1.2*(1-sq));B=empty(O,(0,0,0),(0,-pitch,0));nx,nz=XY(470,290);HD=empty(B,(nx,0,nz),(0,-head,0));HD.scale=(1.13,1.13,1.13)
    def poms(L,par,off,cx,cz,a,b,c,name):
        P=[];Q=[];bm=bmesh.new()
        for x,y,r in L:
            X,Z=XY(x,y);R=r*U*1.0;d=1-((X-cx)/a)**2-((Z-cz)/b)**2;D=c*math.sqrt(max(d,0));ys=[0] if D<.10 else[-D,D]
            if D>.34:ys.append(0) if False else None
            for yy in ys:
                R2=R*rng.uniform(.90,1.10);ct=np.array((X-off[0],yy,Z-off[1]));n=int(210000*dens*R2*R2*4*math.pi/ (1)*.55);v=rng.normal(size=(n,3));v/=np.linalg.norm(v,axis=1,keepdims=True)
                lump=1+.035*np.sin(v@rng.normal(0,4,3)+rng.uniform(0,6))+.03*np.sin(v@rng.normal(0,7,3));P.append(ct+v*(R2*.93*lump)[:,None]);Q.append(v)
                bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=R2*.95,matrix=Matrix.Translation(ct))
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));add(name,me,par,M['wool']);strands(name+'f',np.concatenate(P),np.concatenate(Q),.060,.00075,par,M['wool'],curl=1.0,lay=.62,pts=5)
    bx,bz=XY(335,370);poms(POM,B,(0,0),bx,bz,.66,.50,.47,'body');blob('core',[((bx,0,bz),(.55,.38,.37),(0,0,0))],B,M['wool'],.03)
    hx,hz=XY(510,190);poms(CAP,HD,(nx,nz),hx,hz,.34,.30,.22,'cap')
    L=lambda x,y,d=0:(XY(x,y)[0]-nx,d,XY(x,y)[1]-nz)
    hd=blob('head',[(L(585,275),(.235,.20,.215),(0,0,0)),(L(640,280),(.155,.145,.135),(0,.25,0)),(L(520,235),(.17,.17,.17),(0,0,0))],HD,M['skin'],.014,14)
    def fuzz(o,par,d=150000,l=.020,r=.0011,mat='skin'):
        ar=sum(p.area for p in o.data.polygons);P,Q=surf(o,int(ar*d*dens));return strands(o.name+'f',P,Q,l,r,par,M[mat],curl=.8,lay=.75,pts=4)
    fuzz(hd,HD);dg=bpy.context.evaluated_depsgraph_get
    bpy.context.view_layer.update()
    def on(x,y,s,out=.006):
        X,_,Z=L(x,y);ok,p,n,_i=hd.ray_cast(Vector((X,s*2,Z)),Vector((0,-s,0)));return tuple(p+n*out) if ok else(X,0,Z)
    for s in(-1,1):
        tube('eye',[on(582+27*math.cos(t)*1.0,270-35*math.sin(t),s,.012) for t in np.linspace(math.pi*1.02,-.02*math.pi,12)],.021,HD,M['thread'])
        tube('mouth',[on(648+u*40,289+15*math.sin(u*math.pi)*1.0-u*7,s,.008) for u in np.linspace(0,1,9)],.0105,HD,M['thread'])
        tube('nose',[on(668+u*20,247+u*7-5*math.sin(u*3.14),s,.008) for u in np.linspace(0,1,6)],.0075,HD,M['thread'])
        e=blob('ear',[((0,0,-.15),(.118,.040,.205),(0,0,0))],HD,M['ear'],.012,6);X,_,Z=L(512,225);e.location=(X,s*.285,Z);e.rotation_euler=(s*.50,.38,s*.25);f=fuzz(e,HD,mat='ear');f.location=e.location;f.rotation_euler=e.rotation_euler
    for i,(x,y,s,a) in enumerate([(540,455,-1,legs[0][0]),(560,425,1,legs[1][0]),(185,480,-1,legs[0][1]),(165,455,1,legs[1][1])] if pose=='leap' else [(432,510,-1,-90),(470,510,1,-90),(222,510,-1,-90),(262,510,1,-90)]):
        X,Z=XY(x,y);ln=.44 if pose=='leap' else .33
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=24,radius=.108)
        for v in bm.verts:
            if v.co.x>0:v.co.x=v.co.x*.9+ln
        me=bpy.data.meshes.new('leg');bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=add('leg%d'%i,me,B,M['skin'])
        rot=(0,-(a*q if pose=='leap' else -90*q+pitch),0)
        o.location=(X,s*.21,Z);o.rotation_euler=rot;f=fuzz(o,B);f.location=o.location;f.rotation_euler=rot
    return O
FOOT=1.2*((510-430)*U+.33+.097)
# ---------- set
def plane(name,w,d,mat,loc,rot=(0,0,0),seg=(1,1),fn=None,uvs=1):
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=seg[0],y_segments=seg[1],size=.5);L=bm.loops.layers.uv.new()
    for v in bm.verts:
        v.co.x*=w;v.co.y*=d
        if fn:v.co.z=fn(v.co.x,v.co.y)
    for f in bm.faces:
        f.smooth=True
        for l in f.loops:l[L].uv=(l.vert.co.x*uvs,l.vert.co.y*uvs)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=add(name,me,None,mat);o.location=loc;o.rotation_euler=rot;return o
def cut(name,P,mat,y,th=.03):
    bm=bmesh.new();vs=[bm.verts.new((x,z,0)) for x,z in P];f=bm.faces.new(vs);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,th));bmesh.ops.recalc_face_normals(bm,faces=bm.faces);L=bm.loops.layers.uv.new()
    for fc in bm.faces:
        for l in fc.loops:l[L].uv=(l.vert.co.x,l.vert.co.y+l.vert.co.z)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=add(name,me,None,mat);o.location=(0,y,0);o.rotation_euler=(math.pi/2,0,0);w=o.modifiers.new('b','BEVEL');w.width=.006;w.segments=2;w.limit_method='ANGLE';return o
def setdress(sunz=3.0,sunr=1.55,sunx=.1):
    fold=lambda x,y:.022*math.sin(x*1.3+y*.5+.6)*math.sin(y*.8+1)*min(1,max(0,(abs(x)-1.3)*.9)+max(0,(abs(y)-1.3)*.9))
    plane('cloth',16,14,M['cloth'],(0,1.0,0),seg=(160,140),fn=fold)
    plane('wall',18,12,hanji('#d9c6a4','#efe2c8',.22),(0,5.2,4.5),(math.pi/2,0,0))
    cut('sun',[(sunx+sunr*math.cos(a),sunz+sunr*math.sin(a)) for a in np.linspace(0,2*math.pi,128,endpoint=False)],hanji('#ad705a','#cb9a83',.4,name='sunp'),4.75,.05)
    def ridge(b,a,s,ph,y,c0,c1):
        X=np.linspace(-6,6,260);j=np.cumsum(rng.normal(0,.010,260));j-=np.linspace(j[0],j[-1],260);P=[(x,b+a*(.5+.32*math.sin(x*s+ph)+.18*math.sin(x*s*2.3+ph*2)+.05*math.sin(x*s*6))+k*.6) for x,k in zip(X,j)];cut('r',[(-6,-.1)]+P+[(6,-.1)],hanji(c0,c1,.35,name='rp'),y,.03) 
    ridge(.95,.95,1.15,1.0,4.3,'#b79b7c','#dcc6a3');ridge(.45,.75,1.0,3.3,3.75,'#9b795d','#c9a884')
def petals(n,c,sp,vy=(0,1),near=0,size=.085):
    mats=[hanji('#eadcc0','#f8efdc',2,.3,'p0'),hanji('#93393a','#b9605a',2,.3,'p1'),hanji('#cf9460','#e6b682',2,.3,'p2')]
    for i in range(n):
        s=size*rng.uniform(.65,1.25);bend=rng.uniform(.5,2.2);O=[]
        bm=bmesh.new();L=bm.loops.layers.uv.new();R=6;Tn=20;rows=[]
        for r in range(1,R+1):
            row=[]
            for t in range(Tn):
                a=2*math.pi*t/Tn;x=math.sin(a)*(1-.12*math.cos(a));y=math.cos(a)
                if y>.8:y-=.22*(1-min(1,abs(x)/.28))
                if y<0:x*=1-.42*y*y
                x*=r/R*.78;y*=r/R;row.append(bm.verts.new((x*s,y*s,s*(bend*.30*(x*x+.5*y*y)))))
            rows.append(row)
        ce=bm.verts.new((0,0,0))
        for t in range(Tn):
            bm.faces.new((ce,rows[0][t],rows[0][(t+1)%Tn]))
            for r in range(R-1):bm.faces.new((rows[r][t],rows[r+1][t],rows[r+1][(t+1)%Tn],rows[r][(t+1)%Tn]))
        for f in bm.faces:
            f.smooth=True
            for l in f.loops:l[L].uv=(l.vert.co.x+i*.37,l.vert.co.y)
        me=bpy.data.meshes.new('petal');bm.to_mesh(me);bm.free();o=add('petal',me,None,mats[[0,0,1,0,1,2][i%6]]);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.002
        o.location=[c[k]+rng.normal(0,1)*sp[k] for k in range(3)];o.rotation_euler=rng.uniform(0,6.28,3)
def light(sun=(46,40),e=3.6,fill=60,gobo=True,warm='#ffe8cb'):
    l=bpy.data.lights.new('sun','SUN');l.energy=e;l.angle=1.6*q;l.color=hexc(warm)[:3];o=add('sun',l);el,az=sun[0]*q,sun[1]*q;d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    a=bpy.data.lights.new('fill','AREA');a.energy=fill*2;a.size=5;a.color=(1,.93,.85);o=add('fill',a);o.location=(4.5,-5,5.5);o.rotation_euler=(Vector(o.location)-Vector((0,0,1))).to_track_quat('Z','Y').to_euler()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.72,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
    if gobo:  # window bars throwing soft late-afternoon light across the set
        m=N('g');m.set(Base_Color=(0,0,0,1));g=empty(None,tuple(Vector((.2,2.2,1.8))+d*11));g.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        for x,y,w_,h_ in gobo if isinstance(gobo,list) else[(-3.3,0,.36,12),(3.2,0,.36,12),(0,3.7,14,.3)]:
            o=plane('bar',w_,h_,m.m,(x,y,0));o.parent=g;o.visible_camera=False
def camera(tgt,az,el,dist,mm,f,foc=None,shift=(0,0)):
    c=bpy.data.cameras.new('c');o=add('c',c);t=Vector(tgt);a,e=az*q,el*q;o.location=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist;o.rotation_euler=(o.location-t).to_track_quat('Z','Y').to_euler();c.lens=mm;c.sensor_fit='VERTICAL';c.sensor_height=36;c.sensor_width=24;c.shift_x,c.shift_y=shift;c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(foc)-o.location).length if foc else dist;S.camera=o
exec(open(DIR+'shots.py').read())
S.render.engine='CYCLES';cy=S.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=3;cy.glossy_bounces=2;cy.transmission_bounces=2;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=6
S.cycles_curves.shape='RIBBONS';S.render.use_persistent_data=True
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,PCT;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=EXPO;S.render.image_settings.file_format='PNG';S.render.filepath=OUT;bpy.ops.render.render(write_still=True)
