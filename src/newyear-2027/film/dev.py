# the darkroom: window light, film curve, halation, grain
import sys,numpy as np,OpenEXR,glob;from PIL import Image;from scipy.ndimage import gaussian_filter as G,median_filter as MF
def load(p):
    c=OpenEXR.File(p).channels();o={}
    for n in('sun','sky','pos'):
        k=[q for q in c if q.startswith(n)]
        if len(k)==1:o[n]=np.asarray(c[k[0]].pixels)[...,:3].astype('f4')
        else:o[n]=np.stack([c[[q for q in k if q.split('.')[-1].upper()==a][0]].pixels for a in(('X','Y','Z') if any(q.endswith('X') for q in k) else('R','G','B'))],-1).astype('f4')
    o['pos']=np.stack([MF(o['pos'][...,i],5) for i in range(3)],-1);return o
q=np.pi/180;el,az=28*q,-64*q;D=np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]);Rr=np.cross([0,0,1],D);Rr/=np.linalg.norm(Rr);Up=np.cross(D,Rr)
ss=lambda x,w:np.clip(x/w*.5+.5,0,1)**2*(3-2*np.clip(x/w*.5+.5,0,1))
def gobo(pos,sh,soft=.16,pw=1.55,ph=1.75,bar=.17,cols=(-4,2),rows=(0,3),off=(0,0),tilt=.05):
    u=pos@Rr-off[0]-sh;v=pos@Up-off[1];u=u+tilt*v;m=0
    a=ss(u-cols[0]*pw,soft)*ss(cols[1]*pw-u,soft)*ss(v-rows[0]*ph,soft)*ss(rows[1]*ph-v,soft)
    for c in range(cols[0]+1,cols[1]):a=a*(1-ss(bar/2-np.abs(u-c*pw),soft)*.94)
    for r in range(rows[0]+1,rows[1]):a=a*(1-ss(bar/2-np.abs(v-r*ph),soft)*.94)
    return G(a,1.6*pos.shape[0]/1920+.3)[...,None]
def develop(L,ev=0,seed=0,grain=1):
    h=L.shape[0]/1920;L=L*2**ev;hi=np.maximum(L-.9,0);L=L+np.stack([G(hi[...,c],14*h)*k for c,k in enumerate((.16,.06,.02))],-1)
    lum=L@np.array([.2126,.7152,.0722]);L=lum[...,None]+(L-lum[...,None])*.86
    x=np.log2(np.maximum(L,1e-5)/.18);y=1/(1+np.exp(-(x*np.array([.80,.79,.77])+np.array([.10,.07,.05]))*1.0));y=(y-.018)/.95
    y=y*.935+np.array([.030,.029,.031])   # lifted blacks, paper white
    r=np.random.default_rng(seed);n=r.normal(0,1,L.shape[:2]);n=G(n,.75*max(h,.6));n/=n.std();nc=np.stack([G(r.normal(0,1,L.shape[:2]),.9) for _ in range(3)],-1);nc/=nc.std();am=(.0165*(1-np.abs(2*y-0.9)**2*.5))*grain;y=y+am*(n[...,None]*.85+nc*.35)
    H,W=L.shape[:2];yy,xx=np.mgrid[0:H,0:W];vg=1-.13*(((xx/W-.5)*1.1)**2+((yy/H-.5))**2)*2;return np.clip(y*vg[...,None],0,1)
if __name__=='__main__':
    p,o,sh,ev=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);off=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else(0,0)
    d=load(glob.glob(p+'*')[0]);m=gobo(d['pos'],sh,off=off);Image.fromarray((develop(d['sky']+d['sun']*(.05+.95*m),ev)*255).astype('u1')).save(o)
