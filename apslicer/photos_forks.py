#!/usr/bin/env python3
"""APslicer : reprend les images d'imprimantes des slicers libres des fabricants (Creality Print, ElegooSlicer,
Snapmaker Orca, QIDI Studio, Orca-Flashforge : tous sous licence AGPL-3.0) pour les imprimantes d'APslicer
qui n'ont encore qu'une illustration.

- L'image doit correspondre à la marque et au modèle (nom identique une fois nettoyé, ou le même modèle sans
  ses options). Sinon on ne prend rien.
- Chaque image prise est notée dans apslicer/photos/credits.json (source affichée en petit sur l'image).
- Ensuite, illustrations.py met ces images à la place des dessins.

usage : photos_forks.py <dossier des profils APslicer> <source>=<dossier resources/profiles d'un slicer> [...]
ex. : photos_forks.py resources/profiles "Creality Print=/tmp/src/CrealityPrint/resources/profiles"
"""
import glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos_slicers import trouve, vignette  # noqa: E402
from photos_wikimedia import DOSSIER, cle, legende, mots  # noqa: E402

LIENS = {'Creality Print': 'https://github.com/CrealityOfficial/CrealityPrint',
         'ElegooSlicer': 'https://github.com/ELEGOO-3D/ElegooSlicer',
         'Snapmaker Orca': 'https://github.com/Snapmaker/OrcaSlicer',
         'QIDI Studio': 'https://github.com/QIDITECH/QIDIStudio',
         'Orca-Flashforge': 'https://github.com/FlashForge/Orca-Flashforge'}


def index_fork(racine, source):
    """{clé du nom du modèle : (image, nom d'origine, source)} ; la marque est ajoutée si le nom ne l'a pas."""
    idx = {}
    for vj in sorted(glob.glob(os.path.join(racine, '*.json'))):
        marque = os.path.basename(vj)[:-5]
        try:
            d = json.load(open(vj, encoding='utf-8'))
        except Exception:
            continue
        for m in d.get('machine_model_list', []):
            nom = m.get('name', '')
            img = os.path.join(racine, marque, nom + '_cover.png')
            if not nom or not os.path.exists(img):
                continue
            complet = nom if mots(marque)[0] in mots(nom) else marque + ' ' + nom
            for k in (cle(nom), cle(complet)):
                if len(k.split('_')) >= 2:
                    idx.setdefault(k, (img, complet, source))
    return idx


def main():
    vd = os.path.join(sys.argv[1], 'APslicer')
    idx = {}
    for arg in sys.argv[2:]:
        source, racine = arg.split('=', 1)
        for k, v in index_fork(racine, source).items():
            idx.setdefault(k, v)
    fcred = os.path.join(DOSSIER, 'credits.json')
    credits = json.load(open(fcred, encoding='utf-8')) if os.path.exists(fcred) else {}
    fill = os.path.join(DOSSIER, 'ILLUSTRATIONS.md')
    dessinees = {l[2:].rstrip('\n') for l in open(fill, encoding='utf-8') if l.startswith('- ')} if os.path.exists(fill) else set()
    pris = 0
    for f in sorted(glob.glob(os.path.join(vd, 'machine', '*.json'))):
        m = json.load(open(f, encoding='utf-8'))
        if m.get('type') != 'machine_model' or m['name'] not in dessinees:
            continue
        nom = re.sub(r' Klipper$', '', m['name'])
        k = cle(nom)
        if k in credits:
            continue
        res = trouve(idx, nom)
        if not res:
            continue
        fichier, origine, source = res
        os.makedirs(DOSSIER, exist_ok=True)
        vignette(fichier, os.path.join(DOSSIER, k + '.png'))
        legende(os.path.join(DOSSIER, k + '.png'), 'Image : ' + source)
        credits[k] = {'imprimante': nom, 'source': source, 'page': LIENS.get(source, ''), 'titre': origine,
                      'auteur': source, 'licence': 'AGPL-3.0 (profils du slicer)'}
        pris += 1
        print(f'+ {nom} <- {origine} ({source})')
    json.dump(credits, open(fcred, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print(f'{len(idx)} modèles dans les slicers, {pris} images reprises')


if __name__ == '__main__':
    main()
