"""Hand-drawn stickers, all original: wobbly ink lines, a flat colour slightly off-register, and a paper edge.
sticker(name, size, seed) -> RGBA uint8. Three seeds shown in turn make the drawing 'boil' like ink animation."""
import numpy as np, cv2, math, os
INK=(38,32,36); PAPER=(252,247,236); PINK=(240,128,170); GREEN=(126,176,104); RED=(216,82,64); YEL=(246,200,80); BLUE=(142,196,226); BROWN=(166,110,70); GREY=(166,170,182); WHITE=(255,255,255); CREAM=(255,247,222)
U=6                                  # pixels per drawing unit; drawings live in a 100 x 100 box with a 14 unit margin
N=(100+28)*U
class Pad:
    def __init__(s,seed,edge=True):
        s.r=np.random.default_rng(seed); s.col=np.zeros((N,N,3),np.float32); s.a=np.zeros((N,N),np.float32); s.edge=edge; s.sil=np.zeros((N,N),np.uint8)
        g=s.r.normal(size=(5,5,2)).astype(np.float32)*1.0; s.warp=cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)
    def pts(s,p,closed=False,curve=True):
        p=np.array(p,np.float32)
        if curve and len(p)>2:
            q=np.vstack([p[-1],p,p[0],p[1]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
            for i in range(1,len(q)-2):
                a,b,c,d=q[i-1:i+3]; t=np.linspace(0,1,14,endpoint=False)[:,None]
                out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
            p=np.vstack(out+([] if closed else [p[-1:]]))
        else:
            q=np.vstack([p,p[:1]]) if closed else p
            p=np.vstack([q[i]+(q[i+1]-q[i])*np.linspace(0,1,12,endpoint=False)[:,None] for i in range(len(q)-1)]+[q[-1:]])
        p=(p+14)*U; ij=np.clip(p.astype(int),0,N-1); return p+s.warp[ij[:,1],ij[:,0]]*U*.75
    def _put(s,m,c): m=m.astype(np.float32)/255; s.col=s.col*(1-m[...,None])+np.float32(c)*m[...,None]; s.a=np.maximum(s.a,m)
    def fill(s,p,c,off=(1.4,1.2),curve=True):
        q=s.pts(p,True,curve); m=np.zeros((N,N),np.uint8); cv2.fillPoly(s.sil,[q.astype(np.int32)],255)
        cv2.fillPoly(m,[np.int32((q+np.float32(off)*U)*16)],255,cv2.LINE_AA,4); s._put(m,c)
    def line(s,p,w=3.0,c=INK,closed=False,curve=True):
        q=s.pts(p,closed,curve)
        if closed: q=np.vstack([q,q[:3]])
        m=np.zeros((N,N),np.uint8); L=len(q); ph=s.r.uniform(0,6.28)
        for i in range(L-1):
            ww=w*U*(1+.22*math.sin(ph+i*.16)); cv2.line(m,tuple(np.int32(q[i]*16)),tuple(np.int32(q[i+1]*16)),255,max(1,int(ww)),cv2.LINE_AA,4)
        s._put(m,c); s.sil=np.maximum(s.sil,m)
    def shape(s,p,c,w=3.0,curve=True): s.fill(p,c,curve=curve); s.line(p,w,closed=True,curve=curve)
    def dot(s,x,y,r,c=INK): s.shape(ell(x,y,r,r),c,w=.6) if c==INK else s.fill(ell(x,y,r,r),c)
    def done(s,size):
        if s.edge:
            k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(9*U)|1,)*2); e=cv2.dilate(s.sil,k); ff=e.copy(); mk=np.zeros((N+2,N+2),np.uint8); cv2.floodFill(ff,mk,(0,0),255)
            e=cv2.GaussianBlur(np.maximum(e,255-ff),(0,0),1.6*U/3).astype(np.float32)/255; e=np.clip((e-.5)*5+.5,0,1)
            col=np.float32(PAPER)*(1-s.a[...,None])+s.col; al=np.maximum(e,s.a)
            sh=cv2.GaussianBlur(np.roll(al,(int(1.6*U),int(1.2*U)),(0,1)),(0,0),1.6*U)*.38
        else:
            al=s.a; col=np.where(al[...,None]>0.01,s.col/np.maximum(al[...,None],.01),0); sh=cv2.GaussianBlur(al,(0,0),1.4*U)*.75
        A=al+sh*(1-al); rgb=col*al[...,None]/np.maximum(A[...,None],1e-3); o=np.dstack([rgb,A*255])
        return np.clip(cv2.resize(o,(size,size),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8)
def ell(x,y,rx,ry,rot=0,n=12,a0=0,a1=360):
    a=np.radians(np.linspace(a0,a1,n,endpoint=a1-a0<360)); r=math.radians(rot); return [(x+rx*math.cos(t)*math.cos(r)-ry*math.sin(t)*math.sin(r),y+rx*math.cos(t)*math.sin(r)+ry*math.sin(t)*math.cos(r)) for t in a]
def starpts(x,y,R,k=.46): return [(x+(R if i%2==0 else R*k)*math.sin(i*math.pi/5),y-(R if i%2==0 else R*k)*math.cos(i*math.pi/5)) for i in range(10)]
D={}
def icon(f): D[f.__name__]=f; return f
@icon
def apple(p):
    p.shape([(50,34),(63,26),(82,33),(88,52),(79,76),(62,90),(50,86),(38,90),(21,76),(12,52),(18,33),(37,26)],RED); p.shape([(55,22),(66,8),(84,8),(74,22)],GREEN,2.4); p.line([(50,36),(50,24),(56,12)],3.4); p.line([(24,52),(26,42),(33,37)],2.6,WHITE)
@icon
def cinnamon(p):
    for (x0,y0,x1,y1) in [(10,30,82,62),(14,74,84,28)]:
        d=np.array([x1-x0,y1-y0],float); d/=np.hypot(*d); n=np.array([-d[1],d[0]])*10; a=np.array([x0,y0]);b=np.array([x1,y1])
        p.shape([tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],BROWN,curve=False); p.line([tuple(a+d*8-n*.2),tuple(b-d*20-n*.3)],1.8); p.line([tuple(a+d*18+n*.4),tuple(b-d*14+n*.4)],1.8)
        p.shape(ell(*b,5.5,10.5,math.degrees(math.atan2(d[1],d[0]))),(206,150,104),2.4); p.line([tuple(b-n*.5),tuple(b+d*2),tuple(b+n*.4),tuple(b-d*2)],1.8)
@icon
def jasmine(p):
    p.shape([(60,66),(78,66),(94,84),(76,88),(62,78)],GREEN,2.6); p.line([(64,70),(84,82)],1.8)
    for k in range(5):
        a=math.radians(k*72-90); p.shape(ell(48+25*math.cos(a),46+25*math.sin(a),20,12.5,k*72-90),WHITE,2.6)
    p.shape(ell(48,46,8.5,8.5),YEL,2.4)
@icon
def tomato(p):
    p.shape([(50,30),(74,26),(91,44),(88,70),(67,88),(34,88),(12,70),(9,44),(26,26)],RED); c=[]
    for k in range(5): a=math.radians(k*72-90); b=a+math.radians(36); c+=[(50+25*math.cos(a),30+17*math.sin(a)),(50+7*math.cos(b),30+6*math.sin(b))]
    p.shape(c,GREEN,2.4,curve=False); p.line([(50,30),(51,14)],3.2); p.line([(20,56),(22,46),(28,41)],2.6,WHITE)
@icon
def nutmeg(p):
    p.shape(ell(36,40,30,23,-28),BROWN); [p.line([(16+i*10,52-i*7),(22+i*10,42-i*7),(24+i*10,30-i*4)],1.7) for i in range(4)]
    p.shape(ell(68,68,25,21,10),(222,184,140)); p.line([(52,64),(60,58),(64,68),(72,60),(76,70),(84,64)],2.0); p.line([(56,76),(64,74),(68,82),(76,77)],2.0)
@icon
def calendar(p):
    p.shape([(12,20),(88,18),(90,90),(10,90)],WHITE,curve=False); p.shape([(12,20),(88,18),(89,38),(11,39)],PINK,curve=False); p.line([(30,10),(30,28)],4); p.line([(70,9),(70,27)],4)
    for i in range(3):
        for j in range(2):
            x,y=28+i*22,53+j*21
            if (i,j)!=(2,1): p.line([(x-6,y-6),(x+6,y+6)],2.6); p.line([(x+6,y-6),(x-6,y+6)],2.6)
    p.line(ell(72,74,9,9),2.8,PINK,closed=True)
@icon
def plane(p):
    p.shape([(4,46),(96,10),(66,88),(46,60)],WHITE,curve=False); p.fill([(46,60),(96,10),(40,78)],BLUE,curve=False); p.line([(96,10),(46,60),(42,82),(56,72)],2.8,curve=False)
@icon
def palm(p):
    p.fill(ell(68,34,20,20),YEL); p.shape([(8,88),(30,78),(60,76),(92,88),(50,95)],(236,212,160)); p.shape([(44,82),(50,60),(47,38),(53,37),(58,60),(55,82)],BROWN,2.6)
    for q in [[(50,38),(32,22),(12,32),(6,46),(24,38),(40,42)],[(50,38),(34,42),(20,58),(22,68),(36,54),(48,46)],[(50,38),(46,20),(30,6),(48,6),(60,20)],[(50,38),(66,20),(86,26),(94,42),(76,36),(60,42)],[(50,38),(68,44),(80,60),(76,68),(64,54)]]: p.shape(q,GREEN,2.4)
@icon
def mountain(p):
    p.fill(ell(80,24,11,11),YEL); p.shape([(48,88),(74,40),(98,88)],GREEN,curve=False); p.shape([(2,88),(40,16),(76,88)],GREY,curve=False); p.shape([(40,16),(28,40),(35,36),(41,44),(47,36),(53,41)],WHITE,2.6,curve=False)
@icon
def trolley(p):
    p.shape([(24,28),(92,30),(82,62),(32,62)],WHITE,curve=False); [p.line([(24+i*16+4,29),(32+i*14+3,61)],1.9) for i in range(1,5)]; p.line([(27,45),(87,46)],1.9)
    p.line([(4,14),(18,15),(34,74),(82,75)],3.8,PINK,curve=False); p.line([(4,14),(18,15),(34,74),(82,75)],1.6,curve=False); p.shape(ell(42,85,6.5,6.5),GREY,2.6); p.shape(ell(74,85,6.5,6.5),GREY,2.6)
@icon
def drop(p): p.shape([(50,6),(66,32),(80,58),(72,84),(50,94),(28,84),(20,58),(34,32)],BLUE,4); p.line([(34,62),(36,74),(45,82)],3.4,WHITE)
@icon
def koala(p):
    for x in (19,81): p.shape(ell(x,30,19,20),GREY); p.fill(ell(x+(2 if x<50 else -2),32,10,11),PINK,(0,0))
    p.shape([(50,16),(72,20),(86,40),(84,66),(68,86),(50,90),(32,86),(16,66),(14,40),(28,20)],GREY); p.shape(ell(50,56,10,16),(62,54,60),2.4); p.dot(31,47,3.8); p.dot(69,47,3.8); p.line([(40,76),(50,81),(60,76)],2.8); p.line([(47,46),(46,54)],2.2,WHITE); p.fill(ell(26,62,5,3.4),PINK,(0,0)); p.fill(ell(74,62,5,3.4),PINK,(0,0))
@icon
def ice(p):
    p.shape([(50,8),(90,28),(88,72),(50,94),(12,72),(10,28)],BLUE,3.6,curve=False); p.fill([(50,8),(90,28),(50,48),(10,28)],(214,236,247),(0,0),curve=False); p.line([(10,28),(50,48),(90,28)],3.0,curve=False); p.line([(50,48),(50,94)],3.0); p.line([(22,46),(23,60)],3.4,WHITE); p.line([(70,56),(78,51)],3.2,WHITE)
def stopwatch(p,ang=0):
    p.shape([(42,4),(58,4),(58,16),(42,16)],PINK,2.6,curve=False); p.line([(80,20),(87,27)],5); p.shape(ell(50,56,36,36),WHITE,4)
    for k in range(12): a=math.radians(k*30); p.line([(50+29*math.cos(a),56+29*math.sin(a)),(50+(25 if k%3 else 22)*math.cos(a),56+(25 if k%3 else 22)*math.sin(a))],2.4)
    a=math.radians(ang-90); p.line([(50,56),(50+24*math.cos(a),56+24*math.sin(a))],4,PINK); p.dot(50,56,3)
for sec in (3,17,33,47,62): D[f"watch{sec}"]=(lambda q:lambda p:stopwatch(p,q*6))(sec)
@icon
def magnifier(p): p.line([(62,62),(90,91)],11); p.line([(63,63),(89,90)],5.5,PINK); p.shape(ell(40,40,31,31),(222,239,246),4.6); p.line([(24,38),(28,27),(38,21)],3.6,WHITE)
@icon
def pizza(p):
    p.shape([(10,24),(50,12),(90,22),(56,94),(50,95)],YEL); p.shape([(6,20),(26,8),(50,4),(76,7),(95,18),(92,29),(70,21),(50,19),(28,22),(11,32)],(214,150,84),3)
    for x,y,r in [(34,38,8),(62,36,8.5),(50,60,8)]: p.shape(ell(x,y,r,r),RED,2.6)
@icon
def heart(p): p.shape([(50,90),(24,68),(8,44),(12,22),(30,14),(44,22),(50,34),(56,22),(70,14),(88,22),(92,44),(76,68)],RED,4)
@icon
def camera(p): p.shape([(6,30),(94,28),(95,84),(6,86)],WHITE,3.4,curve=False); p.shape([(32,29),(39,15),(62,15),(69,28)],GREY,3,curve=False); p.shape(ell(50,57,21,21),BLUE,3.4); p.line(ell(50,57,12,12),2.6,closed=True); p.shape(ell(83,40,4,4),PINK,2)
@icon
def star0(p): p.shape(starpts(50,53,46),PAPER,4,curve=False)
@icon
def star1(p): p.shape(starpts(50,53,46),YEL,4,curve=False)
# marks with no paper edge
def mark(f): D["_"+f.__name__]=f; return f
@mark
def cross(p): p.line([(16,18),(48,52),(84,86)],11,PINK); p.line([(84,14),(52,48),(18,88)],11,PINK)
@mark
def tick(p): p.line([(10,56),(36,84),(92,14)],11,CREAM,curve=False)
@mark
def ring(p): p.line(ell(50,50,46,43,-6,n=26,a0=-120,a1=265),1.5,PINK)
@mark
def underline(p): p.line([(0,46),(34,41),(68,42),(100,38),(70,49),(38,51),(18,55)],2.0,PINK)
def sticker(name,size,seed=0):
    p=Pad(seed*7+len(name),not name.startswith("_")); D[name](p); return p.done(size)
def polaroid(bgr,w,seed=0):
    """little instant photo: square picture on a paper frame"""
    k=3; W=w*k; m=int(W*.07); s=min(bgr.shape[:2]); im=cv2.resize(bgr,(W-2*m,W-2*m),interpolation=cv2.INTER_AREA); H=W+int(W*.13); pad=int(W*.1)
    o=np.zeros((H+2*pad,W+2*pad,4),np.float32); o[pad:pad+H,pad:pad+W]=(*PAPER,255); o[pad+m:pad+m+im.shape[0],pad+m:pad+m+im.shape[1],:3]=im[:,:,::-1]
    a=o[...,3]/255; sh=cv2.GaussianBlur(np.roll(a,(int(W*.02),int(W*.015)),(0,1)),(0,0),W*.025)*.45; A=a+sh*(1-a); o[...,:3]*=(a/np.maximum(A,1e-3))[...,None]; o[...,3]=A*255
    return cv2.resize(o,(o.shape[1]//k,o.shape[0]//k),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    import sys; names=list(D); c=9; r=-(-len(names)//c); sh=np.zeros((r*220,c*220,3),np.float32); sh[:]=(96,110,104)
    for i,n in enumerate(names):
        t=sticker(n,200,1).astype(np.float32); y,x=(i//c)*220+10,(i%c)*220+10; al=t[...,3:]/255; sh[y:y+200,x:x+200]=sh[y:y+200,x:x+200]*(1-al)+t[...,:3]*al
    cv2.imwrite(sys.argv[1],sh[:,:,::-1])
