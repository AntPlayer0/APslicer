#!/usr/bin/env python3
"""APslicer : reprend les images d'imprimantes publiées dans les profils de slicers libres
(PrusaSlicer et son dépôt de profils des autres marques) pour les imprimantes qui n'ont pas encore d'image.

- L'image doit correspondre à la marque et au modèle (nom identique une fois nettoyé, ou le même
  modèle sans ses options : « Pulse XE-123 » prend l'image de « Pulse XE »). Sinon on ne prend rien.
- Chaque image prise est notée dans apslicer/photos/credits.json (source affichée en petit dans le logiciel).

usage : photos_slicers.py <dossier des profils APslicer> <dossier de profils PrusaSlicer> [<autre dossier>...]
Un dossier de profils PrusaSlicer contient un dossier par marque, avec des .ini et des *_thumbnail.png.
"""
import glob, json, os, re, shutil, sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos_wikimedia import DOSSIER, cle, legende, mots, texte_source  # noqa: E402

SOURCES = {'prusaslicer': ('PrusaSlicer', 'https://github.com/prusa3d/PrusaSlicer'),
           'non-prusa': ('PrusaSlicer', 'https://github.com/prusa3d/PrusaSlicer-settings-non-prusa-fff')}


def version(f):
    return [int(x) for x in re.findall(r'\d+', os.path.basename(f))] or [0]


def index_prusaslicer(racine, source):
    """{clé du nom complet : (chemin de l'image, nom d'origine)} pour chaque modèle qui a une image."""
    idx = {}
    for marque in sorted(os.listdir(racine)):
        d = os.path.join(racine, marque)
        if not os.path.isdir(d):
            continue
        inis = sorted(glob.glob(os.path.join(racine, marque + '.ini')) + glob.glob(os.path.join(d, '*.ini')), key=version)
        if not inis:
            continue
        texte = open(inis[-1], encoding='utf-8', errors='ignore').read()
        for bloc in re.split(r'\n(?=\[)', texte):
            m = re.match(r'\[printer_model:([^\]]+)\]', bloc)
            if not m:
                continue
            nom = re.search(r'^name\s*=\s*(.+)$', bloc, re.M)
            vign = re.search(r'^thumbnail\s*=\s*(.+)$', bloc, re.M)
            fichier = os.path.join(d, vign.group(1).strip()) if vign else os.path.join(d, m.group(1) + '_thumbnail.png')
            bm = re.search(r'^bed_model\s*=\s*(.+)$', bloc, re.M)
            bt = re.search(r'^bed_texture\s*=\s*(.+)$', bloc, re.M)
            plateau = tuple(os.path.join(d, x.group(1).strip()) if x and os.path.exists(os.path.join(d, x.group(1).strip())) else ''
                            for x in (bm, bt))
            if nom:
                img = fichier if os.path.exists(fichier) and fichier.endswith('.png') else ''
                if img or any(plateau):
                    idx.setdefault(cle(nom.group(1).strip()), (img, nom.group(1).strip(), source, plateau))
    return idx


def vignette(src, sortie):
    """Image carrée 240×240 sur fond blanc, comme les autres images d'imprimantes."""
    img = Image.open(src).convert('RGBA')
    img.thumbnail((240, 240), Image.LANCZOS)
    fond = Image.new('RGBA', (240, 240), (255, 255, 255, 255))
    fond.alpha_composite(img, ((240 - img.width) // 2, (240 - img.height) // 2))
    fond.convert('RGB').save(sortie, optimize=True)


def trouve(idx, nom):
    """L'image du modèle, ou celle du même modèle sans ses options (au moins marque + modèle)."""
    m = mots(nom)
    for n in range(len(m), 1, -1):
        k = '_'.join(m[:n])
        if k in idx:
            return idx[k]
    return None


def plateau(vd, m, res):
    """Copie le plateau d'origine (modèle 3D et dessin) dans apslicer/plateaux et dans le profil."""
    ici = os.path.join(os.path.dirname(DOSSIER), 'plateaux')
    os.makedirs(ici, exist_ok=True)
    marque = (m.get('family') or m['name'].split()[0])
    choisi = {}
    for cle_json, src in zip(('bed_model', 'bed_texture'), res[3]):
        if not src:
            continue
        dest = 'bed_' + re.sub(r'[^A-Za-z0-9._-]', '_', marque + '_' + os.path.basename(src))
        shutil.copy(src, os.path.join(ici, dest))
        shutil.copy(src, os.path.join(vd, dest))
        choisi[cle_json] = dest
    return choisi


def main():
    vd = os.path.join(sys.argv[1], 'APslicer')
    idx = {}
    for racine in sys.argv[2:]:
        idx.update({k: v for k, v in index_prusaslicer(racine, 'non-prusa' if 'non-prusa' in racine else 'prusaslicer').items()
                    if k not in idx})
    fcred = os.path.join(DOSSIER, 'credits.json')
    credits = json.load(open(fcred, encoding='utf-8')) if os.path.exists(fcred) else {}
    pris = 0
    fpl = os.path.join(os.path.dirname(DOSSIER), 'plateaux', 'plateaux.json')
    plateaux = json.load(open(fpl, encoding='utf-8')) if os.path.exists(fpl) else {}
    for f in sorted(glob.glob(os.path.join(vd, 'machine', '*.json'))):
        m = json.load(open(f, encoding='utf-8'))
        if m.get('type') != 'machine_model':
            continue
        nom = re.sub(r' Klipper$', '', m['name'])
        k = cle(nom)
        res = trouve(idx, nom)
        if res and not m.get('bed_model') and any(res[3]):
            choisi = plateau(vd, m, res)
            m.update(choisi)
            json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
            plateaux[k] = choisi
        if os.path.exists(os.path.join(vd, m['name'].replace('/', '_') + '_cover.png')) or k in credits:
            continue
        if not res or not res[0]:
            continue
        fichier, origine, source = res[:3]
        os.makedirs(DOSSIER, exist_ok=True)
        vignette(fichier, os.path.join(DOSSIER, k + '.png'))
        legende(os.path.join(DOSSIER, k + '.png'), 'Image : ' + SOURCES[source][0])
        shutil.copy(os.path.join(DOSSIER, k + '.png'), os.path.join(vd, m['name'].replace('/', '_') + '_cover.png'))
        nom_src, lien = SOURCES[source]
        credits[k] = {'imprimante': nom, 'source': nom_src, 'page': lien, 'titre': origine,
                      'auteur': nom_src, 'licence': 'AGPL-3.0 (profils du slicer)'}
        pris += 1
        print(f'+ {nom} <- {origine} ({nom_src})')
    json.dump(credits, open(fcred, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    os.makedirs(os.path.dirname(fpl), exist_ok=True)
    json.dump(plateaux, open(fpl, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print(f'{len(idx)} modèles dans les slicers, {pris} images reprises, {len(plateaux)} plateaux d\'origine')


if __name__ == '__main__':
    main()
