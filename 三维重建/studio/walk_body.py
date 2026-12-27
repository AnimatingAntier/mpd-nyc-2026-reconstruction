"""Strokes in the signal's local frame. Used for both LED geometry and
scanned persistence, before the case masks the display."""
def smooth(a,b,t):
    q=min(max((t-a)/(b-a),.0),1.)
    return q*q*(3.-2.*q)
def strokes(code):
    if code=='box' or code=='crown':
        pts=[(-.345,-.345),(.345,-.345),(.345,.345),(-.345,.345),(-.345,-.345)]
        seg=[(a,b,.0217) for a,b in zip(pts,pts[1:])]
        if code=='crown':
            row=[(-.209,.095),(-.129,-.034),(0,.134),(.129,-.034),(.209,.095)]
            seg.extend((a,b,.028) for a,b in zip(row,row[1:]))
            seg.append(((-.214,-.149),(.214,-.149),.033))
        return seg

def mark(code):
    if code=='cross':return [((-.261,-.247),(.262,.252),.077),((-.263,.248),(.267,-.243),.077)]
    return strokes(code)
