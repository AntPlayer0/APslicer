#!/usr/bin/env python3
"""APslicer : image de droite de l'écran de démarrage = les vraies images de 12 imprimantes (celles du logiciel),
rangées sur trois étagères éclairées. usage (depuis resources/profiles) : image_demarrage.py <sortie.jpg>"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np, sys
sel=["BBL/Bambu Lab X1 Carbon","Prusa/Prusa CORE One","Creality/Creality K1 Max","Voron/Voron 2.4 350",
     "Qidi/Qidi X-Plus 4","Prusa/Prusa MK4S","Elegoo/Elegoo Centauri Carbon","BBL/Bambu Lab H2D",
     "Anycubic/Anycubic Kobra 3","Creality/Creality K2 Plus","Sovol/Sovol SV08","Prusa/Prusa XL"]
def detoure(im):
    im=im.convert('RGBA'); a=np.array(im)
    if a[...,3].min()<10: return im
    rgb=a[...,:3].astype(int); blanc=(rgb.min(axis=2)>238)
    # remplissage depuis les bords seulement
    from collections import deque
    h,w=blanc.shape; vu=np.zeros_like(blanc); q=deque()
    for x in range(w):
        for y in (0,h-1):
            if blanc[y,x]: q.append((y,x)); vu[y,x]=1
    for y in range(h):
        for x in (0,w-1):
            if blanc[y,x] and not vu[y,x]: q.append((y,x)); vu[y,x]=1
    while q:
        y,x=q.popleft()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and blanc[ny,nx] and not vu[ny,nx]: vu[ny,nx]=1; q.append((ny,nx))
    a[...,3]=np.where(vu,0,a[...,3]); return Image.fromarray(a.astype('uint8'))
def rogne(im):
    bb=im.split()[3].point(lambda v:255 if v>20 else 0).getbbox(); return im.crop(bb) if bb else im
# retire la petite mention en bas à droite éventuelle : rien à faire pour les covers Orca
W,H=1152,1080
fond=Image.new('RGB',(W,H),'#17191d')
d=ImageDraw.Draw(fond)
# mur : léger dégradé + lumière chaude au centre
grad=np.zeros((H,W,3),float)
yy,xx=np.mgrid[0:H,0:W]
lum=np.exp(-(((xx-W*0.55)/(W*0.7))**2+((yy-H*0.35)/(H*0.8))**2))
base=np.array([22,24,28],float); chaud=np.array([44,38,36],float)
grad=base+(chaud-base)*lum[...,None]
fond=Image.fromarray(grad.clip(0,255).astype('uint8'))
cols,rows=4,3; marge=34; cw=(W-2*marge)/cols; rh=(H-60)/rows
calque=Image.new('RGBA',(W,H),(0,0,0,0))
for r in range(rows):
    ybas=int(60+rh*(r+1)-34)
    d=ImageDraw.Draw(fond)
    # étagère : plateau métal sombre + bande LED orange sous le bord
    d.rectangle((0,ybas,W,ybas+16),fill='#2a2d33'); d.rectangle((0,ybas,W,ybas+2),fill='#4a4e57')
    led=Image.new('RGBA',(W,40),(0,0,0,0)); ImageDraw.Draw(led).rectangle((0,16,W,19),fill=(232,89,12,255))
    led=led.filter(ImageFilter.GaussianBlur(5)); fond.paste(Image.alpha_composite(Image.new('RGBA',(W,40),(0,0,0,0)),led),(0,ybas+2),led)
    ImageDraw.Draw(fond).rectangle((0,ybas+17,W,ybas+19),fill='#E8590C')
    # lueur au-dessus de l'étagère du dessous (le dessous de l'étagère éclaire le haut des machines)
    for c in range(cols):
        i=r*cols+c
        im=rogne(detoure(Image.open(sel[i]+'_cover.png')))
        hmax=rh-60; wmax=cw-22
        e=min(hmax/im.height,wmax/im.width); im=im.resize((int(im.width*e),int(im.height*e)),Image.LANCZOS)
        x=int(marge+cw*c+(cw-im.width)/2); y=ybas-im.height
        # ombre douce
        om=Image.new('RGBA',(im.width+60,40),(0,0,0,0)); ImageDraw.Draw(om).ellipse((10,8,im.width+50,30),fill=(0,0,0,150))
        om=om.filter(ImageFilter.GaussianBlur(8)); calque.alpha_composite(om,(x-30,ybas-22))
        # reflet très léger sur le plateau
        ref=im.transpose(Image.FLIP_TOP_BOTTOM).crop((0,0,im.width,14)); ra=ref.split()[3].point(lambda v:v*0.18); ref.putalpha(ra)
        calque.alpha_composite(ref,(x,ybas+2))
        calque.alpha_composite(im,(x,y))
out=Image.alpha_composite(fond.convert('RGBA'),calque).convert('RGB')
# vignettage
v=np.array(out).astype(float); m=1-0.45*(((xx-W/2)/(W/1.1))**2+((yy-H/2)/(H/1.1))**2)
out=Image.fromarray((v*m.clip(0.4,1)[...,None]).clip(0,255).astype('uint8'))
out.save(sys.argv[1],quality=92)
