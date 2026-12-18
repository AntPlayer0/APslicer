"""Un plateau à l'apparence de la machine pour chaque imprimante APslicer qui n'a pas de vrai plateau :
plaque aux bonnes dimensions et à la bonne forme (rectangle avec languette à l'avant comme une plaque
magnétique, ou disque pour les delta), et le nom de la marque écrit en clair à l'avant du plateau.
Aucun logo : seulement le nom écrit avec une police libre (DejaVu).
usage : plateaux_generiques.py <resources/profiles>"""
import json, os, re, sys

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from trimesh.creation import extrude_polygon

PROF = sys.argv[1]
VD = os.path.join(PROF, 'APslicer')
POLICE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
EPAIS = 3.0

index = json.load(open(os.path.join(PROF, 'APslicer.json'), encoding='utf-8'))
zones = {}
for e in index['machine_list']:
    try:
        d = json.load(open(os.path.join(VD, e['sub_path']), encoding='utf-8'))
        if d.get('printable_area') and d.get('printer_model'):
            zones.setdefault(d['printer_model'], np.array([[float(v) for v in q.split('x')] for q in d['printable_area']]))
    except Exception:
        continue


def plaque(pts):
    """forme de la plaque, centrée sur le plateau (Orca place l'origine du modèle au centre du plateau)"""
    c = (pts.max(0) + pts.min(0)) / 2
    w, h = pts.max(0) - pts.min(0)
    if len(pts) > 4:   # plateau rond (delta)
        return Point(0, 0).buffer(w / 2 + 6, 64), 'rond'
    marge = 6.0
    r = min(8.0, min(w, h) * 0.05)
    corps = box(-w / 2 - marge + r, -h / 2 - marge + r, w / 2 + marge - r, h / 2 + marge - r).buffer(r, 16)
    lw, ld = min(90.0, w * 0.4), 14.0   # languette avant, comme une plaque magnétique
    y0 = -h / 2 - marge
    lang = Polygon([(-lw / 2, y0 + 1), (lw / 2, y0 + 1), (lw / 2 - ld, y0 - ld), (-lw / 2 + ld, y0 - ld)])
    return unary_union([corps, lang]), 'rect'


def texture(nom_fichier, marque, w, h, rond):
    """texture transparente (la grille d'APslicer reste visible) avec le nom de la marque à l'avant"""
    W = 1024
    H = max(64, int(W * h / w))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    taille = max(18, int(W * 0.045))
    f = ImageFont.truetype(POLICE, taille)
    txt = marque.upper()
    tw = d.textlength(txt, font=f)
    while tw > W * 0.6 and taille > 12:
        taille -= 2; f = ImageFont.truetype(POLICE, taille); tw = d.textlength(txt, font=f)
    y = H - taille * (3.2 if rond else 1.9)
    d.text(((W - tw) / 2, y), txt, font=f, fill=(255, 255, 255, 110))
    im.save(os.path.join(VD, nom_fichier))


faits, stl = 0, {}
for e in index['machine_model_list']:
    f = os.path.join(VD, e['sub_path'])
    m = json.load(open(f, encoding='utf-8'))
    if m.get('bed_model'): continue
    pts = zones.get(e['name'])
    if pts is None: continue
    w, h = pts.max(0) - pts.min(0)
    forme, genre = plaque(pts)
    cle = f'apslicer_plaque_{genre}_{int(round(w))}x{int(round(h))}.stl'
    if cle not in stl:
        mesh = extrude_polygon(forme, EPAIS)
        mesh.apply_translation([0, 0, -EPAIS])   # dessus à z = 0
        mesh.export(os.path.join(VD, cle))
        stl[cle] = True
    marque = m.get('family') or e['name'].split()[0]
    tex = 'apslicer_tex_' + re.sub(r'[^A-Za-z0-9]+', '_', marque).strip('_') + f'_{int(round(w))}x{int(round(h))}.png'
    if not os.path.exists(os.path.join(VD, tex)):
        texture(tex, marque, w, h, genre == 'rond')
    m['bed_model'] = cle
    if m.get('bed_texture', 'apslicer_bed_texture.png') == 'apslicer_bed_texture.png':
        m['bed_texture'] = tex
    json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    faits += 1
print('plateaux à la forme de la machine :', faits, 'imprimantes,', len(stl), 'formes')
