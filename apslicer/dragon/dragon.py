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
    out=[]
    pts=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(pts)-2):
        p0,p1,p2,p3=[np.array(p,float) for p in pts[i-1:i+3]]
        for s in np.linspace(0,1,n,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*s+(2*p0-5*p1+4*p2-p3)*s*s+(-p0+3*p1-3*p2+p3)*s**3))
    out.append(np.array(pts[-2],float)); return np.array(out)
# tête à gauche (vers les textes), corps en S, queue en haut à droite
CTRL=[(330,330),(470,300),(600,370),(650,520),(560,660),(420,720),(380,840),(520,930),(760,930),(930,820),(1010,650),(1060,470),(1120,360)]
C=catmull(CTRL,40)
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=L/L[-1]
def largeur(t):  # t=0 cou (près de la tête) -> 1 queue
    return 78*(1-t)**0.6*(0.9+0.1*math.sin(t*9))+8
SS=2
masque=Image.new('L',(W*SS,H*SS),0); dm=ImageDraw.Draw(masque)
for (x,y),t in zip(C,u):
    r=largeur(t)*SS; dm.ellipse((x*SS-r,y*SS-r,x*SS+r,y*SS+r),fill=255)
# crête dorsale : pointes le long du dos
crete=Image.new('L',(W*SS,H*SS),0); dc=ImageDraw.Draw(crete)
for i in range(8,len(C)-12,7):
    t=u[i]; p=C[i]; tg=C[i+1]-C[i-1]; tg/=np.linalg.norm(tg); nrm=np.array([tg[1],-tg[0]])
    w=largeur(t); base1=p+tg*w*0.45+nrm*w*0.7; base2=p-tg*w*0.45+nrm*w*0.7; pointe=p+nrm*(w*1.55+10)-tg*w*0.5
    dc.polygon([tuple(base1*SS),tuple(pointe*SS),tuple(base2*SS)],fill=255)
# pattes (2) avec 3 griffes
def patte(i,dirn):
    p=C[i]; w=largeur(u[i]); q1=p+np.array(dirn)*w*1.6; q2=q1+np.array([dirn[0]*0.6,1])*w*0.9
    for a,b,r in ((p,q1,w*0.38),(q1,q2,w*0.30)):
        for s in np.linspace(0,1,12):
            c=a+(b-a)*s; dm.ellipse(((c[0]-r)*SS,(c[1]-r)*SS,(c[0]+r)*SS,(c[1]+r)*SS),fill=255)
    for k in (-1,0,1):
        g=q2+np.array([k*w*0.35,w*0.35]); dm.polygon([tuple((q2+np.array([k*w*0.2,0]))*SS),tuple((g+np.array([k*4,10]))*SS),tuple((q2+np.array([k*w*0.2+6,4]))*SS)],fill=255)
patte(110,(-0.6,0.8)); patte(300,(0.5,0.9))
# tête (vue de profil, museau vers la gauche)
tete=[(330,300),(300,270),(250,262),(195,270),(150,282),(120,298),(128,312),(165,318),(205,318),(160,332),(140,350),(170,358),(225,350),(275,358),(320,372),(360,350),(372,315)]
tete=[(360+(x-360)*1.3,330+(y-330)*1.3) for x,y in tete]
dm.polygon([(x*SS,y*SS) for x,y in tete],fill=255)
# cornes et moustaches : courbes effilées
def effile(pts,r0,r1,m):
    c=catmull(pts,30)
    for i,(x,y) in enumerate(c):
        r=(r0+(r1-r0)*i/len(c))*SS; m.ellipse((x*SS-r,y*SS-r,x*SS+r,y*SS+r),fill=255)
effile([(300,272),(330,225),(375,195),(420,190)],11,2,dm)
effile([(280,268),(300,215),(335,180),(370,168)],9,2,dm)
moust=Image.new('L',(W*SS,H*SS),0); mm=ImageDraw.Draw(moust)
effile([(115,305),(70,335),(50,395),(80,445),(130,460)],5,1.2,mm)
effile([(140,345),(130,395),(160,440),(210,450)],4,1,mm)
crinière=Image.new('L',(W*SS,H*SS),0); cm=ImageDraw.Draw(crinière)
for k in range(9):
    a=-0.3+k*0.24; base=np.array([335,300])+np.array([math.cos(a),math.sin(a)])*25
    effile([tuple(base),tuple(base+np.array([60+k*6,-30+k*14])),tuple(base+np.array([110+k*8,-10+k*20]))],10,1.5,cm)
masque=ImageChops.lighter(masque,crete); masque=ImageChops.lighter(masque,crinière)
masque=masque.resize((W,H),Image.LANCZOS); moust=moust.resize((W,H),Image.LANCZOS)

# remplissage : imprimantes posées comme des écailles, de la queue vers la tête, tournées dans le sens du corps
corps=Image.new('RGBA',(W,H),(0,0,0,0))
pas=6
for i in range(len(C)-2,0,-pas):
    t=u[i]; p=C[i]; tg=C[min(i+1,len(C)-1)]-C[i-1]; ang=-math.degrees(math.atan2(tg[1],tg[0]))
    w=largeur(t); nrm=np.array([tg[1],-tg[0]])/np.linalg.norm(tg)
    for o in (np.linspace(-0.9,0.9,3) if w>30 else [0]):
        im=ajuste(random.choice(P),max(14,w*random.uniform(1.0,1.25)))
        colle(corps,im,*(p+nrm*o*w*0.6+np.random.uniform(-3,3,2)),ang+random.uniform(-12,12))
# remplissage général (tête, pattes, cornes, crête, crinière) : grille dense
ys,xs=np.nonzero(np.array(masque)>40)
# d'abord ce qui n'est pas encore couvert (tête, pattes, crête), jusqu'à ce que tout soit rempli
couv=np.array(corps.split()[3])
vides=[(x,y) for x,y in zip(xs,ys) if couv[y,x]<60]
random.shuffle(vides)
for x,y in vides[:: max(1,len(vides)//900)]:
    if np.array(corps.split()[3].crop((int(x)-1,int(y)-1,int(x)+2,int(y)+2))).min()>=60: continue
    tete_zone = x<420 and y<400
    colle(corps,ajuste(random.choice(P),random.uniform(32,46) if tete_zone else random.uniform(20,30)),x,y,random.uniform(-25,25))
# moustaches : chaîne de toutes petites imprimantes
ys2,xs2=np.nonzero(np.array(moust)>60)
for _ in range(260):
    k=random.randrange(len(xs2)); colle(corps,ajuste(random.choice(P),random.uniform(9,14)),xs2[k],ys2[k],random.uniform(-30,30))
m2=ImageChops.lighter(masque,moust)
corps.putalpha(ImageChops.multiply(corps.split()[3],m2))
# ombre portée et lueur orange sur le contour (pour bien lire la silhouette du dragon)
ombre=Image.new('RGBA',(W,H),(0,0,0,0)); ombre.putalpha(m2.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.85)))
img.alpha_composite(ombre,(8,14))
lueur=Image.new('RGBA',(W,H),(232,89,12,0)); lueur.putalpha(m2.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*0.75)))
img.alpha_composite(lueur)
fondc=Image.new('RGBA',(W,H),(20,18,20,255)); fondc.putalpha(m2); img.alpha_composite(fondc)
img.alpha_composite(corps)
# ombre du ventre : assombrit le bas du corps
dec=ImageChops.subtract(m2,ImageChops.offset(m2,0,-16)).filter(ImageFilter.GaussianBlur(6))
noir=Image.new('RGBA',(W,H),(0,0,0,0)); noir.putalpha(dec.point(lambda v:int(v*0.55))); img.alpha_composite(noir)
# reflet sur le dos
dos=ImageChops.subtract(m2,ImageChops.offset(m2,0,6)).filter(ImageFilter.GaussianBlur(2))
cl=Image.new('RGBA',(W,H),(255,190,140,0)); cl.putalpha(dos.point(lambda v:int(v*0.55))); img.alpha_composite(cl)
# œil : bobine orange qui brille
oe=ajuste(B[0],44); halo=Image.new('RGBA',(90,90),(0,0,0,0)); ImageDraw.Draw(halo).ellipse((10,10,80,80),fill=(255,140,40,200)); halo=halo.filter(ImageFilter.GaussianBlur(12))
ex,ey=360+(255-360)*1.3,330+(290-330)*1.3
img.alpha_composite(halo,(int(ex-45),int(ey-45))); colle(img,oe,ex,ey)
# vignettage
v=np.array(img.convert('RGB')).astype(float); m=1-0.5*(((xx-W/2)/(W/1.05))**2+((yy-H/2)/(H/1.05))**2)
Image.fromarray((v*m.clip(0.35,1)[...,None]).clip(0,255).astype('uint8')).save(sys.argv[1],quality=92)
