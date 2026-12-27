"""Tapered upper-case credit, travelling horizontal read-out, and tracking instruments."""
from cycle_hud import *
from tower_motion import val
@lru_cache(100)
def outline(ch,bold,weight):
    if ch not in ('BHAKTI' if not bold else 'PATEL'):
        q=labelmask(ch,144,300,'FiraSans-Bold'if bold else 'FiraSans-Regular',0.)
        return q
    if ch in 'AEL':
        return cap(ch,bold,weight+(.34 if bold else .07))
    w={'B':16.5,'H':16.,'I':4.,'P':20.,'K':17.5,'T':20.}[ch]
    u=12
    q=np.zeros((480,round(w*u)),np.float32)
    stem=(6.97 if bold else 3.62)+weight
    def fill(pts,h=1.):cv2.fillPoly(q,[np.int32(np.rint(np.array(pts)*u))],h)
    def line(x,y,X,Y,v=1.):fill([(x,y),(x,Y),(X,Y),(X,y)],v)
    if ch=='T':
        h=6. if bold else 3.2
        line(0,0,w,h);line((w-stem)/2,0,(w+stem)/2,40)
    elif ch in 'IH':
        if ch=='I':line(0,0,w,40)
        else:line(0,0,stem,40);line(w-stem,0,w,40);line(0,17.88,w,21.17)
    elif ch=='K':
        line(0,0,stem,40)
        fill([(stem-.8,20),(w-4.15,0),(w,0),(8.81,16.05),(w,40),(w-4.,40),(6.45,20.12),(stem-.5,25.5)])
    else:
        def eye(y,Y,b,bottom,r):
            def section(x0,y0,X,H,R):
                return [(x0,y0)]+[(X-R+R*cos(a),y0+R+R*sin(a))for a in np.linspace(-pi/2,0.,14)]+[(X-R+R*cos(a),H-R+R*sin(a))for a in np.linspace(0.,pi/2,14)]+[(x0,H)]
            fill(section(0,y,w,Y,r));fill(section(stem,y+b,w-stem,Y-bottom,max(r-stem*.6,2.1)),.0)
        if ch=='B':eye(0,20.7,3.,2.8,7.36);eye(17.7,40,3.,3.,7.37)
        else:eye(0,24.,5.7,5.71,8.1);line(0,0,stem,40)
    return q
def typebar(img,d,f):
    x,y=pos(d);s=img.shape[1]/1920.;amp=d['amount'];h=d.get('height',40.4)
    w=d.get('width',285.);reach=max(.06,d.get('reach',1.));t=d.get('glitch',0.)
    pix=3.
    strong=(d.get('name_b','')).upper();thin=d.get('name_a','').upper()
    u=size(285*pix);v=size(40*pix)
    body=np.zeros((v,u),np.float32)
    for index,(text,start,jumps,spans) in enumerate([(thin,0.,[0,27,53,81,105,131],[16.5,16.1,18.15,17.57,16.29,4.1]),(strong,161.,[0,26,52,80,106],[20,22.5,20.3,17.8,17.2])]):
        if len(text)!=len(jumps):
            tw=124 if index else 135;step=tw/max(1,len(text)-.27)
            jumps=[step*j for j in range(len(text))];spans=[step*.724]*len(text)
        for j,ch in enumerate(text):
            if ch==' ':continue
            q=outline(ch,bool(index),d.get('weight',0.))
            a=round(pix*((start if not index else start+26*(d.get('gap_gain',1.)-1.))+jumps[j]*d.get('tracking',1.)))
            p=mask_resize(q,spans[j]*pix,v);i=max(0,a);b=min(u,a+p.shape[1])
            if b>i:body[:,i:b]=p[:,i-a:b-a]
    k=size(w*reach*pix);out=mask_resize(body,k,v)
    if t>.001:
        rng=np.random.default_rng(int(d.get('seed',918))+f*113)
        # An expanding slit samples a thin strip of the moving type. Preserve the end letters.
        xx=np.linspace(0,1,k,dtype='f')[None,:];yy=np.linspace(0,1,v,dtype='f')[:,None]
        j=np.float32(rng.normal(0,1,(v,1)))
        q=min(1.,t*1.19)
        # The leading and trailing glyphs run at normal speed. A narrow slit
        # between them opens into the whole credit over the next ten frames.
        a=val([(1187,.145),(1191,.145),(1193,.124),(1194,.108),(1195,.077),(1196,.057),(1197,.0)],f)
        b=val([(1187,.226),(1191,.226),(1192,.214),(1194,.188),(1195,.158),(1196,.097),(1197,.0)],f)
        left=a*reach;right=1.-b*reach
        ratio=(xx-a)/max(.2,1.-a-b)
        core=val([(1187,.474),(1191,.434),(1192,.382),(1193,.342),(1194,.315),(1195,.39),(1196,.477),(1197,.5)],f)
        width=val([(1187,.01),(1191,.037),(1192,.054),(1193,.097),(1194,.217),(1195,.457),(1196,.755),(1197,1.)],f)
        center=core+(ratio-.5)*width+(yy-.5)*t*.011+j*.0041*t
        central=(xx>=a)&(xx<1.-b)
        tip=np.where(xx<a,xx*reach,np.where(xx>1.-b,1.+(xx-1.)*reach,center))
        tip+=j*(.00294*t*t)
        sample=np.float32(np.broadcast_to(tip*u,(v,k)))
        rows=np.broadcast_to(yy*(v-1),(v,k)).astype('f')
        g=cv2.remap(body,sample,rows,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        sparks=rng.standard_normal(g.shape,dtype='f')
        dots=np.clip(1.+.363*sparks,0.,1.)
        printbar=g*dots
        if f<=1194:
            # Grain trails along the scan direction and converges on the I.
            locus=val([(1187,.054),(1188,.091),(1189,.213),(1190,.864),(1191,.984),(1192,.828),(1193,.675),(1194,.761)],f)
            smear=np.exp(-((ratio-locus)/.372)**2)
            h0=val([(1187,.271),(1188,.293),(1189,.18),(1190,.39),(1191,.86),(1192,.99),(1193,.253),(1194,.066)],f)
            grain=cv2.GaussianBlur(sparks,(5,5),1.028)
            bar=(.028+h0*smear)*(.85+1.953*grain)*(.369+.779*yy)
            if f in (1190,1191,1192):
                tear=np.exp(-((ratio-.193-.055*yy**2)/.019)**2)
                bar=np.maximum(bar,tear*(.947+1.39*grain))
            if f in (1192,1193,1194):
                bar=np.maximum(bar,g*(f-1191)*.298*(.98+1.26*grain))
            printbar=np.where(central,bar,printbar)
            printbar[:size(2.18*pix)]=np.maximum(printbar[:size(2.18*pix)],dots[:size(2.18*pix)]*.869)
            if f==1187:printbar*=np.where((xx<.021)|((xx>.054)&(xx<.143))|((xx>.834)&(xx<.967)),.084,1.)
            if f==1188:printbar*=np.where(((xx>.111)&(xx<.148))|((xx>.826)&(xx<.954)),.234,1.)
        if 1195<=f<=1199:
            stutter=val([(1195,.863),(1196,.921),(1197,.858),(1198,.526),(1199,.294)],f)
            v1=np.roll(printbar,round(15*pix*stutter),1)
            v2=np.roll(printbar,-round(11*pix*stutter),1)
            printbar=np.maximum(printbar,stutter*np.maximum(.648*v1,.532*v2))
            printbar=.746*printbar+.254*cv2.blur(printbar,(size(17.*stutter*pix),1))
        factor=1. if f<=1196 else min(1.,2.961*t)
        out=np.float32(np.clip(out*(1.-factor)+factor*printbar,0.,1.))
    m=mask_resize(out,w*s*reach,h*s)
    composite(img,m,x,y,PAPER,amp,.584+t*.182,.324,.141,6.14,center=True)
def marker(img,d,k):
    a=d['amount'];x,y=pos(d);slot=int(d['slot']);w=d['width']
    if slot==0:disc(img,x,y,w*.49,GREEN,a);return
    s=img.shape[1]/1920.;r=.5*w
    sq=[(-r,-r),(r,-r),(r,r),(-r,r)]
    angle=d.get('spin',0.)
    c=tuple(RED[j]*d['fill_state']+PAPER[j]*(1.-d['fill_state'])for j in range(3))
    if k in (1206,1207,1209,1212,1224,1226,1233,1242):flat(img,x-6,y,sq,c,a*.39,angle-.7,1.01)
    flat(img,x,y,sq,c,a,angle,.943)
    if d['trace']>.0:
        for b in [-1,1]:
            u,v=rot(r*.338,r*.338*b,angle)
            inkline(img,(x-u,y-v),(x+u,y+v),DARK,2.7,d['trace']*.971)
def tag(img,d,f):
    x,y=pos(d);slot=int(d['slot']);s=img.shape[1]/1920.;a=d['amount']
    x+=d.get('shift_x',.0);y+=d.get('shift_y',.0)
    z=d['width'];r=z*.5
    if x<-z or y<-z or y>867+z or x>1920+z:return
    soft=d.get('blur',.65)
    p=4.;v=size(z*p)
    b=np.zeros((v,v),np.float32);t=size((1.6 if slot<=3 else 1.31)*p)
    cv2.rectangle(b,(0,0),(v-1,v-1),.94,2*t)
    trace=d.get('trace',.94)
    if trace>.05:
        p0=round(.281*v);p1=round(.719*v)
        if slot in (1,2):cv2.rectangle(b,(p0,p0),(p1,p1),.69,t)
        for direction in [-1,1]:
            i=round(.092*v)
            cv2.line(b,(v//2-i,v//2-direction*i),(v//2+i,v//2+direction*i),float(trace),t+1)
    offset=val([(1207,.0),(1213,.793),(1222,.768),(1235,.881),(1246,.96)],f)
    if slot>=4:
        start=1207+(slot-4)*8
        offset=val([(start,0.),(start+2,.796),(start+9,.884),(start+19,.901),(start+29,.976)],f)
        a*=offset
        speed=val([(1209,1.452),(1217,1.921),(1222,1.623),(1227,.97),(1232,.19),(1239,.035)],f)
        soft+=.87*speed
    noise=f in (1195,1198,1203,1207,1219,1221,1226,1231,1234,1245,1246)
    if noise:
        composite(img,mask_resize(b,z*s,z*s),x-5,y+3,SILVER,a*.26,soft*1.3,center=True)
    composite(img,mask_resize(b,z*s,z*s),x,y,SILVER,a*(.55 if slot in (1,2,3) or slot>=4 and f<=1236 else .653),soft,.113,center=True)
    w=108. if slot in (2,3) else 84. if slot==1 else 83.
    h=14.9 if slot in (2,3) else 11.9
    label=d.get('label','')
    if label:
        mask=labelmask(label,size(w*s),size(h*s),'FiraSans-Bold',.116)
        if slot>=4:
            dx=val([(1210,4.),(1217,9.3),(1225,8.79),(1235,.967),(1247,.152)],f)
            dy=val([(1210,-13.),(1218,-8.967),(1225,-3.23),(1235,-.31)],f)
            motion=np.array([np.float32([[1.,0.,r*dx*s],[0.,1.,r*dy*s]]) for r in np.linspace(-.5,.5,13)])
            mask=.176*mask+.0931*sum(cv2.warpAffine(mask,mx,(mask.shape[1],mask.shape[0])) for mx in motion)
        if noise:
            r0=np.random.default_rng(f*43+slot);mask=np.array([np.roll(row,int(r0.normal(0,1.81*s)))for row in mask])
        composite(img,mask,x-z*.49,y+r+6.,PAPER,a,soft+.38,.179,.064,2.4)
    if slot==4:
        # The locator blinks on the edge of the box before its inner target wakes.
        if (1209<=f<=1223) or (1228<=f<=1233) or f in (1238,1239) or (1241<=f<=1253):
            disc(img,x-r,y-r,2.28,GREEN,a*.822)
    elif f%16<9 or slot==3:disc(img,x-r,y-r,2.94 if slot!=2 else 4.71,GREEN,a)
    if slot==4 and (1216<=f<1232 or 1235<=f<=1237 or 1241<=f<=1243 or f>=1246):
        n=size(z*.46*s);b=np.zeros((n,n),'f')
        # Draw a thinner tilted brass frame with a decaying phosphor response.
        vis=val([(1216,.714),(1217,.707),(1218,.587),(1227,.526),(1230,.407),(1233,.18),
                 (1235,.488),(1237,.29),(1241,.249),(1243,.307),(1246,.517),(1248,.694),(1253,.597)],f)
        cv2.rectangle(b,(0,0),(n-1,n-1),1.,size(2.55*s))
        tilt=val([(1216,-.31),(1228,-1.29),(1232,-1.41),(1240,-2.21),(1253,-3.45)],f)
        b=cv2.copyMakeBorder(b,4,4,4,4,cv2.BORDER_CONSTANT)
        b=cv2.warpAffine(b,cv2.getRotationMatrix2D(((n+7.)*.5,)*2,tilt,1.),b.shape,flags=cv2.INTER_CUBIC)
        composite(img,b,x,y,GREEN,a*vis,soft+.28,.331,center=True)
    if d['fill_state']>.05:
        r0=r*.456
        flat(img,x,y,[(-r0,-r0),(r0,-r0),(r0,r0),(-r0,r0)],GREEN,a*d['fill_state'],soft=.971,gleam=.23)
def draw(img,info):
    f=info['frame'];s=img.shape[1]/1920.;tags={int(d['slot']):d for d in info['fx'] if d['fx_type']=='tower_tag'}
    for d in info['fx']:
        kind=d['fx_type']
        if not kind.startswith('tower_') or d['amount']<.0001:continue
        if kind=='tower_tick':
            x,y=pos(d);u=d['width']*.5
            inkline(img,(x-u,y),(x+u,y),PAPER,d.get('height',1.7),d['amount'])
            if f in (1209,1210,1211) and d['slot']==4:inkline(img,(x-12,y-15),(x+32,y+31),PAPER,1.21,.827)
        elif kind=='tower_mark':marker(img,d,f)
        elif kind=='tower_credit':typebar(img,d,f)
        elif kind=='tower_link' and 1 in tags and int(d['slot']) in tags:
            a,b=pos(tags[1]);c,h=pos(tags[int(d['slot'])])
            q=d.get('travel',1.)
            inkline(img,(a,b),(a+(c-a)*q,b+(h-b)*q),PAPER,d['line_weight'],d['amount'])
        elif kind=='tower_tag':tag(img,d,f)
