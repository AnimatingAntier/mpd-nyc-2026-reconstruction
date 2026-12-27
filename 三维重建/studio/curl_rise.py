"""33  /  The camera skims a twisting collar, then the lamp ranks unfold."""
from street_forge import *
from curl_layout import *
import curl_optic,curl_cast,curl_signs,street_silver as silver,street_glass
from street_return import place_back
def arcs(lens,hub):
    for j,(release,count,guide) in enumerate(TOP):
        name=chr(65+j)
        section('1%d    ·    掠过的灯头  /  %s 排'%(1+j,name))
        row=group(name+'  /  灯臂组',p=hub)
        row['start_source']=release
        for i in range(count):
            t=i/(count-1.)
            cue=release+curl_optic.DELAY[j]*i
            n='%s-%02d'%(name,i+1)
            a=Bracket(n,row,r=.0247,detail=True,squeeze=.851-.019*(j==1))
            a.host['first_light']=cue
            foot=alloy_beam('弯臂基座 '+n,a.host,'背光牌面',N=12)
            seat0=group('接线箱 '+n,p=a.base,sz=.063)
            box('上壳',(0,.027,-.024),(.249,.196,.252),'亮镍  /  抱箍',.043,seat0)
            box('座圈',(.0,-.031,.016),(.18,.14,.197),'亮镍  /  抱箍',.031,seat0)
            blade=box('镀锌托肩',(.011,-.071,-.081),(.193,.079,.277),'支点轴承',.024,seat0)
            top=rod('肩头受光',(-.061,-.103,.058),(.081,-.103,.058),.0127,'亮镍  /  抱箍',10,seat0)
            side=rod('肩头窄边',(-.077,-.111,.046),(-.077,-.111,-.136),.0061,'亮镍  /  抱箍',9,seat0)
            iris=[];glow=[];casts=[];bar=[];sparks=[];glints=[]
            for f in range(1109,1129):
                age=f-cue
                x,y=tip(j,t,f)
                if j==0:x-=13.;y-=24.
                if j==1:x-=3.66*math.sin(math.pi*t);y+=7.31-5.61*t
                if j==2:
                    y-=4.17*(1.-t)+4.81*smooth(.34,.71,t)
                    x+=1.13+1.81*smooth(1119.,1122.,f)*(1.-smooth(1123.,1125.,f))
                    y+=val([(1115,-2.61),(1118,1.06),(1121,2.01),(1125,3.21),(1127,3.54)],f)*(.94+.47*t)
                if j==1:
                    x+=1.71-7.361*t*smooth(1119.,1123.,f)
                    y+=3.29-2.21*t-6.41*smooth(1118.,1122.,f)*t
                if j==3:y+=.71+.32*t
                # Each socket rides the outer helix. The height of its elbow is
                # indexed by projected rise, not by the ordinal within a rank.
                ax=729.-.529*y-4.3*(f-1117.)-10.1*j+12.1*math.sin(.813*i+1.671*j)
                ax=max(x+106.,ax)
                ay=y+97.+6.3*j+22.61*math.cos(t*2.91+j*.671)+2.31*(f-1119.)
                d1=1.473+.316*i-.157*j
                d=1.21-.881*j+.279*i+.029*(f-1119.)
                if j==3:d+=1.823+.731*smooth(1119.,1126.,f)
                base=lens.ray(f,ax,ay,d1)
                target=lens.ray(f,x,y,d)
                ready=.001+.999*smooth(-4.21,-1.13,age)
                opening=.236+.764*val([(-4.,.039),(-2.,.399),(-.6,.767),(0.,.806),(1.1,.944),(2.7,.981),(4.,1.)],age)
                size=(78.+2.14*j-16.11*t)/lens.px(f,d)/.421*opening
                tip0=base.lerp(target,ready)+V((.0,.26,.074))*sin(math.pi*ready)
                armreach=max(.01,math.hypot(tip0.x-base.x,tip0.z-base.z))
                drop=(ay-y)*.946+18.77*math.cos(.473*i+.661*j)
                elbow=lens.ray(f,ax+4.1-16.1*t,ay-drop,d1-.161)
                ctrl=base.lerp(elbow,ready)
                turn=-19.+4.27*(f-1113.)
                angle=(192.77,190.81,187.926,184.36)[j]-9.311*t+turn*.131+1.47*math.sin(i*.691+.711*j)
                bank=-44.3-7.11*t-8.*(1.-opening)-1.79*smooth(1115.,1118.,f)*(1.-smooth(1120.,1122.,f))
                tilted=basis_x(angle,bank,-19.+4.741*j-6.41*t)
                a.pose(f,base,ctrl,tip0,tilted,size,.438*armreach,width=.103+.897*smooth(-4.33,1.12,age),height=1.)
                to=lens.ray(f,ax-122.,ay+173.,d1+.292)
                curve_pose(foot,to,base,f,.056)
                rotate(seat0,(f,(3.,30.+i*1.47+turn*.18,-11.*j+9.*t)))
                aperture,lamp,spark,skin,edge=curl_optic.drive(j,i,t,f,cue)
                iris.append((f,aperture));glow.append((f,lamp));sparks.append((f,spark))
                casts.append((f,skin));bar.append((f,edge*(1.-.224*smooth(1114.,1117.,f))))
                spec=math.exp(-((f-1113.37-1.071*j-.557*i)/3.19)**2)
                glints.append((f,(.016+.971*spec)*(1.103-.221*smooth(1119.,1127.,f))))
            curl_optic.filament(a,sparks)
            silver.illuminate(a,casts,bar)
            for o in seat0.children:
                if o==top:silver.response(o,glints)
                elif o==side:silver.response(o,[(f,g*.287)for f,g in glints])
                elif o!=blade:silver.response(o,[(f,g*.317)for f,g in bar])
            street_glass.light(a,iris,.098,flanged=True)
            silver.accent(a.shade,'Reflector','亮镍  /  抱箍',[(f,h*1.19)for f,h in casts])
            shine=[(f,.018+(.026,.04,1.369,.805)[j]*math.exp(-((f-cue-3.991)/1.704)**2)+.056*(1.-.791*smooth(2.,3.,j))*smooth(1124.,1127.,f)) for f,g in glow]
            curl_optic.glint(a,shine)
            silver.accent(a.shade,'Retaining lip','亮镍  /  抱箍',[(f,h*3.321)for f,h in casts])
            a.lamp(glow)
def light(s,hub):
    s['glare']=.954;s['lift']=.0227;s['contrast']=1.41;s['grain']=.736;s['vignette']=.311
    s.render.motion_blur_shutter=.291;s.cycles.adaptive_min_samples=8;s.cycles.adaptive_threshold=.032
    s.cycles.blur_glossy=.244;s.cycles.sample_clamp_indirect=4.93
    custom(s,'exposure',(1110,-1.906),(1112,-1.288),(1115,-.601),(1118,-.831),(1121,-.797),(1127,-.676))
    custom(s,'lift',(1110,.0437),(1113,.037),(1117,.0241),(1123,.0247),(1127,.028))
    def bar(n,at,target,watts,x,y):
        ob=area(n,at,target,watts,x,y)
        power(ob,*[(f,q*watts)for f,q in [(1110,.069),(1113,.204),(1116,.652),(1119,.934),(1127,1.)]])
        return ob
    bar('金属面窗',(-1.911,-2.536,1.436),(-.286,-1.381,.346),21.,.128,2.911)
    bar('展翅钩',(-1.217,-1.931,1.936),(-.937,1.719,1.091),4.21,.138,.81)
    bar('长线反射',(.814,-2.723,1.813),(.137,.017,.96),5.17,.136,2.13)
    bar('后沿',(-2.136,1.641,1.427),(-.134,.0,.417),24.,.151,1.864)
    bar('灯臂后窗',(-1.01,.674,2.23),(-1.227,.381,1.334),1.32,.091,.614)
    bar('主杆侧光',(-.611,-4.917,.834),(-1.277,-3.11,-.183),14.,.173,.731)
    bar('近侧背光',(-1.349,-3.811,-1.773),(-1.137,-2.171,-.491),7.36,.111,1.247)
    bar('印牌暖光',(.713,-.431,.531),(-.343,.714,.487),6.21,.176,1.41)
    bar('侧缘',(.116,.811,-.816),(-.431,1.713,-.616),5.62,.176,.763)
    bar('远景光',(.311,4.874,-1.318),(.94,6.38,-1.693),11.3,.067,.781)
    rim0=spot('街口倒影',(5.613,4.881,-.673),(5.18,7.15,-1.036),73.,46.,.067,.82)
    power(rim0,(1110,.12),(1114,.21),(1118,.31),(1127,.17))
    catchlight('窄光带',(.617,-2.211,2.461),(-.672,-.818,.731),.073,.087,3.63)
    catchlight('顶光缝',(-2.731,-2.776,2.741),(-1.56,-.246,.713),.014,1.61,.391)
    for nm in ('长臂  /  侧反光','亮镍  /  抱箍','短臂粗钢','背光牌面','弯道  /  冷边','支点轴承'):
        b=bsdf(nm);b.inputs['Metallic'].default_value=.417
        if nm in ('长臂  /  侧反光','支点轴承','亮镍  /  抱箍'):
            b.inputs['Specular IOR Level'].default_value=.171
            b.inputs['Metallic'].default_value=.207
        if nm=='亮镍  /  抱箍':
            b.inputs['Specular IOR Level'].default_value=.053
            b.inputs['Metallic'].default_value=.079
        if nm=='长臂  /  侧反光':
            b.inputs['Base Color'].default_value=rgb(.077)
            for link in list(b.inputs['Base Color'].links):material(nm).node_tree.links.remove(link)
    board('背巷雾气','sky',.869,.658,w=.283,h=.861,cold=.009,hot=[(1110,.016),(1113,.042),(1119,.073),(1127,.097)],near=16.3,fall=8.16,
          bokeh=.00158,spread=.183,amount=1.,seed=336,use_coverage=1.)
    board('底雾','sky',.87,.615,w=.31,h=.86,cold=.003,hot=.023,near=13.,fall=4.7,bokeh=.00117,spread=.147,amount=.41,seed=144)
    fx('地平线雾','vapor',(4.344,4.437,-1.427),w=3.367,h=1.719,amount=[(1110,.009),(1114,.023),(1127,.061)],spread=.143,seed=91)
    fx('钠雾  /  转弯处','vapor',(3.474,3.141,-1.903),w=3.804,h=1.838,amount=[(1110,.009),(1114,.017),(1119,.021),(1123,.034),(1127,.041)],spread=.241,seed=36)
    fx('钠雾  /  叠层','vapor',(-1.196,-1.917,-.936),w=1.137,h=1.186,amount=[(1110,.051),(1114,.054),(1119,.081),(1123,.053),(1127,.043)],spread=.267,seed=86)
    board('辉光','diffusion',.5,.5,radius=.00101,soft=.367,halo=.119,threshold=.264,flare=.011)
def curl():
    s=rig('33  •  卷起的街廊',1110,1127,91,.00131)
    topcoat();silver.materials();curl_cast.finish_casting();curl_signs.facepaint()
    lens=Lens(SCALE,FOCAL,[(1110,1.,0.,0.),(1117,1.,.012,.013),(1127,1.,.053,.011)])
    p=group('01    ·    街廊  /  总控',c=G.ctrl,sz=.22)
    section('10    ·    前景镀锌杆与单行标')
    for i in range(len(CURL)):
        if i==5:section('19    ·    折扇式杆排')
        o,axis=curl_cast.install(lens,p,i)
        curl_signs.rack(lens,o,i)
    arcs(lens,p);curl_optic.after(lens,p)
    curl_signs.tunnel(lens,p);curl_signs.lamellae(lens,p)
    place_back(lens,p)
    curl_signs.needles(lens,p)
    light(s,p);curl_optic.graze()
    for f,n in [(1110,'街名反光'),(1113,'高位初闪'),(1115,'首簇'),(1117,'下簇'),(1122,'合拢'),(1127,'切出')]:mark(f,n)
    finish(frame=1119)
