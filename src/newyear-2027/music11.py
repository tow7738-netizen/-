import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=8.8;N=int(sr*D);rng=np.random.default_rng(7);dry=np.zeros((N+sr*4,2));wet=dry.copy()
def f(m):return 440*2**((m-69)/12)
def put(x,t,g=1,pan=0,w=.3):
    i=max(0,int(t*sr));x=x*g;st=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.3;n=min(len(st),len(dry)-i);dry[i:i+n]+=st[:n];wet[i:i+n]+=st[:n]*w
def flt(x,a,b=None,k='low'):return sosfilt(butter(2,[a,b] if b else a,k if not b else 'band',fs=sr,output='sos'),x)
def pluck(m,d=2.2,br=.55,bend=0): # gayageum-like string: Karplus-Strong
    p=int(sr/f(m));n=int(d*sr);e=rng.uniform(-1,1,p);e=flt(np.tile(e,3),1500+5500*br)[p:2*p];y=np.zeros(n+p);y[:p]=e
    for i in range(p,n+p,p-1):
        j=min(i+p-1,n+p);L=j-i;a=y[i-p:i-p+L];b=y[i-p+1:i-p+1+L];y[i:j]=.997*(.5*a+.5*b)
    y=y[:n]*np.linspace(1,0,n)**.6
    if bend:
        t=np.arange(n)/sr;ph=np.arange(n)+bend*np.exp(-t*9)*60*np.sin(t*34);y=np.interp(ph,np.arange(n),y)
    return y/np.abs(y).max()
def boom(a=150,b=52,d=.5):t=np.arange(int(d*sr))/sr;return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*28))/28))*np.exp(-t*8)
def tok(fr=900,d=.09):t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.7*t))*np.exp(-t*55)
def pop(fr):t=np.arange(int(.12*sr))/sr;return np.sin(2*np.pi*(fr*t+fr*3.2*t*t))*np.exp(-t*38)*np.minimum(t*900,1)
def bell(m,d=3):t=np.arange(int(d*sr))/sr;return sum(np.sin(2*np.pi*f(m)*k*t)*a*np.exp(-t*q) for k,a,q in[(1,1,1.6),(2.0,.35,2.6),(3.01,.2,4),(5.4,.1,7)])
def shaker(d=.07):n=int(d*sr);return flt(rng.normal(0,1,n),6000,None,'high')*np.exp(-np.arange(n)/sr*60)
def pad(ms,d):
    t=np.arange(int(d*sr))/sr;y=sum(np.sin(2*np.pi*f(m)*(1+dt)*t+rng.uniform(0,6))/(1+k*.9) for m in ms for dt in(-.002,.0018) for k in range(1))
    y+=.25*sum(np.sin(4*np.pi*f(m)*t) for m in ms);return y/len(ms)*np.minimum(t/.8,1)*np.minimum((d-t)/1.2,1)
B=.6


def jang(hi):  # janggu: deep left head, dry right head
    if hi: n=int(.12*sr);t=np.arange(n)/sr;return (flt(rng.normal(0,1,n),1400,5200)*.9+np.sin(2*np.pi*430*t)*.5)*np.exp(-t*48)
    return boom(125,68,.42)
def bass(m,d=.42):t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*f(m)*t)+.3*np.sin(4*np.pi*f(m)*t))*np.exp(-t*5)*np.minimum(t*200,1)*np.minimum((d-t)*40,1)
_put=put
def put(x,t,*k):   # the shorter cut: lift one second from the hang and the hops near the end
    if 3.5<=t<4.5 or 8.5<=t<9.95: return
    return _put(x,t+(0 if t<2.2 else .14 if t<3.5 else -.72 if t<9.95 else -2.22),*k)
B=.5
# pickup run under the sheep's bounds
for i,(t,m,v) in enumerate([(0,62,.34),(.25,69,.28),(.5,74,.34),(.75,69,.26),(1.0,71,.34),(1.2,74,.26),(1.3,76,.27),(1.4,78,.28),(1.5,81,.30),(1.6,83,.30),(1.72,86,.32)]): put(pluck(m,1.8,.5),t,v,((i*7)%5-2)*.12,.35)
for t in(0,.5,1.0): put(jang(0),t,.42,0,.1)
for t in(.25,.4,.75,.9,1.25): put(jang(1),t,.12,.25,.15)
n=int(.7*sr);put(flt(rng.normal(0,1,n),900,5000)*np.sin(np.linspace(0,np.pi,n))**2,1.25,.07)
# land, lid bursts open
put(jang(0),2.0,.95,0,.2);put(pluck(50,2.5,.6,1.5),2.0,.5);put(pluck(62,2.2,.6,1.5),2.0,.36)
n=int(.5*sr);put(flt(rng.normal(0,1,n),1500,7000)*np.exp(-np.linspace(0,7,n)),2.24,.15,0,.4)
for i,m in enumerate([74,78,81,83,86,90,93]): put(pluck(m,2.2,.5),2.26+i*.055,.22,i*.14-.4,.6);put(bell(m+12,2.2),2.3+i*.055,.035,i*.16-.5,.9)
# hang time: weightless
put(flt(pad([55,62,66,69],1.9),2200),2.25,.30,0,.6)
for i,(t,m) in enumerate([(3.0,81),(3.25,78),(3.5,83),(3.75,81),(4.0,86),(4.25,83),(4.5,78),(4.62,76),(4.74,74),(4.86,71)]): put(pluck(m,1.9,.45),t,.25,((i*5)%5-2)*.15,.55)
for b in range(4,10): put(shaker(),b*B+.25,.07,.3);put(jang(1),b*B,.07,.2)
n=int(.55*sr);put(flt(rng.normal(0,1,n),600,4500)*np.linspace(0,1,n)**3,4.45,.12)
# shut + greeting groove
put(jang(0),5.0,1.0,0,.2)
for i,m in enumerate([86,90,93]): put(bell(m,3),5.0+i*.05,.06,i*.3-.3,.8)
mel=[(5.0,62),(5.0,86),(5.25,81),(5.5,83),(5.75,81),(6.0,86),(6.0,67),(6.25,83),(6.5,88),(6.5,71),(6.75,86),(7.0,90),(7.0,62),(7.25,86),(7.5,83),(7.75,81),(8.0,86),(8.0,67),(8.25,90),(8.5,93),(8.75,90),(9.0,88),(9.0,69),(9.25,86),(9.42,90),(9.75,81),(10.0,74),(10.0,62),(10.05,78),(10.1,81),(10.15,86)]
for i,(t,m) in enumerate(mel): put(pluck(m,2.2 if t<10 else 3,.5,1 if t%1==0 and m>80 else 0),t,.33 if m<72 else .27,((i*7)%5-2)*.14,.35)
for ms,t,d in[([50,57,62,66],5,2.1),([55,59,62,66],7.9,.7),([57,61,64],8.95,1.2),([50,57,62,66],9.95,1.05)]: put(flt(pad(ms,d+.3),1800),t,.24,0,.5)
for t,m in[(5,38),(5.5,38),(5.75,45),(6,43),(6.5,47),(6.75,45),(7,38),(7.5,38),(7.75,45),(8,43),(8.5,43),(9,45),(9.5,45),(10,38)]: put(bass(m+(0 if m>40 else 0)),t,.34,0,.03)
for b in range(10,20):
    t=b*B;put(jang(0),t,.55 if b%2==0 else .25,0,.1);put(jang(1),t+.25,.17,.25,.15);put(shaker(),t+.125,.06,-.3);put(shaker(),t+.375,.09,.3)
    if b%2: put(jang(1),t+.375,.10,.25,.15)
put(jang(0),10.0,.7,0,.2)
put=_put
# the jar: cork-like pop out of the box, then a round ceramic-glass set-down
n=int(.85*sr);put(flt(rng.normal(0,1,n),900,4200)*np.sin(np.linspace(0,np.pi,n))**2,2.55,.05,.05,.3)   # paper and cloth as it is drawn up
for a,g in[(2.66,.26),(2.715,.16)]: put(tok(420,.09),a,g,-.35,.2)                                          # hooves on the floor
put(boom(120,70,.25),2.66,.22,-.3,.1)
put(boom(170,88,.3),4.14,.42,.3,.15);put(bell(88,1.1),4.145,.06,.3,.5);put(tok(1450,.1),4.14,.12,.3,.3)
n=int(2.2*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*3.4)[:,None];ir=np.stack([flt(ir[:,c],5500) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.8
y=y[:N];y=np.tanh(y/np.abs(y).max()*1.15);y*=.9/np.abs(y).max();k=int(.5*sr);y[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
wavfile.write('music11.wav',sr,(y*32767).astype(np.int16))
