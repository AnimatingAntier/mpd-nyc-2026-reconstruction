"""Shot 25, camera locked to an intersection. The parallax of the near and far
signals is optical; each bicycle rotates with a common moving mounting plate.
"""
from rig import *
import cycle_signal_pose as M
import cycle_stack as stack
from cycle_lens import interpolation
import cycle_passes as passes
import pedal as pd

def camera_rig(ground):
    boom=group('02   /   相机环轨',p=ground,sz=.81)
    bikes=group('03   /   车群主轴',p=ground,sz=.541)
    for k,v in M.MOTION.items():
        rotate(boom,(k,(0.,0.,v[0])))
        loc(bikes,(k,v[1:4]));rotate(bikes,(k,v[4:]))
    interpolation(boom,'LINEAR');interpolation(bikes,'LINEAR')
    cam=G.cam;cam.name='主相机  /  Crosswalk';cam.parent=boom
    cam.location=(0.,-M.FOCUS,.0);cam.rotation_euler=angles((90.,0.,0.))
    c=cam.data;c.type='PERSP';c.sensor_width=36.;c.lens=M.LENS_MM
    c.dof.use_dof=True;c.dof.aperture_fstop=16.4;c.dof.focus_distance=8.95;c.dof.aperture_blades=8
    boom['edit']='绕轴环拍。车群、近端灯架和远端指示灯分别挂于不同的支架。'
    bikes['edit']='七辆主车、两辆中轴车和十六辆底层车共用这套运动。'
    atframe(870);return bikes

def lights(root):
    section('30    ·    光源   /   Backlight')
    area('Rear arc',(.811,2.137,2.44),(-.676,-.557,-.81),265.,.339,.092,p=root)
    area('White shoulder',(-.591,1.074,1.662),(-.983,.22,.114),21.,.141,.118,p=root)
    area('Edge',(-2.99,1.51,.473),(-1.23,-.41,-.533),129.,.15,.469,p=root)
    area('Edge fill',(2.572,.961,1.776),(1.011,.731,-.429),91.,.697,.089,p=root)
    area('Belt',(-1.581,1.11,.179),(-1.491,-.061,-.843),73.,.631,.062,p=root)
    area('Flare rim',(.786,1.422,1.134),(.661,.177,.296),122.,.151,.093,p=root)
    area('Front stitch',(-1.346,-1.331,.817),(-.621,-.349,-.525),9.,.237,.076,p=root)
    area('Fender glint',(2.616,-.077,-.102),(1.74,-.118,-.816),46.,.047,.127,p=root)
    area('Cold shoulder',(-2.426,.411,.721),(-1.617,-.171,-.319),41.,.171,.079,p=root)
    area('Mail glint',(-1.641,.927,.464),(-1.173,.031,-.186),33.,.197,.061,p=root)
    area('Low chrome edge',(1.481,-1.167,-.551),(1.791,-.81,-1.234),6.3,.083,.037,p=root)
    area('Under rim',(-1.41,-.773,-.511),(-.409,-.588,-1.171),19.,.289,.031,p=root)
    area('Lamp rake',(-1.103,-3.215,.772),(-1.531,-3.63,-.309),2.43,.062,.191,p=root)
    area('Bike back flare',(.322,1.216,.917),(.606,.163,-.093),19.,.062,.051,p=root)
    area('Pillar fall',(-1.466,-3.362,-.462),(-1.712,-3.511,-.431),3.81,.035,.049,p=root)
    area('Bottom edge',(1.13,.114,-.531),(.436,-.578,-1.31),42.,.067,.307,p=root)
    area('Bottom strip',(-.341,.181,-.751),(-.632,-1.11,-1.211),24.,.107,.183,p=root)
    area('Carrier spot',(-.813,-.027,.631),(-.239,-.163,-.113),6.8,.061,.041,p=root)
    area('Right flash',(1.63,1.029,.721),(1.124,.614,.154),58.,.243,.098,p=root)
    spot('Basket accent',(-.851,-.563,.228),(-1.115,-.183,-.086),51.,39,.048,.76,p=root)
    area('Saddle edge',(-.771,.931,.996),(-.775,.541,.821),21.,.117,.062,p=root)
    area('Base cap',(-1.047,-1.071,-.774),(-.643,-.744,-1.26),12.,.094,.071,p=root)
    for n,p,v,w,h,i in [
        ('Rear soft box',(.081,2.1,2.119),(-.591,-.27,-.315),3.654,.14,15.),
        ('Wet upper lip',(1.911,.978,.832),(.137,-.411,-.598),.08,1.861,14.7),
        ('Rim glint',(-1.623,1.341,.661),(-1.171,-.12,-.829),1.617,.069,14.8),
        ('Basket bevel',(-2.191,-.712,.154),(-.87,-.215,-.416),.084,1.489,7.74)]:
        ob=pd.catchlight(n,p,v,w,h,i);ob.parent=root

def optics():
    board('01   /  投光口','cross_beam',.526,.031,amount=1.,head=.476,slope=-.456,spread=.142,soft=.029,smoke=.832)
    board('02   /  侧逆光','cross_fill',.679,.333,amount=1.,dim=.91,edge=.142,scatter=.831,spark=1.72)
    board('03   /  雾中投影','cross_shadow',.532,.423,amount=.731,length=.27,cusp=.529)
    board('05   /  灯花','cross_glare',.516,.476,amount=1.,radius=.00148,bloom=.709,hot=.237)
    board('04   /  灯玻璃','diffusion',.5,.5,radius=.00091,soft=.251,threshold=.594,halo=.148,flare=.021)

def build():
    s=rig('25  •  车架轮廓与路灯',864,890,108,.000369)
    s['grain']=.875;s['contrast']=1.50;s['glare']=.696;s['exposure']=-1.429;s['vignette']=.16
    s.cycles.adaptive_threshold=.027;s.cycles.adaptive_min_samples=12;s.cycles.sample_clamp_indirect=7.8
    s.cycles.filter_width=1.039;s.cycles.blur_glossy=.184;s.render.motion_blur_shutter=.106
    street=group('01   /   街道基准',(0.,0.,4.22),c=G.ctrl,sz=.713)
    bikes=camera_rig(street)
    stack.palette();stack.build(bikes)
    import cycle_signal
    cycle_signal.build(street)
    lights(street);optics()
    passes.attach(s,True)
    for k,n in [(864,'切入路口'),(867,'直行'),(869,'箭头分裂'),(874,'圆灯启动'),(878,'中灯扫描'),
            (884,'左转'),(888,'第三盏灯'),(890,'切出')]:mark(k,n)
    finish(frame=886)
