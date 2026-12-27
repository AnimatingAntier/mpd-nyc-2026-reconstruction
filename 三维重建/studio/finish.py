"""Recompose the UHD cut or make a single printed still. No source video is needed.
  python finish.py --still 160 --out proof.png
  python finish.py --out film.mp4
  python finish.py --prepare /scratch/frames --stages 00 01
  python finish.py --from-cache /scratch/frames
An optional cache stores discrete zlib-compressed 10-bit frame planes for QC.
Rebuild any affected slots after changing the artwork, grades or FX.
"""
import os,sys,time,zlib,subprocess as sp,shutil,json,struct,argparse,tempfile
from pathlib import Path
from timeline import *
from concurrent.futures import ThreadPoolExecutor
MAGIC=b'MPD4K03\0'
HEADER=struct.Struct('<8sI16s')
def cell(base,k):
    return Path(base)/ORDER[k]/f'{k:04d}.planes'
def deposit(base,k,planes0):
    path=cell(base,k);path.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(path.parent).free<4*1024**3:raise RuntimeError('Less than 4 GiB free for stills')
    st=verify_buffer(planes0);signature=digest(planes0)
    buf=zlib.compress(planes0,level=1)
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as s:
        s.write(HEADER.pack(MAGIC,k,bytes.fromhex(signature)));s.write(buf)
    tmp.replace(path)
    return dict(edit=k,shot=ORDER[k],size=path.stat().st_size,hash=signature,**st)
def load(base,k):
    with cell(base,k).open('rb') as stream:
        tag,f,h=HEADER.unpack(stream.read(HEADER.size))
        if tag!=MAGIC or f!=k:raise IOError('Frame index incorrect: '+str(k))
        buf=zlib.decompress(stream.read())
    if len(buf)!=WIDTH*HEIGHT*3 or digest(buf)!=h.hex():raise IOError('Frame incomplete: '+str(k))
    return buf
def picture_data(k):
    return pack(active(k))
def produce(a):
    base=a.prepare
    for n in (a.stages or list(CUT)):
        first,last,name=CUT[n]
        clock=time.perf_counter()
        logs=[];pending=None
        print(f'BEGIN {n}  {name}  edit {first}..{last}',flush=True)
        with ThreadPoolExecutor(max_workers=1) as io:
            for i,k in enumerate(range(first,last+1)):
                if a.resume and cell(base,k).exists():buf=load(base,k)
                else:buf=picture_data(k)
                if pending:logs.append(pending.result())
                pending=io.submit(deposit,base,k,buf)
                if i==0 or (i+1)%12==0:
                    print('FRAME',n,k,i+1,'of',last-first+1,'  %.2f s/frame'%((time.perf_counter()-clock)/(i+1)),flush=True)
            if pending:logs.append(pending.result())
        (base/n/'frames.json').write_text(json.dumps(logs,indent=1),encoding='utf-8')
        print('DONE',n,len(logs),'frames %0.1f s, %.1f MiB'%(time.perf_counter()-clock,sum(q['size'] for q in logs)/1048576),flush=True)
def encoder(output,a):
    # Closed random-access points line up with major editorial cuts.
    # All audio is read from the final sample-accurate stereo print.
    cuts=[f'{lo/FPS:.9f}' for n,(lo,hi,_) in CUT.items() if lo>0 and lo<2012]
    params=['pools=16','frame-threads=4','keyint=72','min-keyint=1','open-gop=0',
        'scenecut=35','aq-mode=2','aq-strength=0.60','bframes=6','qg-size=16',
        'deblock=-1,-1','rc-lookahead=44','sao=0','strong-intra-smoothing=0',
        'psy-rd=1.6','psy-rdoq=2','ipratio=1.22','pbratio=1.12','qcomp=.72',
        'colorprim=bt709','transfer=bt709','colormatrix=bt709','chromaloc=0',
        'level-idc=5.1','high-tier=1','vbv-maxrate=152000','vbv-bufsize=157000',
        'repeat-headers=0','log-level=warning']
    return [str(a.ffmpeg),'-hide_banner','-loglevel','warning','-nostats','-nostdin','-y',
        '-f','rawvideo','-pix_fmt','yuv420p10le','-video_size',f'{WIDTH}x{HEIGHT}',
        '-framerate',str(FPS),'-color_range','tv','-color_primaries','bt709',
        '-colorspace','bt709','-color_trc','bt709','-chroma_sample_location','left',
        '-i','pipe:0','-i',str(MIX),'-map','0:v:0','-map','1:a:0',
        '-map_metadata','-1','-c:v','libx265','-preset',a.preset,'-crf',str(a.crf),
        '-profile:v','main10','-pix_fmt','yuv420p10le','-tag:v','hvc1','-x265-params',':'.join(params),
        '-force_key_frames',','.join(cuts),'-forced-idr','1','-fps_mode','passthrough',
        '-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-chroma_sample_location','left','-video_track_timescale','24000','-movie_timescale','48000',
        '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart+write_colr',
        '-metadata','title=Motion Plus Design NYC 2026 | Astra6.3 临摹',
        '-metadata','comment=本视频由Astra6.3临摹生成',
        '-metadata:s:v:0','handler_name=NYC • UHD 24p',
        '-metadata:s:a:0','handler_name=Stereo • 48 kHz',
        '-f','mp4',str(output)]
def encode(a):
    out=Path(a.out or DELIVER).resolve()
    if out.suffix.lower()!='.mp4':raise ValueError('Output must have .mp4 extension')
    if out.exists() and not a.replace:raise FileExistsError('Choose another path or specify --replace: '+str(out))
    if not (Path(a.ffmpeg).is_file() or shutil.which(str(a.ffmpeg))):raise FileNotFoundError(a.ffmpeg)
    test_audio()
    if a.from_cache:
        for k in range(FRAMES):
            if not cell(a.from_cache,k).is_file():raise FileNotFoundError(cell(a.from_cache,k))
    out.parent.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=out.parent,prefix='mpd_stage_') as working:
        staged=Path(working)/'picture.tmp'
        p=sp.Popen(encoder(staged,a),stdin=sp.PIPE,bufsize=2**20)
        try:
            for k in range(FRAMES):
                block=load(a.from_cache,k) if a.from_cache else picture_data(k)
                written=p.stdin.write(memoryview(block).cast('B'))
                if written!=WIDTH*HEIGHT*3:raise IOError('Encoder short write')
                if (k+1)%24==0 or k in (0,FRAMES-1):
                    t=time.perf_counter()-start
                    print(f'{k+1}/{FRAMES}   shot {ORDER[k]}   elapsed {t:.1f} s   {((k+1)/t):.3f} fps',flush=True)
            p.stdin.close()
            if p.wait()!=0 or staged.stat().st_size<1024*1024:raise RuntimeError('HEVC encoding failed')
            if a.replace:os.replace(staged,out)
            else:staged.rename(out)
        finally:
            if p.poll() is None:p.terminate();p.wait()
    print('COMPLETE',out,out.stat().st_size,'bytes, %.1f s'%(time.perf_counter()-start),flush=True)
def main():
    q=argparse.ArgumentParser(description=__doc__)
    mode=q.add_mutually_exclusive_group()
    mode.add_argument('--still',type=int,metavar='EDIT_FRAME')
    mode.add_argument('--prepare',type=Path,metavar='FOLDER')
    mode.add_argument('--from-cache',type=Path,metavar='FOLDER')
    q.add_argument('--stages',nargs='+',choices=list(CUT))
    q.add_argument('--resume',action='store_true')
    q.add_argument('--out',type=Path)
    q.add_argument('--replace',action='store_true')
    q.add_argument('--ffmpeg',default=FFMPEG)
    q.add_argument('--crf',type=float,default=12.5)
    q.add_argument('--preset',default='slow')
    a=q.parse_args()
    if a.stages and not a.prepare:q.error('--stages requires --prepare')
    if a.resume and not a.prepare:q.error('--resume requires --prepare')
    if a.still is not None:
        dst=a.out or ART/'review'/f'edit_{a.still:04d}.png'
        if dst.exists() and not a.replace:raise FileExistsError(str(dst))
        still(a.still,dst);print('STILL',dst)
    elif a.prepare:produce(a)
    else:encode(a)
if __name__=='__main__':main()
