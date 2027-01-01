# animates the customer's own still: flour falls, the sheep gathers on bare cloth, hands breathe and tap
import cv2,numpy as np,sys,os
from multiprocessing import Pool
cv2.setNumThreads(1);FPS=30;N=264;H,W=1920,1080
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
a=cv2.imread('../work/t10/muse.png').astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R=np.random.default_rng(4)
P=np.array([(45,300),(50,235),(85,190),(130,160),(240,140),(340,125),(385,70),(430,45),(500,55),(530,78),(548,120),(535,155),(490,160),(505,215),(492,290),(478,330),(500,412),(478,420),(445,350),(428,352),(462,430),(435,442),(405,385),(380,352),(270,375),(240,410),(272,485),(248,495),(200,425),(188,430),(214,500),(180,510),(120,410),(90,340),(72,310)])+[220,980]
m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[P.astype(np.int32)],1);m=cv2.dilate(m,cv2.getStructuringElement(2,(27,27)))
st=np.zeros((H,W),np.uint8);cv2.fillPoly(st,[np.array([(238,668),(300,700),(380,715),(470,700),(515,672),(560,800),(580,985),(250,985),(236,800)],np.int32)],1)
def fill(img,mask,src):
    ok=1-mask.astype(np.float32);num=0;den=0
    for s,k in((7,1),(20,.05),(60,.002),(160,.00005)):num=num+k*G(img*ok[...,None],s);den=den+k*G(ok,s)
    lo=G(num/(den[...,None]+1e-9),4)
    y0,y1,x0,x1=src;t=img[y0:y1,x0:x1];t=t-G(t,9);t=np.clip(t,-26,26);h,w=t.shape[:2]   # weave resynthesised with random phase: no repeats
    wn=np.sqrt(np.hanning(h)[:,None]*np.hanning(w)[None])[...,None];q=np.zeros((1024,1024,3));q[:h,:w]=(t-t.mean((0,1)))*wn;ph=np.angle(np.fft.fft2(R.normal(0,1,(1024,1024))));t=np.real(np.fft.ifft2(np.fft.fft2(q,axes=(0,1))*np.exp(1j*ph)[...,None],axes=(0,1)));t*=(img[y0:y1,x0:x1]-G(img[y0:y1,x0:x1],9)).std()/t.std()*.95;t=np.tile(t,(2,2,1))[:H,:W]
    f=G(mask.astype(np.float32),5)[...,None];f=np.clip(f*1.6-.3,0,1);return img*(1-f)+(lo+t)*f
base=fill(a,st,(1100,1330,120,255))               # falling streaks baked into the still removed
bare=fill(base,m,(1530,1770,330,760))             # cloth before the sheep
base=base.astype(np.float32);bare=bare.astype(np.float32)
# when each crumb of flour lands
n=lambda s:(lambda q:(q-q.mean())/q.std())(G(R.normal(0,1,(H,W)).astype(np.float32),s))
g=n(1.5)*.55+n(4)*.5+n(14)*.45+n(45)*.35;rk=(g-g.min())/(g.max()-g.min());rk=np.clip((rk-.2)/.6,0,1)
LT=.55+1.0*np.hypot((xx-470)/330,(yy-1130)/380)+rk*2.5
# hands and sieve
hw=np.clip((690-yy)/60,0,1)*np.clip((648-xx)/26,0,1);hw=G(hw,9);hw*=np.clip(yy/120,0,1)*.6+.4
TAP=[.35,.95,1.5,2.1,2.65,3.25,3.85,4.4]
def hand(t):
    dx=3.2*np.sin(t*1.5)+1.6*np.sin(t*3.1+1);dy=2.4*np.sin(t*1.15+.7);r=.0035*np.sin(t*1.3)
    for p in TAP:
        u=t-p
        if u>0:dy+=7*np.exp(-u*13)*np.sin(u*34);r+=.006*np.exp(-u*12)*np.sin(u*30)
    return dx,dy,r
def env(t):return np.clip(t/.3,0,1)*np.clip((5.2-t)/1.0,0,1)*(.42+.9*sum(np.exp(-max(t-p,0)*5)*(t>p) for p in TAP))
M=70000;b=R.uniform(0,5.3,M);keep=R.uniform(0,1.45,M)<np.array([env(x) for x in b]);b=b[keep];M=len(b)
u=np.clip(R.normal(0,.5,M),-1,1);x0=378+u*138;y0=552+150*np.sqrt(np.maximum(0,1-(u*138/172)**2))+R.uniform(-6,4,M);v0=R.uniform(120,330,M);gr=R.uniform(500,900,M);ye=y0+R.beta(1.5,1.5,M)*720+60;dr=R.normal(16,26,M)+u*40;al=R.uniform(.2,.85,M)**1.2;th=np.ones(M,int)
K=70;mx=R.uniform(100,900,K);my=R.uniform(500,1500,K);mv=R.uniform(-9,14,(K,2));ms=R.uniform(.8,2.6,K);ma=R.uniform(.05,.22,K);mp=R.uniform(0,6,K)
nl=[cv2.resize(G(R.normal(0,1,(90,110)).astype(np.float32),8),(1600,1300)) for _ in range(2)];nl=[q/q.std() for q in nl]
ov=cv2.imread('../work/out13/th_ov.png',-1).astype(np.float32);S=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
LAND=np.array([240,247,251],np.float32)[[0,1,2]]
def frame(f):
    t=f/FPS;k=S((t-LT)/.28)[...,None];k=np.maximum(k,S((t-4.6)/.7));o=(bare*(1-k)+base*k).astype(np.float32)
    dx,dy,r=hand(t);e=1-S((t-5.6)/1.6)*.55;dx*=e;dy*=e;r*=e
    o=cv2.remap(o,(xx-(dx-r*(yy-300))*hw).astype(np.float32),(yy-(dy+r*(xx-400))*hw).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    sh=8;L=np.zeros((H,W),np.float32);L2=np.zeros((H,W),np.float32)
    A=t-b;ok=np.flatnonzero((A>0)&(A<2.2))
    for i in ok:
        q=A[i];y=y0[i]+v0[i]*q+gr[i]*q*q/2
        if y>ye[i]:continue
        q2=max(0,q-.014);yb=y0[i]+v0[i]*q2+gr[i]*q2*q2/2;p=(y-y0[i])/(ye[i]-y0[i]);X=x0[i]+dr[i]*q+dx+5*np.sin(q*4+i);c=al[i]*min(1,p*12)*min(1,(1-p)*5)
        cv2.line(L if i%3 else L2,(int(X*sh),int((yb+dy)*sh)),(int((X+dr[i]*.014)*sh),int((y+dy)*sh)),float(c),int(th[i]),cv2.LINE_AA,3)
    L=G(L,.6)*1.15+G(L2,1.3)*1.2;haze=G(L,26)*.55
    for i in range(K):
        X=mx[i]+mv[i,0]*t*2+8*np.sin(t*.7+mp[i]);Y=my[i]+mv[i,1]*t*2;q=np.zeros((21,21),np.float32);cv2.circle(q,(10*8,10*8),int(ms[i]*8),float(ma[i]*(.5+.5*np.sin(t*1.1+mp[i]))*S(t/1.5)),-1,cv2.LINE_AA,3);q=G(q,1.1);yi,xi=int(Y),int(X)
        if 12<yi<H-12 and 12<xi<W-12:L[yi-10:yi+11,xi-10:xi+11]+=q
    L=np.clip(L+haze,0,.9)[...,None];lit=(.62+.38*np.clip(G(base,30)/190,0,1));o=o*(1-L)+LAND*lit*L
    # leaves moving far outside the window
    M1=np.float32([[1,0,60+t*17],[0,1,120+22*np.sin(t*.55)]]);M2=np.float32([[1,0,200-t*9],[0,1,90+t*7]])
    z=cv2.warpAffine(nl[0],M1,(540,960),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)*.6+cv2.warpAffine(nl[1],M2,(540,960),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)*.5
    o=o*(1+.055*cv2.resize(z,(W,H)))[...,None]
    s=1+.045*S(t/8.8)*1.0;cx,cy=540,1120;o=cv2.warpAffine(o,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    o=o+cv2.resize(np.random.default_rng(f).normal(0,1.5,(H,W)).astype(np.float32),(W,H))[...,None]
    q=(ov[...,3:]/255)*S((t-5.3)/1.3);o=o*(1-q)+ov[...,:3]*q
    cv2.imwrite(f'fr/{f:04d}.jpg',np.clip(o,0,255).astype(np.uint8),[1,96])
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True);F=range(N) if sys.argv[1]=='all' else list(map(int,sys.argv[1:]))
    cv2.imwrite('bare.png',bare)
    with Pool(4) as p:p.map(frame,F,chunksize=1)
