"""Prismatic glass with a squarer cross-section, two silvering bands and
a narrow sodium arc. Local optical falloff remains attached to each fixture."""
from street_forge import *
from tower_cells import Nodes
import street_silver as silver
def shape(b,exponent=.674):
    for q in list(b.shade.children):
        if not q.name.startswith(('Lens','Rib','Retaining lip','Reflector')):continue
        if 'press' not in q.data:
            q.data['press']=exponent
            for v in q.data.vertices:
                x,y,z=v.co
                a=math.atan2(y,x)
                k=(abs(sin(a))**(2./exponent)+abs(cos(a))**(2./exponent))**(-exponent*.5)
                v.co.x*=k;v.co.y*=k
        if q.name.startswith('Lens'):q.scale.x=1.339
        elif q.name.startswith('Rib'):q.scale.x=1.344
def light(b,aperture,edge=.104,flanged=False):
    shape(b,.699 if flanged else .674)
    m=b.glow;sh=bsdf(m);a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
    old=sh.inputs['Emission Color'].links[0].from_socket
    c=N('ShaderNodeTexCoord','玻璃局部坐标',-1638,-435)
    n=N('ShaderNodeSeparateXYZ','玻璃断面',-1417,-459)
    L(c.outputs['Object'],n.inputs[0])
    x=op('ABSOLUTE',op('MULTIPLY',n.outputs['X'],6.329,'横向',-1174,-431),None,'距灯丝',-944,-451)
    y=op('ABSOLUTE',op('MULTIPLY',n.outputs['Y'],6.329,'纵向',-1174,-574),None,'边缘',-944,-541)
    r=op('ADD',x,op('MULTIPLY',y,.27,'边角',-717,-598),'亮边',-474,-484)
    rr=op('MAXIMUM',r,op('MULTIPLY',y,.441,'端点',-474,-619),'发光断面',-238,-441)
    def shift(o,low,high,u,v,label,xp,yp):
        j=N('ShaderNodeMapRange',label,xp,yp);j.interpolation_type='SMOOTHSTEP'
        for i,z in enumerate([o,low,high,u,v]):L(z,j.inputs[i])
        return j.outputs[0]
    aperture=a.scalar('亮起行程   /   灯丝 → 反光片',aperture,-495,-292)
    diff=op('SUBTRACT',aperture,rr,'灯丝预热',-28,-444)
    if flanged:
        mask=shift(diff,-edge,edge,.061,1.,'扩散',185,-387)
        arc=shift(x,.073,.479,1.23,.163,'钠灯管',-712,-821)
        band=shift(x,.477,.659,0.,.416,'银边',-499,-837)
        edge0=shift(x,.726,.931,1.,.051,'遮光片',-249,-821)
        edge1=op('MULTIPLY',band,edge0,'介质反光',-23,-879)
        flange=shift(y,.625,.914,.0,.772,'锥缘反射',-247,-1033)
        t=op('ADD',arc,edge1,'亮度截面',182,-701)
        t=op('ADD',t,flange,'灯箱前缘',365,-796)
    else:
        mask=shift(diff,-edge,edge,.091,1.,'扩散',185,-387)
        arc=shift(x,.134,.591,1.21,.207,'钠灯管',-712,-821)
        band=shift(x,.578,.745,0.,.418,'银边',-499,-837)
        edge0=shift(x,.775,.927,1.,.03,'遮光片',-249,-821)
        edge1=op('MULTIPLY',band,edge0,'介质反光',-23,-879)
        t=op('ADD',arc,edge1,'亮度截面',182,-701)
    u=op('MULTIPLY',mask,t,'束光',414,-488)
    v=op('MULTIPLY',u,old,'晶碗出光',668,-221)
    L(v,sh.inputs['Emission Color']);sh.location=(914,117)
    for q in m.node_tree.nodes:
        if q.type=='OUTPUT_MATERIAL':q.location=(1281,137)
