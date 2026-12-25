"""Tiny frame-accurate video editor: shots -> frames -> mp4, plus a sample-accurate audio mix."""
import subprocess, json, hashlib, os, sys
import numpy as np, cv2, math, icons
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor
Q=float(os.environ.get("VLOG_SCALE","1"))   # 0.5 = quick draft
W,H,FPS,SR=int(1080*Q),int(1920*Q),30,48000
ROOT=os.environ["VLOG_ROOT"]
cv2.setNumThreads(1)
FONTS={}
def font(kind,size):
    path={"talk":f"{ROOT}/fonts/inter600.ttf","note":f"{ROOT}/fonts/serif-italic.ttf","mono":f"{ROOT}/fonts/inter500.ttf"}[kind]
    return FONTS.setdefault((path,size),ImageFont.truetype(path,size))
CREAM=(255,247,222); PINK=(255,186,218); WHITE=(255,255,255)
COL={"me":CREAM,"her":PINK,None:WHITE}
def text_layer(txt,kind,size,color,y,align="center",maxw=900,x=None):
    size=int(size*Q); y=int(y*Q); maxw=maxw*Q
    f=font(kind,size); d0=ImageDraw.Draw(Image.new("RGBA",(8,8)))
    lines=[]
    for para in txt.split("\n"):
        ws=para.split(" ")
        if d0.textlength(para,font=f)<=maxw or len(ws)<2: lines.append(para); continue
        k=min(range(1,len(ws)),key=lambda k:max(d0.textlength(" ".join(ws[:k]),font=f),d0.textlength(" ".join(ws[k:]),font=f)))
        lines+=[" ".join(ws[:k])," ".join(ws[k:])]
    lh=int(size*1.18); h=lh*len(lines)
    im=Image.new("RGBA",(W,H),(0,0,0,0)); sh=Image.new("RGBA",(W,H),(0,0,0,0))
    di,ds=ImageDraw.Draw(im),ImageDraw.Draw(sh); yy=y-h//2
    for l in lines:
        tw=d0.textlength(l,font=f); xx=(W-tw)/2 if align=="center" else (x or 84)
        ds.text((xx,yy+2*Q),l,font=f,fill=(0,0,0,235),stroke_width=max(1,int(3*Q)),stroke_fill=(0,0,0,200))
        di.text((xx,yy),l,font=f,fill=color+(255,)); yy+=lh
    sh=sh.filter(ImageFilter.GaussianBlur(7*Q)); sh=Image.alpha_composite(sh,sh)
    out=Image.alpha_composite(sh,im); bb=out.getbbox()
    a=np.asarray(out.crop(bb)).astype(np.float32); return a,bb[0],bb[1]
def blend(fr,layer,alpha=1.0,dy=0):
    a,x,y=layer; y=int(round(y+dy)); h,w=a.shape[:2]
    y0,y1=max(0,y),min(H,y+h); a=a[y0-y:y1-y]
    al=a[...,3:4]/255*alpha; roi=fr[y0:y1,x:x+w].astype(np.float32)
    fr[y0:y1,x:x+w]=(roi*(1-al)+a[...,2::-1]*al).astype(np.uint8)
_L={}
def grade(img,warm=0.0,con=1.0):
    """local contrast (cuts the lens haze) -> tone curve -> slight saturation -> sharpen"""
    h,w=img.shape[:2]
    lo=cv2.GaussianBlur(cv2.resize(img,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),9)
    lo=cv2.resize(lo,(w,h)); f=cv2.addWeighted(img,1+.12*con,lo,-.12*con,0)
    if (warm,con) not in _L:
        x=np.linspace(0,1,256); x=np.clip(x-.012,0,1)**.86*1.01; x=x+.05*con*(x-.5)*(1-np.abs(2*x-1))
        t=np.stack([x*(.985-warm),x,x*(1.012+warm)],-1); _L[(warm,con)]=(np.clip(t,0,1)*255).astype(np.uint8)[None]
    f=cv2.LUT(f,_L[(warm,con)])
    k=1.05; r=(1-k)/3; f=cv2.transform(f,np.float32([[k+r,r,r],[r,k+r,r],[r,r,k+r]]))
    return cv2.addWeighted(f,1.18,cv2.GaussianBlur(f,(0,0),1.6*w/1080),-.18,0)
def ease(p): return p*p*(3-2*p)
def kf(keys,t):
    """keys: [(t,cx,cy,zoom[, 'cut'|'ease'|'lin'])] centre in 0..1 of the source"""
    if t<=keys[0][0]: return keys[0][1:4]
    for a,b in zip(keys,keys[1:]):
        if t<b[0]:
            m=b[4] if len(b)>4 else "cut"
            if m=="cut": return a[1:4]
            p=(t-a[0])/(b[0]-a[0]); p=ease(p) if m=="ease" else p
            return tuple(a[i]+(b[i]-a[i])*p for i in(1,2,3))
    return keys[-1][1:4]
def crop(src,cx,cy,z,ow,oh):
    sh,sw=src.shape[:2]; s=max(ow/sw,oh/sh)*z; vw,vh=ow/s,oh/s
    x=min(max(cx*sw-vw/2,0),sw-vw); y=min(max(cy*sh-vh/2,0),sh-vh)
    M=np.float32([[s,0,-x*s],[0,s,-y*s]])
    return cv2.warpAffine(src,M,(ow,oh),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def reader(path,t0,n,speed):
    w,h=PROBE(path)
    vf=f"setpts=(PTS-STARTPTS)/{speed},fps={FPS}"
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{t0:.4f}","-i",path,"-vf",vf,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-threads","1","-"],stdout=subprocess.PIPE,bufsize=10**8)
    last=None
    for _ in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3: last=np.frombuffer(b,np.uint8).reshape(h,w,3)
        yield last
    p.stdout.close(); p.wait()
def PROBE(path):
    o=subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",path]).decode().strip().split(",")
    return int(o[0]),int(o[1])
def nframes(s): return int(round(s["dur"]*FPS))
def view(shape,cx,cy,z,ow,oh):
    """same maths as crop(): scale and top-left corner, so a drawing can stick to the picture"""
    sh,sw=shape[:2]; s=max(ow/sw,oh/sh)*z; vw,vh=ow/s,oh/s
    return s,min(max(cx*sw-vw/2,0),sw-vw),min(max(cy*sh-vh/2,0),sh-vh)
def rot(L,deg,k=1.0):
    h,w=L.shape[:2]; D=int(math.hypot(h,w)*k)+2; M=cv2.getRotationMatrix2D((w/2,h/2),deg,k); M[0,2]+=D/2-w/2; M[1,2]+=D/2-h/2
    return cv2.warpAffine(L,M,(D,D),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR)
def paste(fr,L,cx,cy,a=1.0):
    h,w=L.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    q=L[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=q[...,3:]*(a/255); t=fr[y0:y1,x0:x1]; fr[y0:y1,x0:x1]=(t*(1-al)+q[...,2::-1]*al).astype(np.uint8)
def picture(spec):
    """square crop for a little instant photo: 'P7350.jpg' or ('IMG_7373',seconds), centre and width as fractions"""
    src,t,cx,cy,fr=spec
    if src.endswith(".jpg"): im=cv2.imread(f"{ROOT}/src/{src}")
    else: im=next(iter(reader(f"{ROOT}/norm/{src}.mkv",t,1,1)))
    h,w=im.shape[:2]; d=int(min(h,w)*fr); x=int(min(max(cx*w-d/2,0),w-d)); y=int(min(max(cy*h-d/2,0),h-d))
    return grade(np.ascontiguousarray(im[y:y+d,x:x+d]))
def prep_stickers(s):
    out=[]
    for c in s.get("stk",[]):
        size=int(c["s"]*Q); r0=c.get("r",0)
        if "pic" in c: b=icons.polaroid(picture(c["pic"]),size); V=[rot(b,r0+d) for d in (0,.7,-.5)]
        else: V=[rot(icons.sticker(c["i"],size,k),r0+d) for k,d in enumerate((0,1.6,-1.3))]
        out.append((c,V))
    return out
def draw_stickers(fr,stk,t,s,shape):
    for c,V in stk:
        a,b=c["t"]
        if not a<=t<b: continue
        u=t-a; L=V[int(t*(3 if "pic" in c else 5))%3]; k=1.0; al=1.0
        if c.get("pop",1) and u<.24: p=min(1,(u+1/FPS)/.24); k=max(.15,1+2.7*(p-1)**3+1.7*(p-1)**2); al=min(1,p*2.5)
        if c.get("out",0) and b-t<.12: k*=max(.2,(b-t)/.12)
        x,y=c["x"],c["y"]
        if "fall" in c: vx,vy,g=c["fall"]; x+=vx*u; y+=vy*u+.5*g*u*u
        if "sway" in c: x+=c["sway"]*math.sin(u*2.6); y+=c["sway"]*.45*math.sin(u*5.2)
        if "cam" in c:      # x,y,size were measured on the picture at time `cam`; follow the zoom from there
            z0,x0,y0=view(shape,*kf(s["kf"],c["cam"]),1080,1920); z1,x1,y1=view(shape,*kf(s["kf"],t),1080,1920); x=((x/z0+x0)-x1)*z1; y=((y/z0+y0)-y1)*z1; k*=z1/z0
        if abs(k-1)>.004: L=cv2.resize(L,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR)
        paste(fr,L,x*Q,y*Q,al)
def render_shot(args):
    i,s,out=args
    if os.path.exists(out): return out
    n=nframes(s); mode=s.get("mode","fill"); layers=[]
    for c in s.get("text",[]):
        kind=c.get("kind","talk")
        size=c.get("size",62 if kind=="talk" else 84 if kind=="note" else 40)
        y=c.get("y",1470 if kind=="talk" else 420)
        layers.append((c["t"][0],c["t"][1],text_layer(c["s"],kind,size,COL.get(c.get("who")),y,c.get("align","center"),c.get("maxw",940)),c.get("fade",0)))
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p","-threads","1","-f","mp4",out+".tmp"],stdin=subprocess.PIPE)
    if s["src"]=="black": frames=(np.zeros((H,W,3),np.uint8) for _ in range(n))
    elif s["src"].endswith(".jpg"):
        im=cv2.imread(f"{ROOT}/src/{s['src']}"); frames=(im for _ in range(n))
    else:
        hold=s.get("hold"); base=reader(f"{ROOT}/norm/{s['src']}.mkv",s["in"],n,s.get("speed",1))
        def gen():
            fz=None
            for k,f in enumerate(base):
                if hold and k/FPS>=hold:
                    fz=f.copy() if fz is None else fz; yield fz
                else: yield f
        frames=gen()
    stk=prep_stickers(s)
    for k,f in enumerate(frames):
        t=k/FPS
        if s.get('flip'): f=cv2.flip(f,1)
        if s["src"]=="black": fr=f.copy()
        elif mode=="fill":
            fr=grade(crop(f,*kf(s.get("kf",[(0,.5,.5,1)]),t),W,H),s.get("warm",0),s.get("con",1))
        elif mode=="stack":        # two halves of a landscape selfie, one above the other
            a=crop(f,*kf(s["top"],t),W,H//2-4); b=crop(f,*kf(s["bot"],t),W,H//2-4)
            fr=np.zeros((H,W,3),np.uint8); fr[:H//2-4]=grade(a,s.get("warm",0)); fr[H//2+4:]=grade(b,s.get("warm",0))
        elif mode=="box":          # landscape shot kept whole-ish inside the vertical frame
            bh=int(s.get("bh",1350)*Q); y0=int(s.get("by",285)*Q)
            fr=np.full((H,W,3),(14,12,12),np.uint8); fr[y0:y0+bh]=grade(crop(f,*kf(s.get("kf",[(0,.5,.5,1)]),t),W,bh),s.get("warm",0))
        if stk: draw_stickers(fr,stk,t,s,f.shape)
        for t0,t1,L,fd in layers:
            if t0<=t<t1: blend(fr,L,1 if not fd else min(1,(t-t0)/fd,(t1-t)/fd+.02))
        if s.get("fadeout") and t>s["dur"]-s["fadeout"]: fr=(fr*max(0,(s["dur"]-t)/s["fadeout"])).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); os.rename(out+".tmp",out); return out
def render_video(shots,out,workers=4):
    d=f"{ROOT}/cache"; os.makedirs(d,exist_ok=True); eng=open(__file__,"rb").read()+open(icons.__file__,"rb").read(); jobs=[]
    for i,s in enumerate(shots):
        k=json.dumps({a:b for a,b in s.items() if a not in("a","gain","name","mute","alead","atail","genv","ain")},sort_keys=True,default=str).encode()+str(Q).encode()
        jobs.append((i,s,f"{d}/{hashlib.md5(k+eng).hexdigest()}.mp4"))
    with ProcessPoolExecutor(workers) as ex: files=list(ex.map(render_shot,jobs))
    lst=out+".txt"; open(lst,"w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",lst,"-c","copy",out],check=True)
# ---------- audio ----------
def load(path,t0=0,dur=None,af=None):
    c=["ffmpeg","-v","error"]+(["-ss",f"{t0:.4f}"])+["-i",path]+(["-t",f"{dur:.4f}"] if dur else [])+(["-af",af] if af else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.check_output(c),np.float32).reshape(-1,2).copy()
def fade(x,a,b):
    a,b=int(a*SR),int(b*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def env(x,atk=.03,rel=.35):
    m=np.abs(x).max(axis=1); hop=480; e=m[:len(m)//hop*hop].reshape(-1,hop).max(axis=1); o=np.zeros_like(e); v=0
    for i,q in enumerate(e):
        k=(hop/SR)/(atk if q>v else rel); v+=(q-v)*min(1,k); o[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(o))*hop+hop/2,o)
