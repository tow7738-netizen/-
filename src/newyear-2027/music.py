import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=14.4;N=int(sr*D);rng=np.random.default_rng(7);dry=np.zeros((N+sr*4,2));wet=dry.copy()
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
# D major pentatonic: D E F# A B
for i,m in enumerate([62,69,74,66,69,76]): put(pluck(m),i*.3,.34,(-.3,.3)[i%2])
for i in range(5): put(tok(700+90*(i%2)),.15+i*.3,.13,.2);put(shaker(),i*.3,.07,-.2)
for i in range(6): put(pluck(74+[0,2,4,7,9,12][i],1.2),1.65+i*.11,.16+.02*i,i*.1-.3)     # leap gliss
n=int(.75*sr);put(flt(rng.normal(0,1,n),900,5000)*np.sin(np.linspace(0,np.pi,n))**2,1.65,.10)
put(boom(),2.4,.8,0,.15);put(tok(420,.15),2.4,.25);put(boom(110,58,.4),3.6,.5,0,.15)
for i,m in enumerate([74,78,81,86,90]): put(bell(m,2),2.5+i*.075,.10,i*.2-.4,.5)
mel=[(2.4,62),(2.7,74),(3.0,78),(3.15,81),(3.3,78),(3.6,69),(3.6,81),(3.9,76),(4.2,74),(4.5,71),(4.8,67),(4.8,74),(5.4,71),(5.7,69),(6.0,66),(6.0,69),(6.6,74),(6.9,76),(7.2,64),(7.2,71),(7.5,74),(7.8,76),(8.1,78),(8.4,57),(8.4,81),(8.7,76),(8.85,78),(9.0,81),(9.15,83),(9.3,85),
 (9.6,50),(9.6,62),(9.6,86),(9.9,81),(10.2,78),(10.5,83),(10.8,81),(10.8,67),(11.1,74),(11.4,76),(11.7,78),(12.0,62),(12.0,81),(12.3,78),(12.6,76),(12.9,71),(13.2,74),(13.2,50)]
for i,(t,m) in enumerate(mel): put(pluck(m,2.6,.5,1 if m in(81,86,78) else 0),t,.36 if m<70 else .30,((i*7)%5-2)*.14,.4)
for ms,t,d in[([50,57,66],2.4,3),([55,59,62],4.6,2),([54,57,62],5.9,1.9),([52,59,67],7.1,1.9),([57,61,64],8.3,1.8),([50,57,62,66],9.5,2.2),([55,59,66],10.7,1.9),([50,57,62,66],11.9,2.6)]: put(pad(ms,d),t,.17,0,.5)
for b in range(4,22):
    t=b*B
    if 8<=b<16: 
        if b%2==0: put(boom(90,48,.35),t,.32,0,.1)
        put(shaker(),t+.3,.07,.3);continue
    put(boom(110,50,.4),t,.5 if b%2==0 else .22,0,.1);put(tok(760),t+.3,.09,.3);put(shaker(),t+.15,.06,-.3);put(shaker(),t+.45,.08,.3)
for i in range(22): put(tok(rng.uniform(2400,4200),.04),5.75+rng.random()*1.2,.05,rng.uniform(-.4,.5)) # rice
put(tok(300,.14),7.05,.35)
for i in range(70):                                     # fermentation bubbles
    t=5.9+rng.random()*7.2;den=np.interp(t,[5.9,8,10,13],[.5,1,.55,.15])
    if rng.random()<den: put(pop(rng.uniform(380,1300)),t,rng.uniform(.04,.13),rng.uniform(-.7,.7),.35)
n=int(4.2*sr);z=flt(rng.normal(0,1,n),5000,12000)*(.6+.4*rng.random(n//2400+1).repeat(2400)[:n]);put(z*np.sin(np.linspace(0,np.pi,n)),6.2,.035)
n=int(1.1*sr);put(flt(rng.normal(0,1,n),500,4000)*np.linspace(0,1,n)**3,8.5,.13)
put(boom(140,46,.9),9.6,.8,0,.2)
for i,m in enumerate([86,90,93,98]): put(bell(m),9.6+i*.06,.10,i*.25-.4,.6)
n=int(2.4*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*3.2)[:,None];ir=np.stack([flt(ir[:,c],5500) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.8
y=y[:N];y=np.tanh(y/np.abs(y).max()*1.5);y*=.9/np.abs(y).max();k=int(.9*sr);y[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
wavfile.write('music.wav',sr,(y*32767).astype(np.int16))
