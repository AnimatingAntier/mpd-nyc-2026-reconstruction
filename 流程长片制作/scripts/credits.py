"""Two black optical slates. Keep artwork and text independent of the base film."""
from project_long import *
import resvg_py
from PIL import Image
@lru_cache(8)
def logo(key,width):
 if not (BASE/'marks'/(key+'.svg')).exists():
  if key=='numpy':return word('N',162,'Montserrat-Bold')
  name={'ffmpeg':'FFmpeg','blender':'Blender','python':'Python','opengl':'OpenGL','opencv':'OpenCV'}[key]
  return word(name,102,'Montserrat-Bold')
 svg=(BASE/'marks'/(key+'.svg')).read_text('utf8').replace('388.84pt','486.05').replace('115.02pt','143.775')
 svg=svg.replace('viewBox="0,0,224.443,60.1867"','viewBox="0 0 224.443 60.1867"')
 b=resvg_py.svg_to_bytes(svg_string=svg,width=2200,skip_system_fonts=True)
 img=cv2.imdecode(np.frombuffer(b,np.uint8),-1)
 ink=img[:,:,3].astype('float32')/255.
 if key=='blender':
  # The white socket is the unprinted counter of the eye.
  ink*=np.float32(np.min(img[:,:,:3],axis=2)<232)
 if key=='python':
  ink[round(len(ink)*.89):]=0
  ink*=np.where((img[:,:,2]>img[:,:,0])&(img[:,:,1]>112),.84,1.)
 if key=='numpy':
  ink*=np.where(img[:,:,1]<136,.79,1.)
 x,y,w,h=cv2.boundingRect(np.uint8(ink>.32));ink=ink[y:y+h,x:x+w]
 return cv2.resize(ink,(width,round(width*h/w)),interpolation=cv2.INTER_AREA)
def title_line(t,sz):
 lead,rest=t.split('】',1);english,cn=rest.strip().rsplit(' ',1)
 parts=[word(lead+'】',sz,'cn',690),word(english,sz,'Montserrat-Bold'),word(cn,sz,'cn',690)]
 gap=[round(.24*sz),round(.32*sz),0]
 w=sum(a.shape[1] for a in parts)+sum(gap)
 p=np.zeros((round(sz*1.6),w),np.float32)
 x=0
 for i,a in enumerate(parts):
  l=a.shape[1];place(p,a,x+l/2,p.shape[0]/2+(3 if i==1 else 0));x+=l+gap[i]
 return p
@lru_cache(2)
def plate(i):
 a=np.zeros((1480,3220),np.float32);c=1610
 def small(t,y):text(a,t,c,y,63,'cn',310,.99,.19)
 if i==0:
  small('原作者',279)
  text(a,AUTHOR,c,470,131,'cn',780)
  small('原作',767)
  place(a,title_line(TITLE,83),c,944)
  text(a,'bilibili.com/video/BV1vAhb6QEcV',c,1111,51,'Montserrat-LightItalic',amp=.94)
 else:
  small('创作署名',180)
  text(a,LABEL,c,355,176,'FiraSans-Bold')
  small('制作工具',616)
  def sep(x,y):a[y-76:y+76,x-1:x+2]=.81
  for y in [862,1220]:
   for x in [1208,2012]:sep(x,y)
  place(a,logo('blender',614),c-822,862)
  place(a,logo('python',588),c,862)
  place(a,logo('opencv',213),c+822,862)
  place(a,logo('numpy',182),c-1035,1220)
  text(a,'NumPy',c-720,1222,101,'Montserrat-Bold')
  place(a,logo('opengl',483),c,1220)
  place(a,logo('ffmpeg',592),c+822,1220)
 return optic(a)
def card(f):
 i=int(f>=C1);j=f-i*C1;dur=[C1,C2][i];slate=finish.cards.load_sheet(CG/'comps/credits.json')['slates'][i]
 start=slate['first'];end=slate['last']
 # Original entrance and exit timings, more reading time in the middle.
 t=start+j if j<18 else end-(dur-j-1) if j>=dur-18 else start+18+(j-18)*(end-start-36)/(dur-36)
 gain=finish.cards.at(slate['opacity'],t)
 zoom=finish.cards.at(slate['zoom'],start+(end-start)*j/(dur-1))
 raw=black();y=finish.planes(raw)[0]
 a=plate(i);h,w=a.shape
 u=cv2.resize(a,(round(w*zoom),round(h*zoom)),interpolation=cv2.INTER_CUBIC)
 rng=np.random.default_rng(621+f)
 u=np.clip(u*gain,0.,1.)
 u+=rng.standard_normal(u.shape,dtype='f')*(.54*(.0023+.041*np.sqrt(u*(1.-u))))*np.minimum(u*61.,1.)
 h,w=u.shape;x=(W-w)//2;v=(H-h)//2
 y[v:v+h,x:x+w]=gray(u)
 return raw
def pages():
 for k in range(CREDITS):
  a=card(k)
  if k in (60,198):keep('credit%d'%(1+int(k>=C1)),a,1920)
  yield a
if __name__=='__main__':
 if 'sample' in sys.argv:
  for i,k in enumerate((60,198)):keep('credit%d'%(i+1),card(k),1600)
 else:encode('credits',pages(),CREDITS,[0,C1],10.5)
