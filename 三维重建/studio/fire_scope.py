"""05 • Object-space trackers, range marks and independent readouts."""
from rig import *
from fire_set import pick
from rack_drive import smooth_keys
from fire_pens import pulse

def hold(*steps):
    a={};prev=None
    for f,v in steps:
        if prev is not None and f-1 not in a:a[f-1]=prev
        a[f]=v;prev=v
    return sorted(a.items())
def tab(*times):
    return hold(*[(f,k%2) for k,f in enumerate(times)])
def cells(o,**atts):
    for key,value in atts.items():
        if isinstance(value,list):custom(o,key,*value)
        else:prop(o,key,value)
    return o
def sensors(S):
    """All position references are measured at layout time. The final
    positions follow articulated XYZ joints via the evaluated camera.
    Short stepped offsets follow individual relay closures, not a global jitter.
    """
    section('32    ·    跟踪点与测距    /    Tracking')
    joints={}
    def node(role,label,handles,parent=None,y=0.,**kwargs):
        rows=[]
        for f,x,v in handles:
            atframe(f)
            m=parent.matrix_world.copy() if parent else Matrix.Identity(4)
            point=pick(f,x,v,Y=m.translation.y+y)
            rows.append((f,m.inverted()@point))
        o=group(label,p=parent,sz=.033)
        props=dict(fx_type='fire_scope',role=role,amount=1.,ink=1,width=42.,size=1.,box=1.,
                   mark=1.,dx=0.,dy=0.,dial=0.,display=1.,weight=1.)
        props.update(kwargs)
        loc(o,*rows);smooth_keys(o);cells(o,**props)
        joints[role]=o
        return o
    node('stair','01 · 楼梯高度',[(187,984,330),(191,978,343),(195,974,356),(199,971,365),
          (202,968,372),(205,966,380),(210,962,391),(216,957,399),(220,954,403),
          (221,949,404),(225,946,408),(226,940,409),(230,936,412),(231,931,412),
          (234,926,412),(235,921,412),(239,917,413)],S.handrail,.026,
        amount=tab(187,189),width=[(189,51),(195,55),(201,57),(208,59),(217,61),(239,63)],
        text='STAIRS.|HEIGHT|APR_55M',letters=hold((189,1),(192,2),(196,3),(200,4),(204,0),(206,4),(208,0),(215,4)),
        box=tab(187,195,198,201),mark=tab(187,192,196,205),tone=hold((187,1),(211,3),(215,1)),
        chip=hold((187,0),(197,.48),(199,.74),(200,.89),(201,1)),dash=hold((187,0),(195,.49),(199,.87),(200,1.)),
        left=tab(187,189,196,204,211,215,221,223,226,233),right=tab(187,189,192,196,204,210,221,228),
        shade=hold((187,0),(208,1),(221,0),(235,.67)),dial=[(187,32),(192,10),(195,17),(204,6),(211,24),(221,52),(232,31),(239,56)])
    node('mezz','02 · 远端高度',[(187,596,389),(191,585,354),(195,578,325),(199,571,304),
          (204,564,280),(210,558,257),(214,560,245),(216,564,237),(220,562,227),(221,568,220),
          (225,566,215),(227,569,212),(230,567,210),(231,572,212),(239,570,214)],S.west,.002,
        amount=tab(187,189),width=[(189,31),(195,35),(202,39),(239,40)],text='33m',
        letters=hold((187,0),(194,1),(197,2),(201,3)),box=tab(187,193),
        chip=hold((187,0.),(195,.581),(197,.786),(198,.846),(200,1)),dial=[(189,10),(195,-9),(207,54),(223,10),(239,54)])
    node('subway','03 · 地铁标高',[(187,88,579),(192,77,552),(195,70,534),(199,58,518),
          (204,56,494),(208,55,484),(211,54,483),(215,57,479),(220,60,477),(222,66,473),
          (225,67,472),(227,72,473),(230,72,473),(234,67,477),(239,66,477)],None,3.379,
          amount=tab(187,193),width=[(187,19),(195,23),(202,28),(216,30),(239,31)],text='SUBWAY|_ST.0M',
          box=tab(187,197),letters=hold((187,0),(195,1),(198,2),(201,3),(203,4)))
    node('low','04 · 下层标高',[(187,111,592),(193,95,558),(196,87,552),(199,85,544),
         (204,83,526),(208,78,512),(211,68,505),(216,70,498),(221,74,492),(222,75,493),
         (223,77,502),(228,78,501),(229,90,501),(234,90,501),(235,85,506),(239,85,506)],None,2.849,
          amount=tab(187,194),mark=tab(187,195),width=[(189,19),(195,23),(199,30),(216,31),(239,32)],
          text='10m',letters=hold((187,0),(195,1),(199,2),(203,3)),dial=[(190,21),(208,-13),(224,16),(239,8)])
    node('cam22','05 · 低位监视器',[(187,801,250),(190,794,237),(195,782,216),(199,775,197),
         (205,765,174),(211,756,161),(216,748,153),(221,740,149),(227,733,144),(233,728,141),(239,725,140)],
         S.c1.parent.parent,-.08,amount=tab(187,190),ink=2,width=[(187,36),(195,38),(208,40),(232,41)],
         text='CAM_SURV|_22_NYC',letters=hold((187,0),(190,1),(194,2),(198,3),(201,4),(215,0),(222,4)),
         box=tab(187,200,204,206),spot=tab(187,198,199,207),paper=tab(187,205,208,222,225,230,233),
         dial=[(187,31),(196,47),(202,41),(208,55),(215,35),(224,59),(232,32),(239,51)])
    node('cam44','06 · 高位监视器',[(187,888,153),(194,891,116),(198,896,94),(202,899,71),
          (206,902,57),(212,903,42),(217,902,30),(222,901,19),(229,900,9),(239,898,-3)],
         S.c2.parent.parent,.07,amount=tab(187,194),ink=2,width=[(190,39),(197,41),(208,43),(232,46)],
         text='CAM_SURV|_44_NYC',letters=hold((187,0),(194,1),(198,2),(201,3),(205,4)),
         box=tab(187,204),spot=tab(187,198),paper=tab(187,209,212,226,229,234,237),
         mark=hold((187,.0),(194,.97),(199,.0),(202,.327),(204,.83),(207,.0),(209,1.)),
         cross=tab(187,199),dial=[(187,31),(195,43),(202,33),(216,49),(227,38),(239,51)])
    node('danger','07 · 高压警告',[(187,1659,620),(191,1690,626),(195,1721,637),(199,1739,644),(204,1752,648),
           (209,1746,648),(213,1736,644),(216,1732,644),(217,1724,646),(223,1716,641),
           (228,1709,641),(230,1711,642),(234,1705,642),(235,1710,648),(239,1704,649)],S.cab,-.189,
         width=hold((187,28),(192,49),(195,57),(199,60),(204,62),(215,64),(225,65),(231,67)),
         ink=2,text='DNGR|HIGH_VOLT|DEATH',letters=hold((187,1),(191,2),(193,3),(195,4),(199,5)),
         target=hold((187,0.),(207,.96),(208,.44),(211,.97),(213,.551),(223,.0)),
         tag=hold((187,.0),(193,.71),(196,.777),(204,.894),(208,.981),(213,.862),(228,.737),(235,.614)),
         point_size=hold((187,.0),(193,.62),(205,.737),(210,.87),(212,1.12),(213,1.607),(214,.97),(218,.593),(223,.427)),
         box=tab(187,190),mark=tab(187,196,199,202,211,213,229,232),
         tint=hold((187,.814),(205,.139),(207,.153),(208,.889),(213,.993),(223,.923),(226,.777),(232,.799),(235,.131),(238,.922)),
         paper=tab(187,205,213,235),spot=tab(187,193),fault=tab(186,187,200,221,225),
         cross=hold((187,1),(207,.0),(223,1),(235,.721),(238,1)),
         dial=[(187,3),(196,46),(202,52),(209,37),(222,51),(225,38),(239,47)])
    node('seal','08 · 变压器检修签',[(187,1434,414),(195,1491,435),(200,1510,439),(204,1521,440),
         (208,1521,440),(211,1517,439),(216,1507,437),(220,1497,432),(222,1493,431),(223,1487,426),
         (229,1470,420),(231,1462,416),(235,1453,414),(239,1446,414)],S.cab,-.17,
         amount=tab(187,202),ink=2,width=[(197,39),(207,42),(216,44),(226,46),(239,46)],
         mark=hold((187,.01),(202,.749),(204,.94),(206,.76),(207,.981),(209,.601),(210,.93),(211,.921),(212,1)),
         dial=[(202,3.),(212,49.),(219,71.),(225,78.),(231,103.),(239,132.)])

    # Five monitoring ticks under the front beam. Unlike the rear scale
    # they are in the camera solve and move relative to the red cross.
    for j,(a,b,cut,print_at) in enumerate([(1055,661,198,218),(1119,699,204,0),
          (1209,737,196,207),(1282,770,201,0),(1369,802,187,194)]):
        points=[]
        for f,dx,dy in [(187,11,191),(192,24,152),(199,37,84),(203,43,79),(208,42,59),
              (214,35,42),(219,29,29),(225,21,18),(231,11,9),(239,0,0)]:
            points.append((f,a+dx+(4-j)*(239-f)*.148,b-dy*(1.-.05*(4-j))))
        node('tick%d'%j,'标尺 · %d'%(j+4),points,S.front,.086,amount=tab(186,cut),
             text='st.0%d'%(j+4) if print_at else '',side=-1,letters=hold((186,0),(print_at,1),(print_at+3,3),
                       (print_at+6,5)) if print_at else 0)
    for j,(x,z,cut,txt,print_at) in enumerate([(324,428,187,'st.01',207),(343,475,201,'',0),
            (366,521,191,'st.02',195),(385,559,205,'',0)]):
        o=group('固定标尺 · %d'%(j+1),(x/1920.,z/867.,0.),sz=.023)
        cells(o,fx_type='fire_scope',screen_space=1,role='rear%d'%j,
            amount=tab(186,cut),text=txt,side=1,
            letters=hold((186,0),(print_at,1),(print_at+3,2),(print_at+6,3),
                    (print_at+9,4),(print_at+12,5)) if txt else 0)
    # Link endpoints are actual object selectors. Moving any node carries
    # the corresponding side of its line. Independent trim and arrow phases.
    section('33    ·    测量连线    /    Connections')
    for title,aa,bb,show,arrow,phase,trim,d in [
        ('地铁 → 楼梯','subway','stair',195,0,0.,1.,.592),
        ('西楼 → 楼梯','mezz','stair',192,0,0.,hold((187,.41),(194,.72),(198,.98),(201,1.)),.65),
        ('楼梯 → 配电箱','stair','danger',197,1,hold((187,.397),(199,.411),(205,.401),(217,.394)),hold((187,.208),(200,.39),(204,.675),(206,.891),(209,1.)),.643),
        ('楼梯 → 上探头','stair','cam44',197,1,hold((187,.543),(205,.565),(213,.581),(226,.577)),hold((187,.09),(201,.36),(202,.681),(206,1.)),.61)]:
        o=group(title,p=joints[aa],sz=.017)
        o['link_to']=joints[bb]
        cells(o,fx_type='fire_link',src=aa,dest=bb,b_x=0.,b_y=0.,b_z=0.,
            amount=tab(187,show),travel=trim,arrow=arrow,dial=phase,width=d,
            flash=tab(187,198 if bb=='cam44' else 199) if arrow else 0.)
