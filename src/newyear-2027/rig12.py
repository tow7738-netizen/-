import numpy as np,cv2,shutil,json
from multiprocessing import Pool
S='../bl/wf/';R=json.load(open('b/rig.json'));R['leg3'][0]=464;R['leg2'][0]=396;json.dump(R,open('b12/rig.json','w'))
for a,b in[('0','p0'),('1','p1'),('2','p2')]+[(f'L{i}',f'leg{i}') for i in range(4)]:shutil.copy(S+a+'.png','b12/'+b+'.png')
O=768;P=np.array([(1130,960),(1115,905),(1180,800),(1290,780),(1400,800),(1540,860),(1540,1040),(1410,1095),(1330,1080),(1288,1060),(1255,1100),(1190,1100),(1140,1070)])-O
m=np.zeros((768,768),np.float32);cv2.fillPoly(m,[P.astype(np.int32)],1.);w=cv2.GaussianBlur(m,(0,0),34);w=np.clip((w-.12)/.72,0,1);w=w*w*(3-2*w)
pr=cv2.imread(S+'s.png',-1).astype(np.float32);pr[...,:3]*=pr[...,3:]/255;yy,xx=np.mgrid[0:768,0:768].astype(np.float32);px,py=1215-O,1075-O
def job(i):
    X,Y=xx.copy(),yy.copy()
    for _ in range(6):
        W=cv2.remap(w,X,Y,1);t=-np.radians(i*.2-2)*W;dx,dy=xx-px,yy-py;X=(px+np.cos(t)*dx-np.sin(t)*dy).astype(np.float32);Y=(py+np.sin(t)*dx+np.cos(t)*dy).astype(np.float32)
    r=cv2.remap(pr,X,Y,2);al=np.clip(r[...,3:],0,255);r[...,:3]=np.clip(r[...,:3]/np.maximum(al,1)*255,0,255);r[...,3:]=al;cv2.imwrite(f'b12/w{i}.png',r.astype(np.uint8))
if __name__=='__main__':
    with Pool(4) as p:p.map(job,range(81))
