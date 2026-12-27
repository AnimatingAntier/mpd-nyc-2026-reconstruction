"""Offline audio assembly. No playback or system audio APIs.
Reprint the stems with --synth, or remix the existing stems with --apply.
Only the one-time source import uses the reference file, as AUDIO only.
"""
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
import argparse,json,os,subprocess,sys,wave
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/'audio';PARTS=AUDIO/'parts';SETTINGS=AUDIO/'levels.json'
R=48000;F=2000;N=96*F;M=1935*F
tracks=['01_Sub','02_Air','03_Switches','04_Metal','05_Plate','06_PreLap','07_Trailer']
titles=['低频与冲击','气流与底噪','开关与机械声','金属共振','空间反射','衔接倒放尾音','样片原有立体声混音']
def smooth(a,b,t):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3-2*x)
def config():
    if not SETTINGS.exists():
        d={'master_gain_db':0.,'opening_filter_hz':26.,'opening_drive':1.135,
            'intro_fade_in_ms':18.,'intro_fade_out_ms':360.,'tracks':{}}
        for i,t in enumerate(tracks):
            d['tracks'][t]={'name':titles[i],'file':'parts/'+t+'.wav','gain_db':0 if i<6 else -1.81,
                'mute':False,'balance':0.,'offset_samples':0,'automation_db':[]}
        SETTINGS.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    return json.loads(SETTINGS.read_text(encoding='utf-8-sig'))
def stem(name,s):
    PARTS.mkdir(exist_ok=True,parents=True)
    wavfile.write(PARTS/(name+'.wav'),R,s.astype(np.float32))
def synth():
    sys.path.insert(0,str(ROOT/'opening'))
    import sound
    for name,s in zip(tracks,(sound.bass,sound.air,sound.fx,sound.metal,sound.verb)):
        stem(name,s)
def import_body(src,exe):
    args=[str(exe),'-nostdin','-hide_banner','-v','error','-i',str(src),'-map','0:a:0','-vn','-sn','-dn','-ar',str(R),'-ac','2','-c:a','pcm_f32le','-f','f32le','pipe:1']
    a=np.frombuffer(subprocess.check_output(args),dtype='<f4').reshape(-1,2)
    if len(a)<M:raise ValueError('The soundtrack is shorter than the film')
    if len(a)>M and np.abs(a[M:]).max()>.00002:
        print('Trimmed audio to the last picture frame. Import length:',len(a))
    print('Input samples',len(a),'used',M,'trimmed',len(a)-M)
    stem(tracks[-1],a[:M])
    pre=np.zeros((N,2),np.float64);p=round(R*.255)
    pre[-p:]=a[p-1::-1].astype(np.float64)*smooth(0.,.19,np.arange(p)/R)[:,None]*.74
    stem(tracks[5],pre)
def samples(path):
    rate,a=wavfile.read(str(path))
    if rate!=R or a.ndim!=2 or a.shape[1]!=2:raise ValueError(f'Expected stereo 48000 Hz WAV: {path}')
    if np.issubdtype(a.dtype,np.signedinteger):return a.astype(np.float64)/(-1.*np.iinfo(a.dtype).min)
    if not np.issubdtype(a.dtype,np.floating):raise ValueError('Use signed PCM or floating point WAV')
    return np.array(a,dtype=np.float64)
def bus(d,length):
    a=np.zeros((length,2),dtype=np.float64)
    if d['mute']:return a
    x=samples(AUDIO/d['file'])
    i=int(d.get('offset_samples',0));i0=max(0,i);j0=max(0,-i)
    count=min(length-i0,len(x)-j0)
    if count>0:a[i0:i0+count]=x[j0:j0+count]
    a*=10.**(d['gain_db']/20.)
    x=d.get('balance',0.)
    a*=np.clip([1-x,1+x],0.,1.)
    env=d.get('automation_db',[])
    if len(env):
        fr,gain=np.array(sorted(env),dtype=np.float64).T
        a*=np.power(10.,np.interp(np.arange(length)/F,fr,gain)/20.)[:,None]
    return a
def derive():
    c=config();d=c['tracks']
    dry=sum(bus(d[t],N) for t in tracks[:5])
    hz=c['opening_filter_hz']
    if hz>0:dry=sosfilt(butter(2,hz,btype='highpass',fs=R,output='sos'),dry,axis=0)
    x=np.tanh(dry*c['opening_drive'])
    t=np.arange(N)/R
    if c['intro_fade_in_ms']>0:x*=smooth(0.,.001*c['intro_fade_in_ms'],t)[:,None]
    if c['intro_fade_out_ms']>0:x*=smooth(4.,4.-.001*c['intro_fade_out_ms'],t)[:,None]
    x+=bus(d[tracks[5]],N)
    pcm=np.vstack([x,bus(d[tracks[6]],M)])*10.**(c['master_gain_db']/20.)
    if pcm.shape!=(M+N,2) or not np.isfinite(pcm).all():raise ValueError('Invalid print')
    peak=float(abs(pcm).max())
    print('Total samples',M+N,'sample peak %.3f dBFS'%(20*np.log10(max(1e-8,peak))))
    if peak>=1:raise ValueError('Reduce the master gain before writing the mix')
    return pcm
def pcm24(path,x):
    # Pack little-endian integer samples without a container-width ambiguity.
    target=path.with_suffix('.printing.wav')
    y=np.rint((2**23-1.)*x).astype('<i4')
    data=y.view(np.uint8).reshape((-1,4))[:,:3].tobytes()
    with wave.open(str(target),'wb') as w:
        w.setnchannels(2);w.setsampwidth(3);w.setframerate(R);w.writeframes(data)
    target.replace(path)
def run():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--synth',action='store_true',help='refresh the five synthesizer tracks')
    q.add_argument('--import-body',type=Path,help='re-import the audio mix and transition from the supplied trailer')
    q.add_argument('--ffmpeg',default=os.getenv('NYC_FFMPEG','ffmpeg'))
    q.add_argument('--apply',action='store_true',help='overwrite 01_Opening.wav and 02_Mix.wav')
    q.add_argument('--compare',action='store_true')
    q.add_argument('--silent-body',action='store_true',help='Create silent tracks when no soundtrack is supplied')
    a=q.parse_args()
    if a.import_body and a.silent_body:q.error('Choose one audio source')
    if a.silent_body:
        if any((PARTS/(name+'.wav')).exists() for name in tracks[5:]):q.error('Body tracks already exist. Use --apply to remix them.')
        stem(tracks[5],np.zeros((N,2)));stem(tracks[6],np.zeros((M,2)))
    PARTS.mkdir(parents=True,exist_ok=True)
    if a.synth:synth()
    if a.import_body:import_body(a.import_body,a.ffmpeg)
    x=derive()
    if a.compare:
        ref=samples(AUDIO/'02_Mix.wav')
        print('L/R delta vs. previous print, peak',float(np.max(np.abs(ref-x))))
        print('Join at frame 96',x[N]-x[N-1])
    if a.apply:
        pcm24(AUDIO/'01_Opening.wav',x[:N]);pcm24(AUDIO/'02_Mix.wav',x)
if __name__=='__main__':run()
