"""34 · Narrow lower bounce and a travelling reflection on the outside of each bend."""
from street_forge import *
import street_silver as silver
from tower_cells import Nodes
def cast_lamp(b,row):
    """Broad tapered yoke at the base, with a low rolled flange around the lens.
    Casting, insulator and bowl have different origins but share the pivot."""
    name='34    /    锥形钠灯压壳'
    if name not in G.mesh:
        # x, half-width, crown height, underside. The bulb is mounted from below.
        form=[(-.442,.061,.041,-.041),(-.421,.077,.054,-.047),(-.409,.083,.062,-.069),
              (-.331,.111,.067,-.082),(-.248,.137,.071,-.087),(-.169,.161,.074,-.083),
              (-.105,.184,.078,-.069),(-.051,.198,.09,-.064),(.036,.208,.101,-.058),
              (.169,.211,.108,-.056),(.278,.193,.096,-.053),(.335,.165,.081,-.048),
              (.388,.112,.063,-.041),(.409,.069,.051,-.031),(.418,.003,.021,-.006)]
        vs=[];faces=[];N=32
        for i,(x,r,top,lower) in enumerate(form):
            for j in range(N):
                t=math.tau*j/N
                side=math.copysign(abs(cos(t))**.69,cos(t))
                h=math.copysign(abs(sin(t))**.619,sin(t))
                vs.append((x,r*side,.5*(top+lower)+.5*h*(top-lower)))
                if i:
                    u=i*N;k=(j+1)%N
                    faces.append((u-N+j,u-N+k,u+k,u+j))
        faces.extend([tuple(range(N-1,-1,-1)),tuple(range(len(vs)-N,len(vs)))])
        G.mesh[name]=meshdata(name,vs,faces,CASE,smooth='sides')
    for q in list(b.shade.children):
        if q.name.startswith('Shell'):
            q.data=G.mesh[name]
        if q.name.startswith('Latch'):
            q.scale*=.533
        if q.name.startswith('Opal cap') or q.name.startswith('Photo eye'):
            q.scale*=.651;q.location.z*=.864
        if q.name.startswith(('Reflector','Retaining lip','Rib','Lens')):
            q.scale.y*=.973
            q.location.x+=.006
    b.shade.scale.z=.831 if row<5 else .795
    lip=rod('壳尾分缝',(-.409,-.049,-.047),(-.135,-.126,-.066),.0047,'穿线杆  /  釉质',8,b.shade)
    lid=rod('灯背铸边',(-.349,.087,-.061),(-.127,.147,-.058),.0055,'亮镍  /  抱箍',8,b.shade)
    silver.response(lip,.092)
    silver.response(lid,.288)
def optics():
    # The tap is on an analytic light field. Normal and height belong to each
    # evaluated tube; the frame never receives an overlaid outline.
    m=material('长臂  /  侧反光')
    b=bsdf(m);a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
    c=N('ShaderNodeTexCoord','沿逆光方向',-1537,-1650)
    uv=N('ShaderNodeSeparateXYZ','相机视野',-1289,-1622)
    L(c.outputs['Window'],uv.inputs[0])
    x,y,_=uv.outputs
    shift=a.scalar('扫过杆面',[(1128,.033),(1132,.061),(1136,.231),(1140,.289),(1143,.346)],-1494,-2005)
    plane=op('ADD',op('MULTIPLY',x,.467,'照射斜率',-1036,-1601),y,'斜向距离',-828,-1602)
    fn=op('MULTIPLY',x,27.31,'相位',-1038,-1811)
    roll=op('MULTIPLY',shift,11.317,'光带位移',-1036,-1969)
    phase=op('SINE',op('ADD',fn,roll,'行程',-826,-1877),None,'曲率亮度',-597,-1895)
    rough=op('ADD',op('MULTIPLY',phase,.371,'波高',-374,-1901),1.,'反光系数',-179,-1908)
    line=N('ShaderNodeMapRange','箱体上缘',-546,-1606);line.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([plane,.601,1.069,.311,1.711]):L(v,line.inputs[j])
    q=op('MULTIPLY',rough,line.outputs[0],'扫光',67,-1734)
    n=m.node_tree.nodes['聚光边界']
    n.inputs[1].default_value=.761;n.inputs[2].default_value=.964;n.inputs[3].default_value=.061
    src=b.inputs['Emission Color'].links[0].from_socket
    slit=op('MULTIPLY',src,q,'镀层',263,-1087)
    # The shallow arcs crossing below the lit heads receive a second strip.
    # Its specular lobe follows the bent surface, not a line on the composition.
    geo=N('ShaderNodeNewGeometry','弯管反射',-1463,-2357)
    dot=N('ShaderNodeVectorMath','第二排条灯',-1216,-2313);dot.operation='DOT_PRODUCT'
    L(geo.outputs['Normal'],dot.inputs[0]);L((-.061,-.746,.663),dot.inputs[1])
    spec=N('ShaderNodeMapRange','狭长亮边',-1003,-2307);spec.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([dot.outputs['Value'],.824,.98,.073,1.673]):L(v,spec.inputs[j])
    band=N('ShaderNodeMapRange','左侧亮度',-759,-2367);band.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([x,.279,.617,.987,.259]):L(v,band.inputs[j])
    flash=op('MULTIPLY',op('MULTIPLY',spec.outputs[0],band.outputs[0],'弧线',-433,-2361),
             m.node_tree.nodes['强度'].outputs[0],'反射率',-91,-2249)
    L(op('ADD',slit,flash,'折臂侧光',492,-1012),b.inputs['Emission Color'])
    for nm in ('短臂粗钢','长臂  /  侧反光','灯头  /  镀锌反射','支点轴承'):
        m=material(nm);b=bsdf(m)
        for link in list(b.inputs['Base Color'].links):m.node_tree.links.remove(link)
        b.inputs['Base Color'].default_value=rgb(.07 if nm.startswith('灯头') else .067 if nm.startswith('短臂') else .099)
        b.inputs['Metallic'].default_value=.307
        b.inputs['Specular IOR Level'].default_value=.178
        b.inputs['Roughness'].default_value=.273
    shell=bsdf('灯头  /  镀锌反射')
    shell.inputs['Emission Strength'].default_value=1.133
    m=material('灯头  /  镀锌反射')
    a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
    n=N('ShaderNodeTexCoord','罩壳位置',-1340,-1447)
    s=N('ShaderNodeSeparateXYZ','罩壳内外',-1093,-1441)
    L(n.outputs['Object'],s.inputs[0])
    x=s.outputs[0];y=s.outputs[1]
    edge=op('ABSOLUTE',y,None,'压边',-881,-1512)
    ramp=N('ShaderNodeMapRange','护沿',-624,-1481)
    for j,v in enumerate([edge,.072,.188,.641,1.826]):L(v,ramp.inputs[j])
    mul=op('MULTIPLY',shell.inputs['Emission Color'].links[0].from_socket,ramp.outputs[0],'折边反射',-239,-1278)
    lip=N('ShaderNodeMapRange','玻璃前缘',-777,-1963);lip.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([x,-.381,.082,.703,1.4]):L(v,lip.inputs[j])
    slope=op('MULTIPLY',mul,lip.outputs[0],'铸铝过渡',90,-1137)
    L(slope,shell.inputs['Emission Color'])
def exposure(row,i,t,age,f,on):
    if row==9: # last row: the tips reflect a point and a crescent before they open
        return (val([(0.,.011),(.026,.051),(.121,.414),(.29,.681),(.611,.911),(1.,1.179)],on),
                val([(.0,.011),(.011,.016),(.043,.129),(.24,.641),(.48,2.467),(.77,4.621),(.966,8.139)],on))
    if row in (5,6,7,8):
        iris=val([(0.,.018),(.126,.316),(.284,.586),(.54,.904),(.779,1.061),(1.,1.221)],on)
        energy=val([(0.,.026),(.114,.328),(.298,1.717),(.529,3.971),(.76,8.21),(1.,12.37)],on)
        return iris,energy
    return None
def contact(a,shell,row,i,t):
    hp=[];edge=[]
    for f,r in shell:
        h=math.exp(-((f-1130.8-.247*i-2.417*(row-4))/1.861)**2)
        spec= .28+.72*max(.0,math.cos(.484*i+.196*(f-1128.)-row))**3
        glow=smooth(1128.,1142.,f)
        e=(r+.211*h+.067*glow)*(.211+.971*spec)
        if row==9:e+=.797*glow*(1.-t)**3
        hp.append((f,e*.294));edge.append((f,e*.71))
    silver.accent(a.shade,'Retaining lip','亮镍  /  抱箍',edge)
    silver.response(silver.assign(a.coupling,'穿线杆  /  釉质'),hp)
    # Double highlights from two real contact screws. They remain very small.
    if row>=4:
        if row==9:
            # The cabinet and the bowl reflect the rim separately.
            edge0=bsdf(a.glow)
            edge0.inputs['Base Color'].default_value=rgb(.027)
            edge0.inputs['Roughness'].default_value=.312
            edge0.inputs['Metallic'].default_value=.23
            edge0.inputs['Specular IOR Level'].default_value=.182
            if i<=8:
                for obj in a.shade.children:
                    if obj.name.startswith(('Drain','Neck','Fastener','Service lid','Latch','Opal cap')):
                        silver.assign(obj,'灯阵暗部')
        m=emit('引线反射 '+a.name,.017,.027,.189,.333)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        power(m,*[(f,r*26.46+(5.43 if row==9 else 3.62))for f,r in edge])
        for s in (-1,1):cyl('灯芯电极',(.127+s*.021,.006,-.146),.0119,.004,m,10,a.shade,b=.001)

def feather(a,j,i,t,keys):
    # Slightly flatter lens. The lamp sockets are repolished along the leading edge.
    from street_glass import shape
    shape(a,.772)
    # Keep the crimp dark, then let a thin glint run from the neck to the bulb.
    lip=rod('镍带 '+a.name,(-.379,-.044,-.039),(-.203,-.094,-.051),.0081,'亮镍  /  抱箍',9,a.shade)
    e=[];root=[]
    for f,g in keys:
        fl=math.exp(-((f-1129.11-.386*i-1.867*(j-4))/2.33)**2)
        lobe=.5+.5*math.sin(.514*i+.687*j+.61*(f-1128.))
        if j>=7:fl=math.exp(-((f-1138.41-.317*i)/3.91)**2)
        e.append((f,(.071+g*1.874+3.841*fl)*(.317+.716*lobe)))
        w=math.exp(-((i-1.173*(f-1126.38-1.113*j))/3.41)**2)
        root.append((f,(.024+.123*g+1.071*w)*(.517+.629*lobe)))
    silver.response(lip,e)
    crest=rod('迎光侧棱',(-.329,-.061,.029),(-.116,-.157,.031),.0059,'亮镍  /  抱箍',8,a.shade)
    silver.response(crest,[(f,.097+2.476*rise)for f,rise in e])
    if j>=7:
        band=cyl('灯颈分光带',(-.339,0.,.0),.074,.0191,'亮镍  /  抱箍',22,a.shade,(0.,90.,0.))
        silver.response(band,[(f,.071+3.271*rise)for f,rise in e])
    silver.response(silver.assign(a.root,'亮镍  /  抱箍'),[(f,v*.441)for f,v in root])
    tor=next((z for z in a.root.children if z.name.startswith('锁紧圈')),None)
    if tor:silver.response(silver.assign(tor,'亮镍  /  抱箍'),root)
    if j<6:
        strip=box('底面掠射',(-.186,-.025,-.053),(.223,.144,.009),'亮镍  /  抱箍',.0034,a.shade)
        silver.response(strip,[(f,r*.249) for f,r in e])
    if j==9:
        for part in a.shade.children:
            if part.name.startswith('Shell'):
                silver.response(part,[(f,z*val([(1128,1.07),(1139,1.376),(1141,.839),(1143,.016)],f-.341*i))for f,z in keys])
def spine(holder,i):
    # A slim moving reflection on one facet of the common diagonal.
    if i==0:
        m=material('穿线杆  /  釉质')
        b=bsdf(m);a=Nodes(m.node_tree);N=a.add;L=a.link;op=a.op
        c=N('ShaderNodeTexCoord','台阶肩口',-1141,-1502)
        u=N('ShaderNodeSeparateXYZ','沿轴',-915,-1483)
        L(c.outputs['Object'],u.inputs[0])
        n=N('ShaderNodeMapRange','上半反光',-663,-1563)
        for k,v in enumerate([u.outputs['Z'],1.279,3.971,.073,3.557]):L(v,n.inputs[k])
        src=b.inputs['Emission Color'].links[0].from_socket
        L(op('MULTIPLY',src,n.outputs[0],'擦光',-139,-1372),b.inputs['Emission Color'])
    for j in range(2 if i<3 else 1):
        phi=rad(232.+j*32.3)
        glint=rod('拖板长边',(.106*cos(phi),.106*sin(phi),1.262),(.074*cos(phi),.074*sin(phi),4.607),.0066,'亮镍  /  抱箍',8,holder)
        levels=[]
        for f in range(1127,1145):
            z=math.exp(-((f-1129.13-1.161*i-.617*j)/2.419)**2)
            if i==0:z+=.493*math.exp(-((f-1137.41)/.941)**2)
            levels.append((f,(.018+1.441*z)*math.exp(-.439*i)))
        silver.response(glint,levels)
    if i: return
    for j in range(5):
        a=-1.8+j*.207
        q=rod('肩部划痕',(.082*cos(a),.082*sin(a),3.513+.171*j),(.076*cos(a),.076*sin(a),3.899+.17*j),.0021,'亮镍  /  抱箍',7,holder)
        silver.response(q,[(1128,1.68),(1132,.734),(1137,.103),(1143,.261)])

def polish():
    # The rising stalks pass two long, narrow strips. Both highlights fall
    # away at the bend. A cool scrim keeps the secondary reflection dark.
    z=material('长臂  /  侧反光').copy()
    z.name='回程弯臂  /  双条灯'
    b=bsdf(z)
    a=Nodes(z.node_tree);N=a.add;L=a.link;op=a.op
    g=N('ShaderNodeNewGeometry','弯臂反射',-2064,1221)
    tc=N('ShaderNodeTexCoord','返程角度',-2083,804)
    uv=N('ShaderNodeSeparateXYZ','顶部光阑',-1857,840)
    L(tc.outputs['Window'],uv.inputs[0])
    x,y=uv.outputs[:2]
    def led(v,bottom,top,dim,hot,k,name):
        d=N('ShaderNodeVectorMath',name+'轴',-1802,k)
        d.operation='DOT_PRODUCT';L(g.outputs['Normal'],d.inputs[0]);L(v,d.inputs[1])
        s=N('ShaderNodeMapRange',name+'弧',-1527,k);s.interpolation_type='SMOOTHSTEP'
        for j,t in enumerate([d.outputs['Value'],bottom,top,dim,hot]):L(t,s.inputs[j])
        return s.outputs[0]
    back=led((-.913,-.373,-.137),.816,.991,.004,.493,1660,'左缘')
    front=led((.829,-.496,.254),.841,.969,.011,.693,1181,'正条')
    ledge=led((.569,-.344,.749),.891,.99,.000,.377,2066,'翻边')
    both=op('ADD',front,back,'双亮线',-1088,1259)
    combine=op('ADD',both,ledge,'肘部横窗',-830,1319)
    ends=op('ADD',y,op('MULTIPLY',x,.238,'入射',-1455,665),'行程',-1167,755)
    p=N('ShaderNodeMapRange','掠射余辉',-921,837);p.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([ends,.755,1.073,.028,1.839]):L(v,p.inputs[j])
    # The bright upper pin and its long crossbar move with the returning rack.
    across=op('MULTIPLY',x,44.81,'反射角',-1808,43)
    step=a.scalar('条形灯相位',[(1128,1.087),(1135,2.492),(1140,4.98),(1143,5.281)],-1787,-153)
    a1=op('SINE',op('ADD',across,step,'电枢推进',-1491,12),None,'立边',-1284,-12)
    tone=op('ADD',op('MULTIPLY',a1,.57,'反射幅值',-1047,111),1.119,'回光',-826,129)
    k=op('MULTIPLY',p.outputs[0],combine,'掠射条灯',-477,1157)
    k=op('MULTIPLY',k,tone,'主杆明暗',-454,498)
    pat=z.node_tree.nodes['锌晶'].outputs[0]
    metal=op('MULTIPLY',pat,3.41,'锌晶变化',-844,473)
    metal=op('MAXIMUM',.029,op('SUBTRACT',metal,.73,'氧化层',-636,242),'抛光点',-458,237)
    a0=op('MULTIPLY',metal,k,'颗粒反射',-276,785)
    gain=z.node_tree.nodes['强度'].outputs[0]
    new=op('MULTIPLY',a0,gain,'物件镀层',-7,849)
    rim=op('MULTIPLY',b.inputs['Emission Color'].links[0].from_socket,.061,'环境补光',423,-1217)
    L(op('ADD',new,rim,'表面加光',806,404),b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=4.17
    b.location=(1132,274)
    for node in z.node_tree.nodes:
        if node.type=='OUTPUT_MATERIAL':node.location=(1504,213)
    return z

def matte():
    # Low angle light falls off on the return stroke, revealing the
    # underside of each bend only for the instant it leaves the dark.
    z=material('长臂  /  侧反光').copy()
    z.name='内排  /  高窗反射'
    b=bsdf(z)
    a=Nodes(z.node_tree);N=a.add;L=a.link;op=a.op
    tc=N('ShaderNodeTexCoord','上沿',-1186,1099)
    uv=N('ShaderNodeSeparateXYZ','投影',-938,1116)
    L(tc.outputs['Window'],uv.inputs[0])
    x,y=uv.outputs[:2]
    gate=op('SUBTRACT',y,op('MULTIPLY',x,.545,'沿线高度',-723,1068),'离梁距离',-421,1160)
    p=N('ShaderNodeMapRange','阳面',-185,1287);p.interpolation_type='SMOOTHSTEP'
    for j,v in enumerate([gate,.31,.547,.118,1.556]):L(v,p.inputs[j])
    L(op('MULTIPLY',p.outputs[0],b.inputs['Emission Color'].links[0].from_socket,'斜切',647,613),b.inputs['Emission Color'])
    b.inputs['Specular IOR Level'].default_value=.051
    b.inputs['Base Color'].default_value=rgb(.043)
    b.location=(1004,318)
    for node in z.node_tree.nodes:
        if node.type=='OUTPUT_MATERIAL':node.location=(1341,231)
    return z
