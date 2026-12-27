"""Broken kerbstones in the foreground of camera 41.
An extruded, irregular arris is cut into a few separate poured sections.
Wet edges, spalls and deeper fissures are independently editable.
"""
from liberty_crown import *
# Local metres along the stone and nominal section height.
FORMS=[
 [(-2.381,.321),(-1.772,.331),(-1.671,.323),(-1.597,.367),(-1.574,.387)],
 [(-1.581,.409),(-1.559,.449),(-1.474,.455),(-1.106,.451),(-.96,.461),
  (-.758,.459),(-.688,.422),(-.667,.411),(-.652,.381),(-.591,.364),(-.534,.346)],
 [(-.558,.327),(-.48,.342),(-.465,.398),(-.44,.417),(-.383,.421),(-.36,.393),(-.261,.396)],
 [(-.27,.408),(-.253,.453),(-.161,.458),(.184,.473),(.417,.472),(.61,.487),(.722,.475),
  (.841,.451),(.963,.453),(.981,.432),(1.071,.411)],
 [(1.038,.51),(1.083,.529),(1.161,.557),(1.266,.526),(1.392,.552),(1.441,.548),
  (1.463,.523),(1.481,.473),(1.513,.419),(1.563,.391)],
 [(1.537,.361),(1.688,.344),(1.768,.368),(2.043,.362),(2.067,.341),(2.124,.293)]]
def pour(curb):
    p=group('Poured stone   /   崩角与裸露砂砾',p=curb)
    foundry('Fracture',.035,.527,.348,2.614,76.317,2.447)
    foundry('Underhang',.008,.89,.316,1.86,31.31,.496)
    foundry('Split top',.132,.382,.247,2.271,32.316,2.63)
    line=emit('Wet arris',.791,.041,.211,.424)
    if hasattr(line.cycles,'emission_sampling'):line.cycles.emission_sampling='NONE'
    rng=np.random.default_rng(7362)
    def grit(n,w,v):
        return np.interp(np.linspace(0,1,n),np.linspace(0,1,w),rng.uniform(-v,v,w))
    def chip(n,base,rad,stone):
        center=np.array(base);scale=np.array(rad)
        faces=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]
        a=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],dtype=float)
        a+=rng.uniform(-.52,.47,a.shape)
        a[:,2]+=.45*a[:,0]+.09*a[:,1]
        q=mesh(n,(center+scale*a).tolist(),faces,stone,p)
        b=q.modifiers.new('Split arris','BEVEL');b.width=.00217;b.segments=2
    for j,sp in enumerate(FORMS):
        low,high=sp[0][0],sp[-1][0]
        n=max(37,int((high-low)*304))
        x=np.linspace(low,high,n)
        zz=np.interp(x,*np.array(sp).T)
        ends=1.-transit(np.minimum(x-low,high-x)/.071)
        top=zz+grit(n,23,.0036)+grit(n,n,.0013)+ends*grit(n,35,.012)
        edge=grit(n,13,.014)+grit(n,55,.007)
        bulge=.024*grit(n,17,1.)
        # Top and underside have different chipped margins, shallow reservoirs
        # and a coarse aggregate band on the vertical face.
        lines=[]
        for y,z,dist,bevel in [(-.043,-.066,.0,.002),(-.077,.14,.0,.007),(-.079,-.083,1.,.006),
                (-.076,-.044,1.,.005),(-.063,-.021,1.,.006),(-.047,-.01,1.,.007),
                (-.032,-.003,1.,.004),(-.016,.0,1.,.003),(.0,.0,1.,.0013),(.059,.004,1.,.0021),
                (.184,.001,1.,.004),(.236,-.017,1.,.004),(.244,-.061,1.,.004),(.247,-.054,.0,.01)]:
            ys=y+edge+grit(n,39,.002)+ends*bulge
            z0=z+top*dist+grit(n,29,bevel)+grit(n,n,bevel*.43)
            lines.append(np.stack([x+grit(n,31,.0016),ys,z0],-1))
        data=np.stack(lines)
        obj=grid('Broken kerb %02d'%(j+1),data,'Fracture',p,loop=False,smooth=False)
        obj.data.materials.append(material('Split top'))
        obj.data.materials.append(material('Underhang'))
        for face in obj.data.polygons:
            if face.index//(n-1)<4:face.material_index=2
            if face.index//(n-1) in (5,6,7,8,9,10):face.material_index=1
        forge(obj,.0031,.068)
        # Close end faces. A recessed support under each break prevents skyline
        # leaks when the leading edge passes the lens.
        for col in [0,-1]:
            poly=data[:,col]
            mesh('Kerb return',poly.tolist(),[list(range(len(poly)))[::1 if col else -1]],'Fracture',p)
        box('Basalt foot',((low+high)*.5,.031,.111),(high-low,.166,.29),'Fracture',.007,p)
        if j in (0,1,2,3):
            for k in range(7):
                i0=rng.integers(0,n-10);i1=min(n,i0+rng.integers(8,19+int(n*.43)))
                V=data[7+(k%3),i0:i1].copy();V[:,2]+=.0028
                curve('Rain in fissure',V,.0014 if k%2 else .0024,'Wet arris' if k%4!=1 else EDGE,p,res=1)
        for i in range(10 if j in [1,2,3,4] else 3):
            k=rng.integers(0,n)
            h=.008+(.038 if j==2 or ends[k]>.64 else .013)*rng.random()
            chip('Pebble',data[9,k],(h*1.27,h*.99,h*.61),'Split top' if i%3 else 'Fracture')
        if j in [1,3,4]:
            for pos in ([.026,.089,.51] if j==1 else [.22,.67,.804,.91]):
                i=int(n*pos)
                chip('Broken slab',data[9,i],(.035+.04*rng.random(),.057,.019+.011*rng.random()),'Fracture')
            for t in range(3):
                a=rng.integers(9,n-10)
                track=data[4:12,a].copy()
                track[:,0]+=rng.standard_normal(len(track))*.0041;track[:,2]+=.0026
                curve('Cap crack',track,.00261,BLACK,p,res=2)
    for x,z in [(-1.253,.453),(-.88,.459),(.569,.476),(.942,.449)]:
        a=np.linspace(0.,math.pi,43)
        curve('Rebar',np.stack([x+.065*np.cos(a),.093+.008*np.cos(a),z-.003+.023*np.sin(a)],-1),.0081,ALLOY,p,res=1)
    return p
