"""Vrais plateaux d'origine pour les imprimantes APslicer : modèles 3D des plateaux fournis par Cura
(Ultimaker/Cura, resources/meshes, licence LGPL), simplifiés et convertis en STL pour APslicer.
usage : plateaux_cura.py <resources/profiles> <Cura definitions> <Cura meshes> <printers_raw.json>"""
import glob, json, os, re, sys

import numpy as np
import trimesh

PROF, DEFS, MESHES, RAW = sys.argv[1:5]
VD = os.path.join(PROF, 'APslicer')
MAX_FACES = 6000

defs = {os.path.basename(f)[:-9]: json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(DEFS, '*.def.json'))}


def meta(i, k, n=0):
    d = defs.get(i)
    if not d or n > 10: return None
    v = d.get('metadata', {}).get(k)
    return v if v is not None else meta(d.get('inherits'), k, n + 1)


def convertir(src, dst, offset):
    """Cura met le plateau dans son repère Y vers le haut, dessus du plateau à y = 0, avec platform_offset.
    Les fichiers sont soit en Z vers le haut (Cura les tourne), soit déjà en Y vers le haut.
    APslicer : Z vers le haut, origine au centre du plateau, dessus à z = 0."""
    sc = trimesh.load(src, force='scene')
    m = sc.to_geometry() if isinstance(sc, trimesh.Scene) else sc
    if not isinstance(m, trimesh.Trimesh) or len(m.faces) == 0: return False
    ox, oy, oz = (list(offset or []) + [0, 0, 0])[:3]
    ext = m.bounds[1] - m.bounds[0]
    if ext[2] > 1.5 * ext[1]:      # déjà en Y vers le haut
        m.apply_translation([ox, oy, oz])
        m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=float))
    else:                          # Z vers le haut
        m.apply_translation([ox, -oz, oy])
    if len(m.faces) > MAX_FACES:
        try:
            m = m.simplify_quadric_decimation(face_count=MAX_FACES)
        except Exception:
            pass
    b = m.bounds
    if np.any(np.abs(b) > 2000) or (b[1] - b[0]).max() < 20: return False
    m.export(dst)
    return True


# taille du plateau de chaque modèle (pour refuser un modèle 3D mal placé ou qui montre toute la machine)
zones = {}
for e in json.load(open(os.path.join(PROF, 'APslicer.json'), encoding='utf-8'))['machine_list']:
    try:
        d = json.load(open(os.path.join(VD, e['sub_path']), encoding='utf-8'))
    except Exception:
        continue
    if d.get('printable_area') and d.get('printer_model'):
        try:
            zones.setdefault(d['printer_model'], np.array([[float(v) for v in q.split('x')] for q in d['printable_area']]))
        except ValueError:
            pass


def bien_place(nom_modele, fichier):
    pts = zones.get(nom_modele)
    if pts is None: return False
    w, h = pts.max(0) - pts.min(0)
    b = trimesh.load(fichier).bounds
    cx, cy = (b[0][:2] + b[1][:2]) / 2
    sx, sy = b[1][:2] - b[0][:2]
    return abs(cx) < 0.3 * w and abs(cy) < 0.3 * h and 0.6 * w < sx < 2.5 * w and 0.6 * h < sy < 2.5 * h and -60 < b[1][2] < 40


raw = json.load(open(RAW, encoding='utf-8'))
cura = {x['model']: x['cura']['id'] for x in raw if x.get('source') == 'Cura' and x.get('cura')}
index = json.load(open(os.path.join(PROF, 'APslicer.json'), encoding='utf-8'))
faits, ignores, fichiers = 0, 0, {}
for e in index['machine_model_list']:
    f = os.path.join(VD, e['sub_path'])
    m = json.load(open(f, encoding='utf-8'))
    if m.get('bed_model'): continue
    cid = cura.get(re.sub(r' Klipper$', '', e['name']))
    p = meta(cid, 'platform') if cid else None
    if not p or not os.path.exists(os.path.join(MESHES, p)): continue
    nom = 'cura_' + re.sub(r'[^A-Za-z0-9_.-]', '_', os.path.splitext(p)[0]) + '.stl'
    if nom not in fichiers:
        try:
            fichiers[nom] = convertir(os.path.join(MESHES, p), os.path.join(VD, nom), meta(cid, 'platform_offset'))
        except Exception as ex:
            print('plateau ignoré', p, ex); fichiers[nom] = False
    if not fichiers[nom] or not bien_place(e['name'], os.path.join(VD, nom)):
        ignores += 1; continue
    m['bed_model'] = nom
    json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    faits += 1
utiles = {json.load(open(os.path.join(VD, e['sub_path']), encoding='utf-8')).get('bed_model') for e in index['machine_model_list']}
for n in list(fichiers):
    if n not in utiles and os.path.exists(os.path.join(VD, n)): os.remove(os.path.join(VD, n)); fichiers[n] = False
print('plateaux Cura :', faits, 'imprimantes,', sum(1 for v in fichiers.values() if v), 'fichiers,', ignores, 'ignorés')
