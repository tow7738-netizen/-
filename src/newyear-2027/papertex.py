import numpy as np,cv2
from scipy.ndimage import gaussian_filter as G
r=np.random.default_rng(3);W,H=1080,1920;nz=lambda s:(lambda q:q/q.std())(G(r.normal(0,1,(H,W)),s,mode='wrap'))
tooth=np.clip(.5+.20*nz(1.0)+.13*nz(2.2)+.05*nz(6),0,1)
for c,n in((0,'n1'),(1,'n2')):pass
cv2.imwrite('b13/paper.png',np.dstack([np.clip(.5+.16*nz(13),0,1),np.clip(.5+.16*nz(13),0,1),tooth])[...,::1]*255)
# brush daubs: every stroke samples the gradient a little off its place, with bristle streaks
off=np.full((H,W,3),.5,np.float32)
for k in range(5200):
    L=int(r.uniform(90,260));B=int(r.uniform(16,46));x,y=r.uniform(-60,W+60),r.uniform(-60,H+60);a=-.75+.55*np.sin(x/420+y/610)+r.normal(0,.20)
    u=np.linspace(0,1,L);v=np.linspace(-1,1,B);st=G(r.normal(0,1,B),.9);st=st/st.std();e=np.clip(np.minimum(u/.06,(1-u)/.22),0,1);m=np.clip(e[None]*1.5-.5*np.abs(G(r.normal(0,1,(B,L)),(.7,14)))*8*(u[None]>.55),0,1)*(1-np.abs(v)**6)[:,None]
    val=np.stack([np.full(B,.5+r.normal(0,.16)),np.full(B,.5+r.normal(0,.16)),.5+.10*st+r.normal(0,.07)],1);S=np.repeat(val[:,None],L,1).astype(np.float32);S=np.dstack([S,m*.85]).astype(np.float32)
    M=cv2.getRotationMatrix2D((L/2,B/2),-np.degrees(a),1);R=int(np.hypot(L,B))+2;M[0,2]+=R/2-L/2;M[1,2]+=R/2-B/2;T=cv2.warpAffine(S,M,(R,R));x0,y0=int(x-R/2),int(y-R/2);a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+R,W),min(y0+R,H)
    if a1<=a0 or b1<=b0:continue
    T=T[b0-y0:b1-y0,a0-x0:a1-x0];al=T[...,3:];d=off[b0:b1,a0:a1];d[:]=d*(1-al)+np.where(al>.01,T[...,:3]/np.maximum(al/.85,.01)*1,0)*al if False else d*(1-al)+T[...,:3]*al
cv2.imwrite('b13/brush.png',np.clip(off[...,::-1],0,1)*255)
