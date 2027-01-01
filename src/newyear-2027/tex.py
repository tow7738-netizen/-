import cv2,numpy as np
U='/root/.claude/uploads/431834fe-0dca-552e-ad4f-460b31660129/'
top=cv2.imread(U+'f1511412-image.jpg');k=top.shape[1]/1320;print(top.shape)
Q=np.float32([(441,392),(1008,394),(1060,838),(397,835)])*k
w,h=1400,1040
ins=cv2.warpPerspective(top,cv2.getPerspectiveTransform(Q,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_LANCZOS4).astype(np.float32)
# even out the shop light, keep the print
g=cv2.cvtColor(ins.astype(np.uint8),cv2.COLOR_BGR2GRAY);hole=(g<100).astype(np.uint8);hole=cv2.dilate(hole,np.ones((9,9)))
bgd=cv2.GaussianBlur(cv2.morphologyEx(ins.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61))),(0,0),40).astype(np.float32)
r=np.clip(ins/bgd,0,1.02);r=np.clip((r-1)*1.25+1,0,1);flat=r*np.array([222,234,241])
yy,xx=np.mgrid[0:h,0:w];
for cx in(0,w):
    d=np.hypot(xx-cx,(yy-h*.50))<h*.118; near=np.hypot(xx-cx,(yy-h*.50))<h*.16
    flat[near]=np.array([222,234,241]);flat[d]=np.array([38,46,58])
px=np.array([222,234,241]);pm=r.min(2)>.955;flat[pm]=px
keep=np.zeros((h,w),bool);keep[430:940,400:1000]=1;dk=np.zeros((h,w),bool)
for cx in(0,w): dk|=np.hypot(xx-cx,yy-h*.5)<h*.118
flat[~keep&~dk]=px
m=14;flat[:m]=flat[m+20:m+21];flat[-m:]=(222,234,241)
cv2.imwrite('t/insert.png',np.clip(flat,0,255).astype(np.uint8))
kr=top[int(150*k):int(350*k),int(470*k):int(1000*k)].astype(np.float32);kr=kr/cv2.GaussianBlur(kr,(0,0),40)*np.array([118,150,180]);kr=np.hstack([kr,kr[:,::-1]]);kr=np.vstack([kr,kr[::-1]]);cv2.imwrite('t/kraft.jpg',np.clip(kr,0,255).astype(np.uint8))
# front panel from the product photo, re-lit flat
ph=cv2.imread('work/photo.png') if False else cv2.imread('photo.png')
A=lambda p:[(40+x/2,940+y/2) for x,y in p]
im=cv2.imread('a/front.png',-1);ox,oy=56,979
Q=np.float32(A([(35,180),(1076,204),(1074,874),(39,860)]))-np.float32([ox,oy]);w,h=1600,1096
f=cv2.warpPerspective(im[...,:3],cv2.getPerspectiveTransform(Q,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype(np.float32)
b=cv2.GaussianBlur(cv2.morphologyEx(f.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41))),(0,0),30);r=np.clip(f/b,0,1);r=np.clip((r-.985)*1.5+1,0,1);o=np.full((h,w,3),(222,234,241),np.float32)
o[40:240]=r[40:240]*np.array([222,234,241]);o[:,:60]=o[:,-50:]=(222,234,241)
cv2.imwrite('t/front.png',np.clip(o,0,255).astype(np.uint8))
# the three action poses in the same faded madder
S=cv2.imread('sheep.png',-1)
for i in range(3):
    q=S[(i//2)*768:(i//2+1)*768,(i%2)*768:(i%2+1)*768].copy();a=q[...,3];a[a<40]=0
    n,l,st,_=cv2.connectedComponentsWithStats((a>0).astype(np.uint8));j=1+st[1:,4].argmax();a[l!=j]=0
    H=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32);H[...,0]=(H[...,0]+5.5)%180;H[...,1]*=.74;H[...,2]=H[...,2]*.8+10;q[...,:3]=cv2.cvtColor(np.clip(H,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR);cv2.imwrite(f't/p{i}.png',q);print(i,st[j][:4])
p=np.hstack([cv2.resize(cv2.imread('t/'+n),(560,400)) for n in('insert.png','kraft.jpg','front.png')]);cv2.imwrite('out3/tex.png',p)
