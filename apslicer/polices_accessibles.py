from fontTools.ttLib import TTFont
from fontTools import merge
import os,shutil
R='/home/claude/ap2/resources/fonts/'; S='/tmp/z/fonts/od/package/files/opendyslexic-%s-%s-normal.woff2'
def nommer(f,fam,style,lic):
    n=f['name']; n.names=[]
    for i,t in {0:lic,1:fam,2:style,3:f'{fam} {style}',4:fam if style=='Regular' else f'{fam} {style}',5:'Version 1.000',6:fam.replace(' ','')+'-'+style,13:'SIL Open Font License 1.1',14:'https://openfontlicense.org'}.items():
        n.setName(t,i,3,1,0x409); n.setName(t,i,1,0,0)
    f['OS/2'].usWeightClass=700 if style=='Bold' else 400
    f['OS/2'].fsSelection=0x20 if style=='Bold' else 0x40; f['head'].macStyle=1 if style=='Bold' else 0
for w,st in(('400','Regular'),('700','Bold')):
    L=[]
    for s in('latin','extra','cyrillic','greek'):
        f=TTFont(S%(s,w)); f.flavor=None; p=f'/tmp/z/{s}{w}.ttf'
        for t in('GSUB','GPOS','GDEF','kern','DSIG','MATH','FFTM','fpgm','prep','cvt ','gasp','hdmx','VDMX','LTSH'): 
            if t in f: del f[t]
        print(s,w,f.sfntVersion.encode()[:4],len(f.getBestCmap())); f.save(p); L.append(p)
    m=merge.Merger().merge(L); nommer(m,'APslicer Lecture',st,'Based on OpenDyslexic, Copyright (c) 2019 Abbie Gonzalez. Renamed as required by its license.')
    o=R+f'APslicer_Lecture_{st}.ttf'; m.save(o); c=m.getBestCmap(); print(o,os.path.getsize(o),len(c),{k:all(ord(x) in c for x in v) for k,v in {'fr':'éèàùçœÉ«»’…','de':'äöüßÄ','pl':'ąćęłńóśźż','cs':'ěščřžýůďťň','lt':'ąčęėįšųūž','hu':'őű','tr':'ğışİ','ru':'абвгдежзийклмнопрстуфхцчшщъыьэюяё','uk':'іїєґ','vi':'ếộữđ','sym':'°%×²³–—•→℃±≤'}.items()}, m['hhea'].ascent,m['hhea'].descent,m['head'].unitsPerEm)
for st,d in(('Regular','400Regular'),('Bold','700Bold')):
    s=f'/tmp/z/fonts/ah/package/{d}/AtkinsonHyperlegibleNext_{d}.ttf'; o=R+f'AtkinsonHyperlegibleNext_{st}.ttf'; f=TTFont(s); print(f['name'].getDebugName(1),f['name'].getDebugName(16)); nommer(f,'Atkinson Hyperlegible Next',st,f['name'].getDebugName(0)); f.save(o); c=f.getBestCmap(); print(os.path.getsize(o),len(c),{k:all(ord(x) in c for x in v) for k,v in {'pl':'ąćęłńóśźż','cs':'ěščřž','tr':'ğışİ','ru':'абв','vi':'ếộữđ'}.items()},f['hhea'].ascent,f['hhea'].descent,f['head'].unitsPerEm)
b=TTFont(R+'HarmonyOS_Sans_SC_Regular.ttf'); 
for n,f in(('H',b),('L',TTFont(R+'APslicer_Lecture_Regular.ttf')),('A',TTFont(R+'AtkinsonHyperlegibleNext_Regular.ttf'))):
    c=f.getBestCmap();u=f['head'].unitsPerEm; print(n,sum(f['hmtx'][c[ord(x)]][0] for x in 'Vitesse de la première couche du remplissage')/u,'xh',f['OS/2'].sxHeight/u)
# TrueType (GDI+ ne lit pas les OTF) et 20 % moins large, pour tenir dans les boutons
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import newTable
X=0.80
for st in('Regular','Bold'):
    p=R+f'APslicer_Lecture_{st}.ttf'; f=TTFont(p); gs=f.getGlyphSet(); order=f.getGlyphOrder(); G={}; 
    for n in order:
        t=TTGlyphPen(gs); gs[n].draw(TransformPen(Cu2QuPen(t,1.0,reverse_direction=True),(X,0,0,1,0,0))); G[n]=t.glyph()
    f['hmtx'].metrics={n:(round(a*X),0) for n,(a,l) in f['hmtx'].metrics.items()}
    f['loca']=newTable('loca'); g=f['glyf']=newTable('glyf'); g.glyphOrder=order; g.glyphs=G; del f['CFF ']
    for t in('VORG',): 
        if t in f: del f[t]
    m=f['maxp']; m.tableVersion=0x00010000
    for k,v in dict(maxZones=1,maxTwilightPoints=0,maxStorage=0,maxFunctionDefs=0,maxInstructionDefs=0,maxStackElements=0,maxSizeOfInstructions=0,maxComponentElements=0,maxPoints=0,maxContours=0,maxCompositePoints=0,maxCompositeContours=0,maxComponentDepth=0).items(): setattr(m,k,v)
    f['post'].formatType=3.0; f['post'].extraNames=[]; f['post'].mapping={}
    f['hhea'].ascent=f['OS/2'].sTypoAscender=f['OS/2'].usWinAscent=1050; f['hhea'].descent=f['OS/2'].sTypoDescender=-350; f['OS/2'].usWinDescent=350; f['hhea'].lineGap=f['OS/2'].sTypoLineGap=0
    f['OS/2'].xAvgCharWidth=round(f['OS/2'].xAvgCharWidth*X); f.sfntVersion='\x00\x01\x00\x00'
    f['glyf'].recalcBounds=True if hasattr(f['glyf'],'recalcBounds') else None
    for n in order: G[n].recalcBounds(g); 
    f['hmtx'].metrics={n:(a,getattr(G[n],'xMin',0) or 0) for n,(a,_) in f['hmtx'].metrics.items()}
    f.save(p); f=TTFont(p); print(st,f.sfntVersion.encode(),os.path.getsize(p),max(getattr(x,'yMax',0) or 0 for x in f['glyf'].glyphs.values()) if 0 else '')
open(R+'OFL-OpenDyslexic.txt','w').write("APslicer Lecture is a modified version of OpenDyslexic (narrower, merged subsets), renamed as its license requires.\n\n"+open('/tmp/z/fonts/od/package/LICENSE').read())
shutil.copy('/tmp/z/fonts/ah/package/LICENSE_FONT',R+'OFL-Atkinson-Hyperlegible-Next.txt')
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(900,300),'white'); d=ImageDraw.Draw(im); y=8
for f,s in(('HarmonyOS_Sans_SC_Regular',26),('APslicer_Lecture_Regular',23),('APslicer_Lecture_Bold',23),('AtkinsonHyperlegibleNext_Regular',27)):
    for t in('Vitesse de la première couche, Épaisseur bdpq 0,20 mm','Скорость Größe łąść')[:2]: d.text((8,y),t,font=ImageFont.truetype(R+f+'.ttf',s),fill='black'); y+=36
im.save('/tmp/z/pol.png')
