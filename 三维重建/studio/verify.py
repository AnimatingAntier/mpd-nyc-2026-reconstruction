"""Read-only quality control of the 4K delivery. No display or audio device.
Optional dependency: av (tested with 19.1.0). Examples in the project folder:
python studio/verify.py
python studio/verify.py --live --report delivery/verify.json
python studio/verify.py --from-cache delivery/QC_4K/ten --report delivery/verify.json
"""
from runenv import *
import subprocess as sp
import argparse,hashlib,statistics,math,json,time,collections,struct
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor
import numpy as np,cv2
from scipy.io import wavfile
import av
import finish
from timeline import CUT,ORDER,FRAMES,LEAD,WIDTH,HEIGHT,TOP,ACTIVE,FPS,RF,MIX,DELIVER
def check(test,msg):
    if not test:raise ValueError(msg)
def tc(frame):
    return '%02d:%02d:%02d:%02d'%(frame//(3600*FPS),frame//(60*FPS)%60,frame//FPS%60,frame%FPS)
def calc_hash(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def boxes(path):
    names=[];end=path.stat().st_size
    with path.open('rb') as f:
        while f.tell()<end:
            p=f.tell()
            n,t=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=end-p
            check(8<=n<=end-p,'Damaged MP4 atom')
            names.append(t.decode('ascii'));f.seek(n+p)
    check(names.index('moov')<names.index('mdat'),'Fast start index missing')
    return names
def flags(x):
    return [int(v) for v in (x.color_range,x.color_primaries,x.color_trc,x.colorspace)]
def read_plane(p):
    return np.frombuffer(p,np.uint16).reshape(p.height,p.line_size//2)[:,:p.width]
def active(a,i):
    d=2 if i else 1
    return a[TOP//d:(TOP+ACTIVE)//d]
def thumbnail(y):
    # Keep only the clean aperture and use the nearest integer quarter size.
    return cv2.resize(y.astype(np.float32),(960,434),interpolation=cv2.INTER_AREA)-64.
def ssim(x,y):
    blur=lambda a:cv2.GaussianBlur(a,(11,11),1.5)
    ux,uy=blur(x),blur(y);a,b=ux*ux,uy*uy;c=ux*uy
    vx=blur(x*x)-a;vy=blur(y*y)-b;vxy=blur(x*y)-c
    C1=(.01*876.)**2;C2=(.03*876.)**2
    return float(np.mean(((2.*c+C1)*(2.*vxy+C2)/((a+b+C1)*(vx+vy+C2)))[5:-5,5:-5]))
def metrics(nums):
    a=np.asarray(nums,dtype=float)
    vals=dict(minimum=a.min(),p05=np.percentile(a,5),average=a.mean(),median=np.median(a),maximum=a.max())
    return {n:round(float(x),7) for n,x in vals.items()}
def check_colour(o,label):
    check(flags(o)==[1,1,1,1],'Expected limited Rec.709 in '+label+', got '+str(flags(o)))
def audio(path):
    expected=FRAMES*RF//FPS
    with av.open(str(path)) as mp:
        s=mp.streams.audio[0];c=s.codec_context
        check((c.name,c.sample_rate,c.channels)==('aac',RF,2),'Audio stream')
        check(s.start_time==0 and s.duration*s.time_base==Fraction(FRAMES,FPS),'Audio timeline')
        samples=0;parts=[]
        for frame in mp.decode(s):
            check(frame.pts*frame.time_base==Fraction(samples,RF),'Audio continuity at '+str(samples))
            parts.append(frame.to_ndarray().T.copy());samples+=frame.samples
        check(expected<=samples<expected+1024,'AAC trim or duration')
        stream=dict(codec=c.name,channels=c.channels,profile=c.profile,rate=c.sample_rate,bit_rate=c.bit_rate,
                    duration=s.duration,unit=str(s.time_base),presentation_samples=expected,aac_end_padding=samples-expected)
    sr,ref=wavfile.read(MIX)
    check((sr,ref.shape)==(RF,(expected,2)) and ref.dtype==np.int32,'WAV mix mismatch')
    wave=np.asarray(np.vstack(parts)[:expected],np.float64)
    check(wave.shape==ref.shape and np.isfinite(wave).all(),'AAC decoding')
    ref=ref.astype(np.float64)/2147483648.
    def corr(x,y):
        a=np.sum(x*y,axis=0)/(np.sqrt(np.sum(x*x,axis=0)*np.sum(y*y,axis=0))+1.e-23)
        return np.round(a,8).tolist()
    points=[('all',0,expected),('intro',0,LEAD*RF//FPS),('body',LEAD*RF//FPS,expected),
            ('join',(LEAD-8)*RF//FPS,(LEAD+8)*RF//FPS)]
    stream['same_sample_correlation']={n:corr(wave[i:j],ref[i:j]) for n,i,j in points}
    stream['sample_peak_dBFS']=round(20*math.log10(float(np.max(np.abs(wave)))),5)
    stream['mix_sha256']=calc_hash(MIX)
    check(min(stream['same_sample_correlation']['all'])>.96,'Check AAC alignment')
    check(stream['sample_peak_dBFS']<0.,'Decoded AAC reaches full scale')
    return stream
def video(path,opt):
    required=[lo for n,(lo,hi,_) in CUT.items() if n!='52']
    frames=[];keys=[];log=[];freezes=[];prev=None;count=0;ts=time.monotonic()
    compare=bool(opt.from_cache or opt.live)
    def material(k):
        if opt.from_cache:return finish.load(opt.from_cache,k)
        if opt.live:return finish.picture_data(k)
    with av.open(str(path)) as mp,ThreadPoolExecutor(max_workers=1) as reader:
        check(len(mp.streams)==2 and len(mp.streams.audio)==len(mp.streams.video)==1,'Stream count')
        s=mp.streams.video[0];c=s.codec_context
        check(s.frames==FRAMES and s.start_time==0,'Video length')
        check((s.average_rate,s.time_base,s.duration)==(Fraction(FPS),Fraction(1,24000),FRAMES*1000),'Frame rate or time base')
        check((c.width,c.height,c.name,c.profile,c.codec_tag,c.format.name)==(WIDTH,HEIGHT,'hevc','Main 10','hvc1','yuv420p10le'),'Video format')
        check_colour(c,'stream')
        stream=dict(profile=c.profile,codec=c.name,format=c.format.name,tag=c.codec_tag,width=c.width,height=c.height,
                    fps=s.average_rate.numerator//s.average_rate.denominator,duration=s.duration,unit=str(s.time_base),seconds=float(s.duration*s.time_base),
                    frames=s.frames,bit_rate=s.bit_rate,colour=flags(c),description='BT.709 limited range',
                    metadata=dict(mp.metadata))
        c.thread_count=6;c.thread_type='AUTO'
        if compare:job=reader.submit(material,0)
        for k,frame in enumerate(mp.decode(s)):
            check(k<FRAMES and frame.pts==k*1000 and frame.time_base==s.time_base,'Video PTS at '+str(k))
            check((frame.width,frame.height)==(WIDTH,HEIGHT) and frame.format.name=='yuv420p10le','Resolution or pixel type at '+str(k))
            check_colour(frame,'frame '+str(k))
            if frame.key_frame:keys.append(k)
            pl=[read_plane(p) for p in frame.planes]
            y=active(pl[0],0)
            cur=thumbnail(y)
            motion=None if prev is None else round(float(cv2.norm(prev,cur,cv2.NORM_L1)/(cur.size*876.)),7)
            prev=cur
            if motion==0. and y.max()>72:freezes.append(k)
            # A lossy transform block can straddle the matte boundary. Measure
            # both complete black bars and the part outside shared HEVC CTUs.
            padded=pl[0]
            outer=(padded[:TOP//64*64],padded[((TOP+ACTIVE+63)//64)*64:])
            bars=(padded[:TOP],padded[TOP+ACTIVE:])
            def bar_stat(slices):
                diff=[cv2.absdiff(x,64) for x in slices]
                return round(sum(cv2.sumElems(x)[0] for x in diff)/sum(x.size for x in diff),7),max(int(x.max()) for x in diff)
            matte_err,matte_max=bar_stat(bars)
            outside_err,outside_max=bar_stat(outer)
            check(matte_err<1. and outside_err<.15 and outside_max<=8,'Check matte error at '+str(k))
            d=dict(edit=k,tc=tc(k),shot=ORDER[k],key=bool(frame.key_frame),mean=round(float((cv2.mean(y)[0]-64.)/876.),6),
                   peak=int(y.max()),delta=motion,matte_mae=matte_err,matte_max=matte_max,
                   matte_outside_mae=outside_err,matte_outside_max=outside_max)
            if compare:
                src=finish.planes(job.result())
                if k+1<FRAMES:job=reader.submit(material,k+1)
                for i,(reference,value) in enumerate(zip(src,pl)):
                    a,b=active(reference,i),active(value,i)
                    mse=cv2.norm(a,b,cv2.NORM_L2SQR)/a.size
                    d['PSNR_'+'YUV'[i]]=round(10*math.log10((896. if i else 876.)**2/mse),6) if mse else 120.
                    if not i:d['SSIM_Y_960']=round(ssim(thumbnail(a),cur),8)
            frames.append(d);count+=1
            if k==0 or (k+1)%96==0 or k+1==FRAMES:
                print('QC',k+1,'/',FRAMES,'shot',ORDER[k],'%.1fs'%(time.monotonic()-ts),flush=True)
    check(count==FRAMES,'Decoder short read')
    missing=sorted(set(required)-set(keys))
    check(not missing,'Missing keyframes on shot changes: '+str(missing))
    stream.update(random_access=keys,checked_cuts=len(required),repeated_nonblack=freezes,
                  black_frames=[d['edit'] for d in frames if d['peak']<=66],
                  compared_to=('10-bit composition cache' if opt.from_cache else 'live 10-bit composition') if compare else None)
    stream['matte_abs_error']={k:metrics([s[k] for s in frames]) for k in ('matte_mae','matte_max','matte_outside_mae','matte_outside_max')}
    if compare:
        stream['metrics']={p:metrics([d[p] for d in frames]) for p in ('PSNR_Y','PSNR_U','PSNR_V','SSIM_Y_960')}
        for metric in ('PSNR_Y','SSIM_Y_960'):
            stream['lowest_'+metric]=sorted(frames,key=lambda d:d[metric])[:5]
    return stream,frames
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('video',type=Path,nargs='?',default=DELIVER)
    mode=arg.add_mutually_exclusive_group()
    mode.add_argument('--from-cache',type=Path)
    mode.add_argument('--live',action='store_true')
    arg.add_argument('--report',type=Path)
    arg.add_argument('--detail',type=Path)
    opt=arg.parse_args();path=opt.video;cv2.setNumThreads(2)
    report=dict(file=path.name,bytes=path.stat().st_size,sha256=calc_hash(path),atoms=boxes(path))
    report['audio']=audio(path)
    print(report,flush=True)
    report['video'],detail=video(path,opt)
    print('VIDEO',report['video'],flush=True)
    if opt.detail:
        opt.detail.parent.mkdir(exist_ok=True,parents=True)
        opt.detail.write_text(json.dumps(detail,ensure_ascii=False,indent=1),encoding='utf-8')
    if opt.report:
        opt.report.parent.mkdir(exist_ok=True,parents=True)
        opt.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',path)
if __name__=='__main__':main()
