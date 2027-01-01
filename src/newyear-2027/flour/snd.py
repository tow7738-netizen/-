import numpy as np,wave
from scipy.signal import butter,sosfilt
sr=48000;n=int(8.8*sr);t=np.arange(n)/sr;r=np.random.default_rng(1)
TAP=[.35,.95,1.5,2.1,2.65,3.25,3.85,4.4]
e=np.clip(t/.3,0,1)*np.clip((5.2-t),0,1)*(.25+sum(np.exp(-np.maximum(t-p,0)*6)*(t>p) for p in TAP))
s=np.stack([sosfilt(butter(2,[2500,9000],'band',fs=sr,output='sos'),r.normal(0,1,n)) for _ in range(2)],1)*e[:,None]*.05
k=sum(np.exp(-np.maximum(t-p,0)*70)*(t>p)*np.sin(2*np.pi*210*(t-p)) for p in TAP)*.05;s+=k[:,None]
w=wave.open('sift.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(s,-1,1)*32767).astype('<i2').tobytes())
