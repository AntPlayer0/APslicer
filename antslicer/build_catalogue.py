#!/usr/bin/env python3
"""Fabrique le catalogue HTML et la liste CSV à partir de catalogue.json et statut.json."""
import json, csv, sys, os
B = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, 'out')
DATE = sys.argv[2] if len(sys.argv) > 2 else ''
os.makedirs(OUT, exist_ok=True)
cat = json.load(open(f'{B}/catalogue.json', encoding='utf-8')); st = json.load(open(f'{B}/statut.json', encoding='utf-8'))
SL = {'OrcaSlicer': 'O', 'Bambu Studio': 'B', 'Creality Print': 'C', 'ElegooSlicer': 'E', 'Anycubic Slicer Next': 'A', 'QIDI Studio': 'Q',
      'Snapmaker Orca': 'N', 'PrusaSlicer': 'P', 'SuperSlicer': 'S', 'Cura': 'U', 'MatterControl': 'M', 'Kiri:Moto': 'K', 'Recherche web': 'W', 'Marlin': 'L', 'Klipper': 'R'}
TM = {'Mini (≤ 15 cm)': 'mini', 'Standard (≤ 26 cm)': 'std', 'Grande (≤ 40 cm)': 'big', 'Très grande (> 40 cm)': 'xl', 'Inconnue': '?'}
rows = []
with open(f'{OUT}/Liste_imprimantes_3D.csv', 'w', encoding='utf-8-sig', newline='') as fcsv:
    w = csv.writer(fcsv, delimiter=';')
    w.writerow(['Marque', 'Modèle', 'Largeur mm', 'Profondeur mm', 'Hauteur mm', 'Type', 'Taille', 'Firmware', 'Profil', 'Raison si pas de profil', 'Vue dans'])
    for c in cat:
        s, why = st.get(c['key'], ['non', '?'])
        code = {'orca': 0, 'ant': 1, 'non': 2}[s]
        f = lambda v: round(v) if v else 0
        rows.append([c['marque'], c['modele'], c['structure_code'] or '?', TM[c['taille']], c['firmware'], f(c['largeur']),
                     f(c['profondeur']), f(c['hauteur']), code, ''.join(SL[x] for x in c['sources']), why if code == 2 else ''])
        w.writerow([c['marque'], c['modele'], f(c['largeur']), f(c['profondeur']), f(c['hauteur']), c['structure'], c['taille'],
                    c['firmware'], ['Déjà dans OrcaSlicer', 'Ajoutée par AntSlicer', 'Pas de profil'][code], why if code == 2 else '',
                    ', '.join(c['sources'])])
html = open(f'{B}/catalogue_template.html', encoding='utf-8').read()
html = html.replace('__DATA__', json.dumps(rows, ensure_ascii=False, separators=(',', ':'))).replace('__DATE__', DATE)
open(f'{OUT}/Catalogue_imprimantes_3D.html', 'w', encoding='utf-8').write(html)
print(len(rows), 'imprimantes dans le catalogue')
