# the red sheep drawn by hand: gouache fill, coloured-pencil curls and line. three drawings of each pose, so the line "breathes".
import numpy as np,cv2,json,sys
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter as G
Z={'s':dict(hd=(590,232),hr=0,ear=(455,262)),'1':dict(hd=(594,272),hr=4,ear=(455,300)),'0':dict(hd=(594,272),hr=4,ear=(450,296)),'2':dict(hd=(588,172),hr=-16,ear=(430,232))}
SS=2;N=768*SS
def hx(h):return np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)   # bgr
class Page:
    def __init__(s,w,h,seed):
        s.w,s.h=w*SS,h*SS;s.c=np.zeros((s.h,s.w,3),np.float32);s.a=np.zeros((s.h,s.w),np.float32);s.r=np.random.default_rng(seed)
        n=s.r.normal(0,1,(s.h,s.w));t=G(n,1.5)/G(n,1.5).std()*.6+G(n,3.2)/G(n,3.2).std()*.5;s.tooth=np.clip(.5+t*.42,0,1);n=np.random.default_rng(5).normal(0,1,(s.h//8+2,s.w//8+2));s.wash=cv2.resize(G(n,4)/G(n,4).std(),(s.w,s.h),interpolation=cv2.INTER_CUBIC)
    def lay(s,m,col,al=1,tooth=0.,wash=0.):
        m=np.clip(m,0,1)*al
        if tooth:m=m*np.clip((s.tooth-(tooth-.5))*2.2,0,1)
        c=hx(col)[None,None]*(1+wash*s.wash[...,None]) if wash else hx(col)[None,None];k=m+s.a*(1-m);s.c=np.where(k[...,None]>1e-4,(c*m[...,None]+s.c*(s.a*(1-m))[...,None])/np.maximum(k,1e-4)[...,None],s.c);s.a=k
    def line(s,pts,w,col,al=.9,tooth=.5,taper=True):   # a pencil: a few overlapping passes with pressure
        p=np.asarray(pts,np.float32);n=len(p);a=np.maximum((p.min(0)-w-8).astype(int),0)*SS;b=np.minimum((p.max(0)+w+9).astype(int)*SS,[s.w,s.h])
        if (b<=a).any():return
        m=np.zeros((b[1]-a[1],b[0]-a[0]),np.float32)
        for k in range(2):
            j=(p+s.r.normal(0,.7,2)+np.cumsum(s.r.normal(0,.16,(n,2)),0))*SS-a
            for i in range(n-1):
                u=i/max(1,n-2);pr=(.55+.45*np.sin(np.pi*min(1,max(0,u*.9+.05)))) if taper else 1
                cv2.line(m,tuple(int(v*16) for v in j[i]),tuple(int(v*16) for v in j[i+1]),.75,max(1,int(round(w*SS*pr*(.8+.1*k)))),cv2.LINE_AA,4)
        sl=(slice(a[1],b[1]),slice(a[0],b[0]));f=(s.c,s.a,s.tooth,s.wash);s.c,s.a,s.tooth,s.wash=[q[sl] for q in f];s.lay(m,col,al,tooth);c_,a_=s.c,s.a;s.c,s.a,s.tooth,s.wash=f;s.c[sl]=c_;s.a[sl]=a_
    def out(s):
        o=np.dstack([np.clip(s.c,0,255),np.clip(s.a,0,1)*255]);pm=o.copy();pm[...,:3]*=pm[...,3:]/255;pm=cv2.resize(pm,(s.w//SS,s.h//SS),interpolation=cv2.INTER_AREA);pm[...,:3]=np.clip(pm[...,:3]/np.maximum(pm[...,3:],1)*255,0,255);return pm.astype(np.uint8)
def smooth(c,k):
    c=c[:,0].astype(np.float32);return np.stack([np.convolve(np.r_[c[-k:,i],c[:,i],c[:k,i]],np.ones(2*k+1)/(2*k+1),'valid') for i in(0,1)],1).astype(np.float32)
def cont(m,k=5):
    cs,_=cv2.findContours((m>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);return[smooth(c,k) for c in cs if len(c)>120]
def fill(pg,poly,col,**k):
    m=np.zeros((pg.h,pg.w),np.float32);cv2.fillPoly(m,[(np.asarray(poly)*SS*16).astype(np.int32)],1.,cv2.LINE_AA,4);pg.lay(G(m,.8),col,**k);return m
RED,DK,LT,LN='#c64a3a','#7f211b','#f0a07e','#651c17';BR,BRL,EAR='#7d4638','#3a1b16','#693629'
def legs(pg,m):
    for c in cont(m,7):
        fill(pg,c,BR,wash=.03)
        for _ in range(26):
            i=pg.r.integers(len(c));p=c[i];q=p+np.array([pg.r.normal(0,5),pg.r.uniform(16,34)]);mm=np.zeros((pg.h,pg.w),np.float32)
            if cv2.pointPolygonTest(c.reshape(-1,1,2),(float(q[0]),float(q[1])),False)>0:pg.line([p,(p+q)/2,q],3,'#5a2c22',.5,.55)
        pg.line(np.r_[c,c[:6]][::5],5,BRL,.9,.42,False)
LG={'1':[((505,455),(655,508)),((555,420),(690,448)),((235,480),(92,548)),((190,440),(62,482))],'0':[((250,505),(318,606)),((480,490),(432,566)),((350,510),(372,578)),((500,480),(468,560))],'2':[((505,385),(665,350)),((560,345),(696,286)),((275,535),(202,630)),((215,505),(134,568))],'s':[]}
def limb(pg,a,b,far):
    a,b=np.array(a,float),np.array(b,float);b=b+(b-a)*.06;d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);e=np.linspace(-1.57,1.57,12);cap=np.stack([b+d*19*np.cos(x)+n*24*np.sin(x) for x in e]);o=np.r_[[a-n*29,(a+b)/2-n*24],cap,[(a+b)/2+n*24,a+n*29]]
    fill(pg,o,'#6a392d' if far else BR,wash=.04);h=np.r_[[b-d*6-n*24],cap,[b-d*6+n*24]];fill(pg,h,'#4a241c',al=.9)
    for k in range(7):
        p=a+(b-a)*pg.r.uniform(.1,.7)+n*pg.r.uniform(-4,18);pg.line([p,p+d*12,p+d*26],3,'#4f271e',.55,.5)
    pg.line(np.concatenate([np.linspace(o[i],o[i+1],4)[:-1] for i in range(len(o)-1)]),5,BRL,.92,.36,False)
def sheep(job):
    pose,v=job;pg=Page(768,768,100+v*17+ord(pose));r=np.random.default_rng(ord(pose));I=cv2.imread(f'../bl/wf/{pose}.png',-1).astype(np.float32);b,g,rr,al=[I[...,i] for i in range(4)];al=al/255
    hue=G(rr,2)/np.maximum(G(g,2),1);wool=G(((hue>2.35)&(al>.5)).astype(np.float32),7)>.5;z=Z[pose];a=np.radians(z['hr']);hx_,hy=z['hd'];H=lambda u,w:(hx_+u*np.cos(a)-w*np.sin(a),hy+u*np.sin(a)+w*np.cos(a))
    yy,xx=np.mgrid[0:768,0:768];U=(xx-hx_)*np.cos(a)+(yy-hy)*np.sin(a);V=-(xx-hx_)*np.sin(a)+(yy-hy)*np.cos(a);face=((U-26)/118)**2+((V)/104)**2<1
    n,l,st,_=cv2.connectedComponentsWithStats(wool.astype(np.uint8));wool=l==1+st[1:,4].argmax();cs,_=cv2.findContours(wool.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);wf=np.zeros((768,768),np.uint8);cv2.drawContours(wf,cs,-1,1,-1);wool=wf>0
    brown=(al>.5)&~wool&~face&(yy>hy+105);brown=G(brown.astype(np.float32),3)
    for k in(1,3,0,2):
        if LG[pose]:limb(pg,*LG[pose][k],k%2)
    # wool: a soft cloud of scallops
    c=max(cont(wool.astype(np.float32),9),key=len);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];n=int(L[-1]/38);tt=(np.arange(n)+r.uniform(-.13,.13,n))*L[-1]/n;P=np.stack([np.interp(tt%L[-1],L,c[:,i]) for i in(0,1)],1)
    ctr=np.zeros((pg.h,pg.w),np.float32);cv2.fillPoly(ctr,[(c*SS).astype(np.int32)],1.);R=r.uniform(20,25,n);D=c.mean(0)-P;D/=np.linalg.norm(D,axis=1,keepdims=True);Q=P+D*R[:,None]*.62
    for p,q in zip(Q,R):cv2.circle(ctr,tuple(int(x*SS) for x in p),int(q*SS),1.,-1,cv2.LINE_AA)
    pg.lay(G(ctr,1.2),RED,wash=.03)
    hl=np.clip((330-cv2.resize((yy+.35*(xx-300)).astype(np.float32),(N,N)))/260,0,1);pg.lay(G(ctr,2)*hl,'#e27458',.42,.5);sh=np.clip((cv2.resize(yy.astype(np.float32),(N,N))-400)/260,0,1);pg.lay(G(ctr,2)*sh,DK,.34,.55)
    # curls
    pts=[];ok=cv2.erode((ctr>.5).astype(np.uint8),np.ones((34,34)))
    for _ in range(5000):
        p=r.uniform(60,720,2)
        if ok[int(p[1]*SS),int(p[0]*SS)] and not(((p[0]-hx_-22)/104)**2+((p[1]-hy)/88)**2<1) and all((p[0]-o[0])**2+(p[1]-o[1])**2>(44+14*((i_*7)%3))**2 for i_,o in enumerate(pts)):pts.append(p)
    for p in pts:
        t=np.linspace(0,r.uniform(1.25,1.7)*6.283,26);s=r.choice([-1,1]);r0=r.uniform(17,29);rad=r0*(1-.72*t/t[-1]);ph=r.uniform(0,6.283);q=np.stack([p[0]+rad*np.cos(ph+s*t),p[1]+rad*.92*np.sin(ph+s*t)],1)
        pg.line(q+[-3.5,-4],6,LT,.8,.50);pg.line(q,6,DK,.92,.40)
        if r.random()<.55:
            o=p+r.normal(0,1,2)*4+[24,18]
            if not ok[min(N-1,int(o[1]*SS)),min(N-1,int(o[0]*SS))]:continue
            tt_=np.linspace(0,2.4,9);pg.line(np.stack([o[0]+8*np.cos(ph+tt_),o[1]+8*np.sin(ph+tt_)],1),4,DK,.6,.5)
    for p,d,q in zip(Q,D,R):   # the scalloped line
        an=np.arctan2(-d[1],-d[0]);tt_=an+np.linspace(-1.12,1.0,13);pg.line(np.stack([p[0]+q*np.cos(tt_),p[1]+q*np.sin(tt_)],1),6.4,LN,.95,.36)
    # head
    E=np.linspace(0,6.283,90);R_=lambda e:np.stack(H(8+96*np.cos(e)+14*np.exp(-((e if True else 0)-0)**2*3)+14*np.exp(-(e-6.283)**2*3),0*e+80*np.sin(e)*(1-.16*np.cos(e))),1);hd=R_(E)
    fill(pg,hd,BR,wash=.03)
    hm=np.zeros((pg.h,pg.w),np.float32);cv2.fillPoly(hm,[(hd*SS).astype(np.int32)],1.)
    for k in range(15):
        u=-70+k*12+r.normal(0,2);q=np.stack(H(np.linspace(u,u-26,6),np.linspace(20,74,6)),1);m=Page.line
        if all(cv2.pointPolygonTest(hd.astype(np.float32).reshape(-1,1,2),(float(x),float(y)),False)>0 for x,y in q):pg.line(q,3.4,'#5b2e24',.5,.56)
    ck=np.stack(H(30+20*np.cos(E),30+13*np.sin(E)),1);fill(pg,ck,'#c96a52',al=.55,tooth=.5)
    pg.line(hd[::3],5.6,BRL,.9,.42,False)
    pg.line([H(-6+24*np.cos(t),-8-26*np.sin(t)) for t in np.linspace(3.2,-.05,14)],8.5,'#1f0d0a',.97,.2)
    pg.line([H(62+u*36,20+13*np.sin(u*3.14)-u*9) for u in np.linspace(0,1,9)],5.4,'#1f0d0a',.95,.3);pg.line([H(78+u*18,-26+u*8) for u in np.linspace(0,1,5)],5,'#1f0d0a',.9,.3)
    # forelock over the brow
    for u,w,q in[(-74,-62,27),(-40,-80,27),(-2,-86,25),(32,-74,20)]:
        x,y=H(u,w);e=np.linspace(0,6.283,40);fill(pg,np.stack([x+q*np.cos(e),y+q*.9*np.sin(e)],1),RED,wash=.03);t=np.linspace(0,9,24);s=q*.62*(1-.7*t/9);pg.line(np.stack([x+s*np.cos(t+u),y+s*np.sin(t+u)],1),4.8,DK,.85,.46);e=np.linspace(.1,2.9,14);pg.line(np.stack([x+q*np.cos(e),y+q*.9*np.sin(e)],1),5,LN,.85,.45)
    # ear
    ex,ey=z['ear'];a2=np.radians(40+z['hr']*.7);e=np.linspace(0,6.283,60);X=33*np.cos(e)*(1-.18*np.sin(e));Y=60*np.sin(e);er=np.stack([ex+X*np.cos(a2)-Y*np.sin(a2),ey+X*np.sin(a2)+Y*np.cos(a2)],1);fill(pg,er,EAR,wash=.03);X*=.5;Y*=.62;fill(pg,np.stack([ex+X*np.cos(a2)-Y*np.sin(a2),ey+4+X*np.sin(a2)+Y*np.cos(a2)],1),'#a55a48',al=.6,tooth=.5);pg.line(er[::2],5.4,BRL,.9,.42,False)
    cv2.imwrite(f'b13/{pose}_{v}.png',pg.out())
def leg(job):
    i,v=job;pg=Page(73,150,900+i*7+v);I=cv2.imread(f'../bl/wf/L{i}.png',-1)[...,3].astype(np.float32)/255;I=np.pad(I,((0,0),(0,0)));I[:3]=0;legs(pg,G(I,1.5));cv2.imwrite(f'b13/L{i}_{v}.png',pg.out())
def nods(v):
    O=768;P=np.array([(1130,960),(1115,905),(1180,800),(1290,780),(1400,800),(1540,860),(1540,1040),(1410,1095),(1330,1080),(1288,1060),(1255,1100),(1190,1100),(1140,1070)])-O
    m=np.zeros((768,768),np.float32);cv2.fillPoly(m,[P.astype(np.int32)],1.);w=cv2.GaussianBlur(m,(0,0),34);w=np.clip((w-.12)/.72,0,1);w=w*w*(3-2*w)
    pr=cv2.imread(f'b13/s_{v}.png',-1).astype(np.float32);pr[...,:3]*=pr[...,3:]/255;yy,xx=np.mgrid[0:768,0:768].astype(np.float32);px,py=1215-O,1075-O
    for i in range(31):
        X,Y=xx.copy(),yy.copy()
        for _ in range(6):
            W=cv2.remap(w,X,Y,1);t=-np.radians(i*.5-2)*W;dx,dy=xx-px,yy-py;X=(px+np.cos(t)*dx-np.sin(t)*dy).astype(np.float32);Y=(py+np.sin(t)*dx+np.cos(t)*dy).astype(np.float32)
        q=cv2.remap(pr,X,Y,2);al=np.clip(q[...,3:],0,255);q[...,:3]=np.clip(q[...,:3]/np.maximum(al,1)*255,0,255);q[...,3:]=al;cv2.imwrite(f'b13/w{i}_{v}.png',q.astype(np.uint8))
if __name__=='__main__':
    V=range(int(sys.argv[1]) if len(sys.argv)>1 else 3)
    with Pool(4) as p:p.map(sheep,[(q,v) for v in V for q in 's102'],1);p.map(leg,[(i,v) for v in V for i in range(4)]);p.map(nods,V,1)
