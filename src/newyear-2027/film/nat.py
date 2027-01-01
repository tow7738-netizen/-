import dev;from dev import *
dev.WB=np.array([1.115,.99,.87])
d=load(glob.glob('r10/V30*')[0]);p=d['pos'];H,W=p.shape[:2]
# the window blurred by leaves and distance instead of a graphic cross; less vignette, cleaner blacks, finer grain
m=gobo(p,.1,soft=.42,bar=.10);u=p@Rr;v=p@Up;r=np.random.default_rng(8);lf=np.zeros((H,W))
for k in range(46):
    a,b=r.uniform(-4.5,-1.2),r.uniform(1.2,5.5);t=r.uniform(0,3.14);du,dv=u-a,v-b;x=du*np.cos(t)+dv*np.sin(t);y=-du*np.sin(t)+dv*np.cos(t);lf=np.maximum(lf,.55*np.exp(-((x/.42)**2+(y/.13)**2)**1.5))
m=m*(1-G(lf,10))[...,None]
L=d['sky']*1.12+d['sun']*(.05+.95*m);y=develop(L,.30,seed=3,grain=.55)
yy,xx=np.mgrid[0:H,0:W];vg=1-.13*(((xx/W-.5)*1.1)**2+((yy/H-.5))**2)*2;y=y/vg[...,None]
y=np.clip((y-.02)*1.05,0,1);l=y.mean(-1,keepdims=True);y=np.clip(l+(y-l)*1.06,0,1)
I=Image.fromarray((y*255).astype('u1')).rotate(-.7,Image.BICUBIC,center=(W/2,H*.6));c=.975
I=I.crop((int(W*(1-c)/2)+4,int(H*(1-c)/2),int(W*(1+c)/2)+4,int(H*(1+c)/2))).resize((W,H),Image.LANCZOS);I.save('../work/t10/nat.png')
