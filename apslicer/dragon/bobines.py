# bobines de filament dessinées (vue de 3/4), plusieurs couleurs : b/*.png
import cairocffi as cairo, math, os, random
os.makedirs('b',exist_ok=True)
COUL=[(0.91,0.35,0.05),(0.95,0.75,0.10),(0.20,0.62,0.25),(0.12,0.45,0.85),(0.85,0.15,0.20),(0.55,0.25,0.75),
      (0.95,0.95,0.95),(0.15,0.15,0.17),(0.10,0.70,0.70),(0.95,0.45,0.65),(0.55,0.80,0.20),(0.80,0.55,0.30),(0.35,0.60,0.95),(0.98,0.55,0.15)]
for i,c in enumerate(COUL):
    S=220; s=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S); g=cairo.Context(s)
    cx,cy=S/2,S/2; R=100; k=0.86  # ellipse (léger 3/4)
    def ell(r,dx=0):
        g.save(); g.translate(cx+dx,cy); g.scale(k,1); g.arc(0,0,r,0,2*math.pi); g.restore()
    # épaisseur de la bobine (flanc arrière décalé)
    for d in range(14,0,-1):
        ell(R,d*1.0); g.set_source_rgb(0.10,0.10,0.11); g.fill()
    # flanc avant (plastique noir translucide)
    ell(R); lg=cairo.LinearGradient(0,cy-R,0,cy+R); lg.add_color_stop_rgb(0,0.22,0.23,0.25); lg.add_color_stop_rgb(1,0.08,0.08,0.09); g.set_source(lg); g.fill()
    # filament enroulé, vu à travers le flanc
    ell(R*0.9); r0,g0,b0=c
    rg=cairo.RadialGradient(cx-20,cy-25,5,cx,cy,R*0.9); rg.add_color_stop_rgb(0,min(1,r0*1.25+0.08),min(1,g0*1.25+0.08),min(1,b0*1.25+0.08)); rg.add_color_stop_rgb(1,r0*0.65,g0*0.65,b0*0.65)
    g.set_source(rg); g.fill()
    # spires fines
    g.set_line_width(0.8)
    for r in range(38,90,3):
        ell(r); g.set_source_rgba(0,0,0,0.12 if r%2 else 0.06); g.stroke()
    # moyeu
    ell(R*0.38); g.set_source_rgb(0.14,0.14,0.15); g.fill()
    ell(R*0.16); g.set_source_rgba(0,0,0,0); g.set_operator(cairo.OPERATOR_CLEAR); g.fill(); g.set_operator(cairo.OPERATOR_OVER)
    for a in range(0,360,60):
        g.save(); g.translate(cx,cy); g.scale(k,1); g.rotate(math.radians(a)); g.rectangle(R*0.20,-4,R*0.15,8); g.restore()
        g.set_operator(cairo.OPERATOR_CLEAR); g.fill(); g.set_operator(cairo.OPERATOR_OVER)
    # reflet sur le flanc
    g.save(); g.translate(cx,cy); g.scale(k,1); g.arc(0,0,R-3,math.radians(200),math.radians(290)); g.restore()
    g.set_source_rgba(1,1,1,0.35); g.set_line_width(3); g.stroke()
    ell(R); g.set_source_rgba(0.35,0.36,0.40,1); g.set_line_width(2); g.stroke()
    s.write_to_png(f'b/{i:02d}.png')
print('ok')
