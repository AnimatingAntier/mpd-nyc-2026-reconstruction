"""34  /  Ten interleaved fans. The near three deploy four frames apart."""
from street_forge import *
from arc_stations import FAN,OUT,arm_path,pulley,pulse
import arc_relays,street_iris,arc_finish,arc_roof
import street_silver as silver
FIRST,LAST=1128,1143
def light_row(row,lens,rigid):
    n,birth,depth,width,near,far,lag=FAN[row]
    label=chr(65+row)
    section('%02d    ·    %s    /    %d 盏  ·  喇叭口'%(10+row,label,n))
    rowhub=group(label+'  ·  根架  /  整排移动',p=rigid,sz=.193)
    rowhub['start_source']=birth;rowhub['spacing']=lag
    rowhub['extinguish_source']=OUT[row];rowhub['fixture_count']=n
    for i in range(n):
        name='%s-%02d'%(label,i+1)
        t=i/max(1,n-1)
        trigger=birth+i*lag
        a=Bracket(name,rowhub,r=.0172 if row<6 else .02177 if row==9 else .0173 if row==6 else .0138,detail=i<4 or row>6 or row<2,
                  shaft='长臂铬钢' if row>4 else '短臂粗钢',squeeze=.753 if row<=5 else .761)
        arc_finish.cast_lamp(a,row)
        a.host['first_light']=trigger
        a.host['row']=label
        a.host['position']=i+1
        a.host['retract_light']=OUT[row]+.339*i
        # A physical feeder returns each bracket to the diagonal relay. It also follows
        # the socket when the rack twists.
        clasp=alloy_beam('分线立管 '+name,a.host,LUG,N=10)
        power_keys=[];case_keys=[];rail_keys=[];iris_keys=[]
        for f in range(FIRST-1,LAST+2):
            age=f-trigger
            on=pulse(row,i,trigger,f)
            rad0=street_iris.afterglow(age)
            if row<5:
                strength=smooth(-.51,-.02,age)*val([(0.,.006),(.03,.149),(.21,.767),(.51,.963),(.94,1.)],on if age>=3. else 1.)
                aperture=min(rad0,.087+math.sqrt(max(.0,on))*1.113 if age>=3. else 1.15)
                load=(12.41+37.4*math.exp(-1.443*age**2))*strength+.028
                if row==4 and f>1135:load+=.079
                if row==3 and age>4.:
                    load+=.827*math.exp(-((f-1143.11-.324*i)/.773)**2)
                if row==2 and age>4.:
                    load+=.391*math.exp(-((f-1142.9)/1.11)**2)
                if row==4 and age>4.:
                    decay=math.exp(-((f-1138.6-.31*i)/2.119)**2)
                    load+=.971*decay
                    aperture=max(aperture,.521*decay)
                if row==3 and f>1141:aperture+=.103
                if row==2 and age>4:load*=1.-.584*(1.-t)**2
                if row==3 and age>4:load*=.771
                if row==4:
                    load*=(1.07-.571*t)
                    if age>4:aperture*=1.081-.291*t
                if row<=3:
                    load*=1.111-.187*t
                    aperture*=.962+.011*t
                if row==4:
                    load*=1.069+.411*t*t
                    aperture*=1.+.127*t
            else:
                aperture,load=arc_finish.exposure(row,i,t,age,f,on)
                if row==5:
                    shut=smooth(1138.,1141.86,f)
                    load*=(1.796+.593*math.sin(t*4.47)-1.113*smooth(.71,1.,t))*(1.-.631*shut)
                    aperture*=1.-.301*shut-.17*smooth(.691,.98,t)
                if row==7:
                    xtra=smooth(1134.,1139.,f)
                    load*=2.079+.981*xtra
                    aperture*=1.037+.161*xtra
                if row==6:load*=1.637-.676*smooth(1137.,1141.,f)
                if row==9:
                    load*=1.171+1.064*(1.-t)**4
                    load*=.75+.591*smooth(1136.,1140.,f)
                    aperture*=.91+.216*t
                if row==8:load*=1.814
                if row in (6,7):load*=1.211+.847*smooth(1137.,1142.,f)
            if row in (5,6,7):
                load*=1.-.219*math.exp(-((f-1136.3-.49*i)/2.73)**2)+.417*math.exp(-((f-1141.-.103*i)/1.16)**2)
            if row in (3,4) and age>8:
                load*=1.-.192*smooth(1138.,1142.,f)
            iris_keys.append((f,aperture))
            power_keys.append((f,load*(1.03+.124*sin(i*7.49+row))))
            sil=.16+.037*cos(.51*i+row)
            if row>=7:sil=(.483 if row in (8,9) else .61)-.157*t
            elif row>=4:sil=.423-.207*t
            if row<=3:sil=.176-.079*t
            flash=.659+.431*smooth(1130.8,1141.8,f) if row>=6 else .971
            taper=.267 if row in (3,4,9) else .412
            if row==9 and i<3:taper=.046
            bounce=.579*math.exp(-((f-1134.-2.23*(row-4)-2.14*t)/1.773)**2) if 4<=row<=8 else 0.
            strength=sil*(taper+on*(1.107-taper))*flash + bounce
            if 4<=row<=8:
                strength*=1.476 if row!=5 else 1.116
                if row in (6,7,8):
                    strength+=1.181*math.exp(-((f-1134.-1.33*(row-6)-1.87*t)/4.123)**2)
            if row in (2,3,4):strength+=.081*math.exp(-((f-1139.-.31*i)/4.37)**2)
            if row==9:strength*=(.069+1.973*smooth(.096,.479,t))*(.437+1.639*smooth(.0,.721,on))
            if row==6:strength*=1.033
            if row==9:strength*=1.-.834*smooth(1136.,1142.,f)
            if row==8:strength*=1.-.382*smooth(1135.,1140.,f)
            if row==5:strength*=1.501
            if 1<=row<=3:strength*=1.463
            if row in (3,4,5) and age>4:strength*=1.-.384*t
            case_keys.append((f,max(.0031,strength*smooth(-2,1.6,age))))
            rail=(.141,.187,.263,.381,.62,.371,1.876,.69,.663,2.097)[row]*(.89+.176*cos(i*1.21))
            if row==9:rail*=(4.433+.284*t)*(1.-.222*smooth(1135.,1142.,f))
            if row==6:rail*=1.631-.647*t
            if row==4:rail*=1.28-.4*t
            if row==2:rail*=1.39
            if row in (3,4,5):rail*=.89+.33*math.sin(row*.81+i*.451-.373*(f-1128.))
            if row<=3:rail*=1.11+.373*math.cos(row*.19+i*.51-f*.341)
            if row==8:rail*= (.691+.334*t)*(.231+2.181*smooth(1135.,1142.,f))
            if row==6:rail*=.323+.421*t
            if row==7:rail*=.24+.33*t
            if row==5:rail*=1.492
            if row==4:rail*=1.417
            if row==9:
                rail*=.789+.42*smooth(1131.,1138.,f)
                rail*=1.+.177*t
            if row in (4,5):rail*=1.+1.241*t*(1.-smooth(1131.,1141.,f))
            if row<=3:rail*=1.531+.374*t
            rail_keys.append((f,rail*(1.-.393*t)*(.417+.58*flash)*smooth(-3.,1.,age)))
            # A new row projects out of the shadow just ahead of its first colour.
            ready=smooth(-3.21,-.433,age)
            opening=val([(-3.7,.001),(-1.4,.037),(-.55,.149),(.0,.331),(1.,.638),(2.,.835),(3.4,.968),(5.,1.)],age)
            bore=.002+.998*smooth(-.631,2.612,age)
            opening*=1.+.018*math.exp(-.5*(age-4.5)**2)
            ad=depth+2.07+t*1.616+(1.651 if row in (7,8) else .331 if row==5 else 0.)+.211*sin(.164*(f-FIRST)+row*.577)
            d=depth+.944*t+(1.313 if row in (7,8) else .147 if row==5 else .0)-.0191*(f-1133)+.061*cos(.19*i)
            turn=smooth(1133.,1144.,f)
            bank=-(51.31+.7*row+3.037*t+4.01*sin(.72*row+1.71*t)-6.43*turn+21.97*(1.-opening))
            if row>=6:bank-=4.831
            if row in (5,6,7):bank+=3.437-6.61*t+4.36*turn
            if row==5:bank-=.73
            if row<4:bank+=5.183
            if row==9:bank+=18.7*(1.-smooth(.161,.624,t))
            size=width*(1.-(.239 if row<4 else .229 if row<6 else .143)*t)/.419/lens.px(f,d)*opening
            if row>=7:size*=.977
            if row==3:size*=1.022
            if row==5:size*=1.034
            if row==9:size*=1.164
            if row==9:bank+=16.77*turn-3.21*t
            if row==5:bank+=1.02*turn
            if row<5:size*=1.023-.014*t
            if row in (8,9):
                ax,ay,point,ctrl,end,M,sweep=arc_roof.rack(lens,f,i,ad,d,bank,size,behind=row==8)
            else:
                x,y=pulley(row,t,f)
                ax,ay,cx,cy=arm_path(row,t,f)
                if row==7:
                    ax+=31.-61.*t;ay-=12.+7.*t;cx+=66.-32.*t
                    cy+=32.-26.*t
                if row in (4,5,6):
                    ax+=5.7-16.*t;ay-=16.-11.*t
                    cx+=val([(4.,75.),(5.,94.),(6.,67.)],float(row))*(1.-t*.417)
                    cy+=37.
                    if row==6:
                        ax+=11.*(1.-t)**2
                        cx+=24.*(1.-t)**2
                        cy+=11.*(1.-t)
                if row<=3:
                    cx-=2.-33.*t;cy+=7.+32.*t
                point=lens.ray(f,ax,ay,ad)
                ctrl=lens.ray(f,cx,cy,ad-.579)
                # The arm folds in depth. The growing tip damps for one frame before seating.
                target=lens.ray(f,x,y,d)
                end=point.lerp(target,ready)+V((.047,.641,.213))*sin(math.pi*ready)
                ctrl=point.lerp(ctrl,.004+.996*ready)
                spring=val([(-3.,68.),(-.81,24.),(.61,5.),(2.,-1.88),(4.,0.)],age)
                ang=mix(near,far,t)-spring+(15.5 if row==7 else 7.1 if row>3 else 3.4)*turn
                if row==4:ang+=4.11*t-6.8*turn
                if row==5:ang-=5.15*turn*t
                if row==6:ang+=turn*(18.7-13.51*t)-7.27*(1.-turn)
                if row==7:ang+=7.5*(1.-t)-4.93*turn
                if row==3:ang+=1.4*smooth(1137.,1143.,f)
                recede=-9.-t*10.73+1.44*cos(row*1.47+t)-.36*row
                M=basis_x(ang,bank,recede)
                neck=end+M@V((-.53*size,0.,.107*size))
                # The bend radius follows the projected chord including the socket offset.
                # Trimming the two handles keeps the upper travelling fan free of reverse bends.
                chord=max(.008,math.hypot(neck.x-point.x,neck.z-point.z))
                strength=(.426 if row<=3 else .434 if row<=6 else .366)*(.864+min(1.,1.-t)*.187)
                if row==6:strength=.402-.111*turn
                if row==7:strength=.367-.057*turn
                if row==5:strength=.539-.131*t
                if row<=4:strength*=1.06-.098*t
                if row in (4,5):strength*=.97-.117*t
                sweep=chord*strength*(1.+.029*sin(row*2.343+i*.391))
                v=V((ctrl.x-point.x,0.,ctrl.z-point.z))
                tangent=min(v.length,(.671 if row<7 else .541)*chord)
                ctrl=point+v.normalized()*tangent+V((0.,(d-ad)*.316*ready,0.))
            a.pose(f,point,ctrl,end,M,size,sweep,width=bore,height=bore)
            rodfoot=lens.ray(f,ax-86.-t*13.,ay+97.+t*8.,ad+.113)
            curve_pose(clasp,rodfoot,point,f,.028*bore)
            if f==FIRST-1:silver.assign(clasp,'灯阵暗部' if row in (3,4,5,6,7,8) else '亮镍  /  抱箍')
        silver.response(clasp,[(f,.0031+v*.041)for f,v in case_keys])
        silver.illuminate(a,case_keys,rail_keys)
        arc_finish.contact(a,case_keys,row,i,t)
        arc_finish.feather(a,row,i,t,case_keys)
        if row==9:silver.assign(a.tube,'回程弯臂')
        if row in (4,5,6,7,8):
            silver.assign(a.tube,'下端退光')
        if row in (3,4,5,6,7,8):
            for ob in a.shade.children:
                if ob.name.startswith(('Rib','Latch','Drain','Neck','Shoulder','Service lid','Opal cap','Fastener')):
                    silver.response(silver.assign(ob,'灯头  /  镀锌反射'),[(f,r*.671)for f,r in case_keys])
        if row==9 and i<=8:
            for ob in a.shade.children:
                if ob.name.startswith('Reflector'):silver.assign(ob,'灯阵暗部')
        a.lamp(power_keys)
        street_iris.develop(a.glow,iris_keys)
        a.delay(math.floor(trigger-3.1))
def footway(lens,p):
    section('28    ·    主杆和接线套')
    rail=group('对角主杆',p=p,sz=.152)
    for i in range(20):
        k=i/19.;n='%02d'%(i+1)
        holder=group('弧顶杆 '+n,p=rail,sz=.08)
        post(holder,detail=i<2)
        if i==0:
            silver.accent(holder,'Tapered','穿线杆  /  釉质',[(1128,.223),(1134,.35),(1138,.399),(1143,.287)])
            for j in range(3):badge(holder,2.19+.58*j)
        else:
            for part in holder.children:
                if part.name.startswith(('Tapered','Foot','Collar','Line','Lid')):silver.assign(part,'灯阵暗部')
        if i<6:arc_finish.spine(holder,i)
        for q in holder.children:
            if q.name.startswith(('Sticker','工务贴纸')):q.scale*=.427
        for f in [1127,1129,1132,1135,1138,1141,1144]:
            tx=val([(1128,0.),(1132,6.),(1136,13.),(1140,26.),(1143,71.)],f)
            ty=val([(1128,.0),(1132,10.),(1136,19.),(1140,24.),(1143,21.)],f)
            x=1224.-tx-492.*k+18.*sin(k*math.pi)
            y=347.+ty+221.*k-66.*sin(k*math.pi)
            h=1.86*k-1.167+.125*i+.197*math.sin(.084*f)
            upper=lens.ray(f,x,y,h)
            ang=-45.1+1.983*(f-1128)/15.-29.13*k-7.44*k*k
            lower=upper-unit(ang)*(5.316-1.71*k)+V((0.,.377+.443*k,0.))
            radius=1.084-.392*k
            mount(holder,lower,upper,unit(ang+90.),f,(radius,radius,(upper-lower).length/4.75))
    arc_relays.relay(lens,p)
def lighting(s):
    s.render.motion_blur_shutter=.122;s.cycles.adaptive_threshold=.037
    s.cycles.adaptive_min_samples=7;s.cycles.sample_clamp_indirect=6.711;s.cycles.blur_glossy=.14
    s['grain']=.947;s['contrast']=1.533;s['vignette']=.254;s['glare']=1.069
    custom(s,'exposure',(1128,-.426),(1134,-.567),(1139,-.482),(1141,-.339),(1143,-.261))
    def bar(n,x,y,z,ex,ey,ez,w,a,b):
        return area(n,(x,y,z),(ex,ey,ez),w,a,b)
    bar('长条补光',1.811,-3.188,3.441,.744,-1.831,1.334,96.,.144,1.74)
    bar('顶沿',-.29,1.012,4.211,-.057,.04,1.317,191.,.091,3.171)
    bar('中庭',-1.722,-3.916,1.232,-.63,.311,1.783,46.7,.334,.741)
    bar('翻边',-4.631,1.41,2.83,-2.417,.33,.126,103,.151,1.967)
    bar('内侧',-.881,-.151,-.61,-.114,.94,.127,16.7,.083,1.614)
    side=bar('长线',1.91,-3.73,2.18,1.43,-.831,2.237,126,.107,1.941)
    power(side,(1128,67.1),(1136,106.77),(1143,187.1))
    bar('逆光',2.413,.51,1.631,1.413,-1.77,1.284,137.,1.7,.383)
    bar('摆杆',.67,-2.98,.204,.037,-1.17,.054,8.71,.184,1.93)
    bar('底边',2.12,3.71,-1.767,3.13,5.,-1.461,29.6,.149,1.63)
    bar('对岸',4.79,4.967,-.971,3.526,5.921,-1.811,73.,.227,.811)
    catchlight('弯臂',(-1.341,-2.541,3.693),(-1.311,.044,.867),.121,2.253,5.611)
    catchlight('外段',(.484,-3.917,2.6),(.914,.198,1.772),.107,.241,4.914)
    catchlight('后檐',(3.471,.164,1.83),(.331,.774,1.417),1.039,.091,5.134)
    catchlight('主柱',(-1.211,-3.731,.341),(.313,.049,-.441),.138,2.763,.471)
    board('深街','sky',.795,.773,w=.32,h=.614,cold=.026,hot=.09,near=20.,fall=7.1,bokeh=.0011,spread=.147,amount=1.,use_coverage=1.,seed=374)
    fx('主干飘尘','vapor',(.55,-1.821,-.31),w=2.617,h=1.347,spread=.147,amount=.042,seed=121)
    board('灯晕','diffusion',.5,.5,radius=.00113,soft=.329,halo=.095,threshold=.271,flare=.011)
def scroll():
    s=rig('34  •  灯臂分排抽出',FIRST,LAST,93,.00186)
    topcoat();silver.materials()
    bsdf('长臂  /  侧反光').inputs['Emission Strength'].default_value=3.261
    material('长臂  /  侧反光').node_tree.nodes['聚光边界'].inputs[3].default_value=.232
    bsdf('亮镍  /  抱箍').inputs['Emission Strength'].default_value=1.719
    arc_finish.optics()
    G.m['回程弯臂']=arc_finish.polish()
    G.m['下端退光']=arc_finish.matte()
    lens=Lens(179.,2934.,[(1128,1.,0.,0.),(1133,.971,.087,-.03),(1138,.94,.138,-.054),(1143,.895,.188,-.221)])
    hub=group('01    ·    长臂灯阵  /  总控',c=G.ctrl,sz=.341)
    for row in range(len(FAN)):light_row(row,lens,hub)
    footway(lens,hub);arc_relays.far_side(lens,hub)
    arc_relays.gusset(lens,hub)
    lighting(s)
    for f,n in [(1128,'递进'),(1129,'C 排初亮'),(1133,'B 排初亮'),(1137,'A 排初亮'),(1141,'返照上缘'),(1143,'放射转场')]:mark(f,n)
    finish(frame=1138)
