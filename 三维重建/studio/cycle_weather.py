"""Keyable optical cues for the landing. All control points use the visible
image area. Distances on the gate are expressed as fractions, not output pixels.
All nodes are recreated in Blender. Changing an optical parameter does not
require rebuilding the bicycle meshes.
"""
def settings():
    out=[]
    def add(title,kind,x,y,**opts):
        out.append((title,kind,x,y,opts))
    add('气雾   /   Crosswind','street_haze',.5,.5,amount=1.,seed=486,defocus=.557,
        fog=.914,drift=.781,scatter=.947,low_light=.978,variation=1.077)
    # k, centre x/y, x/y radius, incident light. These are soft volumetric sources,
    # modulated by three advected turbulent density fields in cycle_drift.
    def cloud(title,skew,gain,steps):
        frame,x,y,w,h,b=zip(*steps)
        def anim(seq,scale=1.):return [(k,val/scale) for k,val in zip(frame,seq)]
        add(title,'street_smoke',anim(x,1920.),anim(y,867.),w=anim(w,1920.),h=anim(h,867.),
            power=anim(b),amount=1.,skew=skew,turbulence=gain)
    cloud('西   /   Overhead',.078,.74,[
        (891,61,183,142,189,.083),(900,178,181,287,246,.089),(919,348,53,407,253,.246),
        (937,385,54,406,262,.237),(974,427,22,427,261,.216)])
    cloud('西   /   Service lamp',-.471,1.123,[
        (891,-24,341,201,172,.151),(895,51,344,237,166,.194),(900,162,333,189,158,.253),
        (908,214,333,182,161,.224),(919,321,331,166,109,.38),(930,328,334,153,118,.361),
        (942,345,351,171,115,.339),(954,361,341,157,122,.349),(974,408,327,172,119,.296)])
    cloud('西   /   Upper vapour',-.137,1.23,[
        (891,-44,307,135,147,.001),(900,201,314,107,117,.056),
        (919,367,281,83,141,.172),(942,401,292,98,151,.182),(974,404,271,96,131,.173)])
    cloud('西   /   Entrance low beam',.185,.829,[
        (891,104,569,266,192,.075),(900,271,513,308,264,.153),(910,349,526,229,241,.194),
        (919,381,541,263,191,.258),(931,437,519,237,213,.298),(951,464,498,211,204,.294),
        (974,497,458,179,217,.235)])
    cloud('东   /   Rim light',.067,1.017,[
        (891,926,23,237,302,.04),(900,958,14,288,197,.115),(913,1026,101,219,288,.186),
        (919,1031,83,201,171,.389),(942,1047,68,193,176,.393),(974,1044,75,176,229,.373)])
    cloud('东   /   Fog spill',-.127,1.,[
        (891,1373,329,237,264,.128),(900,1424,162,274,236,.124),(919,1366,173,241,222,.205),
        (942,1362,156,216,234,.173),(974,1317,148,213,241,.16)])
    cloud('东   /   Diagonal opening',-.538,1.014,[
        (891,1451,503,214,193,.087),(900,1478,408,212,187,.104),(919,1456,371,194,237,.212),
        (942,1444,382,167,229,.23),(974,1421,386,169,249,.223)])
    cloud('东   /   Side mist',.146,1.123,[
        (891,1672,337,61,113,.015),(900,1657,235,128,88,.052),(919,1535,285,83,116,.107),
        (942,1558,297,92,129,.089),(974,1556,303,94,149,.088)])
    cloud('东   /   Low diffusion',.311,.718,[
        (891,1734,717,304,165,.048),(900,1714,629,281,189,.057),(919,1523,583,276,183,.071),
        (942,1467,617,267,212,.114),(974,1436,648,269,192,.114)])
    cloud('逆光   /   Cold ambient',-.016,.713,[
        (891,831,194,622,273,.024),(900,891,102,566,312,.071),
        (919,673,217,806,411,.095),(942,616,172,811,374,.094),(974,669,114,829,389,.089)])
    add('钢材高光   /   Specular light','street_silver',.5,.5,amount=1.,bloom=.421,
        return_gain=1.182,blade=.769,sharp=.678,
        flare=[(891,.109),(900,.233),(912,.328),(918,.412),(919,.216),
               (932,.261),(942,.382),(951,.914),(960,1.584),(974,2.219)])
    add('分区关灯   /   Scan gates','street_gate',.5,.5,amount=1.,
        early=[(891,.0),(900,.0),(901,1.),(904,1.),(905,.0),(974,.0)],
        upper=[(891,.0),(904,.0),(905,1.),(907,1.),(908,.0),(974,.0)],
        black=[(891,.0),(907,.0),(908,1.),(918,1.),(919,.0),(974,.0)],
        relight=[(891,.0),(918,.0),(919,1.),(920,.0),(974,.0)],
        threshold=.376,keep=.932,shutter=.73,stairs=.982,decay=.942,
        split_x=.263,split_y=.187,right_x=.581,right_y=.772)
    add('横移回读  01   /   Frame buffer','street_delay',.571,.311,seed=124,
        amount=[(891,.0),(913,.0),(914,.181),(915,.478),(916,.701),(917,.853),(918,.914),
              (919,.557),(920,.484),(922,.387),(924,.157),(926,.0),(974,.0)],
        w=.241,h=.307,edge=.718,speed=.86,
        tail=[(891,.18),(914,.18),(918,.442),(919,.296),(924,.148),(974,.0)])
    add('横移回读  02   /   Lower buffer','street_delay',.635,.769,seed=817,
        amount=[(891,.0),(912,.0),(913,.134),(915,.292),(918,.773),
              (919,.523),(921,.311),(924,.176),(926,.0),(974,.0)],
        w=.256,h=.184,edge=.621,speed=.78,
        tail=[(891,.16),(914,.16),(918,.437),(919,.358),(924,.132),(974,.0)])
    add('反射    /   Glaze','diffusion',.5,.5,amount=1.,radius=.00073,soft=.153,
        threshold=.514,halo=.128,flare=.021)
    return out

def build():
    from rig import board,loc
    from cycle_lens import interpolation
    for title,kind,x,y,d in settings():
        xy=isinstance(x,list)
        obj=board(title,kind,x[0][1] if xy else x,y[0][1] if xy else y,**d)
        if xy:
            for (k,u),(_,v) in zip(x,y):loc(obj,(k,(u,v,.0)))
        interpolation(obj,'LINEAR')
