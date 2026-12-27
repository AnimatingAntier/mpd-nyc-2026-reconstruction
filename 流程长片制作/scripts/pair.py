"""Both views use the same 24 Hz presentation frame. Remove only the letterbox."""
from project_long import *
X,VW,VH=792,2256,1018
Y1,Y2=44,1098
@lru_cache(1)
def base():
 a=black();y=finish.planes(a)[0]
 for top,cn,en in [(Y1,'原作','original'),(Y2,'临摹','reconstruction')]:
  p=np.zeros((360,720),np.float32)
  text(p,en,358,95,55,'Montserrat-LightItalic')
  text(p,cn,358,232,105,'cn',750)
  p[122:243,682:685]=.76
  i=top+VH//2-180;y[i:i+360,42:762]=gray(optic(p))
 return a
@lru_cache(2)
def shot(n):
 a=base().copy();y=finish.planes(a)[0]
 title=finish.CUT[n][2]
 short={'05':'消防梯追踪线','06':'栏杆与车灯','10':'信号灯摆动','11':'篮球与霓虹','13':'篮板投射灯','23':'鱼眼旋转车阵','25':'追光车架','29':'车顶探头','33':'弧灯生长','34':'灯臂展开','36':'灯阵反白','37':'流动网点路牌','39':'天台探照灯'}
 p=np.zeros((500,720),np.float32)
 lines=[short.get(n,title)]
 i=250-44*(len(lines)-1)
 text(p,'shot '+n,361,i-101,60,'Montserrat-LightItalic')
 for j,ln in enumerate(lines):text(p,ln,361,i+42+j*93,min(75,int(580/len(ln))),'cn',680)
 p[186:314,35:38]=.75
 y[830:1330,3078:3798]=gray(optic(p))
 return a
def decode(c,f):
 s=c.streams.video[0];s.cctx.thread_count=4
 if f:c.seek(int((f-.1)/24/s.time_base),stream=s)
 for frame in c.decode(s):
  if round(frame.time*24)>=f:yield frame
def channel(v,ch):
 p=v.planes[ch];dtype=np.uint8 if v.width==1920 else np.uint16
 return np.frombuffer(p,dtype).reshape(p.height,-1)[:,:p.width]
def frame(v,u,f):
 assert abs(v.time*24-f)<.015 and u.pts==(f+OFFSET)*1000,(v.time,u.pts,f)
 n=finish.ORDER[f+OFFSET];a=shot(n).copy()
 for j,d in enumerate(finish.planes(a)):
  k=1 if j==0 else 2
  x,y1,y2,w,h=X//k,Y1//k,Y2//k,VW//k,VH//k
  ref=channel(v,j).astype(np.uint16)*4
  if j==0:b=cv2.resize(ref[107:974],(w,h),interpolation=cv2.INTER_CUBIC)
  else:
   sx,sy=960/w,433.5/h
   b=cv2.warpAffine(ref,np.float32([[sx,0,(sx-1)*.25],[0,sy,53.5+(sy-1)*.5]]),(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
  tgt=channel(u,j)[TOP//k:(TOP+AH)//k]
  down=cv2.resize(tgt,(w,h),interpolation=cv2.INTER_AREA)
  np.clip(b,64,940 if j==0 else 960,out=d[y1:y1+h,x:x+w])
  np.clip(down,64,940 if j==0 else 960,out=d[y2:y2+h,x:x+w])
 return a
def pictures(start=0,end=COMPARE):
 with av.open(str(REF)) as c,av.open(str(MASTER)) as m:
  original=decode(c,start);remake=decode(m,start+OFFSET)
  for f in range(start,end):
   a=frame(next(original),next(remake),f)
   if f in (3,126,205,834,947,1212,1541,1663):keep('pair_%04d'%f,a,1920)
   yield a
if __name__=='__main__':
 if 'sample' in sys.argv:
  encode('test',pictures(939,957),18)
 elif 'check' in sys.argv:
  for n in range(1,49):shot(str(n).zfill(2))
  print('All labels fit.')
 else:
  cuts=[finish.CUT['%02d'%n][0]-OFFSET for n in range(1,49)]
  encode('comparison',pictures(),COMPARE,cuts,11.5)
