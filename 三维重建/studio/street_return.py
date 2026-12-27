"""33  /  Far end of the coil. Individual crooks rise out of the underpass
behind the name blades. Independent polished rims skim the spot at each tip."""
from street_forge import *
import street_silver as silver
# Lead blade tangency, its two measured sight lines and the line across the street.
BANK=[(1110,1821,665,43,161,2069,603,42),
      (1113,1744,624,45,151,1998,584,45),
      (1115,1695,597,46.49,155,1886,592,51.6),
      (1117,1658,577,48,152,1838,571,51.1),
      (1119,1623,559,51,146,1788,546,43.9),
      (1121,1603,553,54,148,1747,529,34.5),
      (1123,1577,539,59,145,1701,518,23.),
      (1125,1561,528,63.9,135,1691,510,16.8),
      (1127,1549,522,70.2,125,1623,516,11.4)]
def backlit(o,l):
    return silver.response(silver.assign(o,'弯道  /  冷边'),l)
def corner(lens,p):
    section('32    ·    远街交口')
    q=group('反光交界  /  路口',p=p)
    for j in range(7):
        m=group('反光牌角 / %d'%j,p=q,sz=.087)
        w=1.14
        sign('街名牌',(w*.5,.0,.131),w,.249,'GREENE ST',m,0.,tag=False)
        a=rod('薄边',(0.,-.041,0.),(w,-.041,0.),.0087,'弯道  /  标尺',10,m)
        b=rod('短镍边',(.0,-.026,.0),(.0,-.026,.347),.0057,'弯道  /  标尺',10,m)
        c=rod('端盖',(w,-.028,.026),(w,-.028,.364),.0056,'弯道  /  标尺',10,m)
        if j==4:
            d=plate('反光箭尖',[(.052,.009),(.241,.082),(.178,.217),(.037,.169)],.002,'弯道  /  箭头',m,pos=(0,-.077,.0),b=.0006)
            silver.response(d,[(1110,.0),(1112,.031),(1114,.416),(1118,2.24),(1120,4.119),(1123,.417),(1127,.921)])
        for k,other in enumerate(m.children):
            if other.name.startswith('街名牌'):
                silver.accent(other,'Back','弯道  /  冷边',[(1110,.011),(1113,.017),(1119,.026),(1127,.034)])
                silver.accent(other,'Enamel plate','弯道  /  冷边',[(1110,.007),(1113,.019),(1119,.023),(1127,.034)])
                silver.accent(other,'Street name','弯道  /  冷边',[(1110,.0),(1113,.044),(1119,.084),(1127,.066)])
        taps=[]
        for f in range(1109,1129):
            x,y,r,l,tx,ty,t=[val(BANK,f,k)for k in range(1,8)]
            if j<4:
                x-=41.*j;y+=1.73*j;r=180.+r+3.23*j
                yaw=11.+5.*j+1.13*max(0.,f-1119.)
                l*=1.-.183*j
                lobe=val([(1110,.0),(1111,.072),(1113,2.53),(1119,1.517),(1125,.61),(1127,1.61)],f+.91*j)
                gain=lobe*math.exp(-.307*j)*(.031+.969*(1.-smooth(1118.-j*2.,1123.,f)) if j else 1.)
            elif j==4:
                x+=24.+.41*(f-1119.);y-=6.;r=r+180.+2.21
                l=107.;yaw=-17.-1.11*(f-1119.)
                gain=val([(1110,.0),(1113,.347),(1115,.146),(1119,.037),(1123,.047),(1127,.071)],f)
            else:
                x=tx+(j-5)*137.;y=ty+(j-5)*21.;r=-t-28.*(j-5)
                l=val([(1110,136.),(1118,98.),(1120,78.),(1127,142.)],f)
                yaw=29.+27.*(j-5)
                gain=val([(1111,.0),(1116,7.21),(1119,4.41),(1124,2.27),(1127,1.341)],f)
                if j==6:gain*=.261
            taps.append((f,2.377*gain*(.11+.89*smooth(1110.3,1113.,f))*(.29+.71*(1.-smooth(1116.-j,1122.,f)) if 0<j<4 else .93)))
            z=2.391-.167*j if j!=4 else 1.73
            if j<4:x+=21.;y+=12.
            loc(m,(f,lens.ray(f,x,y,z)))
            rotate(m,(f,(-17.7,r,yaw)))
            scale(m,(f,(l/lens.px(f,z)/w/max(.491,cos(rad(yaw))),1.,.701)))
        silver.response(a,taps)
        silver.response(b,[(f,h*.19)for f,h in taps])
        silver.response(c,[(f,.14*h+.63*smooth(1112.,1118.,f) if j==4 else h*.061)for f,h in taps])
def place_back(lens,p):
    corner(lens,p)
    section('33    ·    回卷颈与远端过街杆')
    orbit=group('背街  /  回旋',p=p)
    for i in range(46):
        g=group('回转截面  /  %02d'%i,p=orbit,sz=.072)
        p0=group('折肩',p=g)
        s=group('背阴  /  立杆',p=p0)
        body=lathe('斜边',(0.,0.,0.),[(.213,.0),(.194,.134),(.126,3.771),(.106,4.751),(.083,5.207),(.061,5.711)],'斜杆  /  下层铸钢',10,s)
        collar=cyl('肩口',(0.,0.,4.871),.131,.037,'亮镍  /  抱箍',12,s,b=.006)
        r=curve('拱肩',[(0.,.0,5.091),(0.,0.,5.531),(.051,.0,5.719),(.147,0.,5.834),(.518,0.,5.941),(.853,0.,5.944)],.027,'亮镍  /  抱箍',p0,soft=True,res=3)
        t=curve('棱线',[(.087,.021,5.776),(.143,.021,5.833),(.219,.021,5.872)],.014,'弯道  /  白边',p0,soft=True)
        q=group('对向街面',(.0,-.119,4.137),p=s)
        sign('反向街标',(.491,.0,.0),1.273,.226,'GREENE ST',q,0.,tag=False)
        if i%4==0:
            sign('单行牌',(.431,.066,-.224),1.021,.216,'ONE WAY',q,23.,mode='oneway',tag=False)
        for obj in (body,collar,r,t):obj['fan_index']=i
        levels=[];glint=[]
        for f in range(1109,1129,2):
            u=(f-1110.)/17.;v=i/45.
            t0=i*.413-u*1.936
            x=697.+921.*v**1.387+159.*(1-u)
            y=404.+251.*sin(v*3.16)+194.*(1-u)+11.*sin(t0)-79.*math.exp(-(v/.277)**2)
            y+=19.*math.sin(7.91*v)+32.*smooth(.028,.543,v)+27.*smooth(.841,1.,v)
            k=val([(0,34.),(.214,45.),(.54,29.),(.691,18.),(1.,-3.)],v)+21.*(1-u)
            d=11.191-7.42*v+1.21*(1.-u)
            a=lens.ray(f,x,y,d)
            b=lens.ray(f,x+cos(rad(k))*(426.+447.*v),y+sin(rad(k))*(426.+447.*v),d-.83)
            side=(b-a).length/5.8
            mount(p0,b,b+(a-b)*.172,unit(k+90.),f,(side*.894,side*.913,side))
            rotate(q,(f,(11.,23.+15.*cos(i*.41),181.+19.*u-7.*v)))
            fl=val([(1110,.006),(1115,.009),(1119,.019),(1123,.042),(1127,.093)],f)
            h=.5+.5*math.cos(t0*.81)
            levels.append((f,fl*(.891+.617*h)))
            glint.append((f,(.019+2.831*h**4*smooth(1113.,1118.,f))*(.051+.949*math.exp(-((v-.673)/.161)**2))))
        silver.response(body,[(f,.731*a)for f,a in levels])
        silver.response(collar,levels);silver.response(r,levels);silver.response(t,glint)
        for label in ('Street name','Lip'):silver.accent(q.children[0],label,'弯道  /  冷边',[(f,1.223*m)for f,m in levels])
    return orbit
