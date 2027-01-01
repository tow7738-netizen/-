# room tone, a felted upright piano, and the sounds of the objects themselves
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=9.6;N=int(sr*D);r=np.random.default_rng(4);dry=np.zeros((N+sr*5,2));wet=dry.copy()
F=lambda m:440*2**((m-69)/12)
def flt(x,a,b=None,k='low'):return sosfilt(butter(2,[a,b] if b else a,k if not b else 'band',fs=sr,output='sos'),x)
def put(x,t,g,pan=0,w=.3):
    i=int(t*sr);s=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*g*1.4;n=min(len(s),len(dry)-i);dry[i:i+n]+=s[:n];wet[i:i+n]+=s[:n]*w
def piano(m,v=.6,d=5):
    t=np.arange(int(d*sr))/sr;f=F(m);y=0;B=.00035*(f/262)
    for dt in(-.0007,.0006):
        for k in range(1,9):
            fk=f*k*np.sqrt(1+B*k*k)*(1+dt)
            if fk<9000:y=y+np.sin(2*np.pi*fk*t+r.uniform(0,6))*(1/k**(2.25-.5*v))*(np.exp(-t*(.55+.42*k)*(f/262)**.45)*.8+.2*np.exp(-t*.5*k))
    n=r.normal(0,1,len(t));th=flt(n,160,620)*np.exp(-t*55)*.5+flt(n,1500,3500)*np.exp(-t*90)*.05   # felt hammer, key bed
    return (y*np.minimum(t/.006,1)+th)*np.minimum((d-t)*3,1)
# room
n=r.normal(0,1,N+sr);room=np.stack([flt(np.roll(n,k),220)+.10*flt(np.roll(n,k*3),900,3000) for k in(0,4001)],1);room/=np.abs(room).max();dry[:N]+=room[:N]*.020
# slow, unhurried phrase (not on a grid)
for t,m,v,g in[(.12,50,.3,.34),(.16,57,.3,.20),(.86,66,.5,.25),(1.62,69,.5,.24),(2.30,64,.4,.20),(2.78,47,.3,.32),(2.84,62,.4,.20),(3.46,66,.5,.23),(4.10,43,.3,.33),(4.15,59,.4,.20),(4.72,62,.4,.20),(5.18,69,.5,.24),(5.82,45,.3,.32),(5.88,61,.4,.19),(6.50,64,.4,.22),(7.14,50,.35,.36),(7.19,57,.35,.22),(7.24,62,.35,.20),(7.86,66,.5,.25),(8.42,74,.5,.20)]:put(piano(m,v),t+r.normal(0,.008),g,(m-60)/60,.42)
t=np.arange(int(.5*sr))/sr
# wooden feet on the carton: two small, close taps
def tap(f,g):return (np.sin(2*np.pi*f*t)*np.exp(-t*70)+.5*np.sin(2*np.pi*f*2.37*t)*np.exp(-t*110)+.6*flt(r.normal(0,1,len(t)),300,2600)*np.exp(-t*120)+.8*np.sin(2*np.pi*115*t)*np.exp(-t*30))*g
put(flt(r.normal(0,1,len(t)),500,2500)*np.exp(-((t-.06)/.03)**2),.78,.05);put(tap(310,1),1.42,.26,.02,.25);put(tap(350,.6),1.50,.20,.05,.25);put(tap(330,.3),1.585,.16,.05,.25)
# carton: a dry slide, then board creaks as each flap gives
def card(d,lo,hi,sh):
    k=int(d*sr);u=np.linspace(0,1,k);x=flt(r.normal(0,1,k),lo,hi);am=np.interp(u,np.linspace(0,1,14),np.r_[0,r.uniform(.25,1,12),0]);return x*am*np.sin(np.pi*u**sh)
put(card(.42,700,4200,.7),4.20,.16,-.1,.2);put(card(.5,400,3000,.6),4.50,.12,.1,.2)
for q,g in[(4.22,.16),(4.55,.10),(4.81,.13),(4.98,.10),(5.06,.07)]:put(tap(190,1)*np.exp(-t*20),q,g,r.uniform(-.2,.2),.2)
# glass set down on linen, just before the cut
put((np.sin(2*np.pi*1830*t)*.25*np.exp(-t*22)+np.sin(2*np.pi*3120*t)*.12*np.exp(-t*30)+np.sin(2*np.pi*140*t)*np.exp(-t*38)+.4*flt(r.normal(0,1,len(t)),300,1800)*np.exp(-t*90)),5.70,.17,.1,.35)
k=int(1.5*sr);ir=r.normal(0,1,(k,2))*np.exp(-np.arange(k)/sr*4.4)[:,None];ir=np.stack([flt(ir[:,c],3600) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.55;y=y[:N];y/=np.abs(y).max();y=np.tanh(y*1.1)*.85
e=int(1.1*sr);y[-e:]*=(np.cos(np.linspace(0,np.pi,e))*.5+.5)[:,None];y[:600]*=np.linspace(0,1,600)[:,None];wavfile.write('music9.wav',sr,(y*32767).astype('i2'))
