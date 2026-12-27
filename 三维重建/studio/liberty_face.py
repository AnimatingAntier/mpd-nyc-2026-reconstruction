"""Sculpted copper head for shots 41 and 45. Analytical sections in metres.
Entirely new geometry. No image projection, scan, normal map or stock face.
Profiles in PROFILE and NOSE give axial control. 'Face' also has live shape keys.
"""
from rig import *
import numpy as np
from corona import metal,CASE,EDGE,ZINC,REF
COPPER='Repoussé  /  copper'
CURL='Copper  /  hair'
COLD='Copper  /  shadow'
DULL='Solder'
EYE='Ivory  /  cast eye'
RING='Blackened recess'
IRIS='Patina  /  eye'
PROFILE=[
# altitude, half width, positive depth to front, depth to back, softness in front
(-2.251,.027,1.187,-1.017,1.03),(-2.213,.349,1.357,-.731,1.031),
(-2.113,.577,1.491,-.271,1.124),(-1.974,.781,1.557,.33,1.094),
(-1.84,.832,1.531,.611,1.011),(-1.664,.984,1.498,.831,.957),
(-1.457,1.083,1.527,1.07,.896),(-1.124,1.126,1.481,1.216,.878),
(-.817,1.141,1.426,1.389,.861),(-.54,1.248,1.407,1.506,.79),
(-.177,1.431,1.386,1.627,.744),(.11,1.543,1.429,1.689,.73),
(.312,1.471,1.457,1.733,.723),(.626,1.531,1.487,1.749,.737),
(.931,1.571,1.484,1.711,.727),(1.267,1.567,1.441,1.641,.751),
(1.557,1.507,1.417,1.526,.817),(1.843,1.419,1.327,1.401,.911),
(2.181,1.223,1.087,1.281,.963),(2.461,.961,.817,1.037,.993),
(2.631,.517,.317,.631,1.),(2.701,.011,-.064,.086,1.)]
from liberty_relief import mouth_position,mouth_surfaces,RIDGE as NOSE,form,arch,relief_keys,patina
POLYMER='Cast recess'
def foundry(n,tone,rough,met=.764,scale=1.,seed=0.,cavity=1.):
    """Layered oxidation, casting pits, polished peaks. Everything in object coordinates."""
    m=mat(n,tone,met,rough)
    b=bsdf(m);t=m.node_tree
    N=t.nodes.new;L=t.links.new
    tc=N('ShaderNodeTexCoord');tc.location=(-1424,657)
    def noise(name,x,y,freq,detail,distort=.0):
        a=N('ShaderNodeTexNoise');a.location=(x,y);a.label=name
        a.noise_dimensions='4D'
        a.inputs['W'].default_value=seed;a.inputs['Scale'].default_value=freq*scale
        a.inputs['Detail'].default_value=detail;a.inputs['Roughness'].default_value=.731
        a.inputs['Distortion'].default_value=distort
        L(tc.outputs['Object'],a.inputs['Vector'])
        return a.outputs[0]
    broad=noise('Oxide',-1107,701,3.111,7.41,.319)
    pattern=noise('Crater groups',-1107,188,11.571,5.21,.193)
    fine=noise('Chased copper',-1107,-331,53.91,4.,.062)
    dust=noise('Micrograin',-1107,-767,277.,2.17)
    def ramp(value,name,x,y,stops):
        a=N('ShaderNodeValToRGB');a.location=(x,y);a.label=name
        r=a.color_ramp;r.interpolation='EASE';r.elements.remove(r.elements[1])
        for j,(k,v) in enumerate(stops):
            item=r.elements.new(k) if j else r.elements[0];item.position=k;item.color=rgb(v)
        L(value,a.inputs[0]);return a.outputs[0]
    base=ramp(broad,'Patina',-791,736,[(.229,.199*tone),(.381,.749*tone),(.569,1.101*tone),(.75,1.359*tone)])
    oxide=ramp(pattern,'Pitting',-811,311,[(.259,.0003),(.318,.059),(.355,.411),(.391,.988),(.814,1.)])
    ro=ramp(fine,'Microfacet width',-646,-318,[(.231,rough*.617),(.53,rough),(.871,min(rough*1.941,.861))])
    mix=N('ShaderNodeMixRGB');mix.location=(-297,613);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=(.521 if n==COPPER else .783) if G.lo!=1434 else (.547 if n==COPPER else .739)
    L(base,mix.inputs[1]);L(oxide,mix.inputs[2]);L(mix.outputs[0],b.inputs['Base Color'])
    L(ro,b.inputs['Roughness'])
    normal=None
    for i,(h,d,strength) in enumerate([(broad,.089,.461),(oxide,.031,.896),(fine,.018,.763),(dust,.0051,.553)]):
        q=N('ShaderNodeBump');q.location=(-806+179*i,36-132*i);q.width=156
        L(h,q.inputs['Height']);q.inputs['Distance'].default_value=d*cavity/scale;q.inputs['Strength'].default_value=strength*(.757 if n==COPPER else .991 if n==CURL else .954)
        if normal:L(normal,q.inputs['Normal'])
        normal=q.outputs[0]
    L(normal,b.inputs['Normal']);b.inputs['Coat Weight'].default_value=.079
    L(normal,b.inputs['Coat Normal']);b.inputs['Coat Roughness'].default_value=.234
    return m
def copper():
    metal()
    foundry(COPPER,.202,.272,.804,1.137,.42,1.681 if G.lo!=1434 else 1.443)
    foundry(CURL,.081,.298,.836,.791,2.931,2.433 if G.lo!=1434 else 2.663)
    foundry(COLD,.107,.367,.781,1.019,14.)
    foundry(DULL,.363,.297,.844,1.37,7.31,.714)
    foundry('Crest',.256,.282,.868,1.34,2.417,1.181)
    mat(EYE,.119 if G.lo!=1434 else .113,.671,.443,.074,49.,grain=.491)
    mat(RING,.00047,.926,.982,.01,66.,grain=.227)
    mat(IRIS,.012,.738,.52,.045,83.,grain=.511)
    mat(POLYMER,.071,.334,.521,.047,37.,grain=.416)
def profiles(rows,z):
    # Monotone Hermite splines with slope limiting. No interpolation dependencies outside Blender.
    table=np.asarray(rows,dtype='float64')
    knot=table[:,0];y=table[:,1:]
    interval=np.diff(knot)
    m=np.diff(y,axis=0)/interval[:,None]
    d=np.zeros_like(y)
    slopes=np.where(m[1:]*m[:-1]>0,2.*m[1:]*m[:-1]/(m[1:]+m[:-1]+1.e-12),0.)
    d[1:-1]=slopes;d[0]=m[0];d[-1]=m[-1]
    q=np.clip(np.asarray(z,dtype='float64'),knot[0],knot[-1])
    j=np.clip(np.searchsorted(knot,q)-1,0,len(knot)-2)
    h=interval[j];u=(q-knot[j])/h
    a=(2*u-3)*u*u+1
    b=u*(u-1)*(u-1);c=u*u*(u-1)
    return tuple(a*y[j,k]+(1-a)*y[j+1,k]+h*(b*d[j,k]+c*d[j+1,k]) for k in range(y.shape[1]))
def transit(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def forms(x,z):
    result=form(x,z,profiles,transit)
    if G.lo==1434:
        from liberty_intaglio import orbital
        orbit,ridge,cheek,nose=result
        result=orbit,ridge+orbital(x,z),cheek,nose
    return result
def front(x,z):
    rx,fore,back,sharp=profiles(PROFILE,z)
    u=(fore+back)*.5
    a=fore-u
    c=np.sqrt(np.maximum(.0,1.-(x/rx)**2))
    return a+u*c**sharp+(sum(forms(x,z))+sum(mouth_surfaces(x,z)))*transit((c-.049)/.467)
def grid(n,v,m,p,loop=True,flip=False,close=False,smooth=True):
    verts=np.ascontiguousarray(v,'float32')
    rows,cols=verts.shape[:2]
    r,c=np.mgrid[:rows-1,:cols if loop else cols-1]
    i=r*cols+c;j=r*cols+(c+1)%cols
    faces=np.stack([i,j,j+cols,i+cols],axis=-1).reshape(-1,4)
    if flip:faces=faces[:,::-1]
    data=meshdata(n,verts.reshape((-1,3)).tolist(),faces.tolist(),m,smooth)
    if close:
        bm=bmesh.new();bm.from_mesh(data);bm.verts.ensure_lookup_table()
        bm.faces.new([bm.verts[j] for j in range(cols-1,-1,-1)])
        bm.faces.new([bm.verts[(rows-1)*cols+j] for j in range(cols)])
        bm.to_mesh(data);bm.free()
    return create(n,data,p=p)
def formkey(o,name,base,vec):
    q=o.shape_key_add(name=name,from_mix=False);q.slider_min=-1.;q.slider_max=1.
    data=np.ascontiguousarray(base+vec,dtype=np.float32).ravel()
    q.data.foreach_set('co',data)
    # These are bipolar sculpt controls, not a stack of active corrections.
    # Explicitly set the rest value after the range is assigned.
    q.value=0.
    return q
def return_plane(x,z):
    # At street distance the unlit temple recedes behind the cheek and jaw.
    # Carry the displacement over the lower lid and the casting edge.
    wedge=transit((-x-.176)/.814)*transit((.178-z)/.307)
    return wedge*np.exp(-((z+.434)/1.133)**2)*(1.-.241*transit((-z-.41)/.537))
def street_plates(x,z,front_mask=1.):
    # Three planar adjustments shared by the casting, the incision, the
    # two nostril openings and raised pits. Keep local registration on the copper.
    from numpy import exp
    mouth=front_mask*exp(-((z+1.168)/.387)**2-(x/.584)**2)
    nose=front_mask*exp(-((z+.526)/.246)**2-(x/.397)**2)
    chin=front_mask*exp(-((z+1.583)/.279)**2-(x/.517)**2)
    return np.stack((-.049*mouth-.072*nose-.029*chin,
                     -.147*mouth-.079*nose-.059*chin,
                     -.076*mouth+.093*nose+.012*chin),axis=-1)
def face(p):
    # Higher sampling on the front half of the head. Clean quad loops for editing.
    rows=np.r_[np.linspace(-2.251,-1.717,29,endpoint=False),np.linspace(-1.717,1.171,302,endpoint=False),np.linspace(1.171,2.701,69)]
    angles=np.r_[np.linspace(-pi*.461,pi*.461,421,endpoint=False),np.linspace(pi*.461,2*pi-pi*.461,93,endpoint=False)]
    a,z=np.meshgrid(angles,rows)
    rx,fore,back,sharp=profiles(PROFILE,z)
    x=rx*np.sin(a);c=np.cos(a);u=fore*.5+back*.5
    depth=fore-u+u*np.sign(c)*np.abs(c)**np.where(c>0,sharp,1.)
    att=transit((c-.049)/.467)
    orbits,brows,cheek,nose=forms(x,z)
    lips=mouth_surfaces(x,z)
    depth+=att*(orbits+brows+cheek+nose+sum(lips))
    v=np.stack([x,-depth,z],axis=-1)
    if G.lo==1511:
        plane=return_plane(x,z)
        recut=np.stack([.176*plane,.209*plane,.034*plane],-1)
        jaw=transit((-z-.427)/.352)*np.exp(-((z+1.064)/.587)**2)*transit((.273-x)/.672)
        recut[:,:,0]-=.036*jaw
        recut[:,:,1]-=.041*jaw*att
        recut+=street_plates(x,z,att)
        v+=recut
    if G.lo==1434:
        from liberty_intaglio import coining
        planes=coining(v)
        v+=sum(planes)
    head=grid('Face    /    面部与形态键',v,COPPER,p,close=True)
    head.shape_key_add(name='Neutral  ·  基准')
    for label,j,k in [('Brow  ·  眉弓深度',brows,.411),('Bridge  ·  鼻梁高度',nose,.213),
                      ('Cheeks  ·  颧骨与唇周',cheek,.384),('Socket  ·  眼窝',orbits,.213)]:
        d=np.zeros_like(v);d[:,:,1]=-att*j*k
        formkey(head,label,v,d)
    if G.lo==1511:formkey(head,'Temple return  /  下颌收分',v,-recut)
    q=np.zeros_like(v)
    q[:,:,0]=x*.147*transit((-z-.5)/1.63)
    formkey(head,'Jaw width  ·  下颌',v,q)
    for nm,relief in zip(('Upper lip  /  唇峰','Lower lip  /  下唇','Seam  /  唇缝','Philtrum  /  人中'),lips):
        d=np.zeros_like(v);d[:,:,1]=-relief*.731*att
        formkey(head,nm,v,d)
    if G.lo==1434:
        for name,vec in zip(('Far mandible  /  背面下颌','Nose  /  鼻头与翼','Oral bow  /  唇弓'),planes):
            formkey(head,name,v,vec)
    relief_keys(head,v,x,z,att,formkey)
    patina(head,v,x,z,att)
    forge(head,.0121,.049,3)
    return head
def forge(o,gain,scale,steps=3):
    tex=bpy.data.textures.new('Planishing • '+o.name,type='CLOUDS')
    tex.noise_scale=scale;tex.noise_depth=steps;tex.noise_type='SOFT_NOISE'
    cast=o.modifiers.new('Hammered bronze  /  敲击纹','DISPLACE');cast.texture=tex
    cast.strength=gain;cast.mid_level=.51;cast.texture_coords='LOCAL'
def ocular(p,k,glance=-17.,tilt=1.):
    side='L' if k==1 else 'R'
    X=k*.653+.022;Z=.277 if k<0 else .303;D=.783;R=.414
    # A ceramic half sphere with a recessed well in its centre, not a painted pupil.
    # Raise the iris axis in its orbit and carry the eyelid over the sphere.
    # The left and right eyes have different reveals in three-quarter view.
    Z0=Z+(.055 if k<0 else .011)
    Z+=.192 if k<0 else .132
    X+=-.025 if k<0 else .089
    D+=.084 if k<0 else -.006
    Z+=.017 if k<0 else .037
    Z0+=.037 if k<0 else .015
    if G.lo==1511:
        glance+=3.02 if k<0 else 4.66
        tilt+=3.61 if k<0 else 6.49
        Z0+=.021 if k<0 else -.017
        D+=.028 if k<0 else .042
        X+=.221 if k<0 else -.063
        Z+=.009 if k<0 else .021
        Z0+=.015 if k<0 else .046
    if G.lo==1434:
        X+=.094 if k<0 else -.058
        D+=.014 if k<0 else .009
        Z+=-.008 if k<0 else -.046
        Z0+=.002 if k<0 else -.04
        glance+=3.38 if k<0 else -1.336
    look=group('Gaze '+side,(X,-D,Z),(tilt+(13.46 if k<0 else 12.47),0,glance+(-6.77 if k<0 else -10.37)),p,sz=.127)
    sclera=group('Sclera',(0,0,0),(90,0,0),look,sz=.037)
    end=acos(.139/R)
    section0=[(R*cos(a),R*sin(a)) for a in np.linspace(-pi/2,end,46)]
    section0.extend([(.138,.398),(.132,.395),(.129,.387),(.128,.347)])
    eye=lathe('Eye white '+side,(0,0,0),section0,EYE,72,sclera)
    eye.data=eye.data.copy()
    # A deep shadow cuts through the upper round of the socket. Across
    # the porcelain, only a short crescent of the lower rim faces the bounce.
    m=eye.data.materials[0].copy();m.name='Eye cup inset   /   '+side;eye.data.materials[0]=m
    b=bsdf(m);t=m.node_tree
    att=t.nodes.new('ShaderNodeAttribute');att.attribute_name='ceramic'
    att.location=(-514,322)
    rgb0=t.nodes.new('ShaderNodeMixRGB');rgb0.blend_type='MULTIPLY';rgb0.inputs[0].default_value=1.
    rgb0.inputs[1].default_value=rgb(.079);rgb0.location=(-304,175)
    t.links.new(att.outputs['Fac'],rgb0.inputs[2]);t.links.new(rgb0.outputs[0],b.inputs['Base Color'])
    t.links.new(att.outputs['Fac'],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=(.254 if k<0 else .081) if G.lo==1434 else (.537 if k<0 else .079)
    attr=eye.data.attributes.new('ceramic','FLOAT','POINT')
    for vert,node in zip(eye.data.vertices,attr.data):
        x,y,z=vert.co
        shade=.001+.999*smooth(-.057,.106,-y-.501*x)*smooth(-.327,-.227,y-.034*x)
        value=shade*(.013+1.31*exp(-((x-.016)/(.074 if k<0 else .134))**2))
        if G.lo==1511 and k>0:value=.044+.857*shade*(.247+1.11*exp(-((x-.041)/.189)**2))
        if G.lo==1434:
            lower=smooth(-.354,-.247 if k<0 else -.211,y-.037*x)
            value=(.051+.949*shade)*(.051+1.51*exp(-((x-.013)/(.102 if k<0 else .201))**2))*lower
        node.value=value
    ring=lathe('Ring '+side,(0,0,0),[(.13,.34),(.13,.377),(.116,.392),(.101,.394),(.089,.373),(.087,.32)],IRIS,64,sclera)
    ring.data=ring.data.copy()
    enamel=ring.data.materials[0].copy();enamel.name='Glancing edge  /  '+side
    ring.data.materials[0]=enamel
    q=bsdf(enamel);t1=enamel.node_tree;att=t1.nodes.new('ShaderNodeAttribute')
    att.attribute_name='ivory';att.location=(-547,324)
    t1.links.new(att.outputs['Fac'],q.inputs['Emission Color'])
    q.inputs['Emission Strength'].default_value=amount=(.34 if k<0 else .148) if G.lo==1434 else (.311 if k<0 else .058)
    attr=ring.data.attributes.new('ivory','FLOAT','POINT')
    for vert,node in zip(ring.data.vertices,attr.data):
        x,y,z=vert.co;rad0=(x*x+y*y)**.5
        node.value=smooth(-.039,.090,-y-.339*x)*smooth(.087,.101,rad0)*smooth(.138,.114,rad0)
    if G.lo==1511:
        for piece,volume in [(m,b.inputs['Emission Strength'].default_value),(enamel,amount)]:
            power(piece,(1563,volume),(1567,volume*.39),(1573,.0))
    torus('Iris groove '+side,(0,0,.376),.122,.0061,COLD,64,sclera,s=8)
    torus('Iris bead '+side,(0,0,.387),.091,.0059,RING,64,sclera,s=8)
    cyl('Pupil '+side,(0,0,.314),.093,.11,RING,64,sclera,b=.0041)
    # Ring courses sweep from the opening, over the edge of the lid, down into
    # the fold and out to the surrounding orbital rim. Corners follow the face.
    theta=np.linspace(0,TAU,161,endpoint=False)
    u=np.cos(theta);s=np.sin(theta);upper=s>=0
    v=np.sign(s)*np.abs(s)**1.078
    depth=np.where(upper,.149,.171)
    X0=X+u*.33
    lid_level=Z0
    Z0=lid_level+v*depth+.019*k*u-.013
    d0=D+np.sqrt(np.maximum(.0071,R*R-(X0-X)**2-(Z0-Z)**2))+.0071
    inner=np.stack([X0,-d0,Z0],axis=-1)
    def line(w,h0,h1):
        x=X+u*w;z=lid_level+v*np.where(upper,h0*.851,h1*.897)+.016*k*u-.011
        return x,z
    rows=[]
    for w,h0,h1,edge,F,fold in [
       (.311,.152,.171,-.037,.0,0.),(.326,.164,.174,-.001,.0,0.),
       (.332,.171,.181,.016,.0,.0),(.351,.176,.187,.014,.0,.0),
       (.372,.186,.186,.022,.0,.0),(.387,.208,.199,.027,.133,.0),
       (.397,.217,.213,.012,.226,.013),(.412,.237,.218,.01,.326,.047),
       (.424,.254,.232,.008,.503,.037),(.446,.283,.267,.01,.689,.0),
       (.52,.333,.311,.018,.868,.0),(.563,.364,.369,.013,.952,.0),
       (.576,.434,.417,.002,.994,.0),(.661,.487,.491,-.071,1.,.0)]:
        x,z=line(w,h0,h1)
        skin=front(x,z);zeta=np.abs(s)**.719
        t=(d0+edge*(.213+.787*zeta))*(1.-F)+F*skin
        t+=np.where(upper,.137,.005)*zeta*min(1.,F*4.)*(1.-F)
        t+=np.maximum(.0,k*u)*.017*F
        t-=fold*np.where(upper,1.,.23)*zeta
        t=np.maximum(t,D+np.sqrt(np.maximum(0.,R*R-(x-X)**2-(z-Z)**2))+.006) if w>.34 else t
        t=t*(1.-transit((w-.413)/.19)*.569)+skin*transit((w-.413)/.19)*.569
        if w>=.326:
            # Never let the sphere break through the cheek. The crescent
            # is lit by the recessed copper rings, not a second opening.
            room=R*R-(x-X)**2-(z-Z)**2
            stop=D+np.sqrt(np.maximum(.001,room))+ .022
            t=np.where(room>-.007,np.maximum(stop,t),t)
        if w>.32:
            t+=transit((.611-w)/.178)*transit((w-.302)/.058)*transit((z-.422)/.103)*.03
        if G.lo==1434 and k<0:
            # Ease the lower rim into the cheek, and keep the medial fold
            # behind the bridge. Preserve the spherical part in the centre.
            blend=transit((w-.394)/.154)*(.58+.42*transit((.411-z)/.119))
            stop=D+np.sqrt(np.maximum(.0,R*R-(x-X)**2-(z-Z)**2))+.019
            t=t*(1.-blend)+np.maximum(skin-.031,stop)*blend
            t-=.084*transit((x+.316)/.21)*transit((w-.428)/.131)
            if w>.522:t-=.051*transit((w-.522)/.092)
        if w>.61:t=skin-(.024 if G.lo==1434 else .016)
        rows.append(np.stack([x,-t,z],axis=-1))
    if G.lo==1511 and k<0:
        for j,row in enumerate(rows):
            plane=return_plane(row[:,0],row[:,2])
            rows[j]=row+np.stack([.176*plane,.209*plane,.034*plane],-1)
    q=grid('Lids '+side+'  /  眼睑',np.stack(rows),COLD,p,flip=True)
    lid=q.data.materials[0].copy();lid.name='Orbital shadow · '+side;q.data.materials[0]=lid
    node=bsdf(lid);t0=lid.node_tree;src=node.inputs['Base Color'].links[0].from_socket
    mul=t0.nodes.new('ShaderNodeMixRGB');mul.inputs[0].default_value=1.;mul.blend_type='MULTIPLY'
    mul.inputs[2].default_value=rgb(.272);node.inputs['Specular IOR Level'].default_value=.123;node.inputs['Coat Weight'].default_value=.001;mul.location=(-91,418)
    t0.links.new(src,mul.inputs[1]);t0.links.new(mul.outputs[0],node.inputs['Base Color'])
    sd=q.modifiers.new('Soft rim','SUBSURF');sd.levels=2;sd.render_levels=2
    data=np.stack(rows);q.shape_key_add(name='Neutral')
    z=np.zeros_like(data)
    z[:,:,2]=-np.where(upper[None,:],.061,.027)*v[None,:]*transit((.73-np.arange(len(rows))[:,None]/len(rows))/.57)
    z[:,:,1]=-.027*transit(.5-np.arange(len(rows))[:,None]/len(rows))
    formkey(q,'Squint  /  眼睑开合',data,z)
    # Shape the raised metal edge above each eye.
    u=np.linspace(-1,1,97)
    x=k*((.726 if k<0 else .654)+.549*u)
    z=arch(np.abs(x))+.064-.044*u-.019*max(k,0)*np.exp(-((x-.566)/.468)**2)
    if G.lo==1511:
        if k<0:z+=.027-.067*u*u+.019*u
        else:z+=.069+.031*u-.011*u*u
    if G.lo==1434:
        if k<0:
            x-=.033+.053*(1.-u*u)
            z+=.048+.039*np.exp(-((u-.146)/.514)**2)-.061*u**2
        else:
            x=.662+.449*u
            z+=-.034-.071*u**2-.041*u+.019*np.exp(-((u+.09)/.43)**2)
    thick=np.maximum(0.,1.-u**2)**.397
    points=[]
    for a in np.linspace(-pi/2,3*pi/2,18,endpoint=False):
        zz=z+thick*((.071 if G.lo==1434 else .032)*sin(a)-.014*u)
        y=front(x,zz)+((.077 if G.lo==1434 else .064)*cos(a)-.033)*thick
        if G.lo==1434:
            y+=(-.014 if k<0 else .027)*thick-.007-.018*u*u
        points.append(np.stack([x,-y,zz],axis=-1))
    g=grid('Brow '+side,np.stack(points,axis=1),COPPER,p,flip=k==1)
    # The cut between the two eyebrow courses tapers at either temple.
    line_z=z+(.066 if G.lo==1434 else .051)*thick
    if G.lo==1434:
        line_z-=.014*thick+.062*np.exp(-((u-.167)/.51)**2) if k>0 else .036*thick+.019*np.exp(-((u-.21)/.32)**2)
    line_y=front(x,line_z)+.0011
    if G.lo==1434:
        line_y+=-.0029+ .0048*np.sin(9.27*u)+.0012*np.sin(u*18.77)
    curve('眉上刻槽 '+side,np.stack([x,-line_y,line_z],axis=-1)[12:87],.0032 if G.lo==1434 else .0054,COLD,p,res=1)
    forge(g,.0112,.05,2)
    # Each gaze has a nested copper lip on the inside of the socket.
    arc=np.linspace(-2.957,-.669,57)
    a0=np.stack([.149*np.cos(arc),.149*np.sin(arc),np.full_like(arc,.393)],axis=-1)
    curve('Outer iris recess '+side,a0,.0086 if G.lo==1434 else .0041,POLYMER,sclera,res=3)
    if G.lo==1434:
        h=np.linspace(-3.033,-.721,62)
        outer=np.stack([.173*np.cos(h),.173*np.sin(h),np.full_like(h,.377)],axis=-1)
        curve('Porcelain channel '+side,outer,.0049,RING,sclera,res=3)
    return look
def mouth(p):
    # Profiles of the two lips meet along an actual carved line.
    u=np.linspace(-1.,1.,151)
    x=u*.453
    lip=mouth_position(u);q=(1.-u*u)**.693
    rows=[]
    for a in np.linspace(-1.,1.,9):
        z=lip+a*.0184*q
        d=front(x,z)+.019*q+.0042
        rows.append(np.stack([x,-d,z],axis=-1))
    incision=np.stack(rows)
    if G.lo==1511:incision+=street_plates(incision[:,:,0],incision[:,:,2])
    if G.lo==1434:
        from liberty_intaglio import coining
        incision+=sum(coining(incision))
    grid('Incision',incision,RING,p,False)
    # Undercut nostrils with raised margins. Each is a separate editable patch.
    for k in [-1,1]:
        t=np.linspace(-1.,1.,57)
        x=k*(.273+.082*t);z=-.531+.049*t+.019*(1.-t*t)
        thick=np.maximum(0.,1.-t*t)**.51
        for key in ['Nostril','Lip of nostril']:
            rows=[]
            for b in np.linspace(-1.,1.,13):
                dz= .009*b if key=='Nostril' else .016+.011*b
                zz=z+thick*dz;dep=front(x,zz)+.01*(.91+thick*(1-b*b))
                if key!='Nostril':dep+=thick*(.009-.023*b*b)
                rows.append(np.stack([x,-dep,zz],axis=-1))
            plate=np.stack(rows)
            if G.lo==1511:plate+=street_plates(plate[:,:,0],plate[:,:,2])
            if G.lo==1434:plate+=sum(coining(plate))
            grid(key,plate,RING if key=='Nostril' else COPPER,p,False,flip=k==-1)
def headmodel(p,glance=-14.1,tilt=-2.37):
    section('22    ·    铜像轮廓与形态键')
    m=face(p)
    section('23    ·    眼球、眼睑、眉骨')
    eyes=[ocular(p,k,glance,tilt) for k in [-1,1]]
    section('24    ·    唇及鼻翼')
    mouth(p)
    return m,eyes
