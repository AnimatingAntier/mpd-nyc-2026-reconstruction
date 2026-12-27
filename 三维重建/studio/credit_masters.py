"""Hand-lettered sponsor slates. No pixel assets are used.
Run once to generate the pristine SVG and timing masters. Editing an exported
SVG or comps/credits.json is enough for the film renderer to use it.
"""
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from html import escape
import math,json
ROOT=Path(__file__).resolve().parents[1]
MASTERS=ROOT/'assets'/'credits'
W='#fff'
K='#000'
@lru_cache(12)
def font(face):
    return TTFont(ROOT/'assets'/'fonts'/(face+'.otf'))
def path(d,c=W,**kwargs):
    a=' '.join(f'{k.replace("_","-")}="{v}"' for k,v in kwargs.items())
    return f'<path d="{d}" fill="{c}" fill-rule="evenodd" {a}/>'
def stroke(d,w,c=W,join='round',end='round'):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="{join}" stroke-linecap="{end}"/>'
def circle(x,y,r,c=W):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def ring(x,y,r,t,c=W):return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" fill="none" stroke-width="{t}"/>'
def box(x,y,w,h,c=W):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def group(name,shapes,tr=''):return f'<g id="{escape(name)}" transform="{tr}">\n'+shapes+'\n</g>\n'
def text(body,x,y,w,h,face='Montserrat-Bold',spacing=0,c=W):
    f=font(face);gs=f.getGlyphSet();cm=f.getBestCmap()
    xb=yb=1e9;xe=ye=-1e9;s='';u=0.
    for i,ch in enumerate(body):
        g=gs[cm[ord(ch)]]
        p=SVGPathPen(gs);g.draw(p)
        b=BoundsPen(gs);g.draw(b)
        if b.bounds:
            l,d,r,t=b.bounds
            xb=min(xb,l+u);xe=max(xe,r+u);yb=min(yb,d);ye=max(ye,t)
            s+=path(p.getCommands(),c,transform=f'translate({u:.3f} 0)',id=f'Char_{i+1}')+'\n'
        u+=g.width+spacing
    return group(body,s,f'translate({x} {y}) scale({w/(xe-xb):.7f} {-h/(ye-yb):.7f}) translate({-xb} {-ye})')
def fit(ax,ay,bw,bh,VW,VH,d):
    return f'<g transform="translate({ax} {ay}) scale({bw/VW} {bh/VH})">{d}</g>'
def save(name,vw,vh,d):
    MASTERS.mkdir(parents=True,exist_ok=True)
    s=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" viewBox="0 0 {vw} {vh}" preserveAspectRatio="none">\n'
       f'<title>{name}</title>\n{d}\n</svg>\n')
    (MASTERS/(name+'.svg')).write_text(s,encoding='utf-8')
def first():
    save('49_With',61,23,text('with',0,0,61,23,'Montserrat-LightItalic',35))
    q=group('Disc',stroke('M19 2 A18 18 0 1 1 5 8',2)+ring(6,7,3.,2.)+circle(19,20,9))
    q+=text('Render Network',49,8,244,24,'Montserrat-Bold',-16)
    q+=ring(302,14,6.74,1.7)+text('R',299.3,10.8,5.7,6.4,'Montserrat-ExtraBold')
    save('49_Render_Network',310,40,q)
    save('49_Adobe',90,80,path('M0 80 L33 0 H57 L90 80 H65 L44.9 27.5 30.1 61.8 H47.3 L53.4 80 Z'))
    r=path('M0 1 H17 L26 10 Q34 -1 54 1 V28 Q27 25 27 44 V90 H0 Z')
    u=path('M61 1 H88 V48 C88 59 93 65 102 65 S117 59 117 48 V1 H145 V90 H129 L120 81 Q109 92 93 92 C73 92 61 78 61 55Z')
    n=path('M152 1 H169 L177 10 Q190 0 203 0 C225 0 237 14 237 37 V90 H209 V41 Q209 25 195 25 Q180 25 180 41 V90 H152 Z')
    w=path('M234 1 H262 L276 49 292 1 H311 L327 49 340 1 H367 L340 90 H314 L300 42 284 90 H262 Z')
    a=path('M364 32 Q369 0 403 0 Q441 0 441 40 V90 H425 L417 81 Q405 92 391 92 C369 92 360 78 360 65 C360 44 376 37 399 37 H414 Q414 22 401 22 Q391 22 389 32 Z M414 54 H398 Q387 54 387 63 Q387 71 398 71 Q414 71 414 54 Z')
    y=path('M437 1 H469 L487 47 L504 1 H535 L486 119 H457 L472 81 Z')
    save('49_Runway',535,119,''.join(group('Runway_'+i,j) for i,j in zip('runway',[r,u,n,w,a,y])))

def partners():
    save('50_In_partnership',224,24,text('in partnership with',0,0,224,24,'Montserrat-LightItalic',-12))
    s=path('M70 13 V36 C54 26 42 22 32 22 C25 22 21 25 21 31 C21 37 28 40 46 49 C68 60 75 68 75 85 C75 110 46 125 0 106 L9 87 Q26 98 41 95 Q54 94 53 83 Q53 78 37 69 C13 56 2 52 2 32 C2 5 31 -9 70 13Z')
    s+=path('M79 14 L111 41 158 0 V113 H137 V46 L111 69 79 42 Z')
    s+=ring(226,56.8,46.2,21.6)
    s+=path('M285 1 C332 -2 361 19 361 57 C361 93 336 116 285 113 V93 C322 94 338 81 338 57 S323 21 285 21 Z')
    s+=path('M371 2 H435 V23 H392 V45 H435 V67 H392 V91 H435 V113 H371 Z')
    save('50_Smode',436,116,s)
    q=path('M0 2 H42 V112 H16 V26 H0 Z M50 2 H137 L81 112 H53 L96 26 H50Z')
    q+=path('M131 52 C131 6 178 -18 207 13 C236 -17 284 4 284 49 V112 H257 V49 C257 18 220 18 220 49 V112 H194 V49 C194 18 157 18 157 49 V112 H131Z')
    q+=path('M404 112 H378 V103 A56.4 56.4 0 1 1 404 57 Z M378 57 A31.3 31.3 0 1 0 315.4 57 A31.3 31.3 0 1 0 378 57Z')
    q+=path('M414 112 V49 Q415 0 464 0 V26 Q440 26 440 50 V112 Z')
    q+=path('M551 11 L540 33 Q505 16 499 31 Q495 42 520 44 C547 47 560 57 560 79 C560 114 515 127 468 97 L480 73 Q500 90 519 88 Q535 87 532 76 Q529 70 502 67 C478 63 470 52 471 35 C472 3 513 -12 551 11 Z')
    save('50_17mars',561,115,q)
    # The U, V and D form a single continuous ligature.
    q=path('M1 0 H27 V53 Q27 73 48 73 Q69 73 69 53 V0 H106 L133 64 157 0 H186 V99 H166 V43 L144 99 H120 L86 24 Q95 52 95 61 C93 89 76 100 48 100 C16 100 1 87 1 61 Z')
    q+=path('M184 0 H213 C250 0 266 18 266 50 C266 82 249 99 215 99 H183 V73 H213 C232 73 238 66 238 50 C238 34 231 26 213 26 H193 Z')
    q+=text('UNIT MOTION DESIGN',1,121,265,12,'Montserrat-Medium',266)
    save('50_UMD',267,134,q)
    q=path('M0 0 H118 V133 H0Z M17 64 C31 74 44 54 61 61 C77 65 79 51 101 68 C85 61 77 77 61 71 C46 66 35 78 17 64 Z')
    q+=text('STUDIO RIVER',0,146,118,12,'Montserrat-Bold',-4)
    save('50_Studio_River',118,159,q)
    q=path('M38 25 H27 V17 C27 8 11 8 11 17 V59 C11 68 27 68 27 59 V47 H18 V36 H38 V59 C38 84 0 84 0 59 V17 C0 -6 38 -6 38 17 Z')
    q+=path('M43 1 H54 L68 40 83 1 H94 V77 H83 V31 L71 64 H65 L54 31 V77 H43Z M99 1 H110 V33 L125 1 H137 L122 31 141 77 H129 L115 42 110 54 V77 H99Z')
    q+=box(1,81,140,1.45)+text('PRODUCTIONS',1,86,140,24,'FiraSans-Bold',-8)
    save('50_GMK',142,111,q)
    brave()

def brave():
    b=path('M2 29 C21 22 50 0 80 0 C108 0 125 10 125 29 C125 54 104 64 68 79 C108 66 146 89 146 129 C146 167 118 189 64 189 H1 C13 183 13 179 13 163 V45 Q13 25 2 33 Z M36 31 C36 13 53 5 70 5 Q100 5 100 31 C100 65 58 79 36 106 Z M36 130 V162 Q36 184 66 184 C104 184 120 165 120 131 C120 104 107 82 87 82 C62 82 41 103 36 130 Z')
    r=path('M147 47 L185 26 V45 C196 20 235 16 235 38 C235 55 215 57 206 42 C198 30 186 45 186 73 V166 Q186 185 200 189 H146 Q159 184 159 166 V69 Q159 46 147 47 Z')
    a=path('M262 79 C224 72 228 25 281 25 C315 25 326 49 338 83 L366 167 Q372 184 383 189 H349 L333 144 Q321 191 274 191 C222 191 208 146 270 111 C306 89 316 83 311 63 C306 40 292 27 276 31 C261 35 258 49 266 64 Q270 74 262 79 Z M316 81 C305 104 260 111 260 157 C260 199 337 184 328 127 Z')
    v=path('M335 29 H391 C380 31 379 38 384 55 L419 161 453 55 Q461 33 448 29 H485 Q473 32 465 53 L427 165 Q421 184 429 189 H400 L351 52 Q343 32 335 29Z')
    e=path('M587 151 C578 178 560 192 530 192 C492 192 466 163 466 113 C466 60 495 27 541 27 C574 27 594 41 594 65 C594 111 512 96 498 134 C493 188 554 198 583 150 Z M495 125 C511 103 567 104 567 63 C567 40 558 30 542 30 C513 30 492 58 495 125 Z')
    save('50_Brave',595,193,''.join(group('Brave_'+i,j) for i,j in zip('Brave',[b,r,a,v,e])))

def supports():
    save('51_With_support',226,24,text('with the support of',0,0,226,24,'Montserrat-LightItalic',-15))
    r=text('Motionographer',0,0,262,38,'FiraSans-Medium',21)
    r+=ring(272.6,14.25,5.6,1.4)+text('R',270.6,11.3,4.63,5.7)
    save('51_Motionographer',280,39,r)
    ss=path('M84 23 L65 41 C46 27 19 32 23 47 Q24 53 51 55 C75 56 90 67 90 87 H62 Q62 80 44 79 C7 76 0 64 0 46 C0 12 44 -2 84 23 Z')
    tt=path('M96 0 H123 V18 H141 V39 H123 V87 H96 V39 H85 V18 H96Z')
    aa=path('M150 26 Q164 11 190 12 Q232 12 232 46 V87 H205 V77 H188 Q173 77 172 87 H146 Q147 56 189 56 H205 V49 Q205 25 166 42 Z')
    hh=path('M334 0 H362 V23 C382 0 424 12 424 44 V87 H397 V52 Q397 36 383 36 Q362 36 362 56 V87 H334Z')
    save('51_Stash',425,88,ss+tt+aa+group('s2',ss,'translate(245 0)')+hh)
    logo=path('M0 24 L4 4 29 0 Z M3 25 L30 1 24 28 Z M27 24 L29 17 31 17 Z')
    logo+=text('aescripts + aeplugins',40,0,234,30,'Montserrat-Regular',-72)
    save('51_Aescripts',275,31,logo)
    q=circle(33,33,32.4)
    q+=stroke('M34 54 L16 36 Q11 31 16 26 L33 9 51 27 Q55 31 50 36 L40 46 32 39 45 26 Q49 23 52 29 M16 26 Q20 23 24 27 L29 32 M24 19 H43',3.2,K,'miter','butt')
    q+=group('LE',path('M74 2 H78 V11 H94 V15 H74 Z M96 2 H118 V5 H100 V7 H118 V10 H100 V12 H118 V15 H96 Z'))
    q+=group('CLUB',path('M96 19 V22 H82 Q78 22 78 25 Q78 28 82 28 H96 V31 H82 Q74 31 74 25 Q74 19 82 19 Z M99 19 H103 V28 H120 V31 H99 Z M122 19 H126 V25 Q126 28 129 28 H139 Q142 28 142 25 V19 H146 V25 Q146 31 139 31 H129 Q122 31 122 25 Z M148 19 H166 Q175 19 170 25 Q175 31 166 31 H148 Z M152 22 V23.5 H166 V22Z M152 26.4 V28 H166 V26.4Z'))
    d=path('M74 35 H89 Q97 35 97 41 Q97 47 89 47 H74 Z M78 38 V44 H89 Q93 44 93 41 Q93 38 89 38 Z')
    q+=group('DES',d+path('M99 35 H121 V38 H103 V39.5 H121 V42.4 H103 V44 H121 V47 H99 Z M145 35 V38 H128 V39.5 H141 Q146 39.5 146 43 Q146 47 141 47 H123 V44 H141 V42.5 H128 Q123 42.5 123 39 Q123 35 128 35 Z'))
    q+=group('DA',group('D',d,'translate(0 16.5)')+path('M106 63.5 L116 51 H121 L132 63.5 H127 L125 61 H112 L110 63.5 Z M114.5 58.5 H122.5 L118.5 54Z')+box(98.5,60,5.4,3.5)+box(134,60,5.4,3.5))
    save('51_Club',173,66,q)
    names()
    q=path('M0 0 H12 L34 48 54 0 H71 L96 56 H84 L62 9 42 56 H25Z M88 0 H100 L125 56 H113 Z M118 0 H130 L155 56 H143 Z')
    q+=techno('VISUAL ATELIER 8',26,62,130,8.6)
    save('51_VA',157,73,q)
def techno(txt,x,y,w,h):
    a={'V':'M0 0 L6 10 12 0','I':'M1 0 V10','S':'M12 0 H3 Q0 0 0 2.5 Q0 5 3 5 H9 Q12 5 12 7.5 Q12 10 9 10 H0',
       'U':'M0 0 V7 Q0 10 3 10 H9 Q12 10 12 7 V0','A':'M0 10 L6 0 12 10 M2 7 H10','L':'M0 0 V10 H12',
       'T':'M0 0 H12 M6 0 V10','E':'M12 0 H0 V10 H12 M0 5 H12',
       'R':'M0 10 V0 H9 Q12 0 12 3 Q12 6 9 6 H0 M7 6 L12 10',
       '8':'M3 5 Q0 5 0 2.5 Q0 0 3 0 H9 Q12 0 12 2.5 Q12 5 9 5 H3 Q0 5 0 7.5 Q0 10 3 10 H9 Q12 10 12 7.5 Q12 5 9 5'}
    i=1.3;s=''
    for j,ch in enumerate(txt):
        if ch==' ':i+=8;continue
        s+=group('va'+str(j),stroke(a[ch],2.76,W,'round','square'),f'translate({i} 1.5)')
        i+=5 if ch=='I' else 15.1
    return fit(x,y,w,h,i,13,s)
def names():
    # Letter by letter, in a local brush alphabet with rounded terminals and slight overshoot.
    def ink(d,w=3.9):return stroke(d,w)
    w=ink('M3 5 Q3 10 5 21 L11 5 14 20 21 2',4.85)
    e=ink('M34 3 H26 L24 18 33 16 M25 10 L32 9',5.04)
    a=group('WE',w+e,'translate(28 0) scale(.76 .78)')
    a+=group('LOVE',
        ink('M4 7 Q3 18 4 32 L16 27',7.5)+
        path('M14 17 C14 1 36 -2 38 13 C41 28 20 36 15 23 Z M23 17 C23 25 32 22 31 15 C30 9 23 11 23 17Z')+
        ink('M41 7 L49 28 Q54 10 57 3',7.82)+
        ink('M74 7 L64 8 64 30 75 26 M65 18 L73 16',7.7),'translate(14 19) scale(.77 .78)')
    a+=group('Your',
        ink('M9 1 L6 15 M16 1 L1 24',4.4)+
        path('M12 19 Q12 11 19 5 Q30 5 25 15 Q19 28 13 21 Z M17 17 Q22 13 22 9 Q17 13 17 17 Z')+
        ink('M30 7 Q26 28 37 7 L35 19 M44 7 L41 19 Q46 1 51 10',4.42),'translate(29 46) scale(.77 .75)')
    a+=group('NAMES',ink('M4 31 Q3 20 7 5 Q10 6 15 31 Q20 9 18 6',6.66)+
        path('M22 30 Q22 22 35 2 Q38 0 38 8 Q36 12 42 17 L43 21 Q47 35 41 35 Q38 35 37 27 L30 27 Q30 35 26 35 Q22 35 22 30Z M32 20 H36 L35 16Z')+
        ink('M50 31 Q48 20 54 5 Q58 6 61 31 Q64 19 64 6 Q69 11 76 30 Q79 31 77 27',6.93)+
        ink('M93 2 L85 5 Q84 21 87 30 L96 27 M86 18 L93 15',7.4)+
        ink('M104 24 C101 38 121 31 112 19 L107 13 C101 5 117 -6 116 7 L114 10',6.61),'translate(0 65) scale(.745 .8)')
    save('51_Names',90,96,a)

def script():
    def item(name,x,y,w,h,a=1.):
        return dict(name=name,x=x,y=y,width=w,height=h,opacity=a,rotation=0.,visible=True,
                    file='' if name.startswith('rule') else name+'.svg',dx=[],dy=[],magnification=[],opacity_keys=[])
    def rule(i,x,y,h):return item('rule_'+str(i),x,y,.744,h,.747)
    a=[item('49_With',689,224,60.6,22.7,.933),item('49_Render_Network',232,331,310,39.6),
       rule(1,611.5,321.6,55.9),item('49_Adobe',676.5,311.5,90,80.1),rule(2,834.3,321.6,55.9),item('49_Runway',949.4,332.5,182.8,42.2)]
    b=[item('50_In_partnership',612,90.6,222.6,23.4,.94),item('50_Smode',433,188.1,183.2,48.6),rule(1,726.2,184.4,60.5),
       item('50_17mars',837.1,189.7,211.3,43.1),item('50_UMD',338,332.5,136,67.6),rule(2,574.4,326.1,61.3),
       item('50_Studio_River',684,303.8,88.8,119.8),rule(3,877.7,326.1,61.3),item('50_GMK',1001.5,314.6,107.7,84.4),item('50_Brave',640.3,495.4,173.3,56.1)]
    c=[item('51_With_support',613,152.4,226,23.21,.927),item('51_Motionographer',247.4,275,278,38.1),rule(1,585.8,257,60.3),
       item('51_Stash',639.5,268,182.5,38.2),rule(2,861.6,257,60.3),item('51_Aescripts',920.7,276.7,274.8,30.39),
       item('51_Club',339.3,387.4,173.1,64.4),rule(3,587.6,397.8,60.8),item('51_Names',686.36,378.03,89.11,95.56),
       rule(4,863.3,397.8,60.8),item('51_VA',925.6,386.1,156.6,72.1)]
    def card(i,els,f,g,mid,zoom,curve):
        return dict(id=i,first=f,last=g,opacity=curve,zoom=[[f,1-(mid-f)*zoom],[mid,1.],[g,1+(g-mid)*zoom]],layers=els)
    return dict(width=1452,height=655.66875,x=725.5,y=326.5,white=.811,softness=.89,halation=.83,grain=.54,
        slates=[
            card(49,a,1677,1752,1707,.000759,[[1677,.158],[1678,.342],[1679,.526],[1680,.722],[1681,.934],[1683,.985],[1684,1],[1736,1],[1739,.959],[1742,.844],[1744,.708],[1746,.51],[1748,.294],[1750,.128],[1752,.023]]),
            card(50,b,1753,1834,1796,.000865,[[1753,.037],[1755,.126],[1757,.312],[1759,.505],[1761,.719],[1764,.89],[1767,.985],[1769,1],[1819,1],[1822,.917],[1825,.745],[1827,.552],[1829,.33],[1831,.165],[1834,.002]]),
            card(51,c,1835,1915,1870,.000862,[[1835,.043],[1837,.159],[1839,.32],[1841,.56],[1843,.731],[1846,.918],[1850,1],[1899,1],[1902,.947],[1905,.835],[1908,.629],[1910,.39],[1912,.201],[1915,.03]])
        ])
if __name__=='__main__':
    MASTERS.mkdir(exist_ok=True,parents=True)
    first();partners();supports()
    dest=ROOT/'comps'/'credits.json';dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(script(),indent=2),encoding='utf-8')
    print(len(list(MASTERS.glob('*.svg'))),'editable vector masters in',MASTERS)
