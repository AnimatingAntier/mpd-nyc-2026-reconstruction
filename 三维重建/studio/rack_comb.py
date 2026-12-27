"""Telescoping finger stock, two separate feeds, and the bearings on
the north seal. This uses the same pitch as rack_fold. The needle on
each sliding leaf remains full size as the carriers converge. The pin
where it meets the bar retracts later than its reflection.
"""
from math import atan
from rig import *
from rack_drive import keypose,spline
from rack_fold import PITCH
from scribe import pen

# Pin, retaining nut and tangent to the traveller. Aperture units.
NORTH=[
 (1583,1041.,158.,-.065),(1588,970.,219.,.045),(1591,945.,267.,.093),
 (1593,937.,282.,.124),(1595,935.,290.,.136),(1597,934.,294.,.145),
 (1599,933.5,300.,.147),(1601,932.,308.,.151),(1603,931.,317.,.155),
 (1605,930.,326.,.159),(1608,929.5,343.,.154),(1612,928.,362.,.137),
 (1618,931.,343.,.076),(1623,931.,331.,.0)]
SOUTH=[
 (1594,914.,618.,.188),(1599,921.,581.,.166),(1601,922.9,586.,.152),
 (1602,923.4,593.,.146),(1604,924.,595.,.143),(1606,924.,598.,.143),
 (1608,924.4,596.,.146),(1610,924.3,590.,.149),(1612,924.5,587.,.136),
 (1615,925.,580.,.121),(1617,925.,576.,.108),(1621,927.,561.,.012),
 (1626,931.,541.,.0)]
def build(cases):
    section('54    ·    上行止动销和下行镍簧   /   Release')
    main=group('两组导向轴   /   Guides',sz=.071)
    for bank,n in (('N',10),('S',8)):
        arm=group('行程总控   /   '+bank,p=main)
        north=bank=='N'
        for i in range(n):
            stem=group('分勾  %s %02d'%(bank,i),p=arm,sz=.071)
            stem['rank']=i;stem['bank']=bank
            poses=[]
            # Shorter distance to the lens on each next return. The pitch
            # is optically corrected since the rail is inclined in depth.
            for f in range(1580 if north else 1594,1629):
                cm,d=cases[f]
                x,y,tangent=spline(NORTH if north else SOUTH,f)
                pitch=spline(PITCH,f)[0]
                u=i*pitch
                h=d-1.33-.036*i+(.29 if north else 0.)
                j=x+u*tangent
                k=y+u
                tuck=smooth(1603.+i*.374,1609.+i*.251,f) if north else smooth(1615+.17*i,1619+.143*i,f)
                open_=smooth(1588.5,1593.5,f) if north else smooth(1598.36,1602.,f)
                scale1=max(.001,open_*(1.-tuck))
                if north:
                    stretch=scale1
                else:stretch=scale1*mix(1.,.131,smooth(1605.,1616.6,f))
                if not north and i>=5:
                    stretch*=1.-.434*smooth(1605.,1614.,f)
                pos=cm@V(((j-960.)*h/2400.,(433.5-k)*h/2400.,-h))
                a=cm.to_quaternion()@Euler((rad(-6.4 if north else 1.11),rad(-3.11),atan(tangent)*.217)).to_quaternion()
                g=h/24.
                poses.append((f,pos,a,(g*scale1,g*stretch,g*scale1)))
            keypose(stem,poses)
            if north:rivet(stem,i)
            else:spring(stem,i)
def rivet(p,i):
    # The two machined offsets on every nut hit the light on consecutive
    # passes. The top retaining screw receives no light from the left.
    body=group('间隔套 · %02d'%i,p=p)
    rod('青钢套环',(0.,-.084,-.034),(0.,.086,-.034),.048,BLACK,12,body,.004)
    rod('卡帽',(-.004,-.043,-.043),(.0,.015,.015),.031,STEEL,6,body)
    for y in (-.032,.037):
        rod('双线肩口',(0.,y,-.031),(0.,y+.011,-.031),.053,ALLOY,14,body,.003)
    rod('尾钩',(0.,.049,-.036),(-.021,.179,-.098),.014,BLACK,9,body)
    j=i if i<5 else 4+(i-4)*.29
    val=(.493,.498,.786,.983,1.,.86,.647,.379,.213,.141)[i]
    def keys(v):
        seq=[(1589,.0),(1591,.163),(1593,.348),(1595,.559),(1597,.91),
             (1599,1.05),(1601,.91),(1602.3,.764),(1604.4,.348),(1606.6,.0)]
        return [(f+j*.237,u*v*val) for f,u in seq]
    def line(name,ps,ev,r,fill=0,fd=.339):
        pen(name+'  ·  北 %02d'%i,body,ps,keys(ev),r,channel='catch',memory=3,
            fade=fd,loss=.513,style='glint',fill=fill)
    line('六角扣边',[[(-.032,-.026,.04),(-.032,.032,.04),(-.017,.016,.042),(.014,.028,.035),(.021,-.017,.036),(.011,-.022,.038),(.002,-.053,.034),(-.012,-.041,.041)]],.762,1.,1)
    line('止销',[[(-.014,-.061,.034),(-.008,.014,.041),(-.01,.082,.032)],
             [(.018,-.028,.054),(.014,.026,.046),(.011,.047,.037)]],1.086,1.064)
    line('卡帽逆光',[[(-.062,.029,.03),(.02,.019,.023),(.054,.024,.023)],[(-.004,.037,.047),(-.044,.038,.032)]],.487,1.36)
    line('钩头像',[(-.027,.082,.007),(-.017,.279,.006)],.249,1.086,0,.171)
def spring(p,i):
    hook=group('弹片 · %02d'%i,p=p)
    # Front face, hem and blackened backs. These slide independently, the
    # narrower specular catches ride 0.6 mm above each crown.
    plate('楔形簧片',[(-.048,-.313),(-.019,-.337),(.023,-.328),( .021,.048),
        (.012,.169),(-.002,.269),(-.015,.241),(-.029,.127)],.035,BLACK,hook,(.0,.0,-.015),(-90.,0.,0.),.0024)
    rod('镍簧圆边',(-.006,-.311,.016),(-.011,.151,.018),.012,ALLOY,12,hook,.002)
    for j in range(3):
        y=-.191-.098*j
        beam('夹块 %d'%j,(-.108,y,-.073),(.014,y,-.013),.048,.027,STEEL if j==1 else BLACK,.004,hook)
    gain=(.95,.793,.853,.742,.843,.721,.594,.451)[i]
    def keys(ev):
        seq=[(1599.,0.),(1600.,.181),(1601.,.942),(1602.,.973),(1604.,1.),
             (1606.,.867),(1609.,.763),(1612.,.712),(1615.,.64),(1617.,.494),(1619.,.264),(1620.,.0)]
        return [(f+.041*i,ev*gain*k)for f,k in seq]
    def line(name,ps,u,w,fill=0,fd=.127):
        pen(name+' · 南 %02d'%i,hook,ps,keys(u),w,channel='catch',memory=3,
            fade=fd,loss=.416,style='glint',fill=fill)
    line('弹片向光面',[(-.002,.264,.015),(.005,.121,.022),(.012,-.193,.027),(.008,-.278,.029),
          (-.013,-.276,.022),(-.011,-.079,.018),(-.007,.176,.017)],.684,1.,1)
    line('弹片亮边',[[(-.003,.264,.028),(-.013,.08,.027),(-.012,-.244,.028)],
          [(.011,-.082,.018),(.011,-.251,.021),(.01,-.284,.027)]],1.078,.911)
    for j in range(3):
        y=-.194-.096*j
        u=-.067-.027*(j==1)
        line('齿槽 %d'%j,[(u,y+.023,.04),(-.023,y+.019,.036),(-.019,y-.019,.026),(u+.01,y-.022,.035)],(.739,.418,.371)[j],1.,1,.264)
    line('簧片折光',[(-.056,-.171,.011),(-.04,.021,.02),(-.031,.079,.021)],.329,1.53)
