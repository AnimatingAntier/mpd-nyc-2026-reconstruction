"""Joint street stage for 26, 27 and 28. Every scene is standalone. All
three use the same physical support and camera animation, including the
exposures in the central scanner pass.
"""
from rig import *
import pedal as pd
import cycle_street_pose as M
from cycle_lens import interpolation
import cycle_mobile as mobile
import cycle_landing as landing
import cycle_lamps as lamps
import cycle_passes as volumes
PLATES={26:(891,900,'车阵侧移',897),27:(901,918,'车轮扫描',913),28:(919,974,'车阵全景',942)}

def movement(street):
    root=group('02    /    总轴    ·    Axle',p=street,c=G.ctrl,sz=.41)
    cam=G.cam;cam.parent=street;cam.name='主相机    /    Landing orbit'
    c=cam.data;c.lens=42.;c.type='PERSP';c.sensor_width=36.;c.clip_end=184.
    c.dof.use_dof=True;c.dof.aperture_fstop=1.86;c.dof.aperture_blades=7
    for k,v in M.CAMERA.items():
        loc(cam,(k,v[:3]));rotate(cam,(k,v[3:6]));rotate(root,(k,M.AXIS[k]))
        key(c,'lens',[(k,v[6])]);key(c.dof,'focus_distance',[(k,v[7]-.21)])
    for o in (cam,c,root):interpolation(o,'LINEAR')
    cam['edit']='位置、欧拉角、焦距和焦面各自有关键帧。三镜共用同一条相机轨迹。'
    root['edit']='着地点是旋转原点。前排的安装槽和后排的车架可以单独调整。'
    atframe(G.lo)
    return root

def light_set(s):
    section('30    ·    反光条   /   Cold strips')
    for title,co,target,u,v,strength in [
        ('Rim left',(-3.09,1.18,2.839),(-.541,.117,2.926),.17,4.371,6.2),
        ('Long strip',(-.938,-2.228,4.718),(.21,.11,2.671),2.468,.079,4.2),
        ('Upstage',(.317,2.23,3.452),(.027,.123,1.71),3.061,.33,3.6),
        ('Right glints',(3.831,.419,3.114),(.314,.18,2.376),.083,2.94,3.243),
        ('Saddle flash',(-1.841,-.781,1.317),(-.336,-.02,1.14),.32,.056,8.121)]:
        pd.catchlight(title,co,target,u,v,strength)
    arc=area('Rear kick',(-2.171,.99,4.993),(-.149,-.159,3.323),128.,.811,.193)
    power(arc,(891,78.),(900,142.),(913,79.),(919,123.),(954,191.),(974,321.))
    spot('Backbone',(-2.683,-1.613,5.819),(-.343,.281,3.621),274.,42.,.107,.548)
    area('Upper edge',(-1.309,-1.663,5.08),(-.741,.162,3.719),64.,.133,.077)
    area('Carriage',(-2.859,-.673,2.317),(-.756,-.63,2.343),41.,.073,.221)
    area('Rack trim',(-.661,-1.031,2.087),(-.609,.091,1.191),17.,.216,.034)
    area('Axle kick',(.116,1.117,1.731),(-.132,.048,.863),18.,.076,.371)
    area('High puncture',(.419,-1.436,4.331),(-.153,-.227,3.797),13.,.241,.063)
    spot('Strip on wheel',(3.72,.472,3.331),(1.827,-.54,2.736),117.,32.,.038,.427)
    spot('Service bell',(-1.168,-.311,1.873),(-.194,.0,.372),14.,41.,.043,.396)
    # Two grazers move with the lift and reveal the same pierced-metal trays
    # at different angles. Keep lights small so the dark rubber stays distinct.
    crest=area('上舷掠光   /   Crown',(-.647,-2.683,4.258),(-.637,-.613,4.019),134.,.112,.516)
    power(crest,(891,44.),(900,57.),(906,33.),(911,36.),(918,47.),(919,56.),(942,72.),(958,128.),(974,172.))
    lamp=spot('左侧立管   /   Steel seam',(-2.541,-2.224,3.639),(-1.441,-.316,2.784),73.,52.,.061,.542)
    power(lamp,(891,10.),(900,12.),(907,17.),(913,18.),(919,56.),(974,87.))
    area('斜管冷光  /  Stay',(.634,-1.761,2.812),(.538,-.41,2.139),9.8,.103,.156)
    area('踩踏板   /   Assembly light',(-.221,-.309,1.347),(.117,.101,.738),1.847,.132,.027)
    area('链罩  /   Guard return',(1.091,-2.113,3.53),(1.046,-.718,2.861),4.47,.141,.061)
    spot('壁上自行车  /   Carrier bag',(.276,.364,4.974),(.793,1.771,4.786),20.9,56.,.06,.671)
    spot('上舷深处  /   Perforations',(-.212,-.871,4.056),(-.496,-1.284,3.75),1.633,59.,.029,.474)
    pd.catchlight('Shoulder card',(.736,-1.912,3.654),(.713,.174,2.322),.043,2.412,2.981)
    pd.catchlight('Thin kick',(.094,-1.023,1.389),(.831,.167,1.779),.076,1.116,2.661)
    pd.catchlight('Side flash',(-1.411,-2.256,3.716),(-.784,-1.117,2.741),2.116,.051,3.212)
    area('Pavement strip',(.296,-.614,.769),(-.203,-.041,.186),1.341,.573,.021)

def optics(s,mode):
    s['contrast']=2.298;s['grain']=.744;s['vignette']=.204;s['glare']=.469;s['exposure']=1.687
    s['vignette']=.185
    import cycle_weather
    cycle_weather.build()
    import cycle_targets
    cycle_targets.build()

def build(mode):
    a,b,title,poster=PLATES[mode]
    s=rig(str(mode)+'  •  '+title,a,b,106,.000418)
    s.cycles.adaptive_threshold=.027;s.cycles.adaptive_min_samples=10;s.cycles.sample_clamp_indirect=7.31
    s.cycles.filter_width=1.131;s.cycles.blur_glossy=.217;s.render.motion_blur_shutter=.184
    street=group('01    /    着地点与街台  ·  Landing',c=G.ctrl,sz=.572)
    root=movement(street)
    units=mobile.build(root,street)
    scenery=landing.build(s,street)
    scenery.update(lamps.build(street))
    light_set(s);optics(s,mode)
    volumes.attach(s,True)
    mark(a,'车阵');mark(poster,'定帧');mark(b,'切出')
    finish(frame=poster)
