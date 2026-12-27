"""Eight hand-drawn outlines. One line of the declaration in a 100-unit
type space. Coordinates run down the page, overshoots out to -1 and 101.
Adjust a path, side bearing or bounding width here and run outlines.py.
"""
from fontTools.svgLib.path import parse_path
import numpy as np

# Each item is a character, the left edge of its pen, then ink boundaries.
# The diamond of the capital and the square decimal share the same pitch.
PENS=[
 ('A',0,'M0 100L33 0H55L89 100H66.5L60 79H28L21.5 100Z M33.5 60.8H54.4L44 26Z'),
 ('s',92.3,'M1 91L10.2 76.8C17.1 82.3 25.4 85.4 33.1 85.4C39.1 85.4 42.2 83.6 42.2 80.1C42.2 76.5 38.3 74.5 28.9 71.7C12.9 67.4 4.2 62.2 4.2 48.9C4.2 35.1 15.5 25.1 31.3 25.1C41.6 25.1 51.3 28.1 59.2 33.1L51.4 47.7C44.1 43.1 36.8 40.9 31.6 40.9C26.1 40.9 23.1 43.2 23.1 46C23.1 49.4 27.1 51.4 37.8 54.5C51.8 58.4 61.3 63.8 61.3 77.1C61.3 93.2 49.6 101.3 32.5 101.3C20.7 101.3 9.4 97.6 1 91Z'),
 ('t',157.6,'M0 26.4H8.8V8H29.5V26.4H47.8V44.4H29.5V73.7C29.5 79.5 31.9 82.1 37.1 82.1C40.6 82.1 44.5 81 47.8 79V96.3C43.2 99.7 37.7 101 30.1 101C16.4 101 8.8 94.3 8.8 78.1V44.4H0Z'),
 ('r',212.8,'M0 26.4H20.7V40.6C25.1 30.3 31.9 24.5 44.4 25.1V46.7H43.3C28.9 46.7 20.7 55.4 20.7 73V100H0Z'),
 ('a',262.9,'M0 78.9C0 62.2 12.7 54.8 30.6 54.8C37.1 54.8 42.5 55.9 47.9 57.7V56.4C47.9 47.4 42.6 42.5 31.5 42.5C23.7 42.5 17 44.3 10.2 46.9L5.3 31.4C14.2 27.3 23.5 25.1 34.9 25.1C57.7 25.1 68.3 36.3 68.3 57.7V100H47.8V92.5C42.6 98.1 35.6 101.3 25.7 101.3C11.1 101.3 0 93.1 0 78.9Z M19.8 78C19.8 83.2 24.5 86.6 31.5 86.6C41.5 86.6 48.2 81.1 48.2 73.5V69.4C44.6 67.9 39.5 66.6 34.2 66.6C25.3 66.6 19.8 70.1 19.8 78Z'),
 ('6',338.6,'M69.9 8.8L58.2 25.7C52.5 21.1 46.5 18.1 38.9 18.1C27.6 18.1 21.7 27.7 21.1 41.2C26 37.6 32.5 34.3 41.8 34.3C61.8 34.3 74.6 46.1 74.6 65.8C74.6 86.5 58.6 101.4 37.5 101.4C12.2 101.4 0 84.7 0 54.4C0 18.8 14.1 -1.2 39.6 -1.2C52.2 -1.2 62.2 2.6 69.9 8.8Z M21.7 67.5C21.7 76.7 28.3 83 37.5 83C46.9 83 53.5 76.7 53.5 67.5C53.5 58.4 46.9 52.3 37.5 52.3C28.3 52.3 21.7 58.4 21.7 67.5Z'),
 ('.',419,'M0 79.6H20.4V100H0Z'),
 ('3',445.5,'M0 84.7L14.5 70.6C20.3 78.1 27.5 82.8 36.6 82.8C45.1 82.8 50.3 78.3 50.3 70.9C50.3 62.4 43.7 58 30.7 58H21.6L18.7 44.6L42.2 19H4.3V0H69V16.5L44.8 41.3C60.5 43.7 71.8 52.3 71.8 69.9C71.8 88.9 57.8 101.4 36 101.4C20.4 101.4 8.6 95.1 0 84.7Z')
]
def line(pen,left,top,width,height):
    sx=width/517.3;sy=height/102.6
    items=[]
    for i,(ch,bearing,path) in enumerate(PENS):
        p=pen(None);parse_path(path,p)
        x=left+bearing*sx;y=top+1.2*sy
        items.append(dict(ch=ch,x=x,y=y,sx=sx,sy=sy,path=path,row=1,num=i,
            coords=[[[round(float(x+sx*t),4),round(float(y+sy*u),4)]for t,u in seg]for seg in p.paths]))
    return items,(left,top,width,height)
