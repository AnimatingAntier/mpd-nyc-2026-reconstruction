"""Vector art for the wheat-paste layers, the folded boat and the billboard.
Each design is authored in layers. Its SVG can also be edited in a drawing program.
Run press.py --print-only to rasterise modified SVG files without overwriting them.
"""
from pathlib import Path
import math, random,sys
from math import sin,cos,pi
import resvg_py
ROOT=Path(__file__).resolve().parent.parent/'assets'
P=ROOT/'print'
P.mkdir(exist_ok=True,parents=True)
K='#101010';W='#e8e8e8'
class Proof:
    def __init__(self,w,h,background=K):
        self.w=w;self.h=h
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
        self.add(f'<rect width="{w}" height="{h}" fill="{background}"/>')
    def add(self,s):self.parts.append(s)
    def mark(self,title,transform='',opacity=1.):
        self.add(f'<g id="{title}" transform="{transform}" opacity="{opacity}">')
    def close(self):self.add('</g>')
    def box(self,x,y,w,h,c=W):
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')
    def path(self,d,c=W):self.add(f'<path d="{d}" fill="{c}"/>')
    def draw(self,d,w=1.,c=W):self.add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    def type(self,x,y,t,size,ink=W,weight=700,font='Fira Sans',letter=1):
        self.add(f'<text transform="translate({x} {y})" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{ink}" letter-spacing="{letter}">{t}</text>')
    def run(self,name,px):
        path=P/(name+'.svg')
        if '--print-only' not in sys.argv or not path.exists():path.write_text('\n'.join(self.parts+['</svg>']),encoding='utf-8')
        raw=resvg_py.svg_to_bytes(svg_string=path.read_text(encoding='utf-8'),width=px,font_dirs=[str(ROOT/'fonts')])
        (P/(name+'.png')).write_bytes(raw)
        print(name,len(raw))
def grit(p,n,seed,sz=1.,dots=.24):
    rng=random.Random(seed);u=rng.uniform
    def f(x):return round(u(-x,x),1)
    p.mark('fly-speck-'+str(seed),'',.85)
    for j in range(n):
        x=u(0,p.w);y=u(0,p.h);s=sz*(.15+rng.random()**6*4)
        c=rng.choice([W,'#b2b2b2']) if rng.random()<dots else K
        if j%29:
            p.path(f'M{x:.1f} {y:.1f} l{f(2*s)} {f(s)} {f(3*s)} {f(s*1.6)} {f(2*s)} {f(s)} Z',c)
        else:
            p.draw(f'M{x:.1f} {y:.1f} l{f(2*s)} {f(s*5)} {f(3*s)} {f(s*13)} {f(2*s)} {f(3*s)}',.77,c)
    p.close()
def bridge():
    p=Proof(1800,860,'#111111')
    p.mark('Manhattan-truss')
    p.path('M10,845 L218,748 L1500,731 L1800,764 L1800,806 L127,842 Z','#252525')
    def xx(t):return 98+1685*(1-(1-t)**2.88)
    def yt(t):
        a=(xx(t)-98)/1685
        return 137+514*(1.337*a-a**2*.337)
    def yb(t):return 765-t*48
    rg=random.Random(75)
    for n,off in enumerate([32,0]):
        p.mark('cable-'+str(n),f'translate({off},-{off*.46})')
        for j in range(66):
            t=j/66
            x=xx(t)
            a=int(21+(91+rg.random()*131)*(1.-t)**4)
            if x<200:a=220
            a='#%02x%02x%02x'%(a,a,a)
            p.draw(f'M{x:.1f},{yt(t):.1f} V{yb(t):.1f}',max(.85,3.72*(1.-t)**3),a)
            for y in (yt(t),yb(t)):
                p.box(x-1.7,y-3,4.7,9,a)
        for i in (-11,0,9):
            p.draw('M'+' L'.join('%.2f,%.2f'%(xx(j/90),yt(j/90)+i*(1-j/90)) for j in range(91)),2.68 if i==0 else 1.15,'#d1d1d1' if i<2 else '#828282')
        p.close()
    for j in range(72):
        t=j/72;q=(j+1)/72
        x=xx(t);right=xx(q);y=yb(t);dy=81*(1-t)**3
        p.draw(f'M{x:.1f},{y:.1f} L{right:.1f},{y+dy:.1f} V{y:.1f} L{x:.1f},{y+dy:.1f} Z',3.45*(1-t)**2+.86,'#cacaca')
        p.box(x,y-8,right-x+1,6*(1-t)+2,'#a4a4a4')
        for i in range(8):
            p.box(x+rg.random()*(right-x),y-rg.random()*17,rg.random()*9,rg.random()*7,'#626262' if i%3 else W)
    p.close()
    p.mark('Masonry')
    p.path('M20 860 L63 135 H53 V92 H66 L76 62 H113 V93 L137 102 V144 L124 159 L162 860 Z','#222222')
    for i in range(3):
        x=i*31+99
        p.draw(f'M{x} 90 V548 l-3 79 8 56 v177',8.3,W)
        p.draw(f'M{x+9} 103 V655 l3 205',1.78,'#aaaaaa')
    p.path('M18 2 L70 6 L121 17 L124 31 L191 42 L207 98 L249 159 L179 177 L165 199 L127 158 L104 127 L70 127 L60 106 L29 90 Z','#afafaf')
    p.draw('M89 112 L104 55 L113 47 L137 56 L161 88 L118 93 L131 111 L151 138 L137 156 L211 188 L218 153 L188 141 L245 191 L297 194',12,K)
    p.draw('M0 5 H122 L154 56 L193 67 V121 L232 175 L245 181 H268',5,W)
    p.close()
    p.mark('photogravure')
    for i in range(803):
        t=rg.random()**1.72
        x=xx(t);y=yb(t)+rg.uniform(-61,47)*(1.-t)**2.64
        w=rg.uniform(1.4,28)*(1.-t)**2.1
        p.draw(f'M{x:.2f} {y:.2f}l{w:.2f} {rg.uniform(-5,3):.2f} 0.6 {rg.uniform(-4,4):.2f}',rg.uniform(.56,2.74),'#333333' if i%4 else W)
    for j in range(82):
        t=rg.random()
        x=xx(t);y=yt(t)
        p.path(f'M{x:.2f} {y:.2f}l-7 2 -3 -4 18 -2 2 7 -5 -1 Z','#606060' if j%3 else W)
    p.close()
    grit(p,24337,941,1.18,.123)
    p.run('01_Cables',3400)
def wall():
    p=Proof(1800,860,'#999999')
    rg=random.Random(673)
    for j in range(130):
        x=rg.random()*1800;y=rg.random()*860
        p.mark('chip'+str(j),'',rg.uniform(.04,.33))
        p.box(x,y,rg.uniform(1,180),rg.uniform(8,217),W if j%2 else '#232323')
        p.close()
    p.mark('paste')
    p.draw('M60 30 L92 816 M367 39 L379 779 M855 0 L848 860 M1210 0 L1202 823',4,'#626262')
    p.draw('M-20 375 L605 363 L960 381 L1211 358 L1500 368 L1600 356 H1830',6,'#8a8a8a')
    p.type(49,229,'BRKLYN',82,'#616161',900,'Montserrat',-10)
    p.type(378,472,'ART / SIGNAL GRAPHICS   03  27  26',17,'#575757')
    p.path('M905 613 L1228 590 L1237 667 L1187 701 L1072 812 L925 838 L858 701 Z','#c7c7c7')
    p.type(1042,701,'MOTION',134,'#363636',900,'Montserrat',-8)
    p.type(1036,811,'PLUS',132,'#363636',900,'Montserrat',-8)
    p.type(1041,882,'DESIGN',93,'#494949',900,'Montserrat',-4)
    for j in range(437):
        x=rg.uniform(0,1800);y=rg.uniform(0,860);w=rg.uniform(.3,5.8)
        p.draw(f'M{x:.1f} {y:.1f}l-1.1 4 1.7 {w*1.2:.1f} -2.6 {w*1.72:.1f} 0.6 {w*1.9:.1f}',w*.441,'#575757' if j%2 else '#bdbdbd')
    p.close()
    p.mark('chalk')
    p.draw('M83 -98 C-50 391 562 -240 437 248 C337 638 379 -75 458 63 S334 587 751 582 S1409 -366 1227 482 S1407 227 1446 323 S1409 646 1605 596 S1700 308 1715 411 L1821 737',26,'#d9d9d9')
    p.draw('M11 121 C711 -161 559 623 470 566 C320 491 256 -73 522 197 C609 286 513 441 668 467 S1288 75 1110 729 S1032 229 773 312',7,'#bdbdbd')
    p.draw('M905 589 L1028 822 L1185 632 M1247 582 L1130 733 L1350 827 L1517 481',28,'#757575')
    p.close()
    grit(p,19488,53,2.31,.573)
    p.run('02_Wheatpaste',3050)
def face():
    p=Proof(556,881,'#202020')
    p.mark('stairs')
    p.path('M0 0 H301 L243 59 L254 74 L221 68 L173 103 L197 117 L144 125 L88 183 L0 192 Z','#d0d0d0')
    for j,tone in enumerate(['#646464','#919191','#a7a7a7']):
        p.type(32+6*j,79+j*19,'STILL RENDERING',19,tone,500,'Montserrat',0)
    for i in range(10):
        x=5+i**1.72*4;y=511-i*49
        p.draw(f'M0 {y} H{x+75} L{x+83} {y-18} H{x+199}',3.7,'#aba9a9')
    p.draw('M-11 647 L62 517 L111 283 L207 162 L359 -2 M-15 504 L97 309 M67 903 L92 406 L100 285 M99 252 L25 127 M70 337 L303 20',6.7,'#ededed')
    p.close()
    p.mark('liquid-ink')
    p.path('M124 877 C127 742 140 567 130 471 L132 263 L181 235 L283 232 L335 246 L418 237 L472 261 C468 336 509 338 485 392 Q504 457 477 461 L512 583 L470 708 L526 874 Z','#242424')
    p.path('M144 248 C153 266 164 265 173 246 C199 216 252 282 281 243 C322 229 349 264 373 235 L425 266 L429 318 L406 344 L382 333 L345 407 Q363 439 317 451 L292 534 C262 575 276 592 237 516 L213 504 L190 531 L187 466 L132 422 L138 381 L173 403 L162 349 C145 353 132 344 138 310 Z','#bbbbbb')
    p.path('M137 274 C177 312 224 261 276 309 Q303 315 315 371 L290 361 L302 414 L270 431 L259 463 L276 488 L252 512 L231 479 Q222 423 184 418 L181 379 L133 360 L157 339 L212 357 L194 328 L129 315 Z','#e4e4e4')
    p.path('M317 257 Q349 287 343 351 L324 382 L348 428 L295 510 L282 464 L300 446 L279 418 L280 396 L302 394 L283 364 L311 370 L302 343 L268 318 L282 303 L268 275 Q293 289 317 257 Z','#1b1b1b')
    p.path('M135 324 Q154 276 210 318 L211 335 Q151 305 146 352 Z M138 367 L178 374 L210 401 L188 419 L163 401 L134 413 Z M223 368 L274 377 L276 399 L244 391 Z M235 437 L272 453 L250 462 Z M236 473 L258 492 L212 489 Z','#414141')
    p.path('M132 488 C172 455 145 429 187 395 L204 449 Q215 443 231 471 L199 483 Q185 509 213 526 Q228 552 198 593 L153 543 L160 507 Z','#101010')
    p.path('M169 488 C206 542 237 508 219 554 C188 587 265 561 255 609 Q231 668 199 626 Q156 612 181 552 L158 510 Z','#535353')
    p.draw('M162 489 C211 580 240 461 211 560 S274 568 255 626 C227 637 181 620 193 596 M165 526 Q193 546 190 586 M184 633 Q163 597 196 578 T226 572',6,'#909090')
    p.path('M326 235 L425 236 Q410 278 461 326 C475 355 476 422 498 455 Q511 469 480 467 C503 494 477 524 510 534 Q541 543 514 568 L487 547 L471 512 L437 496 Q410 467 419 396 L441 336 L386 320 L364 275 Z','#5c5c5c')
    p.draw('M418 259 C400 309 456 300 465 365 Q466 410 488 432 L467 439 Q478 476 461 486 C467 501 525 532 515 547 M468 481 Q476 453 434 405 M425 499 C463 503 451 524 488 553 L517 557',5,'#9e9e9e')
    p.draw('M390 309 H352 V340 H431 V365 H340 V413 H318 V477 H381 M390 443 H349 V411 H409 V511 H383',15,'#dddddd')
    p.path('M143 854 Q149 785 214 786 C226 750 249 777 260 754 C264 721 291 741 293 720 L305 753 L297 782 L271 782 C250 812 184 777 164 839 Z','#5f5f5f')
    p.draw('M147 839 Q153 795 201 795 C241 806 253 766 262 771 C278 778 309 722 315 714 M162 827 Q176 803 201 813 T255 787',6,'#a4a4a4')
    p.path('M312 887 Q399 853 389 745 L371 677 Q399 679 395 734 L411 755 C466 733 457 673 496 660 Q538 614 558 673 L529 898 Z','#838383')
    for j in range(6):
        p.draw(f'M{523-j*8} 872 Q{481-j*9} 815 {519-j*6} 721 T{491-j*9} 722 Q{481-j*12} 782 {434-j*7} 794 T{437-j*8} 876',7-j*.631,'#222222' if j%2==0 else '#b0b0b0')
    p.path('M241 884 Q317 868 346 815 L358 767 L393 794 L437 855 L381 863 L321 887 Z','#c4c4c4')
    p.type(379,611,'MOTIO',31,W,700,'Montserrat',-.6)
    p.type(376,647,'+ DESIGN  26',10,'#ababab',400)
    p.close()
    grit(p,12318,146,1.401,.307)
    p.run('03_Wanders',1480)
def regatta():
    # Art for a prop, engraved seal with Liberty's crown.
    p=Proof(800,600,'#dddddd')
    p.mark('engraving')
    for j in range(66):
        y=6+j*9
        p.draw(f'M0 {y} Q190 {y-21} 400 {y} T800 {y}',.68,'#989898')
    p.draw('M-1 160 Q441 121 815 160 M0 166 Q534 129 800 166',2,'#545454')
    p.type(246,370,'STATES',92,'#373737',400,'Times New Roman',-2)
    p.type(502,139,'50',183,'#242424',400,'Times New Roman',-12)
    p.close();p.run('05_Crest',1536);p.mark('Liberty-emblem')
    p.mark('Liberty','translate(342 28) scale(.71)')
    p.path('M78 439 L111 207 L113 164 L86 142 L79 120 L100 90 L120 51 L163 28 L210 61 L232 122 L234 154 L218 189 L211 201 L243 353 L258 419 Z','#595959')
    for j in range(-3,4):
        t=j*.433;x=math.sin(t);y=-math.cos(t)
        p.path('M%d %d L%d %d L%d %d Z'%(152+71*x+11*y,148+70*y-10*x,152+197*x,148+183*y,152+65*x-9*y,148+66*y+12*x),'#303030')
    p.draw('M82 147 C134 88 186 81 230 145 M90 173 C131 106 178 104 227 170',10,'#1a1a1a')
    p.path('M125 151 L154 134 L186 146 L197 182 L192 219 L171 243 L146 236 L124 204 L136 186 Z','#b0b0b0')
    p.path('M153 135 L128 148 L139 186 L149 176 L157 189 L145 198 L156 212 L165 205 L169 219 L187 210 L158 227 L149 218 L156 243 L133 223 L110 181 L116 151 Z','#303030')
    p.draw('M159 161 H187 L169 168 M131 162 L147 169 L137 167 M168 167 V194 H155',6,'#393939')
    for j in range(11):
        x=95+j*12;y=112+.008*(x-155)**2
        p.draw(f'M{x} {y} v-19 M{x} {y+143} l{(j-5)*4} 120',4.3,'#353535')
    p.close()
    p.close()
    p.run('04_Regatta',1536)
if __name__=='__main__':
    bridge();wall();face();regatta()
