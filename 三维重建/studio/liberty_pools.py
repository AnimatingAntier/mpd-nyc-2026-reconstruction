"""Street negative • wet asphalt in the wide camera.
A second, much smoother surface sits above the diffuse asphalt. Ripple crests,
isolated puddles and the reflection strips all move in their own spaces.
"""
from rig import *
import numpy as np
from city import puddle

# In metres. Long shoulders along the kerb and small, deeper depressions.
PANS=[
    (-16.49,-10.18,2.917,1.913,.017),(-18.224,-13.63,2.443,1.561,.53),
    (-14.48,-12.71,2.671,1.337,.611),(-13.737,-10.42,2.661,.911,1.01),
    (-11.734,-17.814,1.713,.819,.746),(-12.289,-15.68,1.643,1.171,.714),
    (-11.392,-13.443,2.193,1.136,.416),(-10.411,-12.364,1.386,.931,.771),
    (-9.167,-15.823,.829,.741,.739),(-8.416,-15.822,1.103,1.037,.61),
    (-7.774,-14.917,.893,.987,.731),(-6.699,-15.993,1.317,1.374,.721),
    (-5.47,-15.339,1.81,.921,.84),(-5.033,-16.127,1.23,.94,.667),
    (-3.77,-16.72,1.564,.847,.821),(-2.63,-12.247,1.647,1.016,.812),
    (-1.841,-17.61,1.601,.611,.517),(1.83,-8.857,1.21,.561,.417),
    (2.261,-17.011,1.47,.611,.43),(-9.014,-9.493,3.841,.314,.53),
    (-4.33,-9.923,1.537,.437,.513),(-11.319,-8.473,1.913,.719,.326)]
# Warm pools of light come from narrow floating reflectors. Only visible
# through specular paths, as with black flags above a rain stage.
KICK=[
    (-22.33,1.34,1.19,3.511,.66,4.061),(-21.1,6.23,1.187,3.43,.41,10.783),
    (-18.7,3.193,1.187,4.869,.733,4.133),(-16.716,5.419,1.176,3.711,.333,2.917),
    (-14.947,-5.891,1.172,1.27,.187,1.041),(-14.351,1.71,1.239,3.379,.427,1.441),
    (-12.4,3.121,1.21,1.419,.39,1.311),(-10.63,-1.781,1.161,.491,.41,.763),
    (-9.441,-1.763,1.171,.432,.617,2.317),(-8.357,-.273,1.13,.837,.179,1.089),
    (-6.857,-2.011,1.173,.491,.413,1.884),(-5.113,-.977,1.147,.198,.79,.591),
    (-4.629,-2.271,1.169,.217,.453,2.413),(-4.541,-2.176,1.169,.117,.517,1.168),
    (-2.367,-3.087,1.167,1.713,.103,.661),(-.783,3.617,1.193,1.961,.139,1.317),
    (.543,-4.211,1.181,.571,.119,.733),(5.76,8.237,1.22,.714,.787,.451)]
def pools(parent):
    section('61    ·    雨水与路面回光')
    sheet=group('Rain hollows   /  浅水面',p=parent)
    coat=mat('Rain • sheet',.126,.919,.082)
    b=bsdf(coat);nt=coat.node_tree;N=nt.nodes.new;L=nt.links.new
    tc=N('ShaderNodeTexCoord');tc.location=(-1451,382)
    wave=N('ShaderNodeVectorMath');wave.operation='MULTIPLY';wave.location=(-1191,263)
    wave.inputs[1].default_value=(2.381,9.971,.77)
    L(tc.outputs['Object'],wave.inputs[0])
    drift=N('ShaderNodeVectorMath');drift.operation='ADD';drift.location=(-997,169)
    L(wave.outputs[0],drift.inputs[0])
    key(drift.inputs[1],'default_value',[(1511,(0.,0.,0.)),(1541,(.416,.781,.011)),(1575,(.851,1.374,.067))])
    earlier=None
    for i,(freq,k,t)in enumerate(((.461,.002826,.823),(1.796,.000981,.789),(4.533,.000271,.656))):
        noise=N('ShaderNodeTexNoise');noise.location=(-732,532-419*i)
        noise.inputs['Scale'].default_value=freq;noise.inputs['Detail'].default_value=3.373
        noise.inputs['Roughness'].default_value=.693;noise.inputs['Distortion'].default_value=.14
        L(drift.outputs[0],noise.inputs[0])
        bump=N('ShaderNodeBump');bump.location=(-487+174*i,273-231*i)
        L(noise.outputs['Fac'],bump.inputs['Height'])
        if earlier:L(earlier,bump.inputs['Normal'])
        bump.inputs['Distance'].default_value=k;bump.inputs['Strength'].default_value=t
        earlier=bump.outputs['Normal']
    L(earlier,b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.497;b.inputs['Coat Roughness'].default_value=.084
    L(earlier,b.inputs['Coat Normal'])
    for j,(x,y,rx,ry,z)in enumerate(PANS):
        m=puddle((x,y,-.0047+.0021*z+.000037*j),rx,ry,sheet,911+j*21)
        m.name='Reflection well %02d'%(j+1);m.data.materials[0]=coat
    g=group('Water flags  /  反光板',p=parent)
    for j,(x,y,z,w,h,k) in enumerate(KICK):
        n='Reflection • pool %02d'%(j+1)
        q=emit(n,k*(.581 if j<4 else 1.434 if j<16 else .981),.023,.167,.307)
        # Feathered slits behind a mottled diffuser. Glossy rays reach the
        # wet asphalt only, leaving the four corners optically transparent.
        nt=q.node_tree;N=nt.nodes.new;L=nt.links.new
        tex=N('ShaderNodeTexCoord');tex.location=(-1511,137)
        pa=N('ShaderNodeVectorMath');pa.operation='MULTIPLY';pa.location=(-1316,127)
        L(tex.outputs['Generated'],pa.inputs[0]);pa.inputs[1].default_value=(2.,0.,2.)
        length=N('ShaderNodeVectorMath');length.operation='DISTANCE';length.location=(-1064,96)
        length.inputs[1].default_value=(1.,0.,1.);L(pa.outputs[0],length.inputs[0])
        feather=N('ShaderNodeMapRange');feather.location=(-826,211)
        feather.interpolation_type='SMOOTHERSTEP';feather.clamp=True
        L(length.outputs['Value'],feather.inputs['Value'])
        feather.inputs[1].default_value=.287;feather.inputs[2].default_value=1.09
        feather.inputs[3].default_value=1.;feather.inputs[4].default_value=0.
        dither=N('ShaderNodeTexNoise');dither.location=(-966,-227)
        L(pa.outputs[0],dither.inputs[0]);dither.inputs['Scale'].default_value=3.351
        mult=N('ShaderNodeMath');mult.operation='MULTIPLY';mult.location=(-491,-111)
        L(dither.outputs[0],mult.inputs[0]);L(dither.outputs[0],mult.inputs[1])
        bright=N('ShaderNodeMath');bright.operation='MULTIPLY';bright.location=(-277,-111)
        L(mult.outputs[0],bright.inputs[0]);bright.inputs[1].default_value=4.616
        L(bright.outputs[0],bsdf(q).inputs['Emission Color'])
        through=N('ShaderNodeBsdfTransparent');through.location=(337,446)
        mix=N('ShaderNodeMixShader');mix.location=(691,397)
        output=next(m for m in nt.nodes if m.type=='OUTPUT_MATERIAL')
        output.location=(971,394)
        L(feather.outputs[0],mix.inputs[0]);L(through.outputs[0],mix.inputs[1]);L(bsdf(q).outputs[0],mix.inputs[2])
        L(mix.outputs[0],output.inputs[0])
        if hasattr(q.cycles,'emission_sampling'):q.cycles.emission_sampling='NONE'
        panel=box('Gloss bounce %02d'%(j+1),(x,y,z),(w,.013,h),n,.005,g,(0.,0.,1.31*cos(j*2.53)))
        panel.visible_camera=False;panel.visible_diffuse=False;panel.visible_volume_scatter=False
        panel.visible_transmission=False;panel.visible_shadow=False
    # Varying widths of the long horizontal seams along the road.
    rng=random.Random(747)
    for j in range(39):
        x=rng.uniform(-17.,1.);y=rng.uniform(-14.,-5.)
        if j%4==0:y=-10.087+rng.uniform(-.02,.02)
        w=rng.uniform(.19,2.77);scale0=rng.uniform(.0027,.011)
        pts=[(x+t*w,y+scale0*(rng.random()+sin(t*6.137)),-.0014)for t in np.linspace(0.,1.,17)]
        curve('Crack',pts,scale0,BLACK,sheet,res=1)
