"""Twelve monthly slots, a hand drawn oval clock, its stepped hand and trotting dog."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DEFAULT_WORDS=["TickTape"]
FOCUS=(.32,.6,.45,.52,.5,.37,.44,.54,.48,.44,.55,.55)
DEGREES=(21,50,89,129,158,180,203,231,270,309,338,359,381)
GLYPHS=[[6, 0, 2, 3, 0, 10, 0, 18, 2, 24, 6, 27, 11, 26, 15, 21, 17, 12, 16, 5, 13, 1, 8, 0, 5, 2], [0, 8, 9, 0, 7, 10, 6, 19, 5, 27], [0, 6, 5, 1, 10, 0, 14, 2, 15, 6, 13, 12, 8, 18, 0, 26, 8, 25, 16, 25], [0, 6, 5, 2, 13, 1, 16, 3, 11, 9, 5, 13, 12, 13, 15, 15, 15, 20, 11, 24, 6, 27, 0, 27], [13, 0, 0, 18, 16, 17, 16, 12, 13, 27], [16, 1, 3, 1, 2, 13, 8, 10, 12, 10, 16, 13, 16, 18, 12, 25, 6, 27, 0, 25], [15, 0, 9, 4, 3, 12, 1, 19, 2, 24, 5, 27, 10, 26, 15, 22, 16, 17, 14, 14, 10, 13, 5, 15, 1, 19], [0, 3, 15, 1, 7, 13, 2, 26, 4, 19], [5, 12, 2, 9, 2, 5, 5, 1, 10, 0, 14, 2, 12, 7, 6, 12, 1, 18, 0, 22, 3, 26, 8, 27, 13, 24, 14, 20, 11, 16, 5, 12], [2, 26, 9, 19, 15, 9, 15, 3, 12, 0, 7, 0, 2, 4, 0, 10, 2, 15, 6, 16, 12, 13, 15, 8]]
NUMBERS=[(270,98),(353,132),(411,222),(434,337),(411,454),(353,543),
         (269,577),(187,543),(130,454),(107,337),(134,224),(188,132)]
L=4
WHITE='#fffdf3'
INK='#2d2727'
SIZE=(720,960)
cos,sin=math.cos,math.sin

class Pen:
    def __init__(self, out, cx=0,cy=0,angle=0,scale=1):
        self.x,self.y=cx,cy
        self.c,self.s=scale*cos(angle),scale*sin(angle)
        self.p=ImageDraw.Draw(out)
    def point(self,x,y):
        return ((self.x+x*self.c-y*self.s)*L,(self.y+x*self.s+y*self.c)*L)
    def line(self,coords,weight=2,colour=WHITE):
        points=[self.point(*p) for p in zip(coords[::2],coords[1::2])]
        self.p.line(points,colour,round(weight*L),joint='curve')
        r=weight*L*.48
        for x,y in [points[0],points[-1]]:self.p.ellipse((x-r,y-r,x+r,y+r),colour)
    def oval(self,x,y,w,h,color,a=0,border=0):
        px,py=self.point(x,y)
        points=[]
        for j in range(32):
            t=math.pi*j/16
            dx=w*cos(t)*cos(a)-h*sin(t)*sin(a)
            dy=w*cos(t)*sin(a)+h*sin(t)*cos(a)
            points.append(self.point(x+dx,y+dy))
        self.p.polygon(points,color)
        if border:self.p.line(points+[points[0]],WHITE,round(border*L),joint='curve')

def shadow(pic):
    mask=pic.getchannel('A').filter(ImageFilter.GaussianBlur(1.1)).point(lambda a:a*.36)
    out=Image.new('RGBA',pic.size,(51,29,17,0))
    out.putalpha(mask)
    out.alpha_composite(pic)
    return out

@lru_cache(maxsize=6)
def dial(sign,path):
    plate=Image.new('RGBA',(540*L,720*L))
    pen=Pen(plate)
    a=0
    while a<2*math.pi:
        x,y=268+192*sin(a),337-275*cos(a)
        b=math.atan2(275*sin(a),192*cos(a))
        z=sin(237*a)+.65*cos(172*a)
        pen.oval(x+z,y+z*.7,2.35+.52*cos(a*119),1.22+.29*sin(a*62),WHITE,b+z*.31)
        a+=(9.5+sin(a*99))/math.hypot(275*sin(a),192*cos(a))
    for j,(x,y) in enumerate(NUMBERS):
        pen=Pen(plate,x,y,.031*cos(8*j))
        digits=str(j or 12)
        dx=-14 if len(digits)==2 else -7
        for digit in digits:
            pts=GLYPHS[int(digit)]
            xy=[]
            for xx,yy in zip(pts[::2],pts[1::2]):
                xy.extend((dx+xx-.13*(yy-13),yy-13))
            pen.line(xy,1.75)
            dx+=13 if digit=='1' else 18
    pen=Pen(plate,269,337)
    pen.line([-54,-44,-40,-34,-24,-22,-14,-14,3,1],3.35)
    if sign.strip():
        font=ImageFont.truetype(path,60)
        x,y,w,h=font.getbbox(sign)
        m=Image.new('L',(w-x,h-y))
        ImageDraw.Draw(m).text((-x,-y),sign,font=font,fill=166)
        if m.getbbox():
            m=m.crop(m.getbbox()).resize((max(1,round(min(310,len(sign)*7.7)*L)),16*L),Image.Resampling.LANCZOS)
            plate.paste((255,253,243,255),(270*L-m.width//2,684*L),m)
    return shadow(plate.resize(SIZE,Image.Resampling.LANCZOS))

def render(f,images,cfg,assets):
    t=f/30;i=min(11,int(t));u=min(1,t-i)
    words=cfg.get('words') or DEFAULT_WORDS
    dz=8*sin(u*1.8)
    im=images[i]
    w,h=740+2*dz,980+2*dz
    sc=max(w/im.width,h/im.height)
    x=(im.width-w/sc)/2+(10+dz-(u-.5)*10)/sc
    y=(im.height-h/sc)*FOCUS[i]+(10+dz)/sc
    bg=im.resize(SIZE,Image.Resampling.BICUBIC,box=(x,y,x+720/sc,y+960/sc))
    bg=Image.blend(bg,Image.new('RGB',SIZE,(23,14,14)),.27)
    fixed=dial(str(words[0]),str(assets/'font.ttf'))
    bg.paste(fixed,(0,0),fixed)
    p=max(0,min(1,(u-.67)/.33));p=p*p*(3-2*p)
    angle=math.radians(DEGREES[i]+(DEGREES[i+1]-DEGREES[i])*p)
    hand=Image.new('RGBA',(240*L,240*L))
    pen=Pen(hand,120,120,angle)
    pen.line([0,2,.8,-23,-.6,-52,.35,-88,0,-108],2.25)
    pen.line([-7,-95,0,-108,6,-96],2.2)
    pen=Pen(hand,120,120)
    pen.oval(0,0,10.7,10,(15,9,14,138),0,1.8)
    pen.oval(.4,.4,6.9,6.5,'#f383ed',0,.7)
    hand=shadow(hand.resize((320,320),Image.Resampling.LANCZOS))
    bg.paste(hand,(199,289),hand)
    r=(i+1+p)*math.pi/6; trot=sin(t*16)*3
    center=(268+199*sin(r),337-281*cos(r))
    a=math.atan2(279*sin(r),200*cos(r))
    dog=Image.new('RGBA',(72*L,72*L))
    pen=Pen(dog,36-abs(trot)*.5*sin(a),36+abs(trot)*.5*cos(a),a,.97)
    tail=[-12,1,-20,0,-25,-4,-26,-10+trot,-25,-13+trot]
    pen.line(tail,4.8);pen.line(tail,2.3,INK)
    for z in range(4):
        x=-13+z*6 if z<2 else 4+(z-2)*5
        q=trot if z%2 else -trot
        leg=[x,4,x+q,11,x+3+q,11]
        pen.line(leg,5.4);pen.line(leg,3.4,INK if z%2 else '#bbb7b3')
    pen.oval(-4,0,16,7.4,'#c7c3bd',.04,1.7)
    pen.oval(-8,-3,6,4,INK,-.09);pen.oval(13,-6,9,9,'#dedad7',-.1,1.6)
    pen.oval(7,-5,4.4,7.6,INK,.18);pen.oval(18,-4,6,4,'#e9e3df',0,1.1)
    pen.oval(23,-5,2.1,1.8,INK);pen.oval(16,-9,1.45,1.5,INK);pen.oval(18,.5,1.6,1.6,'#ff9fa4')
    dog=shadow(dog.resize((96,96),Image.Resampling.LANCZOS))
    bg.paste(dog,tuple(round(c*4/3)-48 for c in center),dog)
    return bg

