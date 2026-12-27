"""Sound for the opening. Original synthesizer, impacts, plate reflections, edit and print.
48 kHz, 2000 samples per film frame. Requires only numpy + scipy and local FFmpeg.
"""
import math,sys,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
P=Path(__file__).resolve().parent
R=48000;N=R*4;F=2000
rng=np.random.default_rng(631704)
def tim(d):return np.arange(int(R*d))/R
def sat(x):return np.clip(x,0.,1.)
def s(a,b,t):
    x=sat((t-a)/(b-a));return x*x*(3.-2.*x)
def damp(t,decay,attack=.0012):return (1.-np.exp(-t/attack))*np.exp(-t/decay)
def g(t,a,width):return np.exp(-.5*((t-a)/width)**2)
def filt(u,f,typ='bandpass',order=3):
    return sosfilt(butter(order,f,btype=typ,fs=R,output='sos'),u,axis=0)
def band(n,a,b):
    m=filt(rng.normal(size=n),(a,b))
    return m/np.std(m)
def wave(hz,t,phi=0):return np.sin(2*math.pi*(np.cumsum(hz+0*t)/R+phi))
def st(n):return np.zeros((n,2),float)
def place(a,fr,x,amp=1.,pan=0,offset=0):
    i=round((fr-1)*F+offset*R);j=min(len(a),i+len(x));u=max(0,-i)
    if j<=0 or i>=j:return
    q=x[u:j-i]
    if x.ndim==1:q=np.column_stack((q*np.sqrt(1-pan),q*np.sqrt(1+pan)))
    a[i+u:j]+=amp*q
def modal(fr,freq,amp,life,pan,kind,off=0):
    t=tim(min(life*6,2.45));u=0*t
    if kind=='steel':modes=[(1,.49,1), (1.283,.53,.51),(2.72,.22,.9),(3.742,.16,.38),(4.5,.15,.31),(6.14,.1,.16),(8.928,.08,.22),(12.47,.05,.18)]
    elif kind=='rim':modes=[(1,.56,.8),(2.024,.15,1.48),(2.795,.43,1),(4.083,.17,.35),(5.903,.18,.24),(7.1,.08,.12),(13.1,.05,.10)]
    else:modes=[(1,.54,1),(1.447,.24,.61),(2.98,.33,.53),(5.4,.19,.53),(8.217,.11,.9),(17.36,.085,.17)]
    for h,w,a in modes:
        if h*freq<15500:
            hz=freq*h*(1.+rng.uniform(.00,.016)*np.exp(-58*t))
            u+=w*damp(t,life*a,.00021)*wave(hz,t,rng.uniform())
    u+=.24*band(len(t),870,9700)*damp(t,.011,.00037)+.11*band(len(t),160,1080)*damp(t,.04,.0006)
    place(metal,fr,u,amp,pan,off)
def spool(fr,dur,go,pitch):
    t=tim(dur);phase=t/dur if go else 1.-t/dur
    env=s(0,.15,phase)*s(1.,.82,phase)
    rpm=(.037+.963*phase**1.65)*pitch
    cycle=np.cumsum(rpm)/R
    pulsed=(.32+.68*np.maximum(0,np.cos(2*np.pi*cycle))**10)
    wnd=band(len(t),380,1727)*.3+band(len(t),110,400)*.6+.091*band(len(t),3250,9110)
    drive=(.5*wave(128.+3.2*rpm,t)+.14*wave(252.+6.46*rpm,t)+.061*wave(1220.+3.9*rpm,t))*env**1.4
    motor=np.tanh((wnd*pulsed+drive)*.98)*env
    place(fx,fr,motor,.114,.43-.84*phase)
    for p in range(1,int(cycle.max())):
        k=np.argmin(abs(cycle-p))
        modal(fr,150+420*phase[k]**1.8,.057*env[k],.018,-.46+.92*phase[k],'rack',t[k])
def gust(fr,dur,glide,power,pan):
    t=tim(dur);u=t/dur
    tw=s(0,.76,u)*s(1,.74,u)
    ps=u if glide else (1.-u)
    e=tw if glide else tw[::-1]
    v=band(len(t),75,235)*.46+band(len(t),280,820)*.27
    v+=band(len(t),870,3440)*.17*ps**2+band(len(t),2380,8260)*.065*ps**2
    v+=.276*wave(127.+254*ps**2+2.*np.sin(t*48.),t)
    place(fx,fr,v*e,power,pan*(u*2-1))
def relay(fr,freq,amp,lr):
    t=tim(.088)
    s1=(wave(freq,t)+.35*wave(freq*1.53,t)+.135*wave(freq*2.,t))*damp(t,.012,.00038)
    s1+=.48*band(len(t),3000,9300)*damp(t,.0076,.00024)
    place(metal,fr,s1,amp,lr)
def hit(fr,amp,hz):
    t=tim(2.23)
    knock=wave(hz+109*np.exp(-t/.024)+227*np.exp(-t/.0028),t)*damp(t,.182,.0019)
    deep=wave(hz*.5+29*np.exp(-t/.071),t)*damp(t,.439,.017)
    slap=band(len(t),68,170)*damp(t,.096,.0016)
    rust=band(len(t),238,680)*damp(t,.059,.0011)
    place(bass,fr,np.tanh(1.71*(knock+.616*deep+.241*slap+.171*rust)),amp)
    modal(fr,hz*1.6,.57*amp,.092,-.23,'rack',.0032)
    modal(fr,hz*3,.42*amp,.147,.28,'rim',.0086)
def printwave(path,x):
    x=np.round(x*(2**23-1)).clip(-2**23,2**23-1)
    wavfile.write(path,R,x.astype(np.int32)<<8)
def db(x):return 20*np.log10(np.maximum(abs(x),1.e-12))
def report(key,x):
    print('%s  peak %+.2f dBFS  rms %+.2f dBFS'%(key,db(np.abs(x).max()),db(np.sqrt(np.mean(x**2)))))
fx=st(N);air=st(N);metal=st(N);bass=st(N);t=tim(4.)
# Crowd-free station air and the upper partials of a D1 tone.
for lr in (-1,1):
    gusty=.003*band(N,214,804)+.00177*band(N,860,4670)+.00061*band(N,5160,15890)
    gusty+=.009*band(N,72,156)
    place(air,1,gusty*s(0,.23,t)*s(4.,3.71,t)*(1+.62*np.sin(3.75*t+lr*.63)),1,lr*.84)
    for j,(hz,lev) in enumerate([(146.825,.022),(220.15,.016),(293.665,.014),(440.13,.0087),(587.43,.0057),(880.82,.0029),(1174.7,.0036),(1321.2,.00155)]):
        phase=.41*j+lr*.158
        f=hz*(1.+lr*.0017+.0024*np.sin(4.35*t+phase)+.001*np.cos(17.3*t+phase))
        w0=(s(.12+.07*j,.95+.081*j,t)*s(3.65,2.88+.031*j,t))*(.91+.19*np.sin(t*5.3+phase*8.3))
        place(air,1,wave(f,t,phase)*w0,lev,lr*.84)
low=36.71+.32*np.sin(t*3.66)+.059*np.sin(t*16.7)
drone=wave(low,t)*.109+wave(low*2,t,.23)*.071+wave(low*3,t,.53)*.032+wave(low*4.015,t,.32)*.016
drone=drone+band(N,54,114)*.012
env=s(.02,.52,t)*s(3.75,3.23,t)*(.34+.55*s(.61,1.,t)+.15*np.cos(4.91*t))
place(bass,1,drone*env)
spool(1,.714,True,37)
gust(1,.801,True,.102,.71)
gust(13.,.66,False,.061,-.57)
for f,h,p in [(4.1,520,-.53),(6.,938,.15),(7.54,680,-.34),(9.,1102,.51),(10.1,694,.38),(12.7,311,.15),(14.4,1340,-.21)]:
    modal(f,h,.066+.069*rng.random(),.018+.023*rng.random(),p,'steel')
hit(16,.365,73.41)
modal(16,437,.258,.224,.21,'steel')
modal(16.45,294,.214,.121,-.38,'rim')
modal(17.07,862,.097,.067,.6,'steel')
modal(19.94,221,.108,.194,-.42,'rim')
hit(24.88,.135,109.97)
for j,fr in enumerate((22.75,24.8,26.9)):relay(fr,[1169.3,882.3,1467.9][j],[.092,.153,.108][j],.41*j-.45)
for j,fr in enumerate([18.3,22.4,25.85,26.57,32.9,50.8,52.83,67.5,71.69]):
    modal(fr,[314,451,910,886,381,334,690,222,227][j],[.077,.048,.043,.051,.027,.026,.014,.019,.014][j],.039,(-1)**j*.6,'steel')
gust(60.5,1.015,True,.113,-.69)
spool(74.,.65,False,49)
hit(79.,.237,82.74)
for j,fr in enumerate((75.5,77.5,78.66,80.2,81.36,83.15,85.7,89.21,91.1)):
    modal(fr,[804,704,584,440,359,334,238,571,526][j],[.086,.131,.143,.174,.135,.124,.111,.054,.043][j],.046+.08*rng.random(),.66-j*.16,'steel')
gust(79.24,.58,False,.089,.84)
relay(86.4,1190,.092,-.52)
relay(91.16,909,.083,-.31)

# Little bursts of contact noise, pitched to the pair of upper modes.
for n,frame in enumerate([7.4,10.5,13.9,19.,25.2,76.2,80.1,82.33]):
    tt=tim(.092);a0=rng.uniform(.0013,.0033)
    pattern=(np.cos(2*np.pi*(tt/(a0*6.)+27*tt**1.75))>.19)
    z=(.34*band(len(tt),1680,7230)+.44*wave(881.6+(n%3)*297.+44*np.cos(77.*tt),tt)+.35*wave(2500.-24.*n,tt))
    z=filt(z*damp(tt,.031,.00114)*pattern,9650,'lowpass',2)
    place(metal,frame,z,.051 if n<5 else .061,(-1)**n*.57)
# An upper line holds through the read, then catches the release.
for side in (-1,1):
    breath=wave(292.9+.34*side+1.3*np.sin(t*5.091),t,.31*side)
    breath+=.23*wave(878.4+.73*side+4.6*np.cos(t*5.67),t,.13*side)
    breath+=.22*wave(1168.32+1.4*side+2.4*np.sin(t*8.1),t,.33*side)
    breath+=.27*band(len(t),780,876)
    place(air,1,breath*s(1.32,2.59,t)*s(3.33,2.83,t),.015,side*.87)
# Dual mono early reflections and a decorrelated steel-plate tail.
verb=st(N)
for j in (0,1):
    u=tim(1.85)
    ir=(band(len(u),211,7600)*.76*damp(u,.107,.016)+band(len(u),125,1650)*1.17*damp(u,.319,.031)+band(len(u),385,916)*.69*damp(u,.415,.02))
    ir=ir/np.sqrt((ir**2).sum())*.231
    ir[:round(R*.022)]=0
    for ms,aa in [(28,.097),(57,.09),(74,.053),(118,.061),(157,.024),(211,.022)]:
        ir[round((ms+rng.uniform(-4,4))*R/1000)]+=aa
    inp=metal[:,j]+fx[:,1-j]*.48+air[:,j]*.46+bass[:,1-j]*.17
    verb[:,j]=fftconvolve(inp,ir)[:N]
mix=bass+air+fx+metal+verb
mix=filt(mix,26,'highpass',2)
mix=np.tanh(mix*1.135)
mix*=s(0,.018,t)[:,None]*s(4.,3.64,t)[:,None]
if __name__=='__main__':
    ff,src,folder=sys.argv[1:4]
    out=Path(folder);out.mkdir(parents=True,exist_ok=True)
    raw=sp.check_output([ff,'-nostdin','-v','error','-i',src,'-vn','-ar','48000','-ac','2','-c:a','pcm_f32le','-f','f32le','-'])
    body=np.frombuffer(raw,dtype='<f4').reshape((-1,2)).astype(np.float64)
    n=1935*F
    assert len(body)>=n and abs(body[n:]).max()<.00002
    # Reverse the first whisper of the location bed under the end of the original sting.
    i=int(R*.255)
    mix[-i:]+=body[i-1::-1]*s(0.,.19,t[:i])[:,None]*.74
    take=body[:n]*10**(-1.81/20.)
    report('Source',body)
    report('Sting',mix)
    total=np.concatenate((mix,take))
    report('Print',total)
    print('RMS by eighth of a second:',db(np.sqrt((total[:6*R].reshape(-1,6000,2)**2).mean((1,2)))).round(1))
    print('Join L/R:',total[N]-total[N-1])
    printwave(out/'Open_48k.wav',mix)
    printwave(out/'Print_48k.wav',total)
