"""Copper hair, jointed diadem, arched lamps and the seven individual rays.
The diadem follows a curved path around the entire head. Each of its parts
can be repositioned or re-profiled, including the depth of the rolled lip.
"""
from liberty_face import *
from mathutils import Quaternion
from math import exp
def unit3(v):
    v=np.asarray(v,float);return v/np.maximum(.0000001,np.linalg.norm(v,axis=-1,keepdims=True))
def polyline(P,n=116):
    """Shape preserving interpolant along chord length, including radii and twist."""
    a=np.asarray(P,dtype=float)
    b=np.r_[0.,np.cumsum(np.linalg.norm(a[1:,:3]-a[:-1,:3],axis=1))]
    b/=b[-1]
    return np.stack(profiles(np.column_stack((b,a)),np.linspace(0,1,n)),axis=1)
def extrude(P,r=(0.,1.,0.),samples=93,cols=52,spiral=0.,ripple=0.,count=8):
    # A parallel transported section frame avoids the discontinuity of a Frenet frame.
    a=polyline(P,samples)
    center=a[:,:3];t=unit3(np.gradient(center,axis=0))
    y=np.empty_like(t)
    y[0]=unit3(np.cross(t[0],r))
    for j in range(1,samples):
        d=V(t[j-1]).rotation_difference(V(t[j]))
        y[j]=d@V(y[j-1])
    x=unit3(np.cross(y,t))
    phase=np.linspace(0,1,samples)[:,None]
    clock=np.linspace(0,TAU,cols,endpoint=False)[None,:]
    angle=clock+phase*spiral+(np.deg2rad(a[:,5:6]) if a.shape[1]>5 else .0)
    gu=np.cos(angle);gv=np.sin(angle)
    edge=1.+ripple*(.61*np.sin(clock*count+.56*np.sin(phase*5.))+.31*np.sin(clock*(count*2+1)+phase*4.7)+.79*np.sin(clock*3+phase*2.17))
    return center[:,None,:]+edge[:,:,None]*(gu[:,:,None]*(a[:,3,None]*x)[:,None,:]+gv[:,:,None]*(a[:,4,None]*y)[:,None,:])
def lock(p,name,points,seed,rich=True,count=11,twist=.34,ripple=.014,m=CURL):
    v=extrude(points,(0,-1,0),108,112,twist,ripple,count)
    if name.startswith('Rolled fringe'):
        x,y,z=np.moveaxis(v.copy(),-1,0)
        if seed==92:
            root=np.exp(-((x+.171)/.479)**2-((z-1.724)/.711)**2)
            crest=np.exp(-((x+1.)/.512)**2-((z-1.324)/.718)**2)
            v[:,:,0]+=-.093*root+.091*crest
            v[:,:,1]-=.101*root-.043*crest
            v[:,:,2]+=.133*root-.096*crest
            x,y,z=np.moveaxis(v.copy(),-1,0)
            part=np.exp(-((x-.117)/.497)**2-((z-1.769)/.511)**2)
            v[:,:,0]+=.046*part+.157*np.exp(-((x+.165)/.338)**2)
            v[:,:,1]+=.065*part-.072*np.exp(-((x-.816)/.518)**2)
            v[:,:,2]+=-.068*part+.112*np.exp(-((x-.727)/.494)**2)
        if seed==90:
            # Press down the inner edge above the arch of the left brow.
            # The lip folds back into the forehead instead of ending at
            # the projected highlight. It stays occluded in the wide shot.
            turn=np.exp(-((x+.32)/.389)**2-((z-1.477)/.217)**2)
            v[:,:,0]+=.102*turn+.061*np.exp(-((x+.359)/.336)**2-((z-1.549)/.286)**2)
            v[:,:,2]+=.122*turn
            v[:,:,2]+=.056*np.exp(-((x+.711)/.418)**2-((z-1.309)/.346)**2)
            v[:,:,1]+=.048*np.exp(-((x+.47)/.51)**2-((z-1.32)/.221)**2)
    if seed==70:
        # Keep the rear roll against the temple, clear of the exposed orbit.
        x,y,z=np.moveaxis(v.copy(),-1,0)
        return0=np.exp(-((x+1.407)/.461)**2-((z-.391)/.46)**2)
        v[:,:,0]-=.147*return0
        v[:,:,1]+=.184*return0
        v[:,:,2]+=.088*return0
        if G.lo==1511:
            recess=transit((.537-z)/.576)*np.exp(-((y+.108)/.597)**2)
            v[:,:,0]+=.212*recess;v[:,:,1]+=.138*recess;v[:,:,2]+=.102*recess
    if G.lo==1511:
        x,y,z=np.moveaxis(v.copy(),-1,0)
        if seed==90:
            # The returning edge flares at the root then curves around the
            # forehead, with the lower third turned into the temple.
            front=np.exp(-((z-1.61)/.794)**2-((x+.676)/.676)**2)
            curl=transit((-x-1.237)/.711)
            v[:,:,0]+=-.092*front+.157*curl-.041
            v[:,:,1]+=.177*curl+.086*front
            v[:,:,2]+=.057*curl-.054*front-.212*np.exp(-((x+.091)/.369)**2-((z-2.317)/.413)**2)
        elif seed==92:
            part=np.exp(-((x+.06)/.438)**2-((z-2.287)/.581)**2)
            base=np.exp(-((x-.27)/.497)**2-((z-1.682)/.437)**2)
            wing=np.exp(-((x-1.294)/.491)**2-((z-1.041)/.664)**2)
            v[:,:,0]+=.142*part+.116*base
            v[:,:,1]+=.109*part-.148*base
            # Under the lip the sheet is folded against the drum. The
            # mating flange must remain visible in grazing light.
            v[:,:,2]+=-.206*part+.164*wing+.053*base
            v[:,:,2]-=.195*transit((z-1.981)/.537)*np.exp(-((x-.397)/.717)**2)
            v[:,:,1]+=.087*transit((z-1.974)/.364)*np.exp(-((x-.51)/.896)**2)
        elif seed==320:
            fall=transit((-x-1.117)/.394)
            v[:,:,0]+=.196*fall;v[:,:,1]+=.093*fall;v[:,:,2]+=.156*fall
        if seed==90:
            # A tapered return, with the outside of the roll turned down.
            lobe=np.exp(-((z-.917)/.481)**2-((x+1.32)/.464)**2)
            v[:,:,0]-=.028*lobe;v[:,:,1]-=.027*lobe;v[:,:,2]-=.082*lobe
            turn=np.exp(-((x+1.366)/.461)**2-((z-.911)/.541)**2)
            v[:,:,0]+=.057*turn;v[:,:,1]+=.052*turn;v[:,:,2]-=.037*turn
            # Narrow at the neck, bury the last curl behind the eye socket.
            end=np.exp(-((x+1.379)/.482)**2-((z-.764)/.481)**2)
            v[:,:,0]+=.161*end;v[:,:,1]+=.057*end;v[:,:,2]-=.147*end
            point=np.exp(-((x+1.127)/.457)**2-((z-1.69)/.662)**2)
            v[:,:,2]+=.026*point;v[:,:,0]-=.047*point
        if seed==92:
            # Close the uneven join at the saddle below the rim.
            lobe=np.exp(-((z-1.647)/.463)**2-((x-.157)/.438)**2)
            v[:,:,0]-=.049*lobe;v[:,:,2]+=.086*lobe
            # Raised fold at the centre of the brow and a rounded lower
            # edge, turning gently back into the forehead.
            bulge=np.exp(-((x-.433)/.391)**2-((z-1.671)/.483)**2)
            crest=np.exp(-((x-.268)/.421)**2-((z-1.542)/.173)**2)
            v[:,:,1]-=.113*bulge-.084*crest
            v[:,:,2]+=.091*bulge-.044*crest-.069*np.exp(-((z-1.78)/.311)**2-((x-.359)/.426)**2)
            v[:,:,0]+=.041*bulge+.057*crest
            arc=np.exp(-((x-.344)/.289)**2-((z-1.782)/.493)**2)
            edge=transit((-y-1.849)/.557)
            v[:,:,1]-=.086*arc*edge
            v[:,:,2]-=.116*arc*(1.-edge)
            v[:,:,0]-=.028*arc
    if G.lo==1434:
        x,y,z=np.moveaxis(v.copy(),-1,0)
        def arc(cx,cz,w,h,k=0.):
            return np.exp(-((x-cx)/w)**2-((z-cz-k*(x-cx))/h)**2)
        if seed==90:
            peak=arc(-.262,1.676,.491,.243,.734)
            slope=arc(-.673,1.322,.417,.177,1.061)
            fall=arc(-.951,1.013,.473,.271,.812)
            v[:,:,0]+=.21*peak+.091*slope-.107*fall
            v[:,:,1]+=.153*peak+.057*slope-.071*fall
            v[:,:,2]+=-.047*peak+.063*slope+.053*fall
            v[:,:,0]-=.067*arc(-.944,1.276,.334,.47,.297)
            v[:,:,1]-=.084*arc(-1.072,1.102,.48,.47,.267)
            cap=arc(-.861,1.286,.63,.274,.822)
            v[:,:,0]+=.088*cap
            v[:,:,2]-=.051*cap
            edge=arc(-.67,1.11,.487,.267,.814)
            v[:,:,0]-=.065*edge;v[:,:,1]+=.012*edge
            v[:,:,0]+=.107*arc(-.76,1.244,.387,.561,.721)
            v[:,:,2]-=.087*arc(-.629,1.416,.372,.231,.511)
            v[:,:,1]-=.083*arc(-.612,1.542,.417,.264,.576)
            wing=arc(-1.097,1.204,.717,.784,.263)
            v[:,:,0]+=.061*wing;v[:,:,1]+=.037*wing
            v[:,:,2]+=.087*arc(-.824,1.274,.386,.337,.577)
            v[:,:,1]-=.063*arc(-.511,1.238,.278,.219,.737)
        if seed==92:
            root=arc(.107,1.746,.471,.551,-.561)
            curl=arc(.563,1.427,.419,.336,-.367)
            point=arc(1.231,1.101,.371,.273,-.408)
            outer=arc(1.531,.592,.416,.35,-.371)
            v[:,:,0]+=.257*root+.029*curl
            v[:,:,1]+=.077*root-.083*curl-.062*point-.073*outer
            v[:,:,2]+=-.028*root-.012*curl+.147*point-.027*outer
        if seed==70:
            v[:,:,0]+=.111*arc(-1.819,-.217,.741,.547)
    if seed in (90,92):
        from liberty_gilding import chasing
        chasing(v,seed,p,G.lo==1511)
    o=grid(name,v,m,p,close=True)
    forge(o,.052 if G.lo==1511 else .031,.048 if G.lo==1511 else .064,3)
    # Each overlapping ribbon and its seams can be hidden without damaging the skin.
    if rich:
        r=random.Random(seed)
        for j in ([] if name.startswith('Rolled fringe') else [4,10,22,38,91,99,107]):
            a=r.randint(0,12);b=r.randint(71,104)
            pts=v[a:b:2,j,:]
            curve('Soldered foliation',pts,r.uniform(.0017,.0053),COLD if j%2 else COPPER,p,res=1)
    return o
def hair(head):
    section('25    ·    分缝、发髻与铜片接缝')
    p=group('Coiffure  /  束发',p=head)
    if G.lo==1511:
        from liberty_face import foundry
        shell='Cast shell  /  背衬'
        foundry(shell,.042,.529,.511,1.061,1.277,.627)
        ball('Back of coiffure   /   背髻',(1.163,1.728,1.121),(2.146,1.591,1.913),shell,112,p,(-7,-14,0))
    # A rebated back plate closes the join between the two curls and
    # casts the soft triangular shadow above the forehead.
    ball('Centre part • folded return',(-.367,-1.641,1.821),(.726,.209,.291),CURL,72,p,(3,29,-21))
    ball('Coiled hair bun',(0,1.37,.498),(1.746,1.216,1.569),CURL,68,p)
    for k in [-1,1]:
        o=group('Twist left' if k<0 else 'Twist right',p=p)
        # The two rolled ribbons have an overlapping centre and a descending suture.
        a=[(-.037,-1.412,1.711,.178,.251,.0),(.036,-1.516,1.679,.343,.311,4),
           (.351,-1.634,1.579,.357,.419,1),(.777,-1.527,1.431,.424,.427,-7),(1.271,-1.249,1.148,.461,.458,-9),
           (1.656,-.816,.936,.474,.446,-19),(1.755,-.397,.733,.458,.491,-10),
           (1.747,.179,.716,.429,.419,-13),(1.591,.714,.688,.446,.437,3),(1.269,1.253,.58,.437,.516,7),
           (.849,1.716,.553,.481,.499,0),(.166,1.847,.531,.447,.361,0)]
        def mirror(rows):
            return [(x*k,y,z+(min(x,.61)*.078 if k<0 else .0),u,v,ang*k) for x,y,z,u,v,ang in rows]
        # The parted ridge forms an asymmetrical wave over the forehead.
        wave=[(x,y-.13*max(0,1.-x*.566),z+.188*max(0,1.-x*.617),u*1.034,v*1.176,r) for x,y,z,u,v,r in a]
        # The crest sweeps to the east, while the left roll hangs deeper.
        # Both meet in a high V, leaving the temples and brow clear.
        data=[]
        for x,y,z,u,v,r in mirror(wave):
            shift=exp(-((x-.19)/.931)**2)
            data.append((x-.074*shift,y-.241*exp(-((x+.37)/.72)**2),
                    z+.164*shift+.021-.079*exp(-((x-.779)/.483)**2)-.119*exp(-((x+.645)/.419)**2),
                    u*(1.153 if k<0 else 1.091),v*(.972 if k<0 else .992),r))
        # Forge both forward facing rolls with a heavy curled root. The
        # bottom edge turns back into the crown at the temple.
        data=[(x-.025*k,y-.106*exp(-((x-.71)/.634)**2),z-.101*exp(-((x-.46)/.389)**2),u,v,r) for x,y,z,u,v,r in data]
        if k<0:
            data=[(x+.102*exp(-((x+.967)/.68)**2),y-.103*exp(-((x+1.021)/.566)**2),
              z+.057*exp(-((x+.38)/.716)**2),u*.949,v*.979,r)for x,y,z,u,v,r in data]
        else:
            data=[(x-.054*exp(-((x-.69)/.666)**2),y-.123*exp(-((x-.489)/.514)**2),
              z+.097*exp(-((x-.53)/.419)**2)-.083*exp(-((x-1.21)/.587)**2),u*1.057,v*.986,r)for x,y,z,u,v,r in data]
        if k>0:
            # Sharpen the folded centre part, then roll the leading lip out
            # into the light above the right temple.
            data=[(x-.076*exp(-(x/.51)**2),y-.119*exp(-((x-.17)/.731)**2),
                   z+.197*exp(-((x-.107)/.549)**2)+.073*exp(-((x-.99)/.751)**2),
                   u*(1.-.057*exp(-(x/.32)**2)),v*(1.-.071*exp(-(x/.686)**2)),r)
                  for x,y,z,u,v,r in data]
        else:
            data=[(x-.037,y,z+.079*exp(-(x/.7)**2),u,v*.964,r) for x,y,z,u,v,r in data]
        if k<0:
            # One continuous spiral transitioning from the high centre part
            # into a recessed temporal arc. Stations include both half axes
            # and the angle of the cross-section.
            data=[(.141,-1.634,2.271,.17,.239,4),(.001,-1.847,2.239,.318,.311,8),
              (-.117,-2.014,2.081,.358,.334,1),(-.266,-2.131,1.932,.394,.366,0),
              (-.509,-2.064,1.784,.461,.351,-3),(-.816,-1.981,1.548,.438,.356,-7),
              (-1.012,-1.764,1.317,.356,.328,-7),(-1.221,-1.439,1.193,.404,.347,-9),
              (-1.391,-1.053,1.021,.408,.436,-4),(-1.527,-.826,.951,.419,.393,-7),
              (-1.643,-.532,.894,.439,.428,-12),(-1.684,-.161,.831,.442,.443,-11),
              (-1.647,.283,.777,.421,.422,-3),(-1.464,.694,.741,.463,.413,0),
              (-1.218,1.269,.661,.465,.474,-7),(-.844,1.691,.623,.471,.481,-9),(-.17,1.841,.516,.442,.359,0)]
        if G.lo==1511:
            if k<0:
                data=[(x-.036,y+.053*exp(-((x+.61)/.747)**2),z-.036*exp(-((x+.817)/.513)**2)
                       +.047*exp(-((x+1.28)/.51)**2),u*1.034,v*1.021,r) for x,y,z,u,v,r in data]
            else:
                data=[(x-.036,y+.026,z+.124*exp(-((x-.373)/.871)**2),
                       u*1.03,v*(1.-.063*exp(-((x-.747)/.671)**2)),r) for x,y,z,u,v,r in data]
        lock(o,'Rolled fringe',data,91+k,True,10,.357*k,.0061)
        b=[(.577,-1.291,1.249,.071,.072,0),(1.17,-1.166,.951,.113,.102,0),(1.587,-.982,.691,.188,.239,0),
          (1.854,-.611,.421,.198,.25,6),(1.953,-.136,.413,.201,.267,8),(1.871,.653,.473,.311,.322,-9),
          (1.435,1.392,.133,.311,.514,0),(.642,1.905,.066,.34,.417,2),(.146,1.861,.12,.274,.311,0)]
        lock(o,'Temple whorl',mirror(b),321+k,True,6,-.63*k,.024,COLD)
        c=[(1.356,-.637,.86,.185,.174,0),(1.59,-.539,.454,.217,.314,0),(1.628,.083,.229,.397,.413,4),
           (1.636,.317,-.031,.337,.396,11),(1.596,.671,-.408,.349,.38,17),
           (1.313,1.091,-.531,.371,.441,0),(.969,1.546,-.416,.512,.521,12),(.549,1.717,-.196,.378,.512,29)]
        lock(o,'Lower braid',mirror(c),71+k,True,9,.431*k,.026)
        # Paired ears under the temple roll.
        ear=group('Auricle',(1.521*k,-.033,-.122),(5,4*k,8*k),o)
        if G.lo==1511 and k<0:
            ear.location.x+=.214;ear.location.y+=.111;ear.location.z+=.063
        ball('Ear',(0.,0.,.037),(.193,.282,.561),CURL,40,ear)
        ball('Ear well',(.117*k,-.044,.027),(.079,.163,.288),COLD,36,ear)
        for t in [0,1]:
            v=np.linspace(.064,TAU-.191,58)
            pts=np.stack([(.156+.033*np.sin(v*2-.6))*k,np.cos(v)*(.181-.061*t)+.043*np.sin(v),np.sin(v)*(.409-.13*t)],axis=-1)
            curve('Helix',pts,.039-.013*t,COPPER,ear,res=3)
    return p
def rimpath(a,v,bias=0.):
    """a = longitude in radians, v = altitude in window units."""
    s,c=np.sin(a),np.cos(a)
    radial=1.931+.147*v+.159*v**3+bias
    h=1.437+.947*c+.086*np.cos(2*a)-.743*s
    if G.lo==1511:
        # Correct the tilt of the vertical mullions at the raised left temple.
        # Periodic terms close the rolled sheet cleanly at the back of the dome.
        h=1.437+.947*c+.086*np.cos(2*a)-.743*s-.156+ .122*v+.417*s*(.75+.25*c)*(1.-.237*v)+.031*np.cos(3.*a)
        radial=radial*1.034
        sweep=v*(.123+.294*c+.256*s)+.071*v*(1.-v)*s
        # Broad brow, high rolled crest and a steeper shoulder to each arch.
        slide=.116+.081*v+.076*(1.-s*s)-.091*s
        lift=-.053+.279*v+.007*c+.033*np.sin(2*a)
        # The concave west cheek meets the upright bays sooner than
        # the temple at the opposite end. Keep the seam periodic.
        roll=transit((-s-.297)/.573)
        correction=-.082-.038*v-.029*s+.237*roll
        shoulder=.084-.056*v-.077*v*v-.067*roll
        shoulder+=.081*transit((s-.331)/.526)
        return np.stack([s*radial+.16+.793*sweep+.827*slide+.09*lift+correction,
            -c*radial*1.03-.037+.686*sweep+.61*slide+.121*lift,
            h+v*(.917+.07*c)-.012+.131*s+lift+shoulder],axis=-1)
    return np.stack([s*radial+.065, -c*radial*1.036-.054, h+v*(1.017+.169*c)-.152-.341*s+.153*transit((.227-s)/.77)],axis=-1)
def band(p,n,z1,z2,d0,d1,m):
    a=np.linspace(-pi,pi,281,endpoint=False)
    lines=[rimpath(a,v,d) for v,d in [(z1,d1),(z1,d0),(z2,d0),(z2,d1),(z1,d1)]]
    q=grid(n,np.stack(lines),m,p)
    b=q.modifiers.new('Rounded seam','BEVEL');b.width=.0097;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.2618
    return q
def aureole(p,lo,hi):
    # Twenty-five arched lights. Each has its own power curve for maintenance.
    drum=group('Diadem   /   冠冕',p=p)
    a=np.linspace(-pi,pi,224,endpoint=False)
    rows=[rimpath(a,t,.001) for t in np.linspace(-.134,1.04,37)]
    grid('Weathered backing',np.stack(rows),COLD,drum)
    # The domed roof closes the space behind the band.
    rr=[]
    top=rimpath(a,1.036,-.001)
    for t in np.linspace(0,pi*.497,52):
        x=top[:,0]*np.cos(t);y=top[:,1]*np.cos(t)
        z=top[:,2]*(1.-np.sin(t))+np.sin(t)*3.203+.336*np.sin(2*t)
        rr.append(np.stack([x,y,z],-1))
    grid('Dome',np.stack(rr),COPPER,drum,close=False)
    for j,(z,d) in enumerate([(0.,.057),(.056,.026),(.989,.046),(1.037,.041)]):
        band(drum,'Curved rim %d'%j,z-.018,z+.019,d,-.08,DULL if j==0 else 'Crest')
    if lo==1511:
        from liberty_inlay import coping
        coping(drum,rimpath)
    step=rad(10.669)
    if lo==1511:
        import liberty_diadem
        metal=liberty_diadem.enamelled()
    for j in range(-12,13):
        a0=j*step
        home=group('Bay  %02d   /   拱窗'%(j+13),p=drum,sz=.074)
        name='Diadem bulb  %02d'%(j+13)
        w=1.884*(1.012+.136*cos(4.11*j))*(1.-.62*abs(j)/12)
        if lo==1511:
            w=.001+1.519*exp(-abs((j-3.787)/3.386)**3.285)*(1.+.093*cos(4.11*j))
            if j>7:w={8:.496,9:.107}.get(j,.0001)
            if j==7:w*=1.126
            if j in (-1,0,1):w+=(-.069,-.198,.023)[j+1]
            if j<3:w=max(.0001,w)
            if j==8:w*=1.017
            if j==9:w*=1.525
            if j in (5,6,7):w*=1.067
        m=emit(name,w,.026 if lo==1511 else .137,.29,.186)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        if lo>=1511:
            # Reduce uplight inside each arch, mounting the reflector at the sill.
            tree=m.node_tree
            uv=tree.nodes.new('ShaderNodeTexCoord');uv.location=(-703,-324)
            z=tree.nodes.new('ShaderNodeSeparateXYZ');z.location=(-481,-324)
            ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.location=(-287,-326)
            ramp.color_ramp.elements[0].color=rgb(1.)
            ramp.color_ramp.elements[0].position=.21
            fill=ramp.color_ramp.elements.new(.587)
            fill.color=rgb(.626 if 1<=j<=6 else .393)
            fill=ramp.color_ramp.elements.new(.873)
            fill.color=rgb(.202 if 1<=j<=6 else .063)
            ramp.color_ramp.elements[1].position=.973
            ramp.color_ramp.elements[1].color=rgb(.012+.0071*cos(j*.796))
            tree.links.new(uv.outputs['Generated'],z.inputs['Vector'])
            tree.links.new(z.outputs['Z'],ramp.inputs[0]);tree.links.new(ramp.outputs['Color'],bsdf(m).inputs['Emission Color'])
            liberty_diadem.peened(m,j)
            power(m,(1510,w),(1539,w*1.02),(1567,w),(1570,w*.603),(1571,w*.214),(1572,w*.067),(1573,w*.0088),(1575,.0))
        angles=np.linspace(-pi/2,pi/2,25)
        spread=(.382+.013*cos(j*2.62)+.009*sin(j*4.74)-.019*(j>5)) if lo==1511 else .389
        left=a0-step*spread;right=a0+step*spread
        signs=a0+step*(spread-.002)*np.sin(angles)
        panel=[]
        top=.791 if lo==1511 else .826
        vault=.167 if lo==1511 else .131
        for v in np.linspace(.061,top,17):
            panel.append(rimpath(signs,v,.023))
        for v in np.linspace(.013,1.,8):
            panel.append(rimpath(signs,top+vault*v*np.cos(angles),.023))
        grid('Arched light',np.stack(panel),m,home,loop=False)
        x=np.r_[np.full(19,left),signs,np.full(19,right)]
        z=np.r_[np.linspace(.047,top,19),top+vault*np.cos(angles),np.linspace(top,.047,19)]
        if lo==1511:liberty_diadem.mount(home,rimpath,j,x,z,step,metal)
        curve('Cast frame',rimpath(x,z,.035),.0214,'Crest',home,res=3)
        curve('Window bead',rimpath(x,z,.049),.0064,DULL,home,res=2)
        curve('Spine',rimpath(np.full(18,a0-step*.494),np.linspace(.037,1.,18),.026),.019,CASE,home,res=3)
        for v in [.021,1.02]:
            ball('Bolt',rimpath(a0,v,.061),.0228,EDGE,12,home)
    return drum
# Seven authored endpoints. These are three-dimensional, measured relative to the face centre.
RAY_POINTS=[(-118.1,.511,(-4.802,1.899,.912)),(-86.,.774,(-5.063,.344,2.664)),
            (-56.,.861,(-4.372,-1.111,4.942)),(-26.,.901,(-2.07,-1.736,5.894)),
            (7.52,.936,(.29,-1.639,5.671)),(40.1,.981,(3.197,-1.116,4.613)),(76.1,.795,(5.434,.141,2.613))]
def ray(p,index,angle,height,endpoint):
    angle=rad(angle)
    origin=rimpath(angle,height,-.217)
    if G.lo==1511:
        # Ray foot and tip both belong to the copper casting. Keep the
        # tapered cross sections in three dimensions behind the band.
        roots=[
            ((-2.0151,.4836,1.6127),(-4.7033,2.007,.9726)),
            ((-1.6762,.0158,2.5759),(-4.9059,.3942,3.1558)),
            ((-.993,-1.011,3.238),(-4.4036,-1.1152,4.9258)),
            ((.219,-1.374,3.451),(-2.4177,-1.7293,6.1565)),
            ((1.236,-1.516,3.398),(.7212,-1.3987,5.9168)),
            ((2.22,-1.179,3.207),(3.5648,-1.3497,4.5706)),
            ((2.6717,-.0222,2.3516),(5.433,-.012,2.546))]
        foot,endpoint=roots[index];origin=np.asarray(foot)
    elif index==0:
        endpoint=(-4.471,2.18,.986)
    elif index==1:
        endpoint=(-5.363,.575,2.675)
        origin=origin+np.array([.081,.01,-.876])
    tip=np.asarray(endpoint,float)
    t=unit3(tip-origin);axis=np.array([np.sin(angle),-np.cos(angle),0.])
    x=unit3(np.cross(t,axis+.437*np.array([0.,0.,1.])))
    y=unit3(np.cross(t,x))
    a=group('Ray %02d   /   独立光芒'%(index+1),origin,p=p)
    lines=[]
    for t0,width,deep in [(0.,.371,.264),(.086,.372,.224),(.226,.316,.187),(.951,.054,.046),(.991,.038,.034),(1.,.019,.019)]:
        c=(tip-origin)*t0
        if G.lo==1511:
            width*=[.797,1.064,.993,1.007,1.123,1.103,.838][index]
            deep*=.806
            if index in (1,2,3,4) and t0>.8:
                width+=.047*t0*t0;deep+=.028*t0*t0
        if G.lo==1434 and index==1:
            width*=.807
            if t0>.9:width+=.069;deep+=.041
        coords=[c+x*u*width+y*v*deep for u,v in [(1,0),(.53,.526),(0,1),(-.577,.412),(-1,0),(-.612,-.463),(0,-1),(.536,-.614)]]
        lines.append(coords)
    v=np.asarray(lines)
    q=grid('Tapered copper ray',v,'Crest',a,close=True,smooth=False)
    if G.lo==1511 and index==0:
        rim=emit('Horizon glint',2.442,.381,.237,.771)
        if hasattr(rim.cycles,'emission_sampling'):rim.cycles.emission_sampling='NONE'
        q.data.materials.append(rim)
        for pf in q.data.polygons:
            if pf.index%8 in (1,2,3,4):pf.material_index=1
        power(rim,(1511,2.442),(1563,2.151),(1569,1.541),(1571,2.327),(1572,.711),(1574,.0))
    if G.lo==1511 and index in (1,2,3,4,5,6):
        glint=(.123 if index in (2,3) else 3.261 if index==5 else 3.87 if index==6 else .04)
        m=emit('Spine • reflection %02d'%index,glint,.023,.361,.863)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        import liberty_diadem
        liberty_diadem.edge(a,v,index)
        j=(0,6,6,5,5,6,2)[index]
        curve('Wet joint',v[:,j],.021 if index==5 else .0128 if index==6 else .0049,m,a,res=2)
        power(m,(1511,glint),(1563,glint*.977),(1570,glint*.714),(1572,glint*.21),(1573,glint*.053),(1574,glint*.0063),(1575,glint*.004))
    if G.lo==1434 and index==1:
        rim=emit('West blade / reflection',1.264,.14,.177,.63)
        if hasattr(rim.cycles,'emission_sampling'):rim.cycles.emission_sampling='NONE'
        q.data.materials.append(rim)
        for pf in q.data.polygons:
            if pf.index%8 in (2,3,4,5):pf.material_index=1
    b=q.modifiers.new('Hammered rim','BEVEL');b.width=.0087;b.segments=2
    for j in [0,2,4]:
        curve('Folded joint',v[:,j],.0067,DULL,a,res=2)
    for k in [.304,.551,.787]:
        ring=np.array([np.interp(k,[0.,.086,.226,.951,.991,1.],v[:,j,i]) for j in range(8) for i in range(3)]).reshape((-1,3))
        curve('Transverse seam',ring,.0047,COLD,a,cyclic=True,res=1)
    return a
def crown(p,lo=1,hi=4):
    hair(p)
    section('26    ·    弧形冠冕与独立拱窗')
    a=aureole(p,lo,hi)
    section('27    ·    七道铜质光芒')
    rays=[ray(p,j,*entry) for j,entry in enumerate(RAY_POINTS)]
    return a,rays
