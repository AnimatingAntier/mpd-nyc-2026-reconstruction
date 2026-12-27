"""Casting-specific polished metal. A scalar attribute in the mesh controls
which raised areas catch the broad studio reflector. Shader noise is evaluated
in object coordinates, including on deformed faces. Zero the reflector in
each material to inspect the underlying, light-linked copper sculpture."""
from liberty_face import *
def chased(o,kind,near):
    mesh=o.data
    v=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',v)
    x,y,z=v.reshape((-1,3)).T
    def wear(cx,cz,rx,rz,turn=0.):
        return np.exp(-((x-cx)/rx)**2-((z-cz-(x-cx)*turn)/rz)**2)
    ax=np.abs(x)
    if kind=='Portrait':
        s=.059*wear(.011,.817,.616,.476)+.085*wear(-.137,.431,.188,.267)
        s+=.109*wear(-.067,-.159,.099,.676)+.081*wear(-.071,.116,.11,.487)
        s+=.072*wear(-.133,-.67,.133,.106)
        s+=.027*wear(.233,-.653,.109,.047,.594)
        s+=.019*wear(.316,-.609,.124,.148,.39)
        s+=.008*wear(.276,-.522,.096,.044,.51)
        s+=.029*wear(.059,-.83,.134,.041,.116)
        s+=.027*wear(.751,-.307,.369,.223,-.071)+.043*wear(.867,-.047,.279,.157,.117)
        s+=.081*wear(.633,.68,.377,.097,-.021)
        s+=.052*wear(-.511,.724,.317,.141,.237)
        s+=.011*wear(1.132,-.514,.338,.47)
        # The ridged margin of the upper lip and the broad, notched lower lip.
        t=mouth_position(np.clip(x/.451,-1.,1.))
        s+=.031*wear(-.091,-1.076,.044,.114,-.351)+.027*wear(.116,-1.029,.047,.111,.026)
        s+=.011*wear(-.052,-1.027,.17,.109)
        s+=.063*np.exp(-((z-t-.049)/.021)**2-((x-.046)/.143)**2)
        s+=.108*np.exp(-((z-t+.091)/.083)**2-((x-.017)/.226)**2)
        s+=.032*wear(.0,-1.398,.298,.137)
        s+=.129*wear(-.087,-1.729,.453,.174)
        s*=transit((-.36-y)*2.549)
        s*=1.-.957*np.exp(-((z-t)/.034)**2-(x/.46)**4)
        s+=.023*wear(-.114,-1.009,.041,.077,-1.11)
        s+=.265*wear(-.039,-.247,.067,.617)
        s+=.084*wear(-.08,-.959,.044,.129,.271)
        s+=.143*wear(.012,-1.223,.286,.061,.217)+.081*wear(.09,-.984,.056,.117,.252)
        s+=.064*wear(.296,-1.111,.166,.031,-.147)
        s+=.017*wear(.274,-.277,.09,.463)
        s+=.224*wear(.084,1.142,.381,.377)
        s+=.292*wear(-.061,-.62,.109,.142)
        s+=.043*wear(.283,-.61,.116,.048,.447)
        s+=.037*wear(.402,-1.291,.104,.076)
        s*=1.-.212*wear(-.061,-1.487,.478,.483)
        s*=1.-.291*wear(-.031,-1.242,.323,.198)
        s*=1.-.661*wear(.91,-.341,.31,.333)
        # A clean light over the narrow arris and a deep return on the east
        # face. Long, low ridges take the strongest reflection near the mouth.
        s*=1.-.74*wear(.257,-.127,.244,.476)
        s+=.106*wear(-.048,-.211,.102,.568)+.083*wear(.16,.511,.146,.279)
        s+=.042*wear(-.394,-.413,.231,.342,-.3)
        s+=.026*wear(.212,-.646,.108,.022,.33)+.039*wear(-.19,-1.867,.295,.163)
        s+=.039*wear(.473,.65,.241,.059,.07)
        s*=1.-.94*np.exp(-((z-t)/.026)**2-(x/.457)**4)
        s*=1.-.49*wear(-.16,.823,.861,.38)
        s*=1.-.387*wear(.03,-1.0,.286,.153)
        s*=1.-.61*wear(.014,-1.32,.45,.119)
        s+=.142*wear(.049,-.297,.093,.518)+.019*wear(-.68,-.599,.274,.393)
        s+=.044*wear(.083,-.667,.084,.112)
        s+=.047*wear(-.351,-1.107,.158,.193,-.397)
        s+=.071*wear(.087,-1.1,.051,.024,.147)
        s+=.049*wear(.406,.657,.243,.068,.217)
        # Oxide clings below the lip of the nose, while the edges hold a
        # narrow streak of burnish. Polish is stored on the moving quad mesh.
        s*=1.-.944*wear(.046,-.724,.187,.123,.154)
        s*=1.-.746*wear(.156,-.313,.118,.658,-1.83)
        s*=1.-.63*wear(-.129,-1.202,.609,.473)
        s+=.137*wear(.042,-.371,.077,.339,.391)+.121*wear(-.041,-.526,.129,.137)
        s+=.129*wear(-.811,.714,.422,.281,-.097)+.039*wear(-.307,.809,.317,.366)
        s+=.054*wear(-.716,-.314,.227,.434,-.397)+.021*wear(-.918,.041,.167,.191)
        s+=.097*wear(.547,-.007,.266,.089,.397)
        s+=.029*wear(-.114,-1.297,.19,.091)+.042*wear(.012,-1.555,.317,.136)
        s+=.069*wear(-.112,-.877,.054,.069,.121)
        s*=1.-.797*wear(.231,-1.444,.43,.143)
        s*=1.-.792*wear(.02,1.498,.736,.121,-.214)
        s*=1.-.841*wear(-.081,-.64,.194,.113,-.391)
        s*=1.-.49*wear(-.037,-.993,.279,.129,-.077)
        s*=1.-.961*wear(.081,-1.714,.697,.213,-.061)
        s*=1.-.711*wear(-.497,1.664,.417,.211)
        s*=1.-.79*wear(.117,-.234,.144,.564)
        s+=.119*wear(.071,-.052,.041,.256,-.471)
        s+=.059*wear(-.131,.581,.196,.183,-.451)
        s+=.107*wear(.068,-1.497,.357,.087,.041)
        s+=.092*wear(-.886,.057,.221,.369,-.229)
        s*=1.-.841*wear(.017,1.317,.711,.301,-.241)
        s*=1.-.811*wear(.092,-.101,.12,.481,-.145)
        s+=.314*wear(.071,-.228,.071,.596)+.276*wear(.081,-.537,.083,.117)
        s+=.083*wear(.111,-.594,.067,.057,.46)+.087*wear(.056,-.422,.048,.211)
        s+=.077*wear(-.174,.747,.107,.271,-.137)
        s+=.049*wear(-.696,.731,.391,.216,.09)
        s+=.047*wear(.467,.724,.171,.077,.244)
        s+=.073*wear(-.821,-.22,.201,.416,-.743)+.077*wear(-.763,.037,.221,.067,.153)
        s+=.014*wear(.287,-.544,.091,.021,.466)+.083*wear(-.116,-1.579,.253,.108,.119)
        s+=.039*wear(.485,-.764,.227,.141,-.623)
        s+=.021*wear(-.156,-1.07,.087,.047,-.747)
        s+=.087*wear(-.072,-1.128,.177,.019,.148)
        s*=1.-.791*wear(.001,-1.296,.314,.13,.051)
        if near:
            from liberty_intaglio import copper as polish
            edge,shadow=polish(x,y,z)
            s+=edge
            s*=np.clip(1.-shadow,.011,1.02)
        if not near:
            s*=.413
            s*=1.-.79*wear(-.293,-1.483,.72,.541)
            s+=.297*wear(.011,-.197,.044,.503)+.131*wear(.027,-.539,.043,.094)
            s+=.211*wear(-.048,-.331,.046,.331,.123)+.071*wear(-.061,.066,.039,.336,-.294)
            s+=.038*wear(.649,-.211,.197,.271,.827)+.103*wear(.701,-.126,.111,.131,.563)
            s+=.192*wear(.104,-.937,.059,.098,.189)+.097*wear(.087,-1.163,.079,.046,.351)
            s+=.061*wear(.581,.411,.147,.173,.697)
            s+=.073*wear(-.174,.827,.544,.267,-.274)
            s+=.058*wear(.461,.613,.263,.141,.141)
            s+=.024*wear(-.384,-.422,.191,.341,-.421)
            s+=.062*wear(-.039,-.814,.063,.143,-.244)
            s+=.113*wear(-.293,.957,.314,.437,.613)+.063*wear(.051,.811,.267,.236,.013)
            s+=.227*wear(-.064,-.916,.063,.077,.146)+.116*wear(.051,-1.331,.173,.064,.183)
            s+=.047*wear(-.091,-1.31,.237,.207,.054)
            s+=.077*wear(.251,-.441,.126,.026,.429)+.102*wear(.113,-.587,.107,.033,.231)
            s+=.072*wear(.741,-.231,.18,.246,.581)+.037*wear(.917,-.53,.241,.174,.443)
            s+=.071*wear(.751,.124,.181,.073,-.184)+.053*wear(1.039,-.356,.157,.309,.771)
            s*=1.-.887*wear(-.783,-.974,.395,.517,.163)
            diffuse=s.copy()
            s+=.497*wear(.061,-.097,.069,.526)+.219*wear(.081,-.396,.079,.207)
            s+=.103*wear(.114,.168,.057,.246,.379)
            s+=.117*wear(-.627,.9,.353,.276,-.031)+.097*wear(-.413,.547,.209,.231,-.571)
            s+=.172*wear(.491,.683,.361,.108,.165)
            s+=.136*wear(.147,-.889,.064,.018,-.203)+.067*wear(-.517,-.697,.271,.681,.146)
            s+=.076*wear(.84,-.221,.241,.291,.526)
            s*=1.-.861*wear(-.041,-1.341,.619,.297)
            s=diffuse*.841+s*.159
            s+=.039*wear(-.764,.972,.319,.319,-.211)
            s+=.058*wear(-.023,-1.019,.067,.036,.098)
            s+=.019*wear(.881,-.134,.146,.137)
            s*=1.-.367*wear(.71,-.297,.211,.387,.146)
            s+=.094*wear(.261,-.38,.094,.034,.471)
            s+=.143*wear(.071,-.349,.047,.219,.022)
            s+=.194*wear(.029,-.014,.047,.344,.089)
            s+=.061*wear(.258,-.41,.111,.031,.346)
            s+=.044*wear(-.083,-.901,.061,.068,.348)
            s+=.33*wear(-.071,-.814,.022,.044,-.841)
            s+=.075*wear(-.711,.759,.329,.141,.136)
            s+=.033*wear(.421,.596,.177,.052,.171)
            s*=1.-.642*wear(-.034,-.558,.134,.114,-.013)
            s+=.087*wear(.068,-1.243,.184,.103,.138)
            s*=1.-.782*wear(.038,-.571,.211,.081,.236)
    elif kind=='Plaits': # paired curls
        # Polished crests on the opposing copper rolls.
        at=transit((-y-.631)*1.447)
        if o.name=='Rolled fringe':
            s=.147*wear(-.471,1.824,.627,.356,.711)+.119*wear(-1.171,1.492,.534,.427,.801)
            s+=.117*wear(-.829,1.593,.364,.476,.81)
            s*=1.-.91*wear(-.488,1.513,.481,.268,.813)
            s*=1.-.77*wear(-1.021,1.087,.508,.447,.934)
            s+=.624*wear(-.414,1.712,.347,.281,.82)
            s+=.173*wear(-.837,1.523,.378,.207,1.117)
            s*=1.-.661*wear(-.371,1.471,.347,.19,.796)
            s+=.043*wear(-.291,1.823,.381,.267,.731)
            s*=1.-.654*wear(-.497,1.438,.597,.211,1.093)
            s+=.043*wear(-1.143,1.079,.241,.381,.911)
        else:
            s=.271*wear(.342,1.841,.357,.311,-.476)+.084*wear(.731,1.446,.449,.337,-.414)
            s+=1.496*wear(.327,1.674,.196,.221,-.374)+.146*wear(.448,1.586,.27,.06,-.423)
        if not near:
            if o.name=='Rolled fringe':
                s+=.161*wear(-.739,1.438,.283,.441,.702)
                s*=1.-.693*wear(-.384,1.653,.296,.299,.511)
                s*=1.-.896*wear(-.716,1.076,.817,.476,.412)
            else:
                s+=.466*wear(.56,1.626,.227,.379,-.418)
                s*=1.-.876*wear(.301,1.664,.186,.189,-.477)
                s+=.081*wear(1.437,1.037,.451,.09,-.41)
                s+=.898*wear(.512,1.791,.237,.249,-.377)
                s+=.523*wear(.302,1.952,.241,.139,-.287)
                s+=.536*wear(.247,1.797,.137,.312,-.361)
                s*=1.-.64*wear(.147,1.491,.211,.156,-.751)
                s+=.185*wear(.661,1.819,.411,.213,-.36)
                s+=.477*wear(.411,1.973,.243,.156,-.381)
                s+=.133*wear(.04,1.997,.193,.18,-.137)
        if near:
            if o.name=='Rolled fringe':
                s+=.617*wear(-.963,1.556,.461,.314,.88)+.213*wear(-.842,1.382,.414,.231,.851)+.107*wear(-.786,1.467,.341,.426,.83)+.278*wear(-.543,1.74,.247,.243,.961)
                s*=1.-.68*wear(-.714,1.29,.343,.227,.7)
            else:
                s+=1.119*wear(.682,1.573,.281,.361,-.541)
                s+=.36*wear(.84,1.714,.306,.311,-.536)+.081*wear(.718,1.614,.429,.339,-.703)
                s+=.097*wear(1.551,.648,.201,.076,-.398)
                s+=.081*wear(.797,1.274,.213,.077,-.53)
                s*=1.-.714*wear(.371,1.432,.431,.094,-.51)
        s*=at
    elif kind=='Lid':
        s=.057*wear(-.541,.121,.211,.123,.149)+.049*wear(.756,.107,.296,.147,.031)
        s+=.033*wear(.692,.151,.267,.067,.163)+.043*wear(.581,.472,.233,.071)
        s+=.096*wear(-.747,.153,.293,.064,-.11)+.032*wear(-.718,.453,.316,.121,.041)
        if not near:
            s*=.37
            s+=.046*wear(.829,.151,.247,.047,.173)+.106*wear(.846,.091,.123,.112,.061)
            s+=.21*wear(-.69,.114,.148,.066,-.491)
            s+=.087*wear(.736,.132,.22,.112,.219)
    elif kind=='Brow':
        s=.231*np.exp(-((ax-.654)/.387)**2-((z-.63)/.113)**2)
        if near:
            s+=.093*wear(-.817,.739,.419,.079,.113)+.372*wear(.535,.647,.24,.059,.171)
            s+=.226*wear(.634,.64,.219,.024,.146)
            s+=.027*wear(-.527,.748,.129,.021,.127)
            s*=1.-.747*wear(-.811,.609,.449,.071,.111)
            s*=1.-.866*wear(.967,.543,.283,.266)
    elif kind=='Thumb':
        # Position the specular seam around the thumb cross sections.
        u=np.linspace(0.,1.,84)[:,None]
        d=np.arange(58)[None,:]
        def rim(a,w):
            return np.exp(-(((d-a+29.)%58.-29.)/w)**2)
        light=(.117+.517*np.exp(-((u-.574)/.347)**2))*rim(55.21+1.43*np.cos(u*6.13),3.57)
        light+=.081*rim(18.7,1.13)*np.exp(-((u-.341)/.417)**2)
        light+=.293*rim(54.1,3.164)*np.exp(-((u-.208)/.118)**2)
        s=light.reshape(-1)
    elif kind=='Glove':
        s=.029*wear(-5.176,2.181,.698,1.983,-1.471)+.02*wear(-6.11,4.746,.476,1.571)
        s+=.622*wear(-4.987,1.773,.318,.96,-2.01)+.128*wear(-5.29,2.623,.238,.494,-2.21)
        s+=.087*wear(-6.324,5.25,.174,.714,-2.347)
        s+=.053*wear(-5.992,5.839,.126,.273,-1.981)
        if not near:
            # The polished bronze follows two longitudinal sectors on the
            # actual elliptical sweeps. Both are independent of the lens.
            along=np.linspace(0,1,152)[:,None];theta=np.linspace(0.,2.*np.pi,89,endpoint=False)[None,:]
            def buff(start,height,phase,spread):
                q=np.exp(-((along-start)/height)**2-2.*(1.-np.cos(theta-phase))/spread**2)
                return q.reshape(-1)
            s+=.741*buff(.422,.142,4.973,.327)+.158*buff(.396,.143,5.176,.313)
            s+=.491*buff(.531,.067,4.923,.246)
            s+=.477*buff(.816,.065,5.239,.172)+.341*buff(.857,.051,5.636,.142)
            s+=.494*buff(.777,.102,.847,.216)+.181*buff(.821,.047,.587,.174)
            s+=.243*buff(.637,.163,.354,.186)
            s+=.103*buff(.606,.158,.571,.373)
            s*=1.-.271*buff(.415,.127,4.983,.613)
            s+=.218*buff(.71,.058,.083,.177)+.081*buff(.756,.039,.329,.261)
            s+=.056*buff(.602,.111,4.299,.154)
        if near:
            s=.249*wear(-5.694,2.571,.174,.613,-1.61)+.377*wear(-5.257,1.998,.179,.523,-1.776)+.146*wear(-5.86,2.873,.13,.355,-1.619)
    elif kind=='Robe':
        s=.003*wear(-3.626,.294,.627,.591)+.029*wear(-2.131,.776,.673,.737)
        if near:
            s+=.046*wear(-1.711,.838,.491,.137,.297)+.081*wear(-3.731,2.584,.409,.053,-.417)+.067*wear(-3.999,2.819,.233,.077,-.531)
            s+=.13*wear(-1.596,.863,.179,.071,.746)
            s+=.047*wear(-3.213,2.206,.387,.062,-1.26)
            row,col=np.mgrid[0:1:211j,0:1:319j]
            face0=np.exp(-((1.-row)/.041)**2).ravel()
            t=col.ravel()
            washes=.284*np.exp(-((t-.112)/.066)**2)+.21*np.exp(-((t-.237)/.061)**2)
            washes+=.253*np.exp(-((t-.328)/.043)**2)+.121*np.exp(-((t-.843)/.024)**2)
            s+=face0*washes
            s*=1.-.822*wear(-2.211,.284,.916,.53)
    else:return
    factor=(1.061 if near else 1.109)
    if kind=='Thumb':factor=1.02
    if kind=='Glove':factor=.39 if near else .612
    elif kind=='Brow':factor=.471 if near else .181
    elif kind=='Plaits':factor=.846 if near else .365
    elif kind=='Robe':factor=1.051 if near else .767
    attr=mesh.attributes.new('Hammer polish','FLOAT','POINT')
    attr.data.foreach_set('value',np.ascontiguousarray(s,dtype='f'))
    m=mesh.materials[0].copy();m.name='Polished • '+kind+'   /   '+o.name.split(' ')[0]
    mesh.materials[0]=m
    if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    b=bsdf(m);nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
    tc=N('ShaderNodeTexCoord');tc.location=(-1543,-1111)
    r=N('ShaderNodeAttribute');r.attribute_name=attr.name;r.location=(-778,-1522);r.label='抛光分区 • '+kind
    def tooth(i,s):
        y0=-1059-i*334
        a=N('ShaderNodeTexNoise');a.location=(-1261,y0)
        a.inputs['Scale'].default_value=s;a.inputs['Detail'].default_value=3.237;a.inputs['Roughness'].default_value=.648
        L(tc.outputs['Object'],a.inputs['Vector'])
        t=N('ShaderNodeValToRGB');t.location=(-1031,y0)
        stops=[(.295,.19),(.399,.547),(.438,.884),(.551,1.),(.642,1.431),(.704,2.131)] if i==0 else [(.163,.033),(.303,.357),(.481,.898),(.651,1.413),(.82,2.413)]
        if kind in ('Plaits','Portrait') and i==0:
            v=.391 if kind=='Plaits' else .173
            stops=[(.244,.061),(.373,.27),(.456,1.-.487*v),(.501,.828),(.583,1.26),
                   (.623,1.37+.643*v),(.673,1.521+1.871*v),(.713,2.+3.747*v)]
        if not near and i==0 and kind in ('Portrait','Plaits','Glove'):
            stops=[(.214,.057),(.391,.301),(.477,.733),(.531,.797),(.594,1.466),(.641,2.078),(.703,3.792)]
            a.inputs['Scale'].default_value=20.17 if kind=='Glove' else 26.79 if kind=='Portrait' else 17.736
            if kind=='Plaits':
                stops=[(.229,.051),(.38,.136),(.461,.441),(.514,.592),(.574,1.264),(.611,2.371),(.667,4.413),(.741,7.33)]
        ramp=t.color_ramp;ramp.elements.remove(ramp.elements[1])
        for j,(c,v) in enumerate(stops):
            item=ramp.elements.new(c) if j else ramp.elements[0]
            item.position=c;item.color=rgb(v)
        L(a.outputs[0],t.inputs[0]);return t.outputs[0]
    q=r.outputs['Fac']
    for j,s0 in enumerate([26.51,65.271] if kind=='Plaits' else [23.91,78.141]):
        op=N('ShaderNodeMath');op.operation='MULTIPLY';op.location=(-423+j*201,-1191-j*87)
        L(q,op.inputs[0]);L(tooth(j,s0),op.inputs[1]);q=op.outputs[0]
    # Hammer marks only show up where the metal still bears a reflection.
    # A narrow specular distribution over the filtered pores gives the
    # copper its broken bright edges at the temples and brow.
    if kind in ('Plaits','Portrait','Brow','Glove','Lid'):
        grain=N('ShaderNodeTexNoise');grain.location=(-1213,-2086)
        grain.inputs['Scale'].default_value=19.83 if kind=='Plaits' else 27.83
        grain.inputs['Roughness'].default_value=.738;grain.inputs['Detail'].default_value=5.03
        grain.inputs['Distortion'].default_value=.327
        L(tc.outputs['Object'],grain.inputs[0])
        dent=N('ShaderNodeBump');dent.location=(-825,-2086)
        dent.inputs['Strength'].default_value=.413;dent.inputs['Distance'].default_value=.026
        L(grain.outputs['Fac'],dent.inputs['Height'])
        v=N('ShaderNodeVectorMath');v.location=(-573,-2081);v.operation='DOT_PRODUCT'
        v.inputs[1].default_value=(.317,-.411,.854);L(dent.outputs[0],v.inputs[0])
        h=N('ShaderNodeValToRGB');h.location=(-371,-2091);h.label='Raking glints  /  錾痕亮边'
        ramp=h.color_ramp;ramp.elements.remove(ramp.elements[1])
        for j,(u,k) in enumerate([(0.,.941),(.418,.927),(.597,.995),(.797,1.271),(.91,2.04),(.969,3.341)]):
            item=ramp.elements.new(u) if j else ramp.elements[0]
            item.position=u;item.color=rgb(k)
        L(v.outputs['Value'],h.inputs[0])
        t=N('ShaderNodeMath');t.location=(51,-1707);t.operation='MULTIPLY'
        L(q,t.inputs[0]);L(h.outputs[0],t.inputs[1]);q=t.outputs[0]
    L(q,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=factor
    if kind=='Plaits':
        # The inside of the coil remains oxidised. Damp catchlights appear
        # along its west edge and dissipate at the root.
        shader=nt.nodes.new('ShaderNodeAttribute')
        shade=mesh.attributes.new('Inside edge','FLOAT','POINT')
        amount=1.-.73*wear(-.137,1.434,.421,.262,.64)
        amount-=.491*wear(-.661,1.266,.386,.149,.709)
        if near and o.name!='Rolled fringe':
            amount=1.-.821*wear(1.38,1.061,.611,.447,-.311)
            amount-=.371*wear(.29,1.511,.379,.127,-.794)
            amount-=.33*wear(.841,1.216,.541,.121,-.564)
        if not near:
            amount=1.-.671*wear(.034,2.193,.387,.427,.1)-.517*wear(-.276,1.78,.287,.524,-.319)
            amount-=.536*wear(.716,1.314,.817,.451,-.337)
            if o.name=='Rolled fringe':amount-=.813*wear(-1.157,.988,.674,.497,.513)
            else:
                amount-=.359*wear(.872,1.737,.651,.317,-.467)
                amount-=.237*wear(.315,1.451,.432,.151,-.417)
                amount+=.069*wear(.32,1.65,.231,.203,-.11)
        shade.data.foreach_set('value',np.ascontiguousarray(np.clip(amount,.19,1.),dtype='f'))
        shader.attribute_name=shade.name;shader.location=(369,-428)
        coat=N('ShaderNodeMixShader');coat.location=(774,99)
        original=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
        original.location=(1171,246);L(shader.outputs['Fac'],coat.inputs[0])
        L(b.outputs[0],coat.inputs[2]);L(coat.outputs[0],original.inputs[0])
    if kind=='Portrait':
        # Recessed copper retains its dark oxide under the overlapping seam.
        # Follow that contact in head space so deformations carry it along.
        hold=np.ones_like(z)
        hold-=.829*wear(-.481,1.523,.813,.281,-.359)
        hold-=.763*wear(-.657,1.273,.413,.318,.712)
        hold-=.319*wear(.043,1.169,.517,.381,-.133)
        hold-=.326*wear(.121,-.764,.448,.097,.157)
        hold-=.516*wear(.273,.027,.164,.517,.729)
        hold-=.559*wear(.341,-.327,.172,.379,.173)
        hold-=.213*wear(-.06,-1.263,.307,.087,.041)
        hold-=.273*wear(.311,-1.674,.386,.287,.074)
        hold-=.274*wear(-.009,-.471,.19,.49)
        hold-=.237*wear(-.311,.513,.437,.187,-.44)
        hold-=.203*wear(.024,.431,.138,.291,.191)
        hold-=.519*wear(-.794,1.491,.427,.289,-.273)
        hold-=.744*wear(-.939,1.54,.289,.341,-.291)
        hold-=.177*wear(.262,-.309,.151,.368,.43)
        hold-=.274*wear(.069,-1.409,.316,.159,-.13)
        hold-=.297*wear(.511,-.077,.204,.227,.279)
        hold-=.306*wear(-.13,-1.427,.283,.081,-.17)
        hold-=.153*wear(.217,.854,.219,.291,-.116)
        hold-=.321*wear(-.26,-1.681,.373,.423,.116)
        if not near:
            hold-=.534*wear(-.481,-1.639,.821,.527,-.219)
            hold-=.193*wear(.164,-1.416,.563,.221,.027)
            hold+=.117*wear(.011,-1.351,.247,.176,.176)
            hold-=.513*wear(-1.007,.019,.521,.417,.151)
            hold-=.521*wear(-.451,-.87,.441,.613,-.117)
            hold-=.961*wear(-.794,-.513,.612,.849,.216)
            hold-=.321*wear(.081,.891,.429,.258,.271)
            hold-=.326*wear(.603,.123,.266,.187,-.117)
            hold+=.084*wear(.059,-.136,.107,.579)
            hold+=.048*wear(-.424,.883,.747,.286,-.221)
            hold-=.189*wear(.386,.437,.139,.274,.229)
            hold-=.414*wear(.921,-.061,.213,.177,.31)
            hold-=.171*wear(.221,-.311,.127,.227,.121)
            hold+=.076*wear(.029,.117,.113,.369)
            hold+=.073*wear(-.134,-.917,.119,.166,.131)
            hold-=.279*wear(.03,-.556,.19,.078,.089)
            hold+=.033*wear(.662,-.346,.243,.261,.371)
            hold-=.078*wear(.121,-1.279,.461,.309)
        if near:
            hold+=.061*wear(-.326,.711,.557,.223)
            hold+=.177*wear(.391,.671,.254,.094,.274)
            hold+=.221*wear(.154,-.362,.104,.172,.11)
            hold-=.311*wear(.066,-.579,.181,.082,-.079)
            hold+=.129*wear(.116,.051,.131,.442,-.117)
            hold+=.249*wear(-.033,-1.219,.251,.092,.103)
            hold*=np.clip(1.-shadow,.098,1.)
            hold+=.117*wear(-.196,.931,.337,.86,.191)
            hold-=.112*wear(-.817,.656,.327,.104,.147)
            hold-=.221*wear(-.211,-1.294,.311,.153)
            hold+=.112*wear(-.174,-1.711,.397,.417,-.374)
            hold+=.074*wear(.083,-.217,.112,.513,.539)
            hold+=.151*wear(.231,-.493,.169,.169,.493)
            hold+=.126*wear(.371,.611,.411,.073,.173)
            hold-=.137*wear(.781,.711,.231,.079,.291)
            hold-=.287*wear(-.566,.542,.339,.093,.076)
            hold-=.399*wear(-.862,.117,.363,.192,.141)
            hold+=.164*wear(-.241,-1.64,.431,.227,.194)
            hold-=.126*wear(-.011,-1.351,.226,.073)
            hold+=.101*wear(-.149,-1.251,.313,.146,.187)
            hold+=.064*wear(.561,.713,.331,.067,.171)
        hold=np.clip(hold,.043,1.)
        layer=mesh.attributes.new('Underhang','FLOAT','POINT')
        layer.data.foreach_set('value',np.ascontiguousarray(hold,dtype='f'))
        depth=N('ShaderNodeAttribute');depth.attribute_name=layer.name;depth.location=(393,-341)
        depth.label='Undercut • 缝下遮蔽'
        coat=N('ShaderNodeMixShader');coat.location=(953,261)
        original=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
        original.location=(1271,316)
        L(depth.outputs['Fac'],coat.inputs[0]);L(b.outputs[0],coat.inputs[2]);L(coat.outputs[0],original.inputs[0])
    if not near:
        mid,late=(.897,.521) if kind in ('Glove','Thumb') else (.856,.31)
        if kind in ('Portrait','Lid','Brow'):
            power(m,(1551,factor),(1559,factor*.804),(1564,factor*.567),(1568,factor*.323),(1570,factor*.577),(1571,factor*1.134),(1572,factor*.602),(1573,factor*.107),(1575,0.))
        elif kind=='Plaits':
            power(m,(1557,factor),(1566,factor*.599),(1568,factor*.437),(1571,factor*1.037),(1572,factor*.645),(1573,factor*.171),(1575,0.))
        else:power(m,(1564,factor),(1568,factor*mid*.856),(1571,factor*.759),(1572,factor*late),(1573,factor*.084),(1575,0.))
def alloy(head,sleeve,near,lantern):
    if not near:
        for ob in lantern.children_recursive:
            if ob.type=='MESH' and ob.name.startswith('Thumb  /'):chased(ob,'Thumb',False)
    for ob in list(head.children_recursive)+list(sleeve.children_recursive):
        if ob.type!='MESH':continue
        for prefix,kind in [('Face    /','Portrait'),('Rolled fringe','Plaits'),('Arm •','Glove'),
             ('Lids ','Lid'),('Brow ','Brow'),('Diagonal folds','Robe')]:
            if ob.name.startswith(prefix):
                chased(ob,kind,near)
                break
