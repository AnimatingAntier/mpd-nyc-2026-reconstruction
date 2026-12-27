"""Adjustable edge polish and light fall on the embossed steel blades, shot 37."""
from rig import *
from tower_cells import Nodes, nodegraph
# Width, obliqueness, strength of residual light, position on the sign and peak.
GRAZE={
    'W0':(.635,.198,.129,[(1187,.37),(1203,.414),(1212,.311),(1219,.379),(1225,.523),(1233,.214),(1253,.287)],1.264),
    'W1':(.497,.26,.026,[(1192,.969),(1197,.824),(1202,.571),(1205,.343),(1217,.031),(1233,.063),(1253,.231)],1.143),
    'W2':(.534,.23,.012,[(1197,-.13),(1206,.13),(1217,.052),(1236,-.02),(1253,.075)],1.),
    'W3':(.35,.2,.02,.021,.779),
    'W4':(.47,.12,.019,[(1205,-.71),(1215,.216),(1229,.292),(1253,.236)],1.211),
    'W5':(.5,.15,.018,[(1205,-.651),(1211,-.198),(1217,.216),(1236,.281),(1253,.231)],1.217),
    'W7':(.332,.177,.001,[(1214,.921),(1221,.984),(1234,1.134),(1253,1.061)],.954),
    'W6':(.351,.12,.074,[(1205,-.66),(1216,.099),(1235,.143),(1253,.182)],1.),
    'L1':(.516,.021,.324,.629,1.16),
    'L2':(.482,.021,.089,[(1205,.674),(1226,.162),(1253,.125)],.518),
    'L3':(.457,.201,.118,[(1205,.486),(1226,.745),(1253,.347)],.638),
    'L4':(.429,.11,.044,.32,.453),
    'L5':(.329,.201,.073,.638,.523),
    'R0':(.651,.24,.083,[(1186,1.7),(1214,1.41),(1224,.529),(1234,.322),(1253,.436)],1.671),
    'R1':(.529,-1.422,.017,[(1186,1.89),(1207,1.418),(1213,.516),(1224,.812),(1234,1.098),(1239,1.104),(1246,1.112),(1253,1.201)],1.536),
    'R2':(.659,.198,.013,[(1197,1.61),(1200,.417),(1203,.549),(1206,.653),(1208,.73),(1212,.962),(1215,1.34),(1223,1.98),(1253,1.93)],1.336),
    'R3':(.488,.162,.009,[(1190,1.83),(1195,.637),(1198,.718),(1201,.828),(1204,.962),(1206,1.193),(1213,1.84),(1253,1.98)],1.367),
    'R4':(.431,.083,.021,[(1186,1.72),(1192,1.128),(1195,.918),(1197,1.113),(1201,1.439),(1205,1.741)],.867),
    'R5':(.387,.072,.009,1.273,.55),
    'R6':(.387,.074,.009,1.233,.46)}
def mask(name,root,w,h):
    breadth,tilt,ambient,path,peak=GRAZE.get(name,(.31,.12,.049,.23,.448))
    t=nodegraph('37  ·  '+name+'  /  反光涂层',['间接亮度'])
    node=Nodes(t);op=node.op;N=node.add;L=node.link
    co=N('ShaderNodeTexCoord','原漆定位',-1940,368);co.object=root
    xy=N('ShaderNodeSeparateXYZ','尺寸',-1736,432);L(co.outputs['Object'],xy.inputs[0])
    x=op('DIVIDE',xy.outputs['X'],w,'牌幅',-1527,420)
    v=op('MULTIPLY',xy.outputs['Z'],tilt/h,'斜切',-1527,317)
    x=op('ADD',x,.5,'归一',-1315,421);uv=op('ADD',x,v,'方向',-1090,418)
    if name=='R1':
        uv=op('MINIMUM',uv,1.076,'镍丝转角',-1081,834)
        # A break in the upper shadow picks out the abbreviation on the far end.
        tail=N('ShaderNodeMapRange','留出街名缩写',-1164,1286);tail.interpolation_type='SMOOTHSTEP'
        for j,a in enumerate([x,.632,.856,.012,1.039]):L(a,tail.inputs[j])
        uv=op('MAXIMUM',uv,tail.outputs[0],'局部反射',-777,1054)
    u=node.scalar('高光的重心',path,-1149,706)
    falloff=N('ShaderNodeMapRange','衰减',-433,463);falloff.interpolation_type='SMOOTHSTEP'
    dist=op('ABSOLUTE',op('SUBTRACT',uv,u,'投影',-882,448),None,'离轴',-667,418)
    for j,y in enumerate([dist,breadth*.084,breadth,peak,ambient]):L(y,falloff.inputs[j])
    grain=N('ShaderNodeTexNoise','氧化点',-1524,194)
    L(co.outputs['Object'],grain.inputs[0]);L(73.21,grain.inputs['Scale']);L(3.,grain.inputs['Detail'])
    weight=N('ShaderNodeMapRange','闪斑',-1069,101)
    for j,y in enumerate([grain.outputs['Fac'],.239,.798,.14,1.814]):L(y,weight.inputs[j])
    p=op('MULTIPLY',falloff.outputs[0],weight.outputs[0],'反射率',-147,364)
    if name=='W0':
        # A sliding flag crosses the arrow as the column turns under the light.
        loc=node.scalar('遮扉位置',[(1193,.404),(1198,.636),(1204,.478),(1213,.609),(1224,.767),(1232,.99),(1253,.929)],-1395,-381)
        shade=op('SUBTRACT',x,loc,'挡片相位',-1064,-422)
        sh=op('ABSOLUTE',op('ADD',shade,v,'轮轴投影',-873,-441),None,'扉宽',-672,-441)
        dark=N('ShaderNodeMapRange','挡片柔边',-436,-395)
        for j,y in enumerate([sh,.025,.144,.059,1.]):L(y,dark.inputs[j])
        # The high edge of the shadow falls through the arrow. Both
        # coordinates are taken from the rotating blade, including its relief.
        z=op('DIVIDE',xy.outputs[2],h,'垂直行程',-1445,-832)
        hi=node.scalar('叶片下移',[(1196,-.76),(1202,-.33),(1205,-.164),(1208,.246),(1211,.314),
                        (1214,.261),(1219,.105),(1224,-.193),(1229,-.584)],-1389,-1156)
        top=N('ShaderNodeMapRange','投影软边',-903,-841);top.interpolation_type='SMOOTHSTEP'
        for j,y in enumerate([op('SUBTRACT',z,hi,'掩边',-1114,-851),-.076,.053,.021,1.]):L(y,top.inputs[j])
        x1=N('ShaderNodeMapRange','遮扉行程',-899,-1274);x1.interpolation_type='SMOOTHSTEP'
        for j,y in enumerate([x,.393,.547,1.,.013]):L(y,x1.inputs[j])
        cut=op('MAXIMUM',x1.outputs[0],top.outputs[0],'横向掠过',-571,-788)
        lift=op('ADD',.291,op('MULTIPLY',dark.outputs[0],.709,'透过率',-198,-533),'保底',-3,-466)
        p=op('MULTIPLY',p,op('MULTIPLY',cut,lift,'投影',-208,-757),'阴影',-181,-133)
    out=N('NodeGroupOutput','反光涂层',98,392);L(p,out.inputs[0])
    return t
def varnish(m0,group):
    base=material(m0)
    name=group.name.split('/')[0].strip()+'  /  漆层 '+base.name
    if name in G.m:return G.m[name]
    m=base.copy();m.name=name;G.m[name]=m
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    a=Nodes(m.node_tree);N=a.add;L=a.link
    out=next(n for n in a.tree.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(865,257)
    link=out.inputs['Surface'].links[0];normal=link.from_socket;a.tree.links.remove(link)
    b=N('ShaderNodeGroup','光缝  /  牌体空间',-138,658);b.node_tree=group;b.width=223
    under=N('ShaderNodeBsdfDiffuse','失光面',181,529)
    L((.001,.001,.001,1.),under.inputs[0])
    q=N('ShaderNodeMixShader','回光',471,317)
    L(b.outputs[0],q.inputs[0]);L(under.outputs[0],q.inputs[1]);L(normal,q.inputs[2]);L(q.outputs[0],out.inputs[0])
    return m
