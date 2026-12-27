"""Nine physical collection passes and four compositing steps per scene.
Everything is shown through the same camera. No capture from the reference video."""
from project_long import *
NAMES={'03':'悬桥钢架','28':'自行车阵','37':'动态路牌','45':'自由女神'}
STEPS=[
 ('模型装配','model'),
 ('深度通道','depth'),
 ('材质与灯光','lighting'),
 ('光学合成','optics'),
 ('最终合成','composite')]
# Physical meaning of each render, captured in the original shot files.
DETAIL={
'03':['砌石桥墩、钢桁架与悬索','分离前后桥墩与远端桥面','石材纹理与钢梁反光','江面薄雾与近景虚焦','灯带余光与胶片颗粒'],
'28':['站台、内圈车架与外层车轮','区分轮辐、台阶与远墙','轮圈高光与背光剪影','逆光烟雾与穿透车阵的光束','姓名、引线与跟踪标记'],
'37':['升降主柱、滑架与路牌','提取旋转叶片的遮挡关系','金属反光与发光牌面','流动网点与灯光扩散','姓名、路牌标记与引线'],
'45':['铜像、火炬与街道设施','区分近景信号灯与远景铜像','铜面高光与街道照明','蒸汽、积水反射与镜头辉光','姓名、定位框与信号连线']}
MARKS=[0,74,108,143,178]
WIDTHS=[0,21,21,22,20]
def label(components,h=196):
 a=np.zeros((h,W),np.float32)
 lengths=[c.shape[1] if c is not None else 3 for c in components]
 gap=68
 x=(W-sum(lengths)-gap*(len(lengths)-1))//2
 for im,l in zip(components,lengths):
  if im is None:a[h//2-37:h//2+37,x:x+3]=.8
  else:place(a,im,x+l/2,h/2)
  x+=gap+l
 return gray(optic(a))
@lru_cache(8)
def top(n):
 return label([word('render breakdown',54,'Montserrat-LightItalic'),None,word('第 '+n+' 镜',61,'cn',530),word(NAMES[n],72,'cn',740)])
@lru_cache(20)
def bottom(n,j):
 return label([word('0'+str(j+1)+' / 05',51,'Montserrat-LightItalic'),None,word(STEPS[j][0],69,'cn',715),None,word(DETAIL[n][j],58,'cn',435)])
def annotate(r,n,k,j):
 y=finish.planes(r)[0]
 h=top(n).shape[0]
 fade=min(ease((k+1)/8),ease((MOTION-k)/9))
 def add(pos,m,a):
  if a<.9999:y[pos:pos+h]=np.uint16(64.+(m-64)*a+.5)
  else:y[pos:pos+h]=m
 add((TOP-h)//2,top(n),fade)
 amount=min(fade,ease((k-MARKS[j]+1)/5),ease(((MARKS[j+1] if j<4 else MOTION)-k)/4))
 add((H+TOP+AH-h)//2,bottom(n,j),amount)
 return r
def clay(n,i):
 a=load_img(LAYERS/n/f'geometry_{i:02d}.png')
 assert a.shape==(AH,W,3)
 return finish.pack(cv2.cvtColor(a,cv2.COLOR_BGR2RGB).astype('float32')*(1./255.))
def sheet(n,j):
 if j==4:return np.frombuffer(finish.load(TEN,HERO[n]+96),dtype='<u2').copy()
 im=load_img(LAYERS/n/(['','depth','light','optical'][j]+'.png'))
 assert im.dtype==np.uint16 and im.shape==(AH,W)
 r=black();y=finish.planes(r)[0][TOP:TOP+AH];y[:]=np.uint16(im.astype(np.float32)*(876./65535.)+64.5)
 return r
def expose(a,b,p):
 if p>=1.:return b.copy()
 if p<=0.:return a.copy()
 r=cv2.addWeighted(a.reshape(-1,1),1-p,b.reshape(-1,1),p,0).reshape(-1)
 # Slightly stronger exposure only where a newly revealed part catches the light.
 dst=finish.planes(r)[0][TOP:TOP+AH]
 aa=finish.planes(a)[0][TOP:TOP+AH]
 bb=finish.planes(b)[0][TOP:TOP+AH]
 delta=cv2.subtract(bb,aa)
 cv2.addWeighted(dst,1.,delta,.22*math.sin(p*math.pi),0,dst=dst)
 np.minimum(dst,940,out=dst)
 return r
def wipe(a,b,p,reverse):
 if p>=1:return b.copy()
 if p<=0:return a.copy()
 r=a.copy()
 # A soft optical boundary with a narrow register line. No change of field of view.
 c=(W+140)*(.7*ease(p)+.3*p)-70
 if reverse:c=W-c
 axis=round(c)
 for j,(dst,new) in enumerate(zip(finish.planes(r),finish.planes(b))):
  u=1 if j==0 else 2
  roi=slice(TOP//u,(TOP+AH)//u)
  dst,new=dst[roi],new[roi]
  l=max(0,math.floor((c-67)/u));h=min(W//u,math.ceil((c+67)/u))
  if reverse:
   if h<W//u:dst[:,max(0,h):]=new[:,max(0,h):]
  elif l>0:dst[:,:l]=new[:,:l]
  if h<=l:continue
  d=(np.arange(l,h,dtype=np.float32)*u-c)[None,:]
  blend=np.clip(.5+(1. if reverse else -1.)*d/95,0.,1.)
  blend=blend*blend*(3-2*blend)
  area=dst[:,l:h]
  y=area*(1.-blend)+new[:,l:h]*blend
  if u==1:
   strength=.86*np.clip(2.3-abs(d),0.,1.)+.105*np.exp(-abs(d)*.07)
   y+=(932.-y)*strength
  area[:]=np.uint16(y+.5)
 return r
def inspect(n,k,raw,selected):
 if (k in selected):keep('pass_'+n+'_'+str(k).zfill(3),raw,1536)
def build(n):
 selected=[17,71,86,100,121,136,157,172,187,208]
 prev=black()
 with ThreadPoolExecutor(1) as io:
  future=io.submit(clay,n,0)
  for i in range(9):
   b=future.result()
   if i<8:future=io.submit(clay,n,i+1)
   else:future=io.submit(sheet,n,1)
   for k in range(i*8,(i+1)*8 if i<8 else MARKS[1]):
    p=ease((k-8*i+1)/5)
    raw=annotate(expose(prev,b,p),n,k,0)
    inspect(n,k,raw,selected)
    yield raw
   prev=b
  for j in range(1,5):
   b=future.result()
   if j<4:future=io.submit(sheet,n,j+1)
   for k in range(MARKS[j],MARKS[j+1] if j<4 else MOTION):
    p=(k-MARKS[j]+1)/WIDTHS[j]
    raw=annotate(wipe(prev,b,p,j%2==0),n,k,j)
    inspect(n,k,raw,selected)
    yield raw
   prev=b
 # Remove all captions for the complete, original-speed shot.
 lo,hi=SPANS[n]
 if n=='45':hi+=100
 for f in range(lo,hi+1):
  raw=finish.load(TEN,f+OFFSET)
  yield raw
def demo():
 for n in HERO:
  q=clay(n,8)
  for j,k in [(0,68),(1,83),(2,134),(3,166),(4,205)]:
   a=q.copy() if j==0 else wipe(q,sheet(n,j),.46,False) if j==1 else sheet(n,j)
   inspect(n,k,annotate(a,n,k,j),[k])
if __name__=='__main__':
 if 'sample' in sys.argv:demo()
 else:
  for n in sys.argv[1:] or HERO:
   cuts=[0,MOTION]
   if n=='45':cuts+=[MOTION+i-1511 for i in (1576,1594,1627)]
   encode('layers'+n,build(n),DUR[n],cuts,11)
