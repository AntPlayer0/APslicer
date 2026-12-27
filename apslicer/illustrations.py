"""Dessine une illustration originale (libre de droit, faite pour APslicer) pour chaque imprimante sans image.
Le dessin suit la forme de la machine (cartésienne à plateau mobile, CoreXY en cube, delta) et ses proportions,
et porte la mention « Illustration » pour ne jamais passer pour une photo.
usage : illustrations.py <resources/profiles>"""
import cairocffi as cairo
import glob, json, math, os, re, sys

PROF = sys.argv[1]
VD = os.path.join(PROF, 'APslicer')
MD = os.path.join(VD, 'machine')
S = 240
TRAIT = (0.29, 0.31, 0.34)
CLAIR = (0.80, 0.82, 0.85)
PLATEAU = (0.20, 0.22, 0.25)

files = {}
for f in glob.glob(MD + '/*.json'):
    files[os.path.basename(f)[:-5]] = json.load(open(f, encoding='utf-8'))

def resolve(d):
    chain = [d]
    while chain[-1].get('inherits') in files:
        chain.append(files[chain[-1]['inherits']])
    out = {}
    for c in reversed(chain): out.update(c)
    return out

infos = {}
for name, d in files.items():
    if d.get('instantiation') != 'true': continue
    r = resolve(d)
    m = r.get('printer_model')
    if m and m not in infos: infos[m] = r

def forme(nom, r):
    s = (r.get('printer_structure') or '').lower()
    if s in ('i3', 'corexy', 'delta'): return s
    n = nom.lower()
    if re.search(r'delta|kossel|rostock|flsun (q|qq|sr|v400|t1|s1)|deltacomb|tinyboy delta|predator|anycubic predator|kossel', n): return 'delta'
    if re.search(r'voron|ratrig|rat rig|vz ?bot|\bk1|\bk2|\bx1|\bp1|qidi|x-max|x-plus|x-cf|core ?xy|corexy|bambu|hypercube|blv|zav|raise3d|ultimaker|bcn3d|makerbot|flashforge|adventurer|dremel|zortrax|up |tiertime|sermoon|enclosed|box', n): return 'corexy'
    return 'i3'

def dims(r):
    try:
        pts = [tuple(float(v) for v in p.split('x')) for p in (r['printable_area'] if isinstance(r['printable_area'], list) else r['printable_area'].split(','))]
        w = max(p[0] for p in pts) - min(p[0] for p in pts)
        dd = max(p[1] for p in pts) - min(p[1] for p in pts)
    except Exception:
        w = dd = 220.0
    try: h = float(str(r.get('printable_height', 250)).split(',')[0])
    except ValueError: h = 250.0
    return max(w, 50), max(dd, 50), max(h, 50)

def ligne(c, pts, fermer=False, larg=4.0, coul=TRAIT):
    c.set_source_rgb(*coul); c.set_line_width(larg); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    if fermer: c.close_path()
    c.stroke()

def remplir(c, pts, coul):
    c.set_source_rgb(*coul); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); c.fill()

def iso(x, y, z, k, ox, oy):
    # vue de trois quarts : x vers la droite, y en profondeur (vers le haut-droite), z vers le haut
    return ox + (x + 0.45 * y) * k, oy - (z + 0.30 * y) * k

def dessin(nom, r, sortie):
    w, d, h = dims(r)
    f = forme(nom, r)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    # fond clair arrondi : le dessin reste lisible en thème clair comme en thème sombre
    r = 18
    c.new_sub_path()
    c.arc(S - r, r, r, -math.pi / 2, 0); c.arc(S - r, S - r, r, 0, math.pi / 2)
    c.arc(r, S - r, r, math.pi / 2, math.pi); c.arc(r, r, r, math.pi, 3 * math.pi / 2)
    c.close_path(); c.set_source_rgb(0.96, 0.96, 0.97); c.fill()
    # encombrement du cadre autour du volume d'impression
    if f == 'delta':
        R = max(w, d) / 2; H = h * 1.9 + R * 0.6
        k = min(150 / (2 * R * 1.25), 175 / (H + 0.6 * R))
        cx, base = S / 2, 205
        rx, ry = R * 1.25 * k, R * 0.42 * k
        tours = [(cx + rx * math.cos(a), base - ry * math.sin(a)) for a in (math.radians(90), math.radians(210), math.radians(330))]
        hh = H * k
        remplir(c, [(x, y) for x, y in [(cx + rx * 1.05 * math.cos(math.radians(a)), base - ry * 1.05 * math.sin(math.radians(a))) for a in range(0, 360, 10)]], CLAIR)
        for x, y in tours: ligne(c, [(x, y), (x, y - hh)], larg=6)
        ligne(c, [(x, y - hh) for x, y in tours], True, 5)
        ligne(c, [(x, y) for x, y in tours], True, 5)
        ex, ey = cx, base - hh * 0.42
        for x, y in tours: ligne(c, [(x, y - hh * 0.72), (ex, ey)], larg=2.5)
        c.set_source_rgb(*TRAIT); c.arc(ex, ey, 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*PLATEAU); c.save(); c.translate(cx, base - 4); c.scale(R * k, R * 0.32 * k); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    else:
        fw, fd, fh = (w * 1.25, d * 1.15, h * 1.30) if f == 'corexy' else (w * 1.35, d * 1.9, h * 1.35)
        k = min(190 / (fw + 0.45 * fd), 185 / (fh + 0.30 * fd))
        ox = (S - (fw + 0.45 * fd) * k) / 2
        oy = S - (S - (fh + 0.30 * fd) * k) / 2
        P = lambda x, y, z: iso(x, y, z, k, ox, oy)
        if f == 'corexy':
            # cube fermé : arêtes, porte vitrée, plateau à mi-hauteur, tête en haut
            av = [P(0, 0, 0), P(fw, 0, 0), P(fw, 0, fh), P(0, 0, fh)]
            remplir(c, av, (0.93, 0.94, 0.95))
            haut = [P(0, 0, fh), P(fw, 0, fh), P(fw, fd, fh), P(0, fd, fh)]
            remplir(c, haut, CLAIR)
            cote = [P(fw, 0, 0), P(fw, fd, 0), P(fw, fd, fh), P(fw, 0, fh)]
            remplir(c, cote, (0.86, 0.88, 0.90))
            z = fh * 0.45
            remplir(c, [P(fw * 0.12, fd * 0.15, z), P(fw * 0.88, fd * 0.15, z), P(fw * 0.88, fd * 0.85, z), P(fw * 0.12, fd * 0.85, z)], PLATEAU)
            tx = fw * 0.55
            remplir(c, [P(tx - fw * 0.07, fd * 0.5, fh * 0.80), P(tx + fw * 0.07, fd * 0.5, fh * 0.80), P(tx + fw * 0.07, fd * 0.5, fh * 0.92), P(tx - fw * 0.07, fd * 0.5, fh * 0.92)], TRAIT)
            ligne(c, [P(fw * 0.1, fd * 0.5, fh * 0.92), P(fw * 0.9, fd * 0.5, fh * 0.92)], larg=3)
            for e in ([P(0, 0, 0), P(fw, 0, 0), P(fw, 0, fh), P(0, 0, fh)], [P(fw, 0, 0), P(fw, fd, 0), P(fw, fd, fh), P(fw, 0, fh)], [P(0, 0, fh), P(0, fd, fh), P(fw, fd, fh)]):
                ligne(c, e, False, 5)
            ligne(c, [P(0, 0, 0), P(0, 0, fh)], larg=5)
            ligne(c, [P(fw * 0.08, 0, fh * 0.06), P(fw * 0.92, 0, fh * 0.06), P(fw * 0.92, 0, fh * 0.94), P(fw * 0.08, 0, fh * 0.94)], True, 2, (0.55, 0.58, 0.62))
        else:
            # cartésienne à plateau mobile : socle, deux montants, portique, plateau, tête
            yb = fd * 0.5
            remplir(c, [P(0, 0, 0), P(fw, 0, 0), P(fw, fd, 0), P(0, fd, 0)], CLAIR)
            ligne(c, [P(0, 0, 0), P(fw, 0, 0), P(fw, fd, 0), P(0, fd, 0)], True, 4)
            bx0, bx1 = (fw - w * k / k) / 2, (fw + w) / 2
            by0, by1 = fd * 0.08, fd * 0.08 + d
            remplir(c, [P(bx0, by0, fh * 0.06), P(bx1, by0, fh * 0.06), P(bx1, by1, fh * 0.06), P(bx0, by1, fh * 0.06)], PLATEAU)
            for x in (fw * 0.04, fw * 0.96):
                ligne(c, [P(x, yb, 0), P(x, yb, fh)], larg=7)
            ligne(c, [P(fw * 0.04, yb, fh), P(fw * 0.96, yb, fh)], larg=7)
            zg = fh * 0.55
            ligne(c, [P(fw * 0.04, yb, zg), P(fw * 0.96, yb, zg)], larg=4)
            tx = fw * 0.45
            remplir(c, [P(tx - fw * 0.06, yb - 2, zg - fh * 0.07), P(tx + fw * 0.06, yb - 2, zg - fh * 0.07), P(tx + fw * 0.06, yb - 2, zg + fh * 0.06), P(tx - fw * 0.06, yb - 2, zg + fh * 0.06)], TRAIT)
            ligne(c, [P(tx, yb - 2, zg - fh * 0.07), P(tx, yb - 2, zg - fh * 0.11)], larg=3)
    # mention
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(11)
    c.set_source_rgba(0.40, 0.42, 0.45, 0.9)
    t = 'Illustration'
    e = c.text_extents(t)
    c.move_to(S - e[4] - 6, S - 6); c.show_text(t)
    surf.write_to_png(sortie)
    return f

if __name__ == '__main__':
    covers = {os.path.basename(p)[:-10] for p in glob.glob(VD + '/*_cover.png')}
    modeles = [d['name'] for d in files.values() if d.get('type') == 'machine_model']
    faits = {'copie_klipper': 0, 'i3': 0, 'corexy': 0, 'delta': 0}
    registre = []
    # 0) les photos déjà rassemblées (apslicer/photos, avec leurs crédits) passent avant tout dessin
    import shutil
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from photos_slicers import cle
    photos = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos')
    anciens = set()
    fill = os.path.join(photos, 'ILLUSTRATIONS.md')
    if os.path.exists(fill):
        anciens = {l[2:].rstrip('\n') for l in open(fill, encoding='utf-8') if l.startswith('- ')}
    faits['photo'] = 0
    for m in modeles:
        if m in covers and m not in anciens: continue
        ph = os.path.join(photos, cle(re.sub(r' Klipper$', '', m)) + '.png')
        if os.path.exists(ph):
            shutil.copyfile(ph, os.path.join(VD, m.replace('/', '_') + '_cover.png'))
            covers.add(m); anciens.discard(m); faits['photo'] += 1
    covers -= anciens
    # 1) une variante Klipper reprend l'image de sa machine
    for m in modeles:
        if m in covers or not m.endswith(' Klipper'): continue
        base = m[:-len(' Klipper')]
        if base in covers and base not in anciens:
            shutil.copyfile(os.path.join(VD, base + '_cover.png'), os.path.join(VD, m + '_cover.png'))
            covers.add(m); faits['copie_klipper'] += 1
    # 2) sinon une illustration originale
    for m in sorted(modeles):
        if m in covers: continue
        r = infos.get(m, {})
        f = dessin(m, r, os.path.join(VD, m + '_cover.png'))
        covers.add(m); faits[f] += 1
        registre.append(m)

    # 3) images d'origine illisibles : dessin blanc sur fond transparent (invisible sur fond clair) → foncé ;
    #    logos à la place de l'imprimante → illustration
    from PIL import Image, ImageOps
    LOGOS = {'OpenEYE Peacock V2'}
    racine = os.path.dirname(VD)
    eclaircis = 0
    for f in glob.glob(racine + '/*/*_cover.png'):
        nom = os.path.basename(f)[:-10]
        if nom in LOGOS:
            dessin(nom, infos.get(nom, {}), f); faits['logo_remplace'] = faits.get('logo_remplace', 0) + 1
            continue
        try:
            im = Image.open(f).convert('RGBA')
        except Exception:
            continue
        a = im.split()[3]
        g = ImageOps.grayscale(im.convert('RGB'))
        px = [(v, al) for v, al in zip(g.get_flattened_data() if hasattr(g, 'get_flattened_data') else g.getdata(), a.getdata()) if al > 40]
        if len(px) < 50: continue
        # seulement les dessins clairs posés sur un fond transparent (au moins un tiers de transparent)
        if len(px) > 0.66 * im.size[0] * im.size[1]: continue
        if sum(v for v, _ in px) / len(px) > 215:
            fonce = ImageOps.invert(g).point(lambda v: min(v, 90))
            fond = Image.new('RGBA', im.size, (245, 245, 247, 255))
            fond.alpha_composite(Image.merge('RGBA', (fonce, fonce, fonce, a)))
            fond.convert('RGB').save(f)
            eclaircis += 1
    faits['images_trop_claires'] = eclaircis
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos', 'ILLUSTRATIONS.md'), 'w', encoding='utf-8') as o:
        o.write('# Illustrations APslicer\n\nDessins originaux faits pour APslicer (libres de droit), utilisés tant qu\'aucune photo libre n\'existe pour ces imprimantes. Chaque dessin porte la mention « Illustration ».\n\n')
        o.write(f'{len(registre)} imprimantes, dessinées le 11/12/2026.\n\n')
        for m in registre: o.write(f'- {m}\n')
    print(faits, 'sans image :', sum(1 for m in modeles if m not in covers))
