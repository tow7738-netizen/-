import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=10.6;N=int(sr*D);rng=np.random.default_rng(7);dry=np.zeros((N+sr*4,2));wet=dry.copy()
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
def jang(hi):  # janggu: deep left head, dry right head
    if hi: n=int(.12*sr);t=np.arange(n)/sr;return (flt(rng.normal(0,1,n),1400,5200)*.9+np.sin(2*np.pi*430*t)*.5)*np.exp(-t*48)
    return boom(125,68,.42)
def bass(m,d=.42):t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*f(m)*t)+.3*np.sin(4*np.pi*f(m)*t))*np.exp(-t*5)*np.minimum(t*200,1)*np.minimum((d-t)*40,1)

TAP=[.25,.75,1.25,1.75,2.25,2.7]
n=int(3.1*sr);tt=np.arange(n)/sr;e=(.25+sum(np.exp(-np.maximum(tt-p,0)*7)*(tt>p) for p in TAP))*np.clip(tt/.2,0,1)*np.clip((3.1-tt)/.5,0,1)
put(flt(rng.normal(0,1,n),2600,9500)*e,0,.055,-.2,.15)
for i,p in enumerate(TAP): put(tok(330,.1),p,.16,-.25,.2);put(pluck([62,69,66,71,69,74][i],2.6,.4),p,.26,(i%3-1)*.15,.5)
put(flt(pad([50,57,62,66],4.6),1500),.1,.17,0,.5)
for i,m in enumerate([66,69,74,78,81]): put(bell(m+12,2.6),3.1+i*.17,.034,i*.2-.4,.9);put(pluck(m,2.4,.35),3.1+i*.17,.15,i*.15-.3,.6)
n=int(.5*sr);put(flt(rng.normal(0,1,n),1800,7000)*np.exp(-np.linspace(0,6,n))*(.6+.4*np.sin(np.arange(n)/sr*190)),4.05,.09,-.3,.3)
put(pluck(74,2,.4),4.5,.22,-.1,.5)
n=int(.7*sr);put(flt(rng.normal(0,1,n),900,4800)*np.sin(np.linspace(0,np.pi,n))**2,4.78,.085,.1,.3)
put(flt(pad([55,59,62,66],2.6),1700),4.8,.19,0,.6)
for i,m in enumerate([67,71,74,78,81,83]): put(pluck(m,2.2,.45),5.35+i*.13,.2,i*.12-.2,.55)
put(pluck(86,2.4,.45),6.25,.2,.25,.6)
put(boom(150,84,.3),6.97,.34,.35,.15);put(bell(88,1.2),6.98,.05,.35,.5)
n=int(.5*sr);put(flt(rng.normal(0,1,n),800,4200)*np.sin(np.linspace(0,np.pi,n))**2,6.85,.05,.1,.2);put(boom(120,70,.2),7.38,.2,.1,.1)
for ms,t,d in[([50,57,62,66],7.2,1.9),([55,62,66,71],8.8,1.9)]: put(flt(pad(ms,d+.3),1700),t,.21,0,.6)
for i,(t,m) in enumerate([(7.2,50),(7.2,74),(7.5,78),(7.8,81),(8.1,78),(8.4,86),(8.8,55),(8.8,83),(9.1,81),(9.4,78),(9.7,74),(9.72,81),(9.74,86)]): put(pluck(m,2.8,.45,1 if m==86 else 0),t,.3 if m<60 else .24,((i*7)%5-2)*.13,.5)
n=int(2.2*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*3.4)[:,None];ir=np.stack([flt(ir[:,c],5500) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.8
y=y[:N];y=np.tanh(y/np.abs(y).max()*1.15);y*=.9/np.abs(y).max();k=int(.5*sr);y[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
wavfile.write('music15.wav',sr,(y*32767).astype(np.int16))
