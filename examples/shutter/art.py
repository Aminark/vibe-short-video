"""Rain on Harbour Road. Original night street, moving car and shutter simulation."""

from functools import lru_cache
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

from engine.design import SIZE, font

RED = (255, 42, 20)
ICE = (130, 246, 246)
PAPER = (255, 241, 209)


def light(draw, x, y, radius, color):
    draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)


def bloom(im, lights, widths=(5, 27, 90)):
    low = lights.resize((lights.width//3, lights.height//3))
    for radius in widths:
        blur = low.filter(ImageFilter.GaussianBlur(radius/3)).resize(im.size)
        im = ImageChops.add(im, blur)
    return im


@lru_cache(maxsize=1)
def street():
    rng = random.Random(327)
    w, h = 1944, 1920
    sky = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(sky)
    emit = Image.new("RGB", sky.size)
    e = ImageDraw.Draw(emit)
    for y in range(1080):
        d.line((0, y, w, y), (9, 28 + int(y*.072), 51 + int(y*.067)))
    # Receding blocks. Window pitch and value change with depth.
    for depth in range(4):
        x = -30
        while x < w:
            width = rng.randint(90, 250)+depth*25
            top = rng.randint(-520, 450)+depth*101
            base = (11-depth*2, 56-depth*13, 77-depth*13)
            d.rectangle((x,top,x+width,1050),fill=base)
            for z in range(3):
                left = x+z*28
                d.rectangle((left,top-42,left+15,top),fill=base)
                light(d,left+5,top-45,3,RED)
            for j in range(top+20, 900, 20+depth*6):
                for i in range(x+9, x+width-18, 17+depth*6):
                    if rng.random()<.47:
                        color = rng.choice([(41,98,123), (161,111,74), (25,79,100), (65,147,158)])
                        d.rectangle((i,j,i+9+depth*5,j+10+depth*2),fill=color)
            x += width + rng.randint(15, 164)
    for x in (13, 340, 1340, 1740):
        d.rectangle((x,-1,x+208,977),fill="#061120")
        for j in range(0,960,110):
            d.rectangle((x+6,j,x+188,j+83),fill="#123243")
            for i in range(14,176,57):
                d.rectangle((x+i,j+5,x+i+48,j+72),fill=rng.choice(["#061323","#122531","#24586a"]))
            d.rectangle((x-28,j+75,x+225,j+90),fill="#050d19")
    for i in range(12):
        y=rng.randint(17,430)
        d.line([(x,y+170*math.sin(.002*x+i*.01)) for x in range(0,w,9)],fill="#06121c",width=rng.randint(2,6))
    # Lit shops and signs behind the guard rail.
    for x in range(-108,w,297):
        d.rectangle((x,711,x+288,1067),fill="#0c2332")
        color = rng.choice(["#ce5535","#0a8094","#177877","#c68651"])
        d.rectangle((x+20,739,x+261,1032),fill=color)
        for y in range(746,1032,12):
            d.line((x+20,y,x+261,y),fill="#0a3140",width=3)
        for j in range(3):
            d.rectangle((x+24+j*107,739,x+41+j*107,1032),fill="#061422")
        d.polygon([(x-20,795),(x+24,693),(x+286,693),(x+296,795)],fill="#061422")
        e.rectangle((x-20,784,x+296,797),fill=ICE)
    for x,y,words,color in [
        (230,306,"冰室",ICE),(506,150,"港灣",RED),(894,426,"夜航",ICE),
        (1236,266,"海景旅館",RED),(1583,525,"汽水",ICE)]:
        d.rectangle((x-85,y-101,x+85,y+119*len(words)-12),fill="#081523")
        e.rectangle((x-73,y-90,x+73,y+119*len(words)-26),outline=color,width=6)
        for j,c in enumerate(words):
            e.text((x,y+j*119),c,font=font(108),anchor="mm",fill=color)
    for x in (405,1096,1690):
        d.rectangle((x,325,x+15,1058),fill="#060f18")
        d.line((x,331,x+125,278,x+190,278),fill="#030916",width=16)
        e.rectangle((x+122,276,x+193,290),fill=PAPER)
    for y in (932, 985, 1052):
        d.line((0,y,w,y),fill="#070e19",width=17)
    for x in range(0,w,103):
        d.line((x,930,x,1062),fill="#050e1b",width=11)
    sky=ImageChops.add(sky,emit)
    sky=bloom(sky,emit)
    # Perturb reflected scanlines with short ripples on the road.
    road=np.array(sky)
    nr=np.random.default_rng(41)
    ripples=nr.normal(0,1,(860,1))*9+nr.normal(0,4,(860,w))
    offset=nr.integers(-25,26,(860,1))
    y=np.arange(860)[:,None]
    xx=(np.arange(w)[None,:]+offset)%w
    yy=np.clip(1057-y*.94+ripples,0,1057).astype(int)
    falloff=.88-.72*y/860
    road[1060:]=(road[yy,xx].astype(float)*falloff[...,None]).astype('uint8')
    wet=Image.fromarray(road).filter(ImageFilter.GaussianBlur(1.6))
    night=ImageDraw.Draw(wet,"RGBA")
    for y in (1234,1248,1667):
        night.line((0,y,w,y),fill=(253,195,139,65),width=8)
    return wet


@lru_cache(maxsize=1)
def coupe():
    car=Image.new("RGBA",(976,367))
    d=ImageDraw.Draw(car)
    d.ellipse((10,240,970,350),fill=(0,7,12,182))
    d.polygon([(19,182),(32,127),(157,108),(336,33),(522,31),(747,131),
               (924,161),(962,211),(949,278),(74,281),(13,235)],fill="#040912")
    d.line((26,127,157,109,336,33,522,31,747,131,924,161),fill=ICE,width=6)
    d.polygon([(204,113),(345,44),(504,43),(688,127)],fill="#134658")
    d.line((421,40,430,124),fill="#030914",width=17)
    d.line((55,139,913,165),fill="#326274",width=7)
    d.line((90,159,878,174),fill="#1f4357",width=3)
    d.line((297,240,691,240),fill="#203954",width=10)
    d.line((439,162,491,162),fill="#768c92",width=5)
    for x in (176,777):
        for radius,c in [(81,"#06111e"),(73,"#04060e"),(51,"#374253"),(46,"#10121d"),(11,"#55606e")]:
            light(d,x,262,radius,c)
    d.rectangle((900,171,942,195),fill="#ffffeb")
    return car


def scene(x, pan, trail, seed):
    im=street().crop((pan,0,pan+1080,1920))
    im.paste(coupe(),(x-37,808),coupe())
    glow=Image.new("RGB",SIZE)
    pen=ImageDraw.Draw(glow)
    rng=random.Random(seed)
    pen.line((x-trail,965,x+2,965),fill=RED,width=24)
    pen.line((x+869-trail,988,x+907,988),fill=PAPER,width=10)
    for j in range(230):
        y=1170+rng.random()**1.4*478
        left=x+rng.gauss(0,43+(y-1170)*.18)
        pen.line((left-trail,y,left+rng.randint(9,65),y),fill=(rng.randint(17,105),4,7),width=3)
    im=ImageChops.add(im,glow)
    im=bloom(im,glow,(9,31,86))
    d=ImageDraw.Draw(im,"RGBA")
    d.line((x-trail,965,x,965),fill=(255,202,140),width=6)
    light(d,x,965,9,(255,241,193))
    for j in range(670):
        xx,yy=rng.randrange(1150),rng.randrange(1920)
        length=rng.randint(13,78)
        d.line((xx,yy,xx-length*.31,yy+length),fill=(156,224,245,rng.randint(14,82)),width=1+(j%8==0))
    return im


def scale(d, x, y, length, label):
    d.line((x-length,y,x,y),width=3,fill=PAPER)
    for left in (x-length,x):
        d.line((left,y-14,left,y+14),width=4,fill=PAPER)
    d.text((x-length/2,y+68),label,font=font(48),anchor="mm",fill=PAPER,stroke_width=4,stroke_fill="#061422")


def frame(cut, k):
    n=int(cut.shot["scene"][4:])
    t=k/max(1,cut.length-1)
    u=t*t*(3-2*t)
    moment=cut.start+k
    if n==1:
        x=round(175+910*t)
        im=scene(x,int(130+200*u),300,moment)
    elif n==2:
        im=scene(410,round(813*u),0,moment)
        im=im.crop((40,437,718,1643)).resize(SIZE,Image.Resampling.LANCZOS)
    elif n in (3,4):
        x=round(202+600*min(1,t*1.32))
        im=scene(x,214,0 if n==3 else x-202,moment)
        d=ImageDraw.Draw(im)
        if n==3:
            scale(d,x,1121,x-202,f"{x-202} px")
        else:
            d.text((540,565),f"{(x-202)/600:.2f} s",fill=PAPER,font=font(96),anchor="mm",stroke_width=7,stroke_fill="#061422")
    elif n in (5,6):
        duration=.5 if n==5 else .05
        move=round(600*duration*min(1,t*2.05))
        x=395+move
        im=scene(x,356,move,moment)
        d=ImageDraw.Draw(im)
        d.text((540,526),"1/2 s" if n==5 else "1/20 s",font=font(134),fill=PAPER,anchor="mm",stroke_width=9,stroke_fill="#061422")
        scale(d,x,1130,move,f"{move} px")
    else:
        # One fixed composition, two exposures. Distances are in 1080-wide source pixels.
        im=Image.new("RGB",SIZE,"#081120")
        for i,exposure in enumerate((.5,.05)):
            length=round(600*exposure)
            strip=scene(745,356,length,moment).crop((0,465,1080,1275))
            im.paste(strip,(0,810*i))
            ImageDraw.Draw(im).text((66,180+i*810),f"{exposure:g} s",fill=PAPER,font=font(78))
    return im
