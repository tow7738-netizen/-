# assemble: 24 fps, five set-ups, locked-off camera. usage: cutit.py all | t t t
import sys,os;from dev import *;from multiprocessing import Pool
FPS=24;N=230;EV=.42
#       in  out  light drift          gobo offset  ev
SH={'W':(0,66,-.10,.16,(0,0),0),'M':(66,97,-.05,.10,(0,0),0),'O':(97,138,-.10,.06,(0,0),0),'J':(138,170,-.05,.10,(0,0),0),'F':(170,230,.0,.26,(0,-1.55),0)}
def src(s,i):
    if s=='W':
        if i<18:return 'W0.000'
        if i<21:return 'W-0.100'
        k=(i-21)//2;L=['0.140','0.290','0.430','0.570','0.710','0.860','1.100','1.200'];return 'W'+(L[k] if k<8 else '1.000')
    if s=='O':k=max(0,(i-4)//2);return 'O%.3f'%min(1,k/10)
    return s+'0.000'
Tt={n:np.asarray(Image.open(f'ti_{n}.png')).astype('f4')/255 for n in 'wofl'}
TI=[('w',8,62,10,6),('o',107,136,8,4),('f',180,999,16,1),('l',196,999,16,1)]
C={}
def get(n):
    if n not in C:
        if len(C)>1:C.clear()
        d=load(glob.glob(f'r/{n}_*')[0]);z=1920/d['sky'].shape[0]
        if z!=1:
            im=lambda a:np.stack([np.asarray(Image.fromarray(a[...,c]).resize((1080,1920),Image.LANCZOS)) for c in range(3)],-1);d={k:im(v) for k,v in d.items()};d['sun']=np.maximum(d['sun'],0);d['sky']=np.maximum(d['sky'],0)
        C[n]=d
    return C[n]
def frame(i):
    for s,(a,b,s0,s1,off,ev) in SH.items():
        if a<=i<b:break
    d=get(src(s,i-a));u=(i-a)/(b-a);t=i/FPS
    m=gobo(d['pos'],s0+(s1-s0)*u,off=off);L=d['sky']+d['sun']*(.05+.95*m)*(1+.035*np.sin(t*1.7)+.02*np.sin(t*3.9+1))
    im=develop(L,EV+ev+.01*np.sin(i*2.1),seed=i+1)
    for n,t0,t1,fi,fo in TI:
        o=min(1,max(0,(i-t0)/fi))*min(1,max(0,(t1-i)/fo))
        if o>0:T=Tt[n];al=T[...,3:]*o;im=im*(1-al)+T[...,:3]*al
    dx,dy=.55*np.sin(t*2.3)+.3*np.sin(t*7.1),.5*np.sin(t*1.9+2)+.3*np.sin(t*6.3);I=Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1'));z=1.004
    return I.transform((1080,1920),Image.AFFINE,(1/z,0,540*(1-1/z)+dx,0,1/z,960*(1-1/z)+dy),Image.BICUBIC)
def job(i):
    frame(i).save(f'fr9/{i:04d}.jpg' if A0 else f'x/c_{i}.jpg',quality=97,subsampling=0)
A0=sys.argv[1]=='all'
if __name__=='__main__':
    os.makedirs('fr9',exist_ok=True);L=list(range(N)) if A0 else [int(v) for v in sys.argv[1:]]
    with Pool(4) as p:p.map(job,L,chunksize=10 if A0 else 1)
