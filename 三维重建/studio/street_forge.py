"""Articulated cobra fixtures for the lamp corridor and the radial mechanism.
The arm is a genuine 3D Bezier tube. Four native hooks couple its endpoints
and tangents to the support socket and the lamp joint. No image inputs.
"""
from corona import *
from tower_motion import val

class Lens:
    """Rectilinear camera. Each camera track stores frame, span scale, truck and lift."""
    def __init__(self,pixels,focal,track):
        self.pixels=pixels;self.focal=focal;self.track=track
        self.dist=focal/pixels
        for f,zoom,x,z in track:
            camera(0.,0.,1920./pixels/zoom,focus=(x,0.,z),dist=self.dist,frame=f)
        G.cam.name='相机  /  镜头升降'
    def ray(self,frame,x,y,plane):
        """Intersection of a measured guide ray and a specified depth plane."""
        zoom=val(self.track,frame);k=(self.dist+plane)/self.focal/zoom
        return V(((x-960.)*k+val(self.track,frame,2),plane,(433.5-y)*k+val(self.track,frame,3)))
    def px(self,f,plane):return self.focal*val(self.track,f)/(self.dist+plane)
def unit(angle):
    b=rad(angle)
    return V((cos(b),0.,-sin(b)))
def basis_x(angle,bank=50.,recede=-5.):
    x=unit(angle)*cos(rad(recede))+V((0,sin(rad(recede)),0))
    y0=V((0,1,0))
    n=(y0-x*y0.dot(x)).normalized()
    z=n*cos(rad(bank))+unit(angle-90.)*sin(rad(bank))
    y=z.cross(x).normalized()
    return Matrix((x,y,z)).transposed()
def orient(o,M,f=None):
    q=M.to_quaternion()
    if o.rotation_mode=='QUATERNION' and o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_mode='QUATERNION';o.rotation_quaternion=q
    if f is not None:o.keyframe_insert('rotation_quaternion',frame=local(f))
def mount(o,r,t,x=V((0.,-1.,0.)),frame=None,sc=(1.,1.,1.)):
    """Place a housing with its local Z following the support."""
    z=(t-r).normalized();y=z.cross(V(x)).normalized();x=y.cross(z)
    orient(o,Matrix((x,y,z)).transposed(),frame)
    if frame is None:o.location=r;o.scale=sc
    else:loc(o,(frame,r));scale(o,(frame,sc))
def seat(o,A,B,r,f,x=V((0.,-1.,0.))):
    mount(o,(A+B)*.5,B,x,f,(r,r,(B-A).length))
def hooktube(n,p,handles,m,r,res=32,taper=.85):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D'
    c.resolution_u=res;c.bevel_resolution=2;c.twist_mode='MINIMUM'
    c.bevel_depth=r;c.use_fill_caps=True
    b=c.splines.new('BEZIER');b.bezier_points.add(1)
    for i,pt in enumerate(b.bezier_points):
        pt.handle_left_type='FREE';pt.handle_right_type='FREE'
        pt.co=pt.handle_left=pt.handle_right=(.0,.0,.0);pt.radius=1. if not i else taper
    c.materials.append(material(m))
    obj=create(n,c,p=p)
    for idx,(o,ind) in enumerate(zip(handles,([0,1],[2],[3],[4,5]))):
        q=obj.modifiers.new(('根座','根部切线','收口切线','灯颈')[idx],'HOOK')
        q.object=o;q.vertex_indices_set(ind);q.use_apply_on_spline=True;q.matrix_inverse=Matrix.Identity(4)
    return obj
def topcoat():
    metal()
    mat('长臂铬钢',.473,.791,.262,.053,32.7,grain=.645)
    mat('短臂粗钢',.211,.72,.359,.073,25.1,grain=.76)
    mat('支点轴承',.193,.829,.302,.077,17.9,grain=.761)
    mat('灯阵暗部',.047,.642,.348,.051,21.3,grain=.633)
    mat('背光牌面',.026,.44,.368,.048,43.,grain=.66)
    mat('路面反光层',.347,.694,.384,.053,72.,grain=.647)
    # The inner glass ribs remain dark, even in the unlit rows.
    bsdf('Prism detail').inputs['Emission Strength'].default_value=.0186
class Bracket:
    def __init__(self,n,p,r=.023,detail=True,shaft='长臂铬钢',squeeze=.812):
        self.name=n;self.r=r
        self.host=group('路灯  /  '+n,p=p,sz=.041)
        self.base=group(n+'  /  根座',p=self.host,sz=.077)
        self.out=group(n+'  /  肘弯',p=self.base,sz=.064)
        self.pivot=group(n+'  /  灯头枢轴',p=self.host,sz=.119)
        self.neck=group(n+'  /  锁紧颈',(-.53,0,.107),p=self.pivot,sz=.035)
        self.tangent=group(n+'  /  末端曲率',(-1.,0,0),p=self.neck,sz=.029)
        self.tube=hooktube('弯臂 '+n,self.host,(self.base,self.out,self.tangent,self.neck),shaft,r,30,.841)
        self.glow=lens_material('晶碗调光 '+n,.0001)
        self.shade=head('灯罩 '+n,(-.127,0.,.107),self.pivot,self.glow,detail=detail)
        self.shade.scale=(1.,squeeze,.932)
        self.coupling=cyl('铆合短套',(.044,0.,0.),.045,.17,'支点轴承',18,self.neck,(0,90,0),.002)
        torus('压线环',(-.033,0.,0.),.044,.0035,'Stainless edge',20,self.neck,(0,90,0),s=5)
        self.root=cyl('承插套',(0,0,0),r*1.68,.159,'支点轴承',16,self.base,b=.003)
        torus('锁紧圈',(0,0,.061),r*1.69,.0041,ALLOY,20,self.root,s=4)
    def pose(self,f,base,ctrl,tip,M,s,sweep,width=1.,height=1.,reach=1.):
        # Length of the incoming tangent and mechanical depth are independent of the bulb scale.
        s=max(.0004,s);width=max(.001,width);height=max(.001,height)
        loc(self.base,(f,base));loc(self.out,(f,ctrl-base))
        orient(self.root,(ctrl-base).to_track_quat('Z','Y').to_matrix(),f)
        scale(self.root,(f,(width,width,height)))
        loc(self.pivot,(f,tip));orient(self.pivot,M,f)
        scale(self.pivot,(f,s))
        loc(self.tangent,(f,(-sweep/s,.0,.0)))
        key(self.tube.data,'bevel_depth',[(f,self.r*width)])
        if reach<1. or 'has_travel' in self.tube:
            self.tube['has_travel']=True
            key(self.tube.data,'bevel_factor_end',[(f,max(.001,min(1.,reach)))])
    def lamp(self,samples):
        power(self.glow,*[(f,max(.00001,float(v))) for f,v in samples])
    def delay(self,start):
        if start<=G.lo:return
        for obj in self.host.children_recursive:
            if obj.type in ('CURVE','MESH','FONT'):
                key(obj,'hide_render',[(G.lo,True),(start-1,True),(start,False)])
def alloy_beam(n,p,m,sz=1.,N=10):
    return cyl(n,(0,0,0),1.,1.,m,N,p)
def caplight(n,p,m,from_x,length,base,extra=0.):
    q=group(n,(from_x,0.,.0),p=p)
    rod('紧固颈',(-length,0.,0.),(0,0.,0.),base,m,14,q)
    for j in [-1.,1.]:cyl('紧固件',(-length/2.,j*.071,extra),.013,.071,LUG,7,q,(90,0,0))
    return q
def showline(n,p,A,B,m,r):
    return rod(n,A,B,r,m,14,p)
def curve_pose(layer,A,B,f,r):
    seat(layer,A,B,r,f,V((.021,-1.,.012)))
