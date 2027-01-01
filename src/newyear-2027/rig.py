import cv2,numpy as np,json
S=cv2.imread('sheep.png',-1);q=S[768:,768:].copy();a=q[...,3];a[a<40]=0
n,l,st,_=cv2.connectedComponentsWithStats((a>0).astype(np.uint8));k=1+st[1:,4].argmax();a[l!=k]=0
# faded madder grade
hsv=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[...,0]=(hsv[...,0]+5.5)%180;hsv[...,1]*=.74;hsv[...,2]=hsv[...,2]*.80+10
q[...,:3]=cv2.cvtColor(np.clip(hsv,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
O=768
legs=[(985,1058),(1061,1130),(1187,1255),(1262,1331)];body=q.copy();out={}
R=cv2.medianBlur(S[768:,768:,2],21).astype(int)
dark=((R<128)&(np.arange(768)[:,None]>1340-O)|(np.arange(768)[:,None]>1376-O)).astype(np.uint8)
dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((15,15)));dark=cv2.dilate(dark,np.ones((5,5)))
for i,(x0,x1) in enumerate(legs):
    x0-=O;x1-=O;y0,y1=1380-O,1450-O
    lg=q[y0:y1,x0:x1].copy();row=q[y0+4:y0+5,x0:x1];lg=np.vstack([np.repeat(row,80,0),lg]);cv2.imwrite(f'b/leg{i}.png',lg);out[f'leg{i}']=[x0,y0-80]
keep=1-cv2.GaussianBlur(dark.astype(np.float32),(0,0),1.5);body[...,3]=(body[...,3]*keep).astype(np.uint8)
P=np.array([(1130,960),(1115,905),(1180,800),(1290,780),(1400,800),(1540,860),(1540,1040),(1410,1095),(1330,1080),(1288,1060),(1255,1100),(1190,1100),(1140,1070)])-O
m=np.zeros((768,768),np.float32);cv2.fillPoly(m,[P.astype(np.int32)],1.);w=cv2.GaussianBlur(m,(0,0),34)
w=np.clip((w-.12)/.72,0,1);w=w*w*(3-2*w)
pr=body.astype(np.float32);pr[...,:3]*=pr[...,3:]/255
yy,xx=np.mgrid[0:768,0:768].astype(np.float32);px,py=1215-O,1075-O
def warp(deg):
    X,Y=xx.copy(),yy.copy()
    for _ in range(6): # invert the forward field
        W=cv2.remap(w,X,Y,1);t=-np.radians(deg)*W;dx,dy=xx-px,yy-py
        X=(px+np.cos(t)*dx-np.sin(t)*dy).astype(np.float32);Y=(py+np.sin(t)*dx+np.cos(t)*dy).astype(np.float32)
    r=cv2.remap(pr,X,Y,2);al=np.clip(r[...,3:],0,255);r[...,:3]=np.clip(r[...,:3]/np.maximum(al,1)*255,0,255);r[...,3:]=al;return r
N=80
for i in range(N+1): cv2.imwrite(f'b/w{i}.png',warp(i*.2-2).astype(np.uint8))
json.dump(out,open('b/rig.json','w'))
# muted box
for n in('front','lid'):
    i=cv2.imread(f'a/{n}.png',-1).astype(np.float32);g=i[...,:3].mean(2,keepdims=True);c=(g+(i[...,:3]-g)*1.0)*np.array([.96,.965,1.0] if n=='lid' else [1.0,1.0,.985])*.975;i[...,:3]=np.clip(c,0,255);cv2.imwrite(f'b/{n}.png',i.astype(np.uint8))

o=[]
for d in(0,40,80):
    bg=np.full((768,768,3),(190,215,230),np.float32)
    for n in['leg0','leg1','leg2','leg3','w%d'%d]:
        im=cv2.imread(f'b/{n}.png',-1).astype(np.float32);x,y=out.get(n,[0,0]);r=bg[y:y+im.shape[0],x:x+im.shape[1]];al=im[...,3:]/255;r[:]=r*(1-al)+im[...,:3]*al
    o.append(bg)
cv2.imwrite('out2/rig.jpg',np.hstack(o))
