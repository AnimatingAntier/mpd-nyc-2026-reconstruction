"""Closed-GOP edit. Keep all 1773 original video samples of the signed-off body intact."""
from project_long import *
import wave
JOIN=TEMP/'long.picture'
STAGE=TEMP/'checked.delivery'
CHAPTERS=[(0,'临摹成片'),(PREFIX,'原作者与原作'),(PREFIX+C1,'创作署名与制作工具'),(PREFIX+CREDITS,'同步对比 · 原作与临摹')]
for n,t in zip(HERO,['悬桥钢架','自行车阵','动态路牌','自由女神']):
 CHAPTERS.append((BREAK+sum(DUR[q] for q in HERO if q<n),'渲染分层 · '+t))
CHAPTERS.append((FRAMES-100,'机械片名'))
def metadata():
 entries=[';FFMETADATA1']
 for i,(k,label) in enumerate(CHAPTERS):
  end=CHAPTERS[i+1][0] if i+1<len(CHAPTERS) else FRAMES
  entries+=['[CHAPTER]','TIMEBASE=1/24000','START='+str(k*1000),'END='+str(end*1000),'title='+label]
 (BASE/'chapters.txt').write_text('\n'.join(entries)+'\n',encoding='utf8')
def sequence():
 return [(MASTER,PREFIX),(segment('credits'),CREDITS),(segment('comparison'),COMPARE)]+[(segment('layers'+n),DUR[n]) for n in HERO]
def join():
 if not all(f.exists() and f.stat().st_size>0 for f,t in sequence()):raise FileNotFoundError('Encode all sections before the final edit.')
 opts={'movie_timescale':'48000','video_track_timescale':'24000','movflags':'+write_colr'}
 with av.open(str(MASTER)) as src,av.open(str(JOIN),'w',format='mp4',options=opts) as out:
  video=src.streams.video[0];profile=arrays(video.cctx.extradata)
  dst=out.add_stream_from_template(video);dst.time_base=video.time_base;dst.cctx.codec_tag='hvc1'
  out.start_encoding()
  cursor=0;fingerprints=[]
  for file,expected in sequence():
   print('Edit at',cursor,'append',file.name,expected,flush=True)
   with av.open(str(file)) as clip:
    stream=clip.streams.video[0]
    assert stream.time_base==Fraction(1,24000) and arrays(stream.cctx.extradata)==profile
    assert stream.frames==(2031 if file==MASTER else expected)
    first=cursor;pts=[]
    for i,pkt in enumerate(clip.demux(video=0)):
     if not pkt.size:continue
     if i==0 or i==expected:assert pkt.is_keyframe and ((bytes(pkt)[4]>>1)&63) in (19,20)
     if i==expected:break
     assert pkt.dts==(i-2)*1000 and pkt.duration==1000
     assert 0<=pkt.pts<expected*1000
     pts.append(pkt.pts);pkt.dts+=first*1000;pkt.pts+=first*1000
     fingerprints.append((pkt.pts,pkt.dts,pkt.duration,pkt.size,sha(pkt)))
     pkt.stream=dst;out.mux(pkt);cursor+=1
    assert sorted(pts)==list(range(0,expected*1000,1000))
  assert cursor==FRAMES
 (BASE/'logs/video_packets.json').write_text(json.dumps(fingerprints),encoding='utf8')
 print('Verified closed boundaries and joined',cursor,flush=True)
def master():
 metadata()
 with wave.open(str(BASE/'Mix_48k.wav')) as w:
  assert (w.getnframes(),w.getnchannels(),w.getframerate(),w.getsampwidth())==(FRAMES*2000,2,48000,3)
 cmd=[FF,'-hide_banner','-v','warning','-nostdin','-nostats','-y','-i',str(JOIN),'-i',str(BASE/'Mix_48k.wav'),
      '-f','ffmetadata','-i',str(BASE/'chapters.txt'),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
      '-c:v','copy','-tag:v','hvc1','-video_track_timescale','24000','-movie_timescale','48000','-c:a','aac','-b:a','320k','-ac','2','-ar','48000',
      '-metadata','title=Motion Plus Design NYC 2026 | 临摹、同步对比与渲染分层',
      '-metadata','artist='+LABEL,'-metadata','comment=原作者：'+AUTHOR+'　原作：'+TITLE+'　'+ORIG_URL,
      '-metadata:s:v:0','handler_name=NYC 2026 • UHD 24p','-metadata:s:a:0','handler_name=Stereo • 48 kHz',
      '-movflags','+faststart+write_colr','-f','mp4',str(STAGE)]
 sp.run(cmd,check=True)
 print('Ready for decode audit',STAGE.stat().st_size,flush=True)
def digest_file(file):
 with file.open('rb') as inp:return hashlib.file_digest(inp,'sha256').hexdigest()
def packets(p):
 frames=json.loads((BASE/'logs/video_packets.json').read_text('utf8'))
 with av.open(str(p)) as c:
  v=c.streams.video[0];a=c.streams.audio[0]
  assert len(c.streams.video)==1 and len(c.streams.audio)==1
  assert v.frames==FRAMES and v.duration==FRAMES*1000 and a.duration==FRAMES*2000,(v.duration,a.duration)
  assert (v.time_base,a.time_base)==(Fraction(1,24000),Fraction(1,48000))
  assert v.average_rate==24 and v.cctx.width==W and v.cctx.height==H and v.cctx.codec_tag=='hvc1' and v.cctx.pix_fmt=='yuv420p10le'
  assert (v.cctx.colorspace,v.cctx.color_primaries,v.cctx.color_trc,v.cctx.color_range)==(1,1,1,1)
  assert a.cctx.sample_rate==48000 and a.cctx.channels==2 and a.cctx.name=='aac'
  assert ORIG_URL in c.metadata['comment'] and AUTHOR in c.metadata['comment'] and TITLE in c.metadata['comment']
  chapters=c.chapters();assert len(chapters)==len(CHAPTERS)
  for entry,(k,label) in zip(chapters,CHAPTERS):
   assert abs(float(entry['time_base']*entry['start'])-k/24)<.002 and entry['metadata']['title']==label,entry
  i=0
  for pkt in c.demux(video=0):
   if not pkt.size:continue
   assert [pkt.pts,pkt.dts,pkt.duration,pkt.size,sha(pkt)]==frames[i],i
   i+=1
  assert i==len(frames)==FRAMES
 print('All',i,'compressed video packets preserved. Chapters',len(chapters),'audio samples',FRAMES*2000,flush=True)
 return dict(file=FINAL.name,size=p.stat().st_size,frames=i,duration_s=FRAMES/24,unchanged_video_prefix=PREFIX,chapters=CHAPTERS,sound_samples=FRAMES*2000,sha256=digest_file(p))
if __name__=='__main__':
 if 'metadata' in sys.argv:metadata();print(CHAPTERS)
 else:
  if 'check' not in sys.argv:
   if 'remux' not in sys.argv:join()
   master()
  status=packets(STAGE)
  (BASE/'logs/container.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf8')
  print(status)
