import glob, math, random, numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
random.seed(7)
W,H=1152,1080
P=[Image.open(f).convert('RGBA') for f in sorted(glob.glob('p/*.png'))]
B=[Image.open(f).convert('RGBA') for f in sorted(glob.glob('b/*.png'))]
fines=[p for p in P if p.height/p.width>1.15] or P   # imprimantes hautes et fines pour les troncs

def taille(im,h):
    e=h/im.height; return im.resize((max(1,int(im.width*e)),max(1,int(h))),Image.LANCZOS)
def ajuste(im,lmax):
    e=lmax/max(im.width,im.height); return im.resize((max(1,int(im.width*e)),max(1,int(im.height*e))),Image.LANCZOS)
def colle(dst,im,cx,cy,ang=0):
    if ang: im=im.rotate(ang,resample=Image.BICUBIC,expand=True)
    dst.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))

# ---------- fond : ciel de nuit chaud, brume ----------
yy,xx=np.mgrid[0:H,0:W]
haut=np.array([16,18,24.]); bas=np.array([40,30,30.])
t=(yy/H)[...,None]; ciel=haut*(1-t)+bas*t
lune=np.exp(-(((xx-W*0.74)**2+(yy-H*0.24)**2)/(2*150**2)))[...,None]
ciel=ciel+np.array([90,55,30.])*lune*0.55
img=Image.fromarray(ciel.clip(0,255).astype('uint8')).convert('RGBA')

# ---------- forêt sur 3 plans ----------
def arbre(hauteur):
    """tronc = imprimantes fines empilées ; feuillage = boule de bobines"""
    l=int(hauteur*0.9); calque=Image.new('RGBA',(l,int(hauteur*1.15)),(0,0,0,0))
    cx=l//2; y=calque.height
    ht=hauteur*0.58; n=3; h1=ht/n
    for i in range(n):
        p=taille(random.choice(fines),h1*1.05); colle(calque,p,cx+random.uniform(-2,2),y-h1*(i+0.5))
    rc=hauteur*0.27; cyf=y-ht-rc*0.6
    pts=[]
    for k in range(34):
        a=random.uniform(0,2*math.pi); r=rc*math.sqrt(random.random())
        pts.append((cx+r*math.cos(a)*1.15, cyf+r*math.sin(a)*0.95, random.uniform(0.30,0.46)*rc))
    pts.sort(key=lambda p:p[1])
    for x,yv,s in pts: colle(calque,ajuste(random.choice(B),s*2),x,yv,random.uniform(-25,25))
    return calque
def plan(nb,hmin,hmax,ysol,flou,brume,couleur=(60,45,40)):
    calque=Image.new('RGBA',(W,H),(0,0,0,0))
    xs=sorted(random.uniform(-60,W+60) for _ in range(nb))
    for x in xs:
        a=arbre(random.uniform(hmin,hmax)); calque.alpha_composite(a,(int(x-a.width/2),int(ysol-a.height+random.uniform(-10,10))))
    if flou: calque=calque.filter(ImageFilter.GaussianBlur(flou))
    # brume : mélange vers la couleur de l'air
    r,g,b,al=calque.split()
    voile=Image.new('RGBA',(W,H),couleur+(255,)); voile.putalpha(al)
    calque=Image.blend(calque,voile,brume); return calque
sol=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sol)
img.alpha_composite(plan(11,220,300,H*0.72,2.2,0.58))
img.alpha_composite(plan(8,320,400,H*0.88,0.8,0.28))
d.rectangle((0,int(H*0.86),W,H),fill=(22,18,18,255)); sol=sol.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(sol)
# brume au sol
br=np.zeros((H,W,4),np.uint8); a=np.clip((yy-H*0.55)/(H*0.45),0,1)*120; br[...,:3]=[70,52,46]; br[...,3]=a.astype(np.uint8)
img.alpha_composite(Image.fromarray(br))

# ---------- dragon ----------
def catmull(pts,n):
    out=[]; pts=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(pts)-2):
        p0,p1,p2,p3=[np.array(p,float) for p in pts[i-1:i+3]]
        for s_ in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*s_+(2*p0-5*p1+4*p2-p3)*s_*s_+(-p0+3*p1-3*p2+p3)*s_**3))
    out.append(np.array(pts[-2],float)); return np.array(out)
SS=2
def M(): return Image.new('L',(W*SS,H*SS),0)
def disque(m,x,y,r): ImageDraw.Draw(m).ellipse(((x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS),fill=255)
def effile(m,pts,r0,r1,n=30):
    c=catmull(pts,n)
    for i,(x,y) in enumerate(c): disque(m,x,y,r0+(r1-r0)*i/max(1,len(c)-1))
def poly(m,pts): ImageDraw.Draw(m).polygon([(x*SS,y*SS) for x,y in pts],fill=255)
def reduit(m): return m.resize((W,H),Image.LANCZOS)

# corps : un grand S, du cou (près de la tête) à la queue
CTRL=[(405,345),(520,330),(640,420),(660,570),(560,690),(450,780),(470,900),(640,960),(850,910),(980,780),(1050,600),(1100,440),(1130,330)]
C=catmull(CTRL,40)
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=L/L[-1]
def largeur(t): return 92*(1-t)**0.62*(0.92+0.08*math.sin(t*8))+8
corpsM=M()
for (x,y),t in zip(C,u): disque(corpsM,x,y,largeur(t))
def normale(i):
    tg=C[min(i+1,len(C)-1)]-C[max(i-1,0)]; tg=tg/np.linalg.norm(tg); return tg,np.array([tg[1],-tg[0]])
# nageoires du dos : arrondies, moins nombreuses
dosM=M()
for i in range(20,len(C)-20,14):
    tg,nr=normale(i); w=largeur(u[i]); p=C[i]
    effile(dosM,[tuple(p+nr*w*0.6+tg*w*0.3),tuple(p+nr*(w*1.25)-tg*w*0.05),tuple(p+nr*(w*1.6+8)-tg*w*0.55)],w*0.28,2,16)

# tête de profil (museau vers la gauche), gueule ouverte
TX,TY,TS=405,345,1.35
def T(x,y): return (TX+x*TS, TY+y*TS)
TETE=[(0,-62),(-40,-78),(-92,-72),(-112,-58),(-150,-52),(-195,-46),(-232,-54),(-252,-38),(-248,-16),(-205,-10),(-150,-6),(-92,6),
      (-150,14),(-205,20),(-222,26),(-228,46),(-205,58),(-150,54),(-95,56),(-30,66),(12,58),(20,0)]
teteM=M(); poly(teteM,[T(x,y) for x,y in TETE])
for x,y,r in ((-90,-40,40),(-30,0,58),(-150,-30,22)): disque(teteM,*T(x,y),r*TS)
# cornes (bois ramifiés), crinière, barbe, moustaches
cornesM=M()
effile(cornesM,[T(-55,-70),T(-15,-125),T(45,-165),T(110,-175)],9*TS,2.5*TS)
effile(cornesM,[T(-15,-125),T(-40,-165),T(-30,-195)],5*TS,2*TS,14)
effile(cornesM,[T(30,-160),T(30,-200),T(55,-225)],5*TS,2*TS,14)
effile(cornesM,[T(-80,-72),T(-70,-115),T(-35,-140)],6*TS,2*TS,16)
crinM=M()
for k in range(7):
    a_=-1.0+k*0.33; b0=np.array(T(-5,-20))+np.array([math.cos(a_),math.sin(a_)])*30
    effile(crinM,[tuple(b0),tuple(b0+np.array([70,-25+k*16])),tuple(b0+np.array([120+k*6,-5+k*24]))],13,2,18)
barbeM=M(); effile(barbeM,[T(-190,55),T(-175,95),T(-150,125)],8*TS,1.5*TS,16); effile(barbeM,[T(-150,55),T(-140,90),T(-115,112)],6*TS,1.5*TS,16)
moustM=M()
effile(moustM,[T(-238,-36),T(-290,-30),T(-330,10),T(-310,70),T(-260,110)],4.5,1.2,40)
effile(moustM,[T(-225,-22),T(-260,25),T(-245,85),T(-205,125)],3.5,1,40)

# pattes avant et arrière, avec 4 griffes
pattesM=M(); griffes=[]
def patte(i,dirn,gauche):
    tg,nr=normale(i); w=largeur(u[i]); p=C[i]; d=-nr*0.85-tg*0.5; d/=np.linalg.norm(d)
    coude=p+d*w*1.9; poignet=coude+(d*0.4+np.array([0,1.0]))/np.linalg.norm(d*0.4+np.array([0,1.0]))*w*1.1
    effile(pattesM,[tuple(p),tuple(coude)],w*0.48,w*0.36,14); effile(pattesM,[tuple(coude),tuple(poignet)],w*0.36,w*0.30,14)
    disque(pattesM,*poignet,w*0.36)
    for k in range(4):
        a_=math.radians(60+k*22 if not gauche else 120-k*22)
        base=poignet+np.array([math.cos(a_),math.sin(a_)])*w*0.30
        bout=base+np.array([math.cos(a_),math.sin(a_)])*w*0.42+np.array([0,w*0.12])
        griffes.append((base,bout,w*0.10))
patte(70,(0,1),True); patte(270,(0,1),False)

dragon=reduit(corpsM)
for m in (dosM,teteM,cornesM,crinM,barbeM,pattesM): dragon=ImageChops.lighter(dragon,reduit(m))
moust=reduit(moustM)

# ---------- remplissage avec de vraies images d'imprimantes (assez grandes pour être reconnues) ----------
corps=Image.new('RGBA',(W,H),(0,0,0,0))
for i in range(len(C)-2,0,-5):
    tg,nr=normale(i); w=largeur(u[i]); p=C[i]; ang=-math.degrees(math.atan2(tg[1],tg[0]))
    offs=[-0.55,0.55] if w>40 else [0]
    for o in offs:
        im=ajuste(random.choice(P),max(16,w*random.uniform(1.15,1.35)))
        colle(corps,im,*(p+nr*o*w+np.random.uniform(-2,2,2)),ang+random.uniform(-8,8))
def remplit(masque,tmin,tmax,n):
    ys,xs=np.nonzero(np.array(masque)>40); idx=list(range(len(xs))); random.shuffle(idx)
    al=np.array(corps.split()[3]); fait=0
    for k in idx:
        x,y=xs[k],ys[k]
        if al[y,x]>=80: continue
        im=ajuste(random.choice(P),random.uniform(tmin,tmax)); colle(corps,im,x,y,random.uniform(-15,15)); fait+=1
        al=np.array(corps.split()[3])
        if fait>=n: break
for m,a_,b_,n in ((reduit(teteM),44,62,120),(reduit(cornesM),22,30,160),(reduit(crinM),26,36,120),(reduit(barbeM),20,28,60),
                   (reduit(pattesM),30,42,140),(reduit(dosM),22,32,200),(dragon,22,30,300)):
    remplit(m,a_,b_,n)
yx=np.nonzero(np.array(moust)>60)
for _ in range(220):
    k=random.randrange(len(yx[0])); colle(corps,ajuste(random.choice(P),random.uniform(10,15)),yx[1][k],yx[0][k],random.uniform(-30,30))
m2=ImageChops.lighter(dragon,moust)
corps.putalpha(ImageChops.multiply(corps.split()[3],m2))

ombre=Image.new('RGBA',(W,H),(0,0,0,0)); ombre.putalpha(m2.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.85)))
img.alpha_composite(ombre,(8,14))
lueur=Image.new('RGBA',(W,H),(232,89,12,0)); lueur.putalpha(m2.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*0.8)))
img.alpha_composite(lueur)
fondc=Image.new('RGBA',(W,H),(20,18,20,255)); fondc.putalpha(m2); img.alpha_composite(fondc)
img.alpha_composite(corps)
dec=ImageChops.subtract(m2,ImageChops.offset(m2,0,-16)).filter(ImageFilter.GaussianBlur(6))
noir=Image.new('RGBA',(W,H),(0,0,0,0)); noir.putalpha(dec.point(lambda v:int(v*0.5))); img.alpha_composite(noir)
dos=ImageChops.subtract(m2,ImageChops.offset(m2,0,6)).filter(ImageFilter.GaussianBlur(2))
cl=Image.new('RGBA',(W,H),(255,190,140,0)); cl.putalpha(dos.point(lambda v:int(v*0.55))); img.alpha_composite(cl)

# dents et griffes ivoire, œil en bobine orange qui brille
dd=ImageDraw.Draw(img)
IVOIRE=(236,228,210,255)
for k in range(6):
    x=-235+k*24
    dd.polygon([T(x,-12),T(x+10,-12),T(x+5,4)],fill=IVOIRE)
    dd.polygon([T(x+6,23),T(x+15,23),T(x+10,8)],fill=IVOIRE)
for base,bout,r in griffes:
    tg=bout-base; nr=np.array([tg[1],-tg[0]])/np.linalg.norm(tg)*r
    dd.polygon([tuple(base+nr),tuple(bout),tuple(base-nr)],fill=IVOIRE)
ex,ey=T(-118,-40)
halo=Image.new('RGBA',(110,110),(0,0,0,0)); ImageDraw.Draw(halo).ellipse((12,12,98,98),fill=(255,140,40,210)); halo=halo.filter(ImageFilter.GaussianBlur(14))
img.alpha_composite(halo,(int(ex-55),int(ey-55))); colle(img,ajuste(B[0],50),ex,ey)
dd.line([T(-150,-66),T(-120,-74),T(-88,-64)],fill=(25,22,22,255),width=7)  # sourcil
# vignettage
v=np.array(img.convert('RGB')).astype(float); m=1-0.5*(((xx-W/2)/(W/1.05))**2+((yy-H/2)/(H/1.05))**2)
Image.fromarray((v*m.clip(0.35,1)[...,None]).clip(0,255).astype('uint8')).save(sys.argv[1],quality=92)
