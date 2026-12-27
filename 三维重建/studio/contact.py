"""Lay out one silent, printable contact sheet from the project's own shot proofs."""
from runenv import *
from PIL import Image,ImageFont,ImageDraw
from changes import when
import proofs as pf
from timeline import CUT
F=ART/'assets/fonts'
def font(file,size):
    f=ImageFont.truetype(str(F/file),size)
    if file.endswith('.ttf'):f.set_variation_by_axes([630])
    return f
mono=lambda sz:font('FiraMono-Medium.otf',sz)
latin=lambda sz:font('Montserrat-Bold.otf',sz)
ch=lambda sz:font('NotoSansSC-VF.ttf',sz)
BG=(13,15,16);MINT=(160,242,193);INK=(235,238,233);S=(166,174,171);DIM=(55,62,61);R=(243,100,108)
def main():
    W=3840;side=80;gap=22;cw=595;ph=269;stride=352;T=310;H=T+9*stride+124
    canvas=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(canvas)
    def label(x,y,txt,f,col=INK,a='lm'):d.text((x,y),txt,font=f,fill=col,anchor=a)
    def cross(x,y,r=18,w=6,c=MINT):
        d.rectangle((x-r,y-w//2,x+r,y+w//2),c)
        d.rectangle((x-w//2,y-r,x+w//2,y+r),c)
    def bar(x,y,w,h,color):d.rectangle((x,y,x+w-1,y+h-1),fill=color)
    cross(102,62,18,7);label(149,63,'MOTION PLUS DESIGN   /   NEW YORK   2026',mono(30),INK)
    label(W-side,63,'ASTRA6.3     /     CG RECONSTRUCTION',mono(30),S,'rm')
    bar(side,107,W-2*side,2,DIM)
    title=latin(113)
    label(side,190,'NYC',title);label(349,190,'26',title,MINT)
    bar(569,146,2,101,DIM)
    label(631,190,'三维重建镜头表',ch(75))
    label(W-side,171,'3840 × 2160    /    24 FPS    /    HEVC MAIN 10',mono(33),INK,'rm')
    label(W-side,229,'53 SEGMENTS    ·    2031 FRAMES    ·    01:24:15',mono(24),MINT,'rm')
    fn=ch(27);ft=mono(24);fs=mono(26)
    for i,(n,(lo,hi,name)) in enumerate(CUT.items()):
        x=side+(i%6)*(cw+gap);y=T+(i//6)*stride
        key=pf.file(n)
        p=pf.REVIEW/key
        with Image.open(p) as photo:canvas.paste(photo.convert('RGB').resize((cw,ph),Image.Resampling.LANCZOS),(x,y))
        if n=='52':label(x+cw//2,y+ph//2,'19 F    /    BLACK',ft,S,'mm')
        col=MINT if i not in (0,49,50,51,52) else (255,151,155)
        label(x+1,y+ph+35,n,fs,col)
        label(x+64,y+ph+32,'片头声明' if n=='00' else name,fn,INK)
        label(x+cw-1,y+ph+35,when(lo)[3:],ft,S,'rm')
        bar(x,y+stride-10,cw,1,DIM)
    x=side+5*(cw+gap);y=T+8*stride
    bar(x,y,cw,ph,(26,32,32));cross(x+cw//2,y+ph//2,47,13)
    label(x+4,y+ph+34,'END   /   01:24:15',ft,MINT);bar(x,y+stride-10,cw,1,DIM)
    label(side,H-61,'本视频由Astra6.3临摹生成',ch(31),INK)
    label(W-side,H-61,'IN POINT   /   MM : SS : FF     ·     24P',mono(25),S,'rm')
    canvas.save(pf.REVIEW/'contact.jpg',quality=96,subsampling=0,optimize=True)
    print('CONTACT',canvas.size)
if __name__=='__main__':main()
