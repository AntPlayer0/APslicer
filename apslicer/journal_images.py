#!/usr/bin/env python3
"""APslicer : journal des images d'imprimantes (une ligne par imprimante, avec un identifiant IMG-xxxx).
- photos libres de droit (Wikimedia Commons, Openverse : domaine public, CC0, CC BY, CC BY-SA) ;
- images reprises de logiciels libres (OrcaSlicer, PrusaSlicer, Creality Print…) : fournies par les fabricants
  dans ces logiciels sous licence AGPL-3.0, mais la photo elle-même appartient au fabricant (pas « libre de droit ») ;
- illustrations dessinées pour APslicer (libres de droit) = imprimantes dont aucune image n'a été trouvée.
Écrit apslicer/photos/CREDITS.md et le journal complet passé en argument.

usage : journal_images.py <resources/profiles> <fichier du journal>"""
import glob, json, os, re, sys, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos_wikimedia import DOSSIER, cle  # noqa: E402

PROF, SORTIE = sys.argv[1], sys.argv[2]
credits = json.load(open(os.path.join(DOSSIER, 'credits.json'), encoding='utf-8'))
dessins = {l[2:].rstrip('\n') for l in open(os.path.join(DOSSIER, 'ILLUSTRATIONS.md'), encoding='utf-8') if l.startswith('- ')}

libres, logiciels, absentes = [], [], []
# 1) imprimantes ajoutées par APslicer
for f in sorted(glob.glob(os.path.join(PROF, 'APslicer', 'machine', '*.json'))):
    m = json.load(open(f, encoding='utf-8'))
    if m.get('type') != 'machine_model':
        continue
    nom = m['name']
    if nom in dessins:
        absentes.append(nom)
        continue
    c = credits.get(cle(re.sub(r' Klipper$', '', nom)))
    if not c:
        absentes.append(nom)
        continue
    ligne = (nom, c.get('source', 'Wikimedia Commons'), c.get('auteur', '?'), c.get('licence', '?'), c.get('titre', ''), c.get('page', ''))
    (logiciels if 'profils du slicer' in c['licence'] else libres).append(ligne)
# 2) imprimantes d'OrcaSlicer (images fournies par chaque marque dans OrcaSlicer)
for vj in sorted(glob.glob(os.path.join(PROF, '*.json'))):
    marque = os.path.basename(vj)[:-5]
    if marque == 'APslicer':
        continue
    try:
        d = json.load(open(vj, encoding='utf-8'))
    except Exception:
        continue
    for mm in d.get('machine_model_list', []):
        nom = mm['name']
        if os.path.exists(os.path.join(PROF, marque, nom + '_cover.png')):
            logiciels.append((nom, 'OrcaSlicer', marque, 'AGPL-3.0 (profils du slicer)', nom + '_cover.png', 'https://github.com/OrcaSlicer/OrcaSlicer'))
        else:
            absentes.append(nom)

n = 0
def ident():
    global n
    n += 1
    return f'IMG-{n:04d}'

with open(SORTIE, 'w', encoding='utf-8') as o:
    o.write('# Journal des images d\'imprimantes APslicer\n\n')
    o.write(f'Mis à jour le {datetime.date.today():%d/%m/%Y}.\n\n')
    o.write(f'- **{len(libres)}** photos **libres de droit** (domaine public ou Creative Commons)\n')
    o.write(f'- **{len(logiciels)}** images reprises de **logiciels libres** (fournies par les fabricants : pas libres de droit, voir plus bas)\n')
    o.write(f'- **{len(absentes)}** imprimantes **sans image trouvée** : elles ont une illustration dessinée pour APslicer (libre de droit, marquée « Illustration »)\n\n')
    o.write('Chaque image a un identifiant (IMG-xxxx), sa source et sa licence.\n\n')
    o.write('## 1. Photos libres de droit\n\nOn peut les utiliser sans risque, en citant l\'auteur (obligatoire pour CC BY et CC BY-SA).\n\n')
    o.write('| Id | Imprimante | Auteur | Licence | Source |\n|---|---|---|---|---|\n')
    for nom, src, aut, lic, titre, page in sorted(libres, key=lambda x: x[0].lower()):
        o.write(f'| {ident()} | {nom} | {aut.replace("|", "/")} | {lic} | [{src} : {titre}]({page}) |\n')
    o.write('\n## 2. Images reprises de logiciels libres (pas libres de droit)\n\n'
            'Ces images viennent des profils d\'imprimantes de slicers libres (licence AGPL-3.0). Elles ont été fournies par les '
            'fabricants pour être affichées dans ces logiciels, comme dans APslicer. La photo elle-même reste la propriété du fabricant : '
            'si un fabricant le demande, on la remplace par une illustration.\n\n')
    o.write('| Id | Imprimante | Pris dans | Fournie par | Fichier d\'origine |\n|---|---|---|---|---|\n')
    for nom, src, aut, lic, titre, page in sorted(logiciels, key=lambda x: x[0].lower()):
        o.write(f'| {ident()} | {nom} | [{src}]({page}) | {aut} | {titre} |\n')
    o.write('\n## 3. Imprimantes sans image trouvée\n\nAucune photo libre ni image de logiciel libre ne correspond exactement à ces modèles. '
            'Elles gardent une illustration dessinée pour APslicer (libre de droit).\n\n')
    for nom in sorted(absentes, key=str.lower):
        o.write(f'- {nom}\n')

with open(os.path.join(DOSSIER, 'CREDITS.md'), 'w', encoding='utf-8') as out:
    out.write('# Crédits des images d\'imprimantes\n\n'
              'Photos sous licence libre (Wikimedia Commons, Openverse) et images reprises des profils de slicers libres. Merci à leurs auteurs.\n\n'
              '| Imprimante | Auteur | Licence | Source |\n|---|---|---|---|\n')
    for k, c in sorted(credits.items(), key=lambda x: x[1]['imprimante'].lower()):
        out.write(f"| {c['imprimante']} | {c['auteur'].replace('|', '/')} | {c['licence']} | [{c.get('source', 'Wikimedia Commons')} : {c['titre']}]({c['page']}) |\n")
print(len(libres), len(logiciels), len(absentes))
