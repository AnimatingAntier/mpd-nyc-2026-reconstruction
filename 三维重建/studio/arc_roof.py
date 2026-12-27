"""34 · Outer chrome rack. Four controls per curved arm.
The entrance, centre and exit guides parameterise the fan in 3D. The end of
the last tangent defines the lamp's orientation, so a curve and its crimp
can never separate. Each guide is a set of construction marks in the camera
reference plane, not a collection of frames. Depth comes from the mount.
"""
from street_forge import *
# station 0, 4 and 8 on the returning rack. Each line gives the root, elbow,
# tangent and socket. All stations share these eight guide poses.
PROFILES=(
   (1128,
     (1232.7, 369.0, 1373.8, 251.1, 1376.8, 229.3, 1369.5, -65.0),
     (1135.0, 359.5, 1216.6, 264.7, 1229.3, 141.1, 1101.9, -79.0),
     (1037.3, 350.0, 1084.6, 270.5, 1004.9, 51.8, 915.7, -7.0),
   ),
   (1131,
     (1222.1, 369.0, 1364.9, 249.1, 1355.7, 210.8, 1378.7, -48.0),
     (1126.8, 359.5, 1217.8, 254.5, 1204.5, 175.4, 1127.2, -68.0),
     (1032.0, 350.0, 1081.5, 271.6, 1045.4, 180.0, 929.6, -7.0),
   ),
   (1134,
     (1204.8, 369.0, 1354.7, 242.4, 1333.1, 193.2, 1389.1, -23.0),
     (1110.8, 359.5, 1213.5, 241.0, 1191.7, 172.5, 1138.3, -56.0),
     (1018.6, 350.0, 1083.6, 245.7, 1035.9, 163.0, 929.4, 0.0),
   ),
   (1136,
     (1195.5, 369.7, 1372.4, 211.8, 1325.1, 141.6, 1399.7, 6.0),
     (1102.8, 360.2, 1230.4, 204.9, 1154.5, 150.0, 1172.7, -22.0),
     (1008.0, 350.8, 1084.2, 221.4, 1009.6, 145.0, 943.8, 3.0),
   ),
   (1138,
     (1181.5, 371.1, 1335.8, 234.0, 1333.1, 162.6, 1407.7, 29.0),
     (1093.7, 361.6, 1208.6, 222.1, 1170.4, 149.0, 1178.3, 14.0),
     (1004.1, 352.2, 1077.8, 219.1, 1006.4, 133.7, 944.3, 13.0),
   ),
   (1140,
     (1170.2, 372.6, 1323.5, 233.4, 1350.1, 152.4, 1420.5, 62.0),
     (1084.2, 363.1, 1191.7, 240.4, 1174.6, 166.8, 1210.1, 43.0),
     (997.6, 353.6, 1066.3, 248.6, 1023.0, 182.7, 990.9, 35.0),
   ),
   (1142,
     (1156.1, 374.0, 1307.7, 236.0, 1374.0, 157.9, 1418.3, 117.0),
     (1071.3, 364.5, 1197.8, 229.7, 1182.2, 172.9, 1227.9, 92.0),
     (988.3, 355.0, 1081.3, 224.6, 1018.7, 186.9, 1011.5, 68.0),
   ),
   (1143,
     (1153.3, 374.7, 1294.5, 236.6, 1381.4, 171.0, 1433.3, 133.0),
     (1069.5, 365.2, 1186.3, 235.7, 1199.8, 170.4, 1239.3, 119.0),
     (987.7, 355.7, 1078.5, 228.2, 1025.8, 192.8, 1030.8, 84.0),
   ),
)
def profile(f,i):
    t=min(1.,i/8.)
    q0=(1-t)*(1-2*t);q1=4*t*(1-t);q2=t*(2*t-1)
    if i>8:
        ex=(i-8)*.209
        q0=0.;q1=-ex;q2=1.+ex
    vals=[]
    for k,a,b,c in PROFILES:
        vals.append([k]+[q0*u+q1*v+q2*w for u,v,w in zip(a,b,c)])
    return [val(vals,f,j)for j in range(1,9)]
def rack(lens,f,i,base_y,tip_y,bank,size,behind=False):
    order=1.647+.866*i if behind else i
    ax,ay,bx,by,cx,cy,dx,dy=profile(f,order)
    a=val([(1136,0.),(1138,.737),(1140,.924),(1142,1.),(1143,.269)],f)
    ax+=3.2*a;bx+=7.8*a
    cx+=7.76*a;dx+=a*(12.7+4.4*math.cos(i*.633))
    dy+=3.6*a
    if behind:
        # Inner set uses the same bell-shaped locus at a different depth.
        # Its sockets emerge between the outer brackets, on a shorter pitch.
        turn=smooth(1134.,1142.,f)
        ax-=12.-4.*turn;ay-=6.
        bx-=13.-11.*turn;by-=19.
        cx-=19.+9.*turn-.31*i;cy-=19.*turn
        dx+=-9.-8.*turn+1.91*i
        dy+=18.+2.7*i-(41.+1.3*i)*turn
    else:
        fade=(1.-smooth(1133.,1137.,f))*smooth(7.,10.,order)
        dy-=50.*fade
        cy-=38.*fade
        cx+=.47*fade
    depth=tip_y+.053
    base=lens.ray(f,ax,ay,base_y)
    ctrl=lens.ray(f,bx,by,(base_y+depth*.61)/1.61)
    end=lens.ray(f,dx,dy,depth)
    joint=lens.ray(f,cx,cy,depth+.183)
    line=end-joint
    ang=math.degrees(math.atan2(-line.z,line.x))
    recede=math.degrees(math.asin(line.y/line.length))
    M=basis_x(ang,bank,recede)
    return ax,ay,base,ctrl,end-M@V((-.53*size,0.,.107*size)),M,line.length
