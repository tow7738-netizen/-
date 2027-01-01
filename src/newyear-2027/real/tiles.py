import numpy as np;from PIL import Image;from scipy.ndimage import gaussian_filter as G
r=np.random.default_rng(3)
# woven linen: threads of uneven thickness, height + tone
N=2048;n=128;p=N//n
def warp():
    a=G(r.normal(0,1,(N,N)),(90,5),mode='wrap');a/=a.std();return a
y,x=np.mgrid[0:N,0:N]/p
wx=warp()*.10;wy=warp().T*.10
tx=x+wx;ty=y+wy
over=((np.floor(tx)+np.floor(ty))%2)
cx=np.abs(np.sin(np.pi*tx))**.6;cy=np.abs(np.sin(np.pi*ty))**.6
tw=r.normal(0,1,n);tv=r.normal(0,1,n)
hx=cx*(.55+.45*np.abs(np.sin(np.pi*ty)))*(1+.10*tw[np.floor(tx).astype(int)%n]);hy=cy*(.55+.45*np.abs(np.sin(np.pi*tx)))*(1+.10*tv[np.floor(ty).astype(int)%n])
h=np.where(over>0,np.maximum(hx,hy*.55),np.maximum(hy,hx*.55))
fib=G(r.normal(0,1,(N,N)),(5,.8),mode='wrap')+G(r.normal(0,1,(N,N)),(.8,5),mode='wrap');fib/=fib.std()
h=np.clip(h*.8+fib*.05,0,1.2)/1.2
tone=np.where(over>0,tw[np.floor(tx).astype(int)%n],tv[np.floor(ty).astype(int)%n])
Image.fromarray((h*255).astype('u1')).save('linen_h.png')
Image.fromarray((np.clip(.62+.30*(h-.5)+.045*tone+.03*fib,0,1)*255).astype('u1')).save('linen_c.png')
# hanji: long mulberry fibres in soft pulp
from PIL import ImageDraw
im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im)
for i in range(1500):
    a=r.uniform(0,6.28);px,py=r.uniform(0,N,2);c=r.normal(0,.03);pts=[]
    for k in range(int(r.integers(12,60))): pts.append((px,py));px+=6*np.cos(a);py+=6*np.sin(a);a+=c+r.normal(0,.06)
    for ox in(-N,0,N):
        for oy in(-N,0,N): d.line([(u+ox,v+oy) for u,v in pts],fill=int(r.integers(60,230)),width=int(r.choice([1,1,2,2,3])))
f=G(np.asarray(im)/255.,.8,mode='wrap')
c=lambda s:(lambda q:q/q.std())(G(r.normal(0,1,(N,N)),s,mode='wrap'))
hj=np.clip(.45+.06*c(2)+.07*c(14)+.05*c(70)+.35*f,0,1)
Image.fromarray((hj*255).astype('u1')).save('hanji.png')
# kraft liner: short fibres, specks, faint flute lines every 3.2mm handled in shader
im=Image.new('L',(N,N),128);d=ImageDraw.Draw(im)
for i in range(26000):
    a=r.normal(0,.5);px,py=r.uniform(0,N,2);L=r.uniform(6,34);d.line([(px,py),(px+L*np.cos(a),py+L*np.sin(a))],fill=int(128+r.normal(0,34)),width=1)
for i in range(900): px,py=r.uniform(0,N,2);d.ellipse([px,py,px+r.uniform(1,3.5),py+r.uniform(1,3)],fill=int(r.integers(40,90)))
k=G(np.asarray(im)/255.,.7,mode='wrap')+.018*c(1.5)+.02*c(40)
Image.fromarray((np.clip(k,0,1)*255).astype('u1')).save('kraft.png')
