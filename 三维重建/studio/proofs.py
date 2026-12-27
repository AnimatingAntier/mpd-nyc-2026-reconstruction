"""Generate stills for the offline shot guide, from the editable composition or prepared 10-bit cache.
The optional --clay folder is created by clay.py. This never reads the reference clip.
"""
from timeline import *
import finish,argparse,time,json
SELECT=[42,64,96,126,163,213,259,293,320,364,418,468,487,506,525,546,555,613,662,681,720,777,814,841,853,884,897,912,947,996,1017,1041,1084,1120,1142,1169,1185,1212,1284,1343,1392,1447,1460,1483,1506,1541,1586,1626,1648,1714,1795,1876,1924]
EXTRA={0:[7,13,18,23,27,53,70,75,78,81,84,89,92,96],1:[8,36],2:[72,76,79,83,88,91,94,98,101,104,107,110],3:[124],5:[190,193,197,200,203,205,210,211,214,215,216,223,232,239],6:[243,252],7:[271,307],8:[337],9:[348,361,375,389],
    10:[399,434],11:[452],12:[480],14:[522],15:[539],17:[575,601],18:[637],19:[689],
    20:[694,704,734],21:[742,756,806],22:[817],23:[819,823,831,837,838,842,845],24:[846,861],25:[864,870,887],26:[891,900],27:[901,908,913,918],28:[919,927,939,957,974],
    29:[987,1004],30:[1023],32:[1058,1086,1105],33:[1110,1112,1115,1118,1123,1127],34:[1128,1129,1133,1137,1141,1143],
    35:[1144,1150,1154,1158,1162,1173,1181],36:[1182,1183,1184],
    37:[1187,1197,1206,1209,1213,1216,1224,1229,1231,1234,1235,1236,1243,1252],
    38:[1268,1298],39:[1319,1346,1358],40:[1387,1415],41:[1434,1437,1440,1444,1450,1453,1456,1459],42:[1470,1478],43:[1491],
    44:[1498],45:[1511,1516,1522,1529,1536,1542,1550,1558,1565,1570,1573,1575],46:[1576,1578,1581,1582,1584,1585,1587,1588,1590,1591,1592,1593],47:[1594,1596,1598,1599,1600,1601,1604,1607,1608,1610,1612,1613,1614,1615,1616,1617,1618,1619,1622,1624,1625],48:[1627,1631,1640,1657,1665,1669,1671,1673,1675,1676],
    49:[1681,1742],50:[1760,1824],51:[1841,1901]}
REVIEW=ART/'review'
def hero(n):
    return SELECT[int(n)]
def points(n):
    return list(dict.fromkeys([hero(n)]+EXTRA.get(int(n),[])))
def file(n,f=None):
    if f is None:f=hero(n)
    return f'{n}_{f:04d}.jpg'
def shot_frame(n,f):return f-1 if n=='00' else f+LEAD
def bgr8(packed,active=True):
    y,u,v=planes(packed)
    if active:
        y=y[TOP:TOP+ACTIVE];u=u[TOP//2:(TOP+ACTIVE)//2];v=v[TOP//2:(TOP+ACTIVE)//2]
    l=(y.astype(np.float32)-64.)*(255./876.)
    if np.min(u)==np.max(u)==np.min(v)==np.max(v)==512:
        return cv2.cvtColor(np.uint8(np.clip(l+.5,0.,255.)),cv2.COLOR_GRAY2BGR)
    M=np.float32([[2.,0.,0.],[0.,2.,.5]])
    def up(s):
        return (cv2.warpAffine(np.float32(s),M,(l.shape[1],l.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-512.)*(255./896.)
    b,r=up(u),up(v)
    rgb=cv2.merge([l+b*1.8556,l-b*.1873243-r*.4681243,l+r*1.5748])
    return np.uint8(np.clip(rgb+.5,0.,255.))
def save(dst,bgr,width=1728,quality=96):
    dst=Path(dst);dst.parent.mkdir(parents=True,exist_ok=True)
    if width and bgr.shape[1]!=width:
        bgr=cv2.resize(bgr,(width,round(width*bgr.shape[0]/bgr.shape[1])),interpolation=cv2.INTER_AREA)
    ok,data=cv2.imencode('.jpg',bgr,[cv2.IMWRITE_JPEG_QUALITY,quality])
    if not ok:raise OSError(dst)
    dst.write_bytes(data.tobytes())
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache',type=Path)
    ap.add_argument('--clay',type=Path)
    ap.add_argument('--stage',nargs='+',choices=list(CUT))
    ap.add_argument('--ready',action='store_true')
    ap.add_argument('--skip',action='store_true')
    ap.add_argument('--title',action='store_true')
    args=ap.parse_args()
    cv2.setNumThreads(4)
    if args.clay:
        for n in list(CUT)[:49]:
            a=args.clay/(Path(file(n)).stem+'.png')
            if not a.is_file() and args.ready:continue
            bgr=cv2.imdecode(np.frombuffer(a.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
            if bgr is None or bgr.shape!=(867,1920,3) or np.std(bgr)<2.:raise RuntimeError(a)
            save(REVIEW/'model'/file(n),bgr,1920)
    def img(k):
        return bgr8(finish.load(args.cache,k) if args.cache else finish.picture_data(k))
    for n in (args.stage or list(CUT)):
        if args.cache and args.ready and not (args.cache/n/'frames.json').is_file():continue
        for i,f in enumerate(points(n)):
            k=shot_frame(n,f)
            if ORDER[k]!=n:raise ValueError((n,f,ORDER[k]))
            path=REVIEW/file(n,f)
            if args.skip and path.is_file() and (REVIEW/'thumb'/file(n)).is_file():continue
            bgr=img(k)
            save(path,bgr,1920 if not i else 1640,97)
            if not i:save(REVIEW/'thumb'/file(n,f),bgr,552,94)
        print('PRINT',n,points(n),flush=True)
    if args.title:
        for k in range(96):
            dst=REVIEW/'intro'/('%02d.jpg'%k)
            if args.skip and dst.is_file():continue
            save(dst,img(k),1280,95)
            if k%24==23:print('INTRO',k+1,'of 96',flush=True)
if __name__=='__main__':main()
