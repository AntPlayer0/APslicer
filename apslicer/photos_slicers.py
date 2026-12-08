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
            if nom and os.path.exists(fichier) and fichier.endswith('.png'):
                idx.setdefault(cle(nom.group(1).strip()), (fichier, nom.group(1).strip(), source))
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


def main():
    vd = os.path.join(sys.argv[1], 'APslicer')
    idx = {}
    for racine in sys.argv[2:]:
        idx.update({k: v for k, v in index_prusaslicer(racine, 'non-prusa' if 'non-prusa' in racine else 'prusaslicer').items()
                    if k not in idx})
    fcred = os.path.join(DOSSIER, 'credits.json')
    credits = json.load(open(fcred, encoding='utf-8')) if os.path.exists(fcred) else {}
    pris = 0
    for f in sorted(glob.glob(os.path.join(vd, 'machine', '*.json'))):
        m = json.load(open(f, encoding='utf-8'))
        if m.get('type') != 'machine_model':
            continue
        nom = re.sub(r' Klipper$', '', m['name'])
        k = cle(nom)
        if os.path.exists(os.path.join(vd, m['name'].replace('/', '_') + '_cover.png')) or k in credits:
            continue
        res = trouve(idx, nom)
        if not res:
            continue
        fichier, origine, source = res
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
    print(f'{len(idx)} images dans les slicers, {pris} reprises')


if __name__ == '__main__':
    main()
