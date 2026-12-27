"""Non-destructive parameters for project.py and the offline desktop inspector."""
from runenv import *
import json,math,copy,datetime
from timeline import CUT,LEAD,ORDER,ACTIVE,WIDTH,TOP
import cue,desk
DEFAULT=ART/'comps/overrides.json'
LABELS={'exposure':'曝光 EV','grain':'胶片颗粒','glare':'辉光','haze':'远景雾度','vignette':'暗角','contrast':'对比','negative':'反片','shutter_flash':'快门闪光','lift':'黑位','streaks':'光线拖尾',
    'ink':'字色 / 色号','motes':'尘埃','white':'印白','softness':'柔焦','halation':'泛光','visible':'可见','amount':'强度','width':'宽度','height':'高度','size':'尺寸倍率',
    'u':'横向位置','v':'纵向位置','bu':'终点横向','bv':'终点纵向','rotation':'旋转角','spin':'旋转角','shift_x':'横向偏移','shift_y':'纵向偏移',
    'time_offset':'延迟帧数','stretch_x':'横向缩放','stretch_y':'纵向缩放','glitch':'信号干扰','speed':'速度','w':'宽度','h':'高度','density':'密度','detail':'细节',
    'light':'照度','radius':'半径','soft':'柔度','reach':'长度','spread':'扩散','bloom':'柔光','dissipation':'消散','label':'标签','name_a':'署名前段','name_b':'署名后段',
    'font_h':'字高','tracking':'字间距','aspect':'字宽比例','travel':'路径进度','seed':'随机种子','line_weight':'字重 / 线宽','gap_gain':'空格倍率',
    'slope':'锥度','mask':'遮光','threshold':'阈值','flare':'光斑','halo':'光晕','zoom':'整体缩放','x':'左侧坐标','y':'顶部坐标','blackout':'熄灯','jitter':'抖动','scale':'倍率','bokeh':'散焦',
    'shear':'斜切量','linear_source':'条形光源','stretch':'纵横比','comb':'亮暗交错','protect':'前景保护距离',
    'shift':'位移幅度','bias':'偏移方向','drag':'拖影长度','pitch':'扫描行间距','edge_mix':'边缘混合','bleed':'焦外轮廓扩散','level':'触发亮度','far':'外圈半径'}
KINDS={'cue':'片头','type':'单字','signature':'署名标识','letter':'主标题单字','edgepiece':'边饰与日期','fuse':'组字连线','lockup':'标题总控',
       'target':'目标框','monitor':'监测点','survey':'标记','plot':'轨迹','route':'引线','credit':'署名','pin':'锚点','cross':'十字',
       'vapor':'薄雾','sky':'天空','rooffog':'云层','ripple':'折射','halation':'泛光','shaft':'光束','steam_settings':'体积蒸汽','roof_plume':'烟迹',
       'breakup':'信号破碎','shred':'水平撕裂','readout':'读数','micro':'微型标注','link':'连线','diffusion':'散射','street_reflection':'湿地反射','mosaic':'像素化',
       'silver':'银盐','scanline':'扫描线','beacon':'指示灯','postneg':'底片反相','caliper':'卡尺','aperture':'光圈','register':'套准','meter':'仪表','ticks':'刻度',
       'hoop':'准星','leg_label':'标注','shadows':'阴影','blank':'遮片','caliper_end':'末端',
       'river_air':'桥面体积雾','near_focus':'近景柔焦','line_delay':'横向错行','silver_spread':'金属光晕'}
FIXED={'fx_type','screen_space','frame','scene','name','camera','slot','index','unit','ordinal','keycode','origin','end','depth','link_to','b_x','b_y','b_z','mode','letter','sharpen','patina','window','channel','preset','position'}
KINDS.update({
    'lens_return':'鱼眼钢圈反光','crown_beam':'逆光组总控','crown_fill':'逆光补光','crown_mist':'背光薄雾',
    'crown_rays':'辐条光束','crown_shadow':'轮廓阴影','cross_beam':'路口投光总控','cross_delay':'信号错行',
    'cross_fill':'路口环境光','cross_glare':'灯花总控','cross_halo':'灯罩光晕','cross_shadow':'灯架投影',
    'cycle_box':'跟踪框','cycle_mark':'信号标记','cycle_path':'署名引线','cycle_scan':'扫描读数','cycle_title':'车阵署名',
    'street_delay':'车阵错行','street_echo':'栏杆回波','street_gate':'路灯断光','street_haze':'街面光雾总控',
    'street_silver':'钢圈反射','street_smoke':'动态雾团'})
LABELS.update({
    'accent':'强调色','angle':'角度','arrow':'箭头','band':'条带宽度','black':'压黑','blade':'边缘反光',
    'cold':'冷端','core':'光束中心','count':'数量','cover':'遮挡','cross':'交叉线','cusp':'尖端',
    'decay':'衰减','defocus':'散焦','diameter':'直径','dim':'衰减','distance':'距离','double':'双重扫描',
    'draw_caps':'绘制窄体字','drift':'漂移速度','dropout':'缺笔','early':'前段遮光','echo':'重影',
    'edge':'边界','end_x':'终点横坐标','end_y':'终点纵坐标','fall':'垂直衰减','falloff':'边缘衰减',
    'feather':'羽化','flash':'闪光','fog':'雾量','font':'备用字体','gap':'间隔','head':'光束上端',
    'hot':'亮部','keep':'高光保留','length':'长度','low_light':'暗部响应','mix':'混合比例',
    'near':'近端','oblique':'倾斜','offset':'偏移','offset_x':'横向偏移','offset_y':'纵向偏移',
    'pen':'线宽','pin':'定位点','power':'能量','range_m':'范围（米）','read_x':'采样横坐标','read_y':'采样纵坐标',
    'relight':'复亮','return_gain':'反射增益','reveal':'显现进度','right_x':'右侧横坐标','right_y':'右侧纵坐标',
    'rule':'横线','scale_rays':'光束尺度','scatter':'散射量','shadow':'阴影','sharp':'锐度','shutter':'快门',
    'side':'左右分组','skew':'倾斜量','smoke':'烟雾','spacing':'字距','spark':'闪点','split_x':'切分横坐标',
    'split_y':'切分纵坐标','stairs':'阶梯反光','stem':'竖笔','stride':'采样间距','sweep':'扫描位置',
    'tail':'尾迹','taps':'采样次数','text':'文字','texture':'纹理','tone':'色号','trace':'描边',
    'turbulence':'湍流','turn':'转角','upper':'上部遮光','variation':'起伏','weight':'笔画粗细'})
KINDS.update({
    'turn_light':'旋转灯阵 · 光束与反射','turn_print':'洗印与反白',
    'tower_edge':'路牌掠射光','tower_grain':'网点边缘','tower_credit':'署名字形',
    'tower_mark':'标定点','tower_tick':'柱面刻度','tower_tag':'跟踪框','tower_link':'动态引线'})
LABELS.update({
    'occlusion':'遮光量','spill':'溢光','veil':'灰雾','crush':'反白压缩',
    'subcell':'微格间距','chip':'边缘缺口','dot_gain':'网点增益',
    'beam':'掠射光','rim':'轮廓光','mist':'薄雾','gate':'遮光板','scan':'扫光进度',
    'fill_state':'填充比例','blur':'模糊半径'})
KINDS.update({
    'escape_gate':'消防梯 · 光学总控','fire_pin':'照明位置','fire_throw':'照明与遮挡基点',
    'fire_scope':'测距与读数','fire_link':'追踪引线','pen_trace':'光迹曲线',
    'spill_way':'轴头反光','nickel':'近景反光圈','press_gate':'机械阵列 · 光学总控'})
LABELS.update({
    'fade':'第一道余光','memory':'余光帧数','loss':'余光递减倍率','filled':'闭合填充',
    'arc':'霓虹','filament':'应急灯','film':'镜片柔光','links':'动态引线','metal':'钢材与电箱',
    'penumbra':'半影宽度','readout_focus':'读数柔焦','readouts':'跟踪框与文字','wires':'辅助线',
    'src':'起点标识','dest':'终点标识','box':'轮廓宽度','dash':'短划长度','dial':'指针位置',
    'display':'显示强度','dx':'水平偏移（像素）','dy':'垂直偏移（像素）','fault':'错行量',
    'left':'左角标','right':'右角标','letters':'字符阶段','mark':'中心记号','paper':'灰白模式',
    'shade':'框底密度','spot':'引导三角','tint':'色彩强度','grate':'梯板反光',
    'hood':'托架阴影','weather':'磨损与曝光纹理','style':'线条类型','afterglow':'余光强度',
    'cove':'近端反射','diffusion':'散射','handoff':'转场比例','return_light':'回光',
    'specular':'镜面反光','slats':'遮片','scoops':'反光杯','shaft':'轴身曝光','body':'字面',
    'target':'十字亮度','tag':'编号显影','point_size':'端点直径倍率',
    'gain':'光迹增益','ghost_width':'余光线宽倍率','falloff':'纵向衰减',
    'precursor':'先导字形','register':'套准线','magnify':'放大倍率'})
KINDS.update({
    'lamp_drags':'信号灯 · 局部拖影','walk_lens':'信号灯 · 景深与泛光','chased_alloy':'铜像 · 颗粒与反光',
    'time_gate':'重影 · 快门与亮边','rack_stop':'传动轴 · 测光点','iris_hub':'光圈 · 投影中心','yoke_hub':'叉架 · 投影中心'})
LABELS.update({
    'echo_gain':'重影强度','echo_decay':'重影衰减','echo_span':'历史采样帧数','letter_memory':'字形重影','line_drag':'笔画拖尾',
    'upper_lamp':'上方反光','lower_lamp':'下方反光','shaft_lips':'轴头亮边','vanes':'遮片亮边','yoke_sheen':'叉架反光',
    'rod_trails':'连杆拖尾','opening':'透光量','corners':'两角十字','iris_gain':'光圈反光',
    'feather':'柔焦半径','hot':'灯罩泛光','direction':'扫描方向','grain_air':'远景颗粒','grain_metal':'铜像颗粒',
    'grind':'铜面纹理','tonal':'局部层次','radial':'收尾变焦','wear':'字面磨损'})
# Display names only. The stable parameter keys remain valid in saved overrides.
KINDS.update({'punch':'片名 · 止点','glass_wake':'街口 · 折射与拖光','crossing_lens':'街口 · 景深分区'})
LABELS.update({
    'advect':'烟流推进','street_backlight':'街道背光','street_settle':'贴地沉降','curb_drag':'路缘阻力',
    'front_blur':'前景柔焦','road_blur':'路面柔焦','window_blur':'窗光柔焦','lamp_return':'灯光回映',
    'glint':'镜面闪光','glint_u':'闪光横向位置','glint_w':'闪光宽度','top':'上沿位置',
    'glass_wake':'玻璃残像','chrome':'镀铬反光','front':'前景亮度','west':'左侧区域','prism':'棱镜散射',
    'refraction':'折射强度','scale_noise':'扰动尺度','splash':'飞溅','stand_hold':'立杆残留','streak':'条状高光','wake':'尾迹',
    'cloud2':'第二层云量','cloud3':'第三层云量','use_coverage':'使用物体覆盖率',
    'u2':'第二层横坐标','v2':'第二层纵坐标','w2':'第二层宽度','h2':'第二层高度',
    'u3':'第三层横坐标','v3':'第三层纵坐标','w3':'第三层宽度','h3':'第三层高度',
    'between':'字间距','bold_width':'粗体宽度','thin_width':'细体宽度','cap_height':'大写字高','pull':'拉伸','smear':'拖影',
    'role':'标记类别','slide_x':'横向滑动','slide_y':'纵向滑动','symbol_scale':'标记大小','timing':'时间倍率',
    'instrument':'仪表标记','font_px':'字号（像素）','track':'跟踪','triangle':'三角标','arrow_phase':'箭头相位',
    'pip':'点标','cue':'起始帧','aux':'附加文字','extend':'引线延伸',
    'bounce':'回弹位置','face':'端面宽度','contact':'触点','clevis':'叉接拉杆','grit':'表面颗粒','spindles':'轴杆',
    'brass':'金属反光','die_open':'开合行程','die_teeth':'齿面光泽','escapement':'擒纵机构','field_grain':'背景颗粒',
    'fresnel':'掠射反光','iris_hold':'光圈停留','recoil':'回缩','return_vane':'回程叶片','shield':'遮光板','skirt':'下缘'
})

def stamp():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
def read_file(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def when(i):
    return '%02d:%02d:%02d:%02d'%(i//86400,i//1440%60,i//24%60,i%24)
def units(meta):
    d={'':{k:v for k,v in meta.items() if k not in FIXED and isinstance(v,(int,float,bool))}}
    for el in meta['fx']:
        if el.get('fx_type') in ('steam','roof_jet'):continue
        d[el['name']]=el.copy()
        d[el['name']].setdefault('visible',True)
        if el.get('fx_type')=='pen_trace':
            # Optional lens-space trims are evaluated after the projection.
            row=d[el['name']]
            for name,base in [('dx',0.),('dy',0.),('gain',1.),('falloff',0.)]:
                row.setdefault(name,base)
            if el.get('memory',0):row.setdefault('ghost_width',.953)
    return d
def params(d):
    order=['amount','exposure','visible','contrast','grain','glare','white','label','name_a','name_b','shift_x','shift_y','size','u','v','x','y','width','height','time_offset','spin','rotation']
    t=d.get('fx_type')
    omit={
        'lamp_drags':{'lane','scale','h'},'walk_lens':{'u','v','scale','seed'},'chased_alloy':{'u','v','scale'},
        'rack_stop':{'rank','bank','scale'},'iris_hub':{'bay','scale','gauge'},'yoke_hub':{'scale','side'},
        'fire_throw':{'u','v','role','scale','amount'},'fire_pin':{'scale','role','amount'},
        'escape_gate':{'u','v','scale'},'fire_scope':{'role','ink'},
        'pen_trace':{'gate_u','gate_v','register','scale'},'fire_link':{'scale','u','v','bu','bv'},
        'spill_way':{'rank','bank','scale'},'nickel':{'scale'},'press_gate':{'u','v','scale'}
    }.get(t,())
    return sorted([k for k,v in d.items() if k not in FIXED and k not in omit and isinstance(v,(str,float,int,bool))],
                key=lambda k:(order.index(k) if k in order else 100,k))
def target(cfg,n,obj,create=False):
    if create:
        sh=cfg.setdefault(n,{})
        return sh.setdefault('objects',{}).setdefault(obj,{}) if obj else sh.setdefault('scene',{})
    sh=cfg.get(n,{})
    return sh.get('objects',{}).get(obj,{}) if obj else sh.get('scene',{})
def typed(source,val):
    if isinstance(source,str):return str(val)
    if isinstance(source,bool):
        s=str(val).strip().lower()
        if s in ('1','true','yes','是','开'):return True
        if s in ('0','false','no','否','关'):return False
        raise ValueError('开关请填 1 或 0')
    v=float(val)
    if not math.isfinite(v) or abs(v)>1.e6:raise ValueError('数值过大或不是有限数值')
    if type(source) is int:return int(round(v))
    return v
def param_state(cfg,n,obj,param):
    d=target(cfg,n,obj)
    for op in ['','+','*']:
        if op+param in d:return op,d[op+param]
    return '',None
def limit(key,val):
    if isinstance(val,str):return
    if key in ('width','height','size','w','h','font_h','radius','line_weight','stretch_x','stretch_y','spread') and val<=0:
        raise ValueError('尺寸需大于 0，隐藏元素请改可见性')
    if key=='echo_span' and not 0<=val<=8:raise ValueError('历史采样应在 0 到 8 帧之间')
    if key in ('echo_gain','letter_memory','line_drag','echo_decay','iris_gain') and val<0:raise ValueError('重影倍率与亮度不能为负值')
    if key=='memory' and not 0<=val<=8:raise ValueError('余光帧数应在 0 到 8 之间')
    if key in ('gain','ghost_width') and not 0<=val<=12:raise ValueError('光迹增益、余光线宽倍率应在 0 到 12 之间')
    if key=='exposure' and abs(val)>16:raise ValueError('请在 ±16 EV 范围内设置曝光')
    if key in ('u','v','bu','bv') and abs(val)>10:raise ValueError('投影坐标通常在 0 到 1 之间')
    if key in ('shift_x','shift_y','x','y') and abs(val)>16000:raise ValueError('位置超出可用范围')
    if key in ('spin','rotation') and abs(val)>7200:raise ValueError('请检查旋转角')
    if key in ('amount','glare','grain','contrast','light','density','white','halation','softness','ink') and not 0<=val<=20:raise ValueError('请使用 0 到 20 之间的值')
    if key in ('size','stretch_x','stretch_y','line_weight') and val>8:raise ValueError('请使用不超过 8 的倍率')
    if key in ('width','height') and val>8192:raise ValueError('请检查尺寸')
class Changes:
    def __init__(self,path=DEFAULT):
        self.path=Path(path);self.undo=[];self.reload()
    def reload(self):
        self.committed=read_file(self.path);self.active=copy.deepcopy(self.committed)
        self.stamp=self.path.stat().st_mtime_ns;self.undo.clear()
    @property
    def dirty(self):return self.committed!=self.active
    def save(self):
        if not self.dirty:return
        if self.stamp!=self.path.stat().st_mtime_ns:raise RuntimeError('外部程序改过配置，先重新载入')
        dest=self.path.parent/'history'/(self.path.stem+'_'+stamp()+'.json')
        dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(self.path,dest)
        temp=self.path.with_suffix('.writing')
        temp.write_text(json.dumps(self.active,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        os.replace(temp,self.path)
        self.stamp=self.path.stat().st_mtime_ns;self.committed=copy.deepcopy(self.active)
    def checkpoint(self):
        self.undo.append(copy.deepcopy(self.active));self.undo=self.undo[-50:]
    def rewind(self):
        if self.undo:self.active=self.undo.pop()
    def change(self,n,obj,prop,base,value,frame,op='',kind='fixed'):
        if op not in ('','+','*'):raise ValueError(op)
        if (type(base) in (bool,str) or prop in ('ink','seed','time_offset') and type(base) is int) and op:
            raise ValueError('文字、色号和开关请用固定替换')
        if kind=='linear' and type(base) not in (float,):raise ValueError('整数、开关与文本请用保持关键帧')
        val=typed(base,value) if op=='' else typed(1.,value)
        value_now=val if op=='' else base+val if op=='+' else base*val
        limit(prop,value_now)
        current,old=param_state(self.active,n,obj,prop)
        if kind!='fixed':
            table=dict(old['keys']) if current==op and isinstance(old,dict) and 'keys' in old else {}
            table[frame]=val
            val={'keys':[[t,table[t]] for t in sorted(table)],'hold':kind=='step'}
        self.checkpoint();d=target(self.active,n,obj,True)
        for other in ('','+','*'):d.pop(other+prop,None)
        d[op+prop]=val
    def clear(self,n,obj,prop,frame=None):
        op,v=param_state(self.active,n,obj,prop)
        if v is None:return
        self.checkpoint();d=target(self.active,n,obj)
        if frame is not None and isinstance(v,dict):
            v['keys']=[a for a in v['keys'] if a[0]!=frame]
            if v['keys']:return
        d.pop(op+prop,None)
        if obj and not d:self.active[n]['objects'].pop(obj,None)
    def rollback_object(self,n,obj):
        if not target(self.active,n,obj):return
        self.checkpoint()
        if obj:self.active[n].get('objects',{}).pop(obj,None)
        else:self.active[n]['scene']={}
