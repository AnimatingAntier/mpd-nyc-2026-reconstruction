"""Mechanical registration, street shot. All distances in 1920-gate pixels.
These are offsets from projected world-space pivots, independent of the
camera move. The stations publish their own editable timing and ink curves.
"""
# Role, in, fully visible, release, off, optional X, Y and instrument width.
STOPS={
 'Danae Gosset':(1511,1515,1571,1583,[(1511,-14),(1514,-8),(1517,-3),(1519,17),(1520,23),(1521,24),(1522,19),(1524,9),(1529,0),(1562,0),(1568,6),(1571,22),(1573,34),(1574,41),(1575,52)],
     [(1511,1),(1516,0),(1538,0),(1564,0),(1571,5),(1574,6),(1575,5)]),
 'Credit underline':(1514,1517,1574,1577,[(1513,10),(1521,11),(1535,15),(1551,14),(1565,14),(1571,35),(1575,61)],[(1511,-10),(1522,-5),(1527,-2),(1541,-1),(1566,0),(1571,5),(1575,1)]),
 'Joint':(1530,1535,1574,1577,[(1511,0),(1534,2),(1550,0),(1566,5),(1571,21),(1575,50)],[(1541,0),(1562,2),(1571,7),(1575,1)]),
 'Lantern node':(1547,1551,1575,1578,[(1511,-13),(1541,-14),(1555,-9),(1571,0),(1575,4)],[(1511,1),(1541,2),(1556,6),(1571,9),(1575,11)]),
 'Pull ring':(1524,1526,1574,1578,-.51,2,[(1524,65),(1531,71),(1542,72),(1566,68),(1575,64)]),
 'Meter tracking':(1515,1517,1571,1575,[(1516,-2),(1526,-3),(1543,-4),(1575,-2)],[(1516,-5),(1531,-4),(1565,-5)],[(1516,58),(1525,69),(1541,68),(1574,61)]),
 'Meter tracking high':(1522,1529,1573,1576,[(1514,20),(1527,16),(1546,14),(1558,23),(1571,14)],[(1514,7),(1534,5),(1545,3),(1558,8),(1574,6)],[(1522,12),(1528,41),(1533,50),(1545,49),(1574,46)]),
 'TRFF.LGHS_02':(1516,1522,1572,1576,[(1515,-6),(1523,-12),(1532,-4),(1541,0),(1551,1),(1567,1),(1573,9),(1575,13)],
    [(1512,-6),(1520,-5),(1532,2),(1542,4),(1554,-3),(1565,-8),(1572,-7),(1575,-10)],
    [(1515,113),(1525,114),(1538,108),(1545,102),(1551,95),(1566,84),(1573,81),(1575,77)]),
 'TRFF.LGHS_01':(1518,1522,1574,1576,[(1512,-20),(1519,-31),(1526,-23),(1533,-14),(1541,1),(1554,-2),(1569,-10),(1575,-13)],[(1513,0),(1535,1),(1541,-2),(1563,-5),(1575,-5)],[(1515,67),(1527,67),(1543,66),(1575,57)]),
 'TRFF.LGHS_03':(1517,1521,1572,1576,[(1518,-26),(1541,-26),(1571,-26)],-6,[(1517,29),(1524,43),(1541,51),(1574,47)]),
 'Walk overlay':(1527,1532,1572,1576,[(1518,-43),(1541,-39),(1571,-39)],-18),
 'Road sign':(1518,1525,1573,1576,4,9,[(1512,47),(1533,53),(1563,51),(1575,47)]),
 'Bollard':(1513,1516,1575,1578,[(1518,-7),(1541,2),(1557,6),(1570,8),(1575,-18)],4,[(1512,38),(1541,38),(1571,34)]),
 'Deck mark':(1515,1516,1571,1575,[(1511,18),(1541,15),(1562,13),(1568,6),(1571,-7),(1575,-35)],[(1511,9),(1541,8),(1560,9),(1571,-2),(1575,-14)],[(1514,59),(1541,56),(1574,53)]),
 'Structural centres':(1519,1524,1574,1577,[(1511,35),(1541,28),(1563,32),(1570,24),(1575,21)],[(1511,13),(1541,11),(1563,11),(1570,6),(1575,6)],[(1526,79),(1541,76),(1571,71)]),
 'Tower foot':(1516,1518,1572,1576,[(1511,35),(1541,28),(1563,32),(1570,24),(1575,21)],[(1511,13),(1541,11),(1563,11),(1570,6),(1575,6)]),
 'Level ladder':(1513,1514,1570,1574,[(1511,13),(1541,7),(1562,4),(1572,-16)],5),
 'Upper triangle':(1523,1526,1575,1579,[(1526,28),(1541,28),(1562,28),(1575,28)],[(1526,-21),(1534,-1),(1546,3),(1573,6)]),
 'Lower triangle':(1516,1519,1573,1576,[(1516,30),(1541,31),(1564,31),(1571,29)],[(1511,21),(1537,34),(1568,33)]),
 'Registration':(1514,1518,1572,1575,[(1516,12),(1541,-2),(1563,-1),(1571,-24),(1575,-49)],[(1511,4),(1541,5),(1566,4),(1574,-16)],[(1511,68),(1538,66),(1568,62),(1575,51)]),
 'Truss point':(1520,1522,1572,1575,[(1516,8),(1541,7),(1564,7),(1569,-11),(1573,-34)],[(1516,9),(1541,9),(1564,9),(1574,-9)],[(1520,12),(1523,21),(1526,21),(1531,29),(1541,25),(1567,23),(1575,21)]),
 'Display':(1536,1539,1573,1576,-12,8),
 'Credit • screen':(1535,1537,1574,1577),
 'Credit • torch':(1541,1544,1575,1578),
 'Display • meter':(1537,1540,1574,1576),
 'Walking path':(1528,1534,1573,1576)}
LINKS={'Credit • screen':('Joint','Display',1536,1540),'Credit • torch':('Joint','Lantern node',1541,1548),
       'Display • meter':('Display','Meter tracking high',1537,1543),'Walking path':('TRFF.LGHS_02','Road sign',1527,1538)}
TITLE={'cap_height':[(1511,22.4),(1517,23.4),(1520,25.6),(1524,31.2),(1528,33.),(1535,35.7),(1542,36.),(1563,34.7),(1570,32.4),(1575,28.6)],
 'thin_width':[(1511,314.),(1514,312.),(1517,299.),(1518,271.),(1519,229.),(1520,201.),(1521,142.),(1522,96.),(1523,89.),(1524,91.),(1527,89.),(1541,91.7),(1560,89.),(1571,82.),(1575,73.)],
 'bold_width':[(1511,94.),(1514,77.),(1519,87.),(1520,128.),(1521,136.),(1522,124.),(1523,117.),(1524,130.),(1527,119.),(1541,126.),(1560,121.),(1571,112.),(1575,98.)],
 'between':[(1511,6.),(1518,6.),(1522,11.),(1531,14.),(1565,14.),(1575,11.)],
 'pull':[(1511,1.),(1515,1.),(1517,.824),(1519,.317),(1521,.031),(1523,0.)],
 'smear':[(1511,14.),(1516,17.),(1519,11.),(1521,6.),(1523,1.7),(1525,.0),(1569,.0),(1573,2.6),(1575,6.9)],
 'drag':[(1511,0.),(1518,.0),(1520,8.),(1521,11.),(1522,7.),(1524,1.),(1527,.0),(1570,0.),(1575,3.1)]}
def role(name):
    return next((key for key in STOPS if name==key or name.startswith(key+'.')),None)
def props(tag):
    start,solid,end,off,*motion=STOPS[tag]
    ink=.902 if tag=='Danae Gosset' else .864
    if tag in ['Upper triangle','Lower triangle','Bollard']:ink=.707
    if tag in LINKS:ink=.763
    d={'role':tag,'timing':1.,'amount':[(start,0.),(solid,ink),(end,ink),(off,0.)]}
    for key,x in zip(['slide_x','slide_y','instrument'],motion):d[key]=x
    if tag=='Danae Gosset':d.update(TITLE)
    if tag in LINKS:
        d['travel']=[(LINKS[tag][2],0.),(LINKS[tag][3],1.)]
    if tag=='Walking path':d['arrow_phase']=[(1531,.26),(1539,.837),(1542,.819),(1558,.691),(1573,.776)]
    # The last few exposures are taken during the pullback. Separate
    # shutter lengths prevent the rear and foreground markers from smearing together.
    drag=0.
    if tag in ['Registration','Truss point','Level ladder','Deck mark']:drag=13.61
    if tag in ['Structural centres','Tower foot']:drag=3.467
    if tag in ['TRFF.LGHS_02','TRFF.LGHS_03','Road sign']:drag=8.691
    if drag:d['sweep']=[(1567,0.),(1570,.186*drag),(1572,.447*drag),(1574,.739*drag),(1575,drag)]
    # Compensate for the plate and the upper truss on separate decks.
    if tag in ('Deck mark','Structural centres','Tower foot','Level ladder','Registration','Truss point','Lower triangle','Upper triangle'):
        dx,dy={'Deck mark':(.36,-8.91),'Upper triangle':(3.,-13.),'Lower triangle':(9.,-14.),
               'Structural centres':(3.,-9.),'Tower foot':(3.,-9.),'Level ladder':(0.,-7.),'Registration':(8.,-8.),'Truss point':(9.,-9.)}[tag]
        for prop,delta in [('slide_x',dx),('slide_y',dy)]:
            v=d[prop];d[prop]=[(t,x+delta)for t,x in v]if isinstance(v,list)else v+delta
    d['symbol_scale']=1.
    d['weight']=.911 if tag not in ['Meter tracking','Structural centres'] else .879
    return d
def build():
    from rig import G,custom,prop
    for item in G.fx.objects:
        if item.get('fx_type') not in ('survey','credit','route'):continue
        key=role(item.name)
        if not key:continue
        # These empties have only custom property animation. Retain their
        # parenting, text, marks, ink and link targets.
        item.animation_data_clear()
        for name,value in props(key).items():
            if isinstance(value,list):custom(item,name,*value)
            else:prop(item,name,value)
        if key=='Meter tracking high':
            item['label']='BUILDING.0X';item['font_px']=9.3
        if key=='Meter tracking':item['label']=''
