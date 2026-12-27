"""Posters for the west portal. The figure, type and damaged paper can be edited separately."""
from press import *
def crouch():
    p=Proof(600,814,'#131313')
    p.mark('oxide')
    for j in range(15):
        x=6+(j*171)%568;y=(j*93+71)%757
        p.draw(f'M{x} {y} l-17 7 32 14 -12 5 -23 14 41 32 -34 6 73 38 -46 -6 -27 18',3,'#3d3d3d')
    p.close()
    # shoulder line and two raised knees
    p.mark('dancer')
    p.path('M88 657L109 547 182 416Q145 304 199 207Q237 125 340 116Q418 90 449 194Q497 279 418 418L461 498Q501 567 473 726Q420 749 376 719L333 550L267 519L217 629L161 716Q118 693 88 657Z','#474747')
    p.path('M180 403Q310 365 385 408L451 491L454 727L411 702L387 573L323 515L246 543L171 695L91 651L71 590Z','#191919')
    p.path('M132 508Q149 420 268 400L370 450L420 511L307 470L231 477L178 525L147 638L80 627Z','#636363')
    p.path('M356 106Q374 57 420 85Q475 103 461 165L424 232L359 209L337 142Z','#202020')
    p.path('M364 117Q384 94 416 112L453 137L434 165L421 207L402 213L359 186Z','#545454')
    p.path('M394 155L433 165L406 175Z M360 137L382 151L364 163Z M388 154L397 187L377 189Z M381 203L405 191L414 199Z',K)
    p.path('M334 89Q393 32 447 69Q476 91 472 142L444 124Q399 90 347 119L311 122Z','#727272')
    p.path('M349 106L470 128L495 158L392 151L348 127Z','#353535')
    p.path('M254 145Q292 102 340 126L347 198L394 263L429 219L406 319L354 249L304 231Z','#252525')
    p.path('M176 247Q210 190 252 206L275 308L206 399L309 485L319 513L283 539L130 405Z','#6d6d6d')
    p.path('M443 221L471 289L416 419L305 456L217 505L171 470L199 425L319 359L358 288Z','#777777')
    p.path('M166 347L211 386L191 397L150 381Z M226 416L215 420L269 481L287 455Z M337 365L425 380L349 327L372 295L411 347L415 388L371 396Z','#333333')
    p.path('M237 494L158 540L108 616L65 599L114 530L181 460Z M288 495L392 553L430 622L403 641L340 588L275 556Z','#4b4b4b')
    p.close()
    p.mark('crosshatch')
    for j in range(14):
        x=136+j*6;y=291+sin(j*.27)*22
        p.draw(f'M{x} {y}l11 15 32 7 18 -5 M{x+135} {y+54}l37 8 18 24 7 19 M{x} {y+219}l24 19 -8 3 M{x+216} {y+229}l26 13 7 48',1.6,'#ababab')
    p.close()
    p.mark('foot')
    p.type(19,773,'NEW YORK CITY     •     MOTION   +   DESIGN',23,'#686868')
    p.draw('M17 745H587M17 789H587',2,'#606060')
    p.close()
    grit(p,7683,987,1.13,.37)
    p.run('05_AirTime',996)
def rock():
    p=Proof(480,634,'#232323')
    p.mark('torn')
    p.draw('M4 4H476V631H4Z',14,'#b3b3b3')
    p.path('M0 0H163L88 23L53 62L27 60L23 93L0 131ZM480 420L436 537L418 531L370 561L338 560L344 583L183 634H480Z','#989898')
    p.close()
    p.mark('flyer','rotate(-3 241 306)')
    p.type(32,62,'THE  HALL    ×    NEW  YORK',22)
    p.type(19,184,'ROCK',154,'#c9c9c9',900)
    p.type(32,229,'MUSIC  FESTIVAL',45,'#b7b7b7',800)
    p.draw('M34 252H442 M34 516H442',4)
    for j,t in enumerate(['THE BLACK RIDERS','LIVE IN CONCERT','FRIDAY  9PM','SOLD OUT','+ WITH SPECIAL GUESTS']):
        p.type(27,301+j*31,t,24 if j==0 else 17)
    p.type(29,574,'SUBWAY',62)
    for i in range(28):
        a=pi*i/14;r=47+38*(i%2)
        p.draw(f'M349 391l{r*cos(a)} {r*sin(a)}',7,'#828282')
    p.close()
    grit(p,3792,794,1.226,.376)
    p.run('06_Rock',960)
def cutout():
    p=Proof(582,694,'#1b1b1b')
    p.mark('rips')
    p.path('M366 0L417 171L516 191L559 276L492 232L484 284L422 221L355 320L321 317L273 439L181 410L163 433L49 355L187 392L206 344L253 308L316 159Z M43 0L0 140L71 66L66 42L91 57L106 0Z M582 232L531 351L582 361Z','#bebebe')
    for j in range(14):
        p.draw(f'M{(j*167+93)%553} {j*49}l34 53 -6 12 4 -48 16 -14',9,'#616161')
    p.close()
    p.type(332,91,'ember',68,'#515151')
    grit(p,3826,196,1.161,.39)
    p.run('07_Torn',841)
if __name__=='__main__':
    crouch();rock();cutout()
