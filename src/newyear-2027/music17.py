import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=8.5;N=int(sr*D);rng=np.random.default_rng(7);dry=np.zeros((N+sr*4,2));wet=dry.copy()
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


put(flt(pad([50,57,62,66],3.0),1400),0,.16,0,.5);put(pluck(50,2.6,.4),.02,.28,0,.4)
for q,g in[(.5,.5),(.64,.3),(.92,.6),(1.06,.36)]: put(tok(300,.1),q,g*.8,.05,.2);put(boom(140,80,.2),q,g*.55,0,.15)
n=int(.6*sr);put(flt(rng.normal(0,1,n),900,4800)*np.sin(np.linspace(0,np.pi,n))**2,1.32,.1,.1,.3)
for t,mm in[(1.8,74),(2.0,78),(2.3,76),(2.5,74)]: put(pluck(mm,1.6,.35),t,.2,(mm%3-1)*.15,.5)
n=int(.3*sr);put(flt(rng.normal(0,1,n),1200,6000)*np.linspace(0,1,n)**2,2.58,.05)
put(pop(300),2.87,.5,0,.25);put(boom(150,78,.35),2.88,.4,0,.2);put(pluck(50,2.8,.5),2.88,.36,0,.4)
for i,mm in enumerate([74,78,81,86,90]): put(pluck(mm,2.3,.45),2.9+i*.06,.22,i*.15-.3,.6);put(bell(mm+12,2.4),2.93+i*.06,.03,i*.18-.4,.9)
for q in(3.2,3.34): put(tok(520,.08),q,.16,.15,.2)
for ms,t,d in[([55,59,62,66],2.95,1.4),([50,57,62,66],4.15,1.9),([55,62,66,71],6.0,1.5),([50,57,62,69],7.3,1.1)]: put(flt(pad(ms,d+.3),1700),t,.21,0,.6)
for i,(t,mm) in enumerate([(3.55,81),(3.85,78),(4.15,50),(4.15,74),(4.45,78),(4.75,81),(5.05,86),(5.35,83),(5.65,81),(6.0,55),(6.0,83),(6.3,78),(6.6,81),(6.9,76),(7.25,50),(7.25,74),(7.28,81),(7.31,86)]): put(pluck(mm,2.7,.45,1 if mm==86 else 0),t,.3 if mm<60 else .23,((i*7)%5-2)*.13,.5)
n=int(2.2*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*3.4)[:,None];ir=np.stack([flt(ir[:,c],5500) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.8
y=y[:N];y=np.tanh(y/np.abs(y).max()*1.15);y*=.9/np.abs(y).max();k=int(.5*sr);y[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
wavfile.write('music17.wav',sr,(y*32767).astype(np.int16))
