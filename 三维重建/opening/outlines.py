"""Create only the visible outlines of the declaration as reusable curves.
Noto Sans SC Variable and Montserrat are used from the workstation.
"""
from pathlib import Path
import math,json,sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
TEXT='本视频由Astra6.3临摹生成'
FONTS=ROOT.parent/'assets'/'fonts'
class Curves(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.paths=[]
    def _moveTo(self,p):self.paths.append([p])
    def _lineTo(self,p):self.paths[-1].append(p)
    def _curveToOne(self,a,b,c):
        base=self.paths[-1][-1]
        for n in range(1,17):
            t=n/16;u=1-t
            self._lineTo([u*u*u*base[i]+3*u*u*t*a[i]+3*u*t*t*b[i]+t*t*t*c[i] for i in (0,1)])
    def _qCurveToOne(self,a,b):
        base=self.paths[-1][-1]
        for n in range(1,13):
            t=n/12;u=1-t
            self._lineTo([u*u*base[i]+2*u*t*a[i]+t*t*b[i] for i in (0,1)])
@lru_cache(None)
def fnt(weight):
    if isinstance(weight,str):ff=TTFont(FONTS/('Montserrat-'+weight+'.otf'));gs=ff.getGlyphSet()
    else:ff=TTFont(FONTS/'NotoSansSC-VF.ttf');gs=ff.getGlyphSet(location={'wght':float(weight)})
    return (ff,gs)
def line(text,weight,left,top,em,kern,stretch=1,tracking=0):
    font,gs=fnt(weight)
    scale=em/font['head'].unitsPerEm
    x=0;items=[]
    minx,miny,maxx,maxy=1e9,1e9,-1e9,-1e9
    for n,ch in enumerate(text):
        g=gs[font.getBestCmap()[ord(ch)]]
        pt=Curves(gs);g.draw(pt)
        bd=BoundsPen(gs);g.draw(bd)
        sp=SVGPathPen(gs);g.draw(sp)
        l,b,r,t=bd.bounds
        x+=kern.get(text[max(0,n-1):n+1],0)
        minx=min(minx,x+l*scale);maxx=max(maxx,x+r*scale)
        miny=min(miny,-t*scale);maxy=max(maxy,-b*scale)
        items.append({'ch':ch,'x':x,'path':sp.getCommands(),'coords':pt.paths})
        x+=g.width*scale+tracking
    for g in items:
        g['x']=left+stretch*(g['x']-minx)
        g['y']=top-miny
        g['sx']=scale*stretch
        g['sy']=-scale
        g['coords']=[[[round(g['x']+g['sx']*u,3),round(g['y']+g['sy']*v,3)] for u,v in curve] for curve in g['coords']]
    return items,(left,top,round((maxx-minx)*stretch,2),round(maxy-miny,2))
def register(k):
    # Three different optical sizes, on the same left bearing.
    # (ink width, top, height in em, optical weight, tracking)
    sets={
        5:[(439.,312.,101.,826,5.1),(474.,427.,145.,'ExtraBold',-3.6),(446.,551.,105.,781,4.42)],
        6:[(371.,315.,89.,649,12.45),(491.,423.,154.,'ExtraBold',-4.81),(390.,558.,92.,687,11.73)],
        7:[(413.,296.,108.,836,5.11),(486.,422.,164.,'Bold',-2.87),(438.,559.,111.,805,4.4)],
        8:[(445.,319.,92.,619,13.31),(463.,425.,143.,'Black',-3.16),(449.,553.,91.,664,13.33)],
        9:[(445.,301.,101.,809,3.61),(448.,418.,153.,'ExtraBold',-4.46),(453.,551.,107.,785,3.127)]
    }
    if k>=10:
        from astra_letters import line as lettering
        sets[10]=[(448.,310.,99.,823,3.17),(478.,425.,101.,'Bold',0),(452.,548.,103.,784,3.67)]
        sets[11]=[(413.,317.,93.,712,6.97),(476.,426.,98.,'Bold',0),(416.,546.,96.,736,6.47)]
        sets[12]=[(449.,303.,108.,831,4.71),(459.,425.,99.,'Bold',0),(451.,544.,108.,821,4.71)]
        sets[13]=[(456.,307.,98.5,801,4.83),(472.,424.,98.7,'Bold',0),(458.,546.,103.,775,4.471)]
    columns=[TEXT[:4],TEXT[4:-4],TEXT[-4:]]
    out=[];box=[]
    shift={5:730.,6:721.,7:725.,8:731.,9:737.,10:727.,11:727.,12:734.,13:729.}[k]
    for row,(txt,(width,top,size,weight,tracking)) in enumerate(zip(columns,sets[k])):
        kern=({'As':1.8,'st':1.29,'tr':1.91,'ra':1.11,'a6':3.116,'6.':2.78,'.3':1.63} if row==1 else
             {'本视':1.21,'频由':2.3,'临摹':.391,'摹生':1.1,'生成':1.56})
        left=shift+(0 if row!=1 else -2.17)
        if row==1 and k>=10:
            sub,rec=lettering(Curves,left,top,width,size)
            out.extend(sub);box.append(rec)
            continue
        _,rec=line(txt,weight,left,top,size,kern,1.,tracking)
        sub,rec=line(txt,weight,left,top,size,kern,width/rec[2],tracking)
        for j,g in enumerate(sub):
            g.update(row=row,num=j)
        out.extend(sub);box.append(rec)
    return out,box
def build(preset=13):
    if preset>=5:return register(preset)
    kern={'As':3.,'st':.06,'tr':.6,'ra':-1.95,'a6':-.1,'6.':1.45,'.3':1.82}
    if preset==0:
        spec=[(TEXT[:4],765,744,335,83,{},1.0,4),(TEXT[4:-4],'Bold',732,450,107,kern,1.0,-.87),(TEXT[-4:],735,744,562,87,{},1.,4)]
    if preset==1:
        spec=[(TEXT[:4],580,762,348,68,{},1.0,5),(TEXT[4:-4],'ExtraBold',759,448,100,kern,.991,-3.65),(TEXT[-4:],760,762,550,86,{},1.,2.2)]
    if preset==2:
        spec=[(TEXT[:4],700,752,338,86,{},1.,5.7),(TEXT[4:-4],'Bold',748,448,98,kern,1.0,-.66),(TEXT[-4:],700,752,553,86,{},1.,5.7)]
    if preset==3:
        spec=[(TEXT[:4],570,751,353,71,{},1.,5.5),(TEXT[4:-4],'Bold',748,451,99,kern,1.,-.75),(TEXT[-4:],700,751,552,83,{},1.,5.5)]
    if preset==4:
        spec=[(TEXT[:4],725,756,342,85,{},1.,4.9),(TEXT[4:-4],'Bold',754,452,100,kern,1.0,-3.5),(TEXT[-4:],570,757,556,84,{},1.,5.3)]
    out=[];box=[]
    for i,l in enumerate(spec):
        g,rect=line(*l);out+=g;box.append(rect)
        for j,z in enumerate(g):z['row']=i;z['num']=j
    return out,box
def export(target,preset):
    g,b=build(preset)
    assert ''.join(x['ch'] for x in g)==TEXT
    target.mkdir(exist_ok=True,parents=True)
    print(preset,b)
    (target/'glyphs.json').write_text(json.dumps(g,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="3840" height="2160" viewBox="0 0 1920 1080">','<title>'+TEXT+'</title>','<g fill="#eeeeef">']
    for x in g:
        svg.append(f'<path id="char_{x["row"]}_{x["num"]}" transform="translate({x["x"]:.5f} {x["y"]:.5f}) scale({x["sx"]:.8f} {x["sy"]:.8f})" d="{x["path"]}"/>')
    svg+=['</g>','</svg>']
    (target/'Astra6.3.svg').write_text('\n'.join(svg),encoding='utf8')
if __name__=='__main__':export(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT,int(sys.argv[2]) if len(sys.argv)>2 else 13)
