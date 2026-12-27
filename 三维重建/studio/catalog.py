"""Build the offline guide's static catalogue. No network, movie or external server."""
import json,re,collections
from runenv import *
import registry,proofs,changes
from timeline import CUT,LEAD
R=ART/'review'
NOTES="""四组机械连杆在灯盘下展开。相机对准 16 枚立体字模，字模沿各自的转轴就位，停留两秒后分批回收。引线最后接入地铁口的两盏球灯。
球灯、栅栏、消防栓与悬线各有独立物体。地下灯先亮，红绿小框由物体锚点在相机中的投影定位。
前排 19 台双窗灯箱沿弧轨错落排列。后排 17 个位置中有 9 台灯箱和 8 块折板。吊点、摇臂和灯面分别运动，末段的三束余像跟着行人灯移动。
近墩、两片中墩和后墩依次错开。前后两排横梁从桥塔两侧露出，竖吊杆和扇形斜索掠过亮面。第 5、6 帧短暂停顿，末段加速，掠光从中肋移向基座。
把窄条车灯放在桥面下方，用斜俯角穿过钢梁。可分开调整灯带、结构和相机倾角。
楼梯下先闪出两排平行线，随后插销和三角撑线依次显影。上框、斜撑和落点按不同节拍回闪。探头、楼梯和配电箱的测距框随各自的支点移动，青色标记只亮四帧。
近处栏杆保持虚焦，远处车灯横穿缝隙。焦距、光束宽度和灯光强度共同决定亮斑形状。
切到高机位，地铁口、闸杆和路面共用街区坐标。这里开始的蒸汽模拟连续穿过后面两个切点。
巴士斜向升出地面，底盘附近喷出蒸汽。车窗、车轴和灯箱可以随车体一起运动或单独调整。
用更远的机位交代路口全貌。湿地反射、车下阴影、远楼窗光及红绿读数分别合成。
多个带遮光罩的信号筒固定在横杆上。外壳翻转与 LED 点阵改字分别控制。
霓虹管拼出 NYC。篮球在不同深度越过画幅，逆光只照出球体边缘。
相机正对篮球架。左右两列泛光灯罩与下方的光锥可以分开调整。
侧向观察篮圈和篮网，球体沿各自轨迹经过。点位和细线用相机投影对齐。
用折面构造纸船，在湿地低机位拍摄。纸张起伏、反光和后景虚焦各自独立。
先搭雨棚、金属座椅、灯箱和路沿，再用版面原稿控制站牌内容。
沿用站台几何，在短暂反相时保留细标线的位置。曝光和负片强度有独立动画。
站牌海报与框架分材质。连线依次指向站台与街道，靠右的 MEHDI HADI 署名可以单独修改。
围绕真实支点搭建伸缩杆和关节。改变杆长、俯仰与相机焦点能分别影响运动和虚实。
机械足下压时，关节滚转、碎屑、地面和扬尘分开运动。落点亮度由底光和雾量决定。
车顶灯的壳体与发光单元分开建模。日期由四块点阵拼出，灯牌的角度与车顶反射连动。
车体、四组机械足与碎裂路面分层搭建。大灯光束穿过扬尘后，再叠加 RACHEL BRICKEL 和连线。
四帧反白衔接出租车和自行车。斜扶手和弯灯杆按等距鱼眼投影，负片与高光分开控制。
外转架带着三辆车旋转。一只钢圈从画面左侧贴近鱼眼，在镜内第 21 帧和第 25 帧两次瞬间放大整个画幅。转轴和相机可独立修改。
逆光穿过交叉的车轮。车架、辐条和货架决定投影轮廓，薄雾接住侧面光束。
七辆车在信号架前交错，路灯罩内有独立发光点阵。镜头移动、灯号切换、车架反射和横向错行可分别修改。
侧移机位逐步露出车身、路口标志和阶梯，后面的烟雾随景深展开。下轮支点和上部车架分层控制。
遮光先截断街灯，再压暗车阵。车轮上的高光穿过错行干扰，红绿定位框与署名依次显现。
灯光恢复，车阵从底部支点向上展开。左右阶梯、灯杆、十层薄雾、VALLÉE 和 DUHAMEL 的字形与引线可以分别调整。
车顶探头与点阵标志靠近镜头。车厢饰条、窗框、贴纸和探头支架各有独立对象。
让两根升降杆围绕交叉处开合，电缆下垂。测量弧和两端的绿色方框跟随支点。
从车头斜侧看向车窗，靠灯光和局部反射交代金属车皮、车门及前景遮挡。
在远景同时呈现悬起的车厢、升降架和轨道。车顶光束、404 读数和 BRIAN YOO 分层显示。
灯臂分四排从弯曲的主杆上依次抽出。灯头先露出两点亮光，反光碗随后照亮，越过切点后逐排变暗。
十排弯臂由内向外伸展。沿一根灯杆看，根座、肘弯、灯头和灯丝先后动作，外缘的灯最后亮起。
镜头从轴心拉开，五带螺旋灯架沿不同半径展开。信号箱和路牌从灯前掠过，后排反射杯逐渐亮起。中间有四次短暂停顿。
从上一镜的轴心跳近。前两帧保留正像，第三帧覆上银灰颗粒，第四帧再跳近并反白，接到路牌塔的负片。
七块 GREENE ST 街牌分层转动。板上的波纹控制格点出现和退去，网格朝向跟随画幅。观察 1234 到 1236 帧，方格从边缘退开，露出实体字。
在很浅的景深里拍金属扣件。压铸外壳、咬合件、镀铬边和刮痕由模型及材质共同形成。
天台上空的活动盖板带着探照灯飞过。尾烟用随物体移动的三维网格计算。
切到水塔全景，三座塔、支架、天线与尾烟叠出远近。每条烟迹有自己的模拟窗口。
眼睑盖过虹膜上沿，鼻翼和唇线从阴影中露出。前额翻卷的铜发、颊侧撕边贴纸、悬索和脚手架可以单独调整。
火炬图案分布在多组会转动的街角信号箱上。地面蒸汽、路灯和散景分开控制。
绕到信号箱近处。灯板像素按帧切换火炬图形，横向扫描只作用于发光区域附近。
街牌从侧方转出，火炬灯箱与立杆各有独立轴心。路牌原稿可替换。
掌根连到前臂，指节绕住带槽的火炬柄。前臂、两侧肌腱、袖口和引线各有独立网格。冠上的 25 扇拱窗和 7 道冠芒沿弧线展开，街灯在末段分区熄灭。
机位沿传动轴回拉，斜拉杆带动两侧挡片。轴头的轮廓线、反光杯和发光亮边分开曝光，历史轨迹跨切点保留。
叉架和伸缩反光板分批回收。亮边上移时，旧位置的光迹逐级衰减。字形短暂拖尾，两角的横竖笔画随后扣合成十字。
折板仍在运动，字标和日期依次落稳。左下方的反射、指针影子、标题及两角十字分别收回。
联合署名拆成独立矢量标识和分隔线。可以改位置、大小、角度和透明度。
合作方署名采用多行布局。每项标识有独立 SVG，位置和转场曲线保存在字卡配置里。
支持方署名沿用同一坐标系。分隔线、细字和末段淡出均可以修改。
保留原剪辑末尾的 19 帧黑场。此段只有时间长度，没有可调画面图层。""".splitlines()
def clean(x):return re.sub(r'\s+',' ',x.strip())
def group(x):
    for k,b in enumerate((0,10,17,21,28,32,38,40,45,48,52)):
        if x<=b:return k
def main():
    out=[]
    assert len(NOTES)==len(CUT),(len(NOTES),len(CUT))
    for i,(n,(lo,hi,label)) in enumerate(CUT.items()):
        pick=proofs.hero(n)
        k=proofs.shot_frame(n,pick)
        data=proofs.cue.baseline(n,k)
        base=changes.units(data)
        parts=[{'name':s,'type':changes.KINDS.get(q.get('fx_type'),q.get('fx_type','镜头总控')),
                'params':changes.params(q)} for s,q in base.items() if changes.params(q)]
        d=dict(id=n,label='片头声明' if not i else label,inFrame=lo,outFrame=hi,chapter=group(i),note=NOTES[i],
               stills=[dict(pic=proofs.file(n,f),k=proofs.shot_frame(n,f)) for f in proofs.points(n)],
               layers=parts)
        if i<=48:
            m=changes.read_file(ART/'manifest'/(n+'.json'))
            for key in ['objects','file','keyframes','polygons','placed_polygons','samples','camera','shape_keys']:
                d[key]=m[key]
            d['groups']=[(clean(x['name']),x['count']) for x in m['collections']]
            d['materials']=[clean(x) for x in m['materials']]
            d['code']='studio/'+registry.STAGES[n][0]+'.py' if i else 'opening/stage.py'
            d['function']=registry.STAGES[n][1] if i else '01_Bell_Array'
            if n=='00':
                aux=changes.read_file(ART/'manifest/letterpress/00B.json')
                d['typecase']={k:aux[k] for k in ('objects','file','keyframes','polygons','samples','camera')}
                d['typecase']['print_samples']=56
                d['groups'].extend([('字模 / '+clean(x['name']),x['count']) for x in aux['collections']])
                d['materials'].extend('字模 / '+clean(x) for x in aux['materials'])
            if n=='02':d['code']='studio/walk_drum.py'
            if n=='03':d['code']='studio/bridge_span.py'
            if 22<=i<=28:
                builder=('cycle_lens','cycle_lens','cycle_crest','cycle_crossing','cycle_wide','cycle_wide','cycle_wide')[i-22]
                d['code']='studio/'+builder+'.py'
                d['function']=('build(True)','build(False)','build()','build()','build(26)','build(27)','build(28)')[i-22]
        elif i!=52:
            content=next(t for t in changes.read_file(ART/'comps/credits.json')['slates'] if t['id']==i)
            d['svg']=[x['file'] for x in content['layers'] if x['file']]
            d['code']='studio/cards.py';d['file']='comps/credits.json'
        else:d['code']='studio/timeline.py'
        out.append(d)
    data={'shots':out,'names':changes.LABELS,'qc':None}
    report=ART/'manifest'/'quality.json'
    if report.exists():
        q=changes.read_file(report)
        data['qc']=dict(hash=q['sha256'],bytes=q['bytes'],rate=q['video']['bit_rate'],peak=q['audio']['sample_peak_dBFS'],
                       cuts=q['video']['checked_cuts'],**q['video'].get('metrics',{}))
    text='window.MPD_INDEX='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n'
    (R/'index.js').write_text(text,encoding='utf8')
    print('Catalog',len(out),'segments,',sum(len(q['layers']) for q in out),'groups,',len(text),'characters')
if __name__=='__main__':main()
