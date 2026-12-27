"""Reflected, grazed edges on the long copper seams.
A parameter around the section marks the polished surface of each flute.
No camera or comp coordinates are used here.
"""
from liberty_crown import *
def gather(o,j):
    mesh=o.data;t,g=np.mgrid[0:1:126j,0:1:35j];g=g[:,:-1];t=t[:,:-1]
    a=g*TAU
    width=[.319,.234,.317,.517][j]
    phi=[-.383,-.48,-.446,-.517][j]+.117*np.cos(t*4.1+j)
    v=np.exp(-2.*(1.-np.cos(a-phi))/width**2)
    amp=([.441,.483,.672,.633][j])*transit((t-.041)/.266)*transit((.94-t)/.311)
    mask=amp*v
    att=mesh.attributes.new('Polished edge','FLOAT','POINT')
    att.data.foreach_set('value',np.ascontiguousarray(mask,dtype='f').ravel())
    alloy=mesh.materials[0].copy();mesh.materials[0]=alloy
    alloy.name='Mantle inner flute %d'%(j+1)
    if hasattr(alloy.cycles,'emission_sampling'):alloy.cycles.emission_sampling='NONE'
    bs=bsdf(alloy);nt=alloy.node_tree;n=nt.nodes.new;l=nt.links.new
    coord=n('ShaderNodeTexCoord');coord.location=(-1243,-1174)
    texture=n('ShaderNodeTexNoise');texture.location=(-957,-1164)
    texture.inputs['Scale'].default_value=48.;texture.inputs['Detail'].default_value=3.1
    l(coord.outputs['Object'],texture.inputs[0])
    atlas=n('ShaderNodeAttribute');atlas.attribute_name='Polished edge';atlas.location=(-897,-846)
    mul=n('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-458,-729)
    l(atlas.outputs['Fac'],mul.inputs[0]);l(texture.outputs['Fac'],mul.inputs[1])
    l(mul.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.957

def hem(o,wide):
    """The exposed fold has a sliver of polished metal just below the rivets."""
    m=o.data
    t,u=np.mgrid[0:1:41j,0:1:319j]
    fade=np.clip(1.-u**3,.051,1.)
    d=.57+.241*np.cos(118.*u)+.211*np.sin(76.33*u+1.)
    d*=.39+1.317*np.exp(-((u-.12)/.071)**2)+1.301*np.exp(-((u-.233)/.047)**2)
    d+=.736*np.exp(-((u-.819)/.074)**2)
    if not wide:
        d+=1.486*np.exp(-((u-.804)/.035)**2)+.819*np.exp(-((u-.713)/.057)**2)
    else:
        d+=.746*np.exp(-((u-.383)/.109)**2)+.438*np.exp(-((u-.17)/.162)**2)
    polished=d*fade*np.exp(-((t-.146)/.159)**2)
    if wide:
        polished+=.244*np.exp(-((u-.225)/.239)**2-((t-.033)/.056)**2)
    else:
        polished+=.491*np.exp(-((u-.802)/.044)**2-((t-.024)/.086)**2)
    attr=m.attributes.new('Rim width','FLOAT','POINT')
    attr.data.foreach_set('value',np.ascontiguousarray(polished,dtype='f').ravel())
    coat=m.materials[0].copy();m.materials[0]=coat;coat.name='Sleeve • windward return'
    if hasattr(coat.cycles,'emission_sampling'):coat.cycles.emission_sampling='NONE'
    nt=coat.node_tree;n=nt.nodes.new;l=nt.links.new
    a=n('ShaderNodeAttribute');a.attribute_name=attr.name;a.location=(-667,-721)
    b=n('ShaderNodeTexNoise');b.location=(-1224,-1086)
    b.inputs['Scale'].default_value=43.11;b.inputs['Detail'].default_value=3.971
    tc=n('ShaderNodeTexCoord');tc.location=(-1501,-1076);l(tc.outputs['Object'],b.inputs[0])
    r=n('ShaderNodeValToRGB');r.location=(-863,-1061)
    r.color_ramp.elements[0].position=.407;r.color_ramp.elements[1].position=.631
    l(b.outputs['Fac'],r.inputs[0])
    mul=n('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-301,-781)
    l(a.outputs['Fac'],mul.inputs[0]);l(r.outputs[0],mul.inputs[1])
    p=bsdf(coat);l(mul.outputs[0],p.inputs['Emission Color'])
    level=4.11 if wide else 12.87
    p.inputs['Emission Strength'].default_value=level
    if wide:power(coat,(1564,level),(1569,level*.416),(1574,0.))
