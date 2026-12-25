"""Contact sheets: two frames per shot (early and late) from the finished file."""
import sys; from cut import *
f=sys.argv[1]; out=sys.argv[2]; cap=cv2.VideoCapture(f); ims=[]
for i,s in enumerate(S):
    for fr in ((.3,.85) if s["dur"]>1.3 else (.6,)):
        t=s["t0"]+s["dur"]*fr; cap.set(cv2.CAP_PROP_POS_FRAMES,int(t*FPS)); ok,im=cap.read()
        if not ok: continue
        im=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA)
        cv2.putText(im,f"{i} {s.get('name','')} {t:.1f}",(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,0,0),3); cv2.putText(im,f"{i} {s.get('name','')} {t:.1f}",(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1); ims.append(im)
n=0
for k in range(0,len(ims),24):
    b=ims[k:k+24]; b+=[np.zeros_like(ims[0])]*(24-len(b)); cv2.imwrite(f"{out}_{n}.jpg",np.vstack([np.hstack(b[r*8:r*8+8]) for r in range(3)]),[1,88]); n+=1
print(len(ims),n)
