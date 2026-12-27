"""Single 24 fps edit. All locations except external applications are relative."""
import os,sys,json,time,hashlib,subprocess as sp,math
from pathlib import Path
from fractions import Fraction
from types import SimpleNamespace
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parent; CG=ROOT/'三维重建'
sys.path[:0]=[str(CG/'studio'),str(BASE/'runtime')]
import runenv,finish,proofs,cv2,numpy as np,av
from PIL import Image,ImageDraw,ImageFont
W,H=3840,2160
TOP,AH=214,1734
FONTS=CG/'assets/fonts';TEN=CG/'delivery/QC_4K/ten'
MASTER=ROOT/'MPD_NYC_2026_Astra6.3_4K.mp4'
REF=Path(os.getenv('NYC_REFERENCE',str(ROOT/'local'/'reference.mp4')))
FINAL=ROOT/os.environ.get('NYC_LONG_NAME','MPD_NYC_2026_Astra6.3_完整制作流程_4K.mp4')
if FINAL.parent!=ROOT or FINAL.suffix.lower()!='.mp4' or FINAL==MASTER:raise ValueError('Use a new long-cut MP4 filename')
TEMP=BASE/'work';PROOF=BASE/'review';LAYERS=BASE/'layers'
for d in (TEMP,PROOF,LAYERS,BASE/'logs'):d.mkdir(exist_ok=True)
FF=runenv.FF;BL=runenv.BL
ORIG_URL='https://www.bilibili.com/video/BV1vAhb6QEcV?spm_id_from=333.1245.0.0'
TITLE='【动态设计样片】Motion Plus Design NYC trailer 2026 MPD 预告片'
AUTHOR='@多罗的笔记'
LABEL='Astra6.3'
PREFIX=1773;C1=138;C2=120;CREDITS=C1+C2;COMPARE=1677;OFFSET=96
HERO={'03':126,'28':947,'37':1212,'45':1541}
SPANS={'03':(111,139),'28':(919,974),'37':(1186,1253),'45':(1511,1575)}
# Frames relative to the beginning of each making-of section.
MOTION=216
DUR={k:MOTION+b-a+1 for k,(a,b) in SPANS.items()}
# The last motion runs through the mechanical title lock-up for a clean finish.
DUR['45']+=100
BREAK=PREFIX+CREDITS+COMPARE
FRAMES=BREAK+sum(DUR.values())
assert PREFIX+CREDITS==2031 and OFFSET+COMPARE==PREFIX
FPS=24
def clip(v):return max(0.,min(1.,v))
def ease(v):
 v=clip(v);return v*v*(3.-2*v)
def save_img(p,im):
 path=Path(p);path.parent.mkdir(parents=True,exist_ok=True)
 ok,b=cv2.imencode(path.suffix,im,[cv2.IMWRITE_JPEG_QUALITY,96] if path.suffix=='.jpg' else [cv2.IMWRITE_PNG_COMPRESSION,2]);assert ok
 path.write_bytes(b)
def load_img(p):return cv2.imdecode(np.frombuffer(Path(p).read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
def keep(key,raw,width=1600):
 p=PROOF/(key+'.jpg')
 img=proofs.bgr8(raw,active=False)
 save_img(p,cv2.resize(img,(width,width*9//16),interpolation=cv2.INTER_AREA))
@lru_cache(75)
def font(name,px,weight):
 file=FONTS/('NotoSansSC-VF.ttf' if name=='cn' else name+'.otf')
 ft=ImageFont.truetype(str(file),px)
 if name=='cn':ft.set_variation_by_axes([weight])
 return ft
@lru_cache(100)
def word(t,size,face='cn',weight=600,slant=0.):
 scale=3
 ft=font(face,int(size*scale),weight)
 x0,y0,x1,y1=ft.getbbox(t)
 img=Image.new('L',(x1-x0+32,y1-y0+32))
 ImageDraw.Draw(img).text((16-x0,16-y0),t,font=ft,fill=255)
 im=np.array(img.crop(img.getbbox()))
 if slant:
  h,w=im.shape;im=cv2.warpAffine(im,np.float32([[1,-slant,h*slant],[0,1,0]]),(w+math.ceil(h*slant),h),flags=cv2.INTER_CUBIC)
 return cv2.resize(im,(round(im.shape[1]/scale),round(im.shape[0]/scale)),interpolation=cv2.INTER_AREA).astype('float32')/255
def place(plate,im,x,y,amp=1):
 h,w=im.shape;x=round(x-w/2);y=round(y-h/2)
 assert 0<=x<=plate.shape[1]-w and 0<=y<=plate.shape[0]-h,(plate.shape,im.shape,x,y)
 a=plate[y:y+h,x:x+w]
 np.maximum(a,im*amp,out=a)
def text(plate,t,x,y,size,face='cn',weight=600,amp=1.,slant=0.):
 place(plate,word(t,size,face,weight,slant),x,y,amp)
def optic(a):
 mask=cv2.GaussianBlur(a,(0,0),.89)
 half=cv2.resize(a,None,fx=.425,fy=.425,interpolation=cv2.INTER_AREA)
 spill=sum(amp*finish.film.blur(half,s) for amp,s in ((.183,1.512),(.205,5.4),(.104,11.73)))
 return np.minimum(.99,.825*mask+cv2.resize(spill,(a.shape[1],a.shape[0]))*(1.-.934*mask)*.83)
def black():
 a=np.empty(W*H*3//2,'<u2');a[:W*H]=64;a[W*H:]=512
 return a
def gray(y):return np.uint16(64.5+876.*np.clip(y,0,1))
def sha(b):return hashlib.sha256(b).hexdigest()
def arrays(h):
 assert h[0]==1 and h[21]%4==3
 at=23;out={}
 for i in range(h[22]):
  ident=h[at]&63;count=int.from_bytes(h[at+1:at+3],'big');at+=3
  for k in range(count):
   size=int.from_bytes(h[at:at+2],'big');at+=2
   if ident in [32,33,34]:out[(ident,k)]=h[at:at+size]
   at+=size
 assert at==len(h)
 return h[:22],out
def segment(name):return TEMP/(name+'.picture')
def validate(p,num):
 with av.open(str(MASTER)) as src,av.open(str(p)) as c:
  s1,s2=[co.streams.video[0] for co in (src,c)]
  assert s1.time_base==s2.time_base==Fraction(1,24000) and s2.frames==num
  a,b=[arrays(t.cctx.extradata) for t in (s1,s2)]
  assert a==b,[key for key in a[1] if a[1][key]!=b[1][key]]
  pts=[]
  for i,pkt in enumerate(c.demux(video=0)):
   if not pkt.size:continue
   if i==0:assert pkt.is_keyframe and ((bytes(pkt)[4]>>1)&63) in [19,20]
   assert pkt.dts==1000*(i-2) and pkt.duration==1000
   pts.append(pkt.pts)
  assert sorted(pts)==list(range(0,num*1000,1000))
 print('Verified',p.name,num,'pictures, 10-bit and headers match.',flush=True)
def encode(name,frames,total,cuts=(0,),crf=11):
 start=time.monotonic();p=segment(name)
 cmd=finish.encoder(p,SimpleNamespace(crf=crf,preset='slow',ffmpeg=FF))
 a=cmd.index('pipe:0')+1;b=cmd.index('-map_metadata');cmd=cmd[:a]+['-map','0:v:0','-an']+cmd[b:]
 a=cmd.index('-c:a');b=cmd.index('-movflags');cmd=cmd[:a]+cmd[b:]
 a=cmd.index('-metadata:s:a:0');cmd=cmd[:a]+cmd[a+2:]
 cmd[cmd.index('-force_key_frames')+1]=','.join(f'{i/24:.9f}' for i in cuts)
 opt=cmd.index('-x265-params')+1
 cmd[opt]=cmd[opt].replace('scenecut=35','scenecut=0')+':me=hex:subme=2:rd=3:early-skip=1'
 job=sp.Popen(cmd,stdin=sp.PIPE,bufsize=2**20)
 try:
  for k,raw in enumerate(frames,1):
   assert job.stdin.write(memoryview(raw).cast('B'))==W*H*3
   if k%36==0 or k==1 or k==total:print(name,k,'/',total,round(time.monotonic()-start,1),'s',flush=True)
  job.stdin.close()
  assert not job.wait() and k==total
 finally:
  if job.poll() is None:job.terminate();job.wait()
 validate(p,total)
