#!/usr/bin/env python3
"""Poids des bobines vides par marque, pour « Peser ma bobine » : resources/data/apslicer_bobines.json.
Source : SpoolmanDB (base libre, licence MIT, github.com/Donkie/SpoolmanDB).
usage : bobines_vides.py <dossier SpoolmanDB> <resources>"""
import glob, json, os, sys

marques = {}
for f in glob.glob(os.path.join(sys.argv[1], 'filaments', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    vus = {}
    for x in d['filaments']:
        for w in x.get('weights', []):
            if w.get('spool_weight'):
                cle = (float(w['weight']), float(w['spool_weight']))
                vus[cle] = vus.get(cle) or (w.get('spool_type') or '')
    if vus:
        marques.setdefault(d['manufacturer'], []).extend([n, v, t] for (n, v), t in vus.items())
# la bobine de 1 kg, la plus courante, en premier
sortie = {m: sorted(l, key=lambda b: (b[0] != 1000, b[0], b[1])) for m, l in sorted(marques.items(), key=lambda x: x[0].lower())}
with open(os.path.join(sys.argv[2], 'data', 'apslicer_bobines.json'), 'w', encoding='utf-8') as f:
    json.dump({'source': 'SpoolmanDB (https://github.com/Donkie/SpoolmanDB), Copyright (c) 2024 Donkie, MIT License',
               'marques': sortie}, f, ensure_ascii=False, indent=1)
    f.write('\n')
# la même base pour l'onglet Appareil (une page locale ne peut pas lire un .json)
with open(os.path.join(sys.argv[2], 'web', 'orca', 'bobines_vides.js'), 'w', encoding='utf-8') as f:
    f.write('/* Poids des bobines vides [poids de filament, poids à vide, matière] en grammes. SpoolmanDB (https://github.com/Donkie/SpoolmanDB), Copyright (c) 2024 Donkie, MIT License */\n')
    f.write('window.APS_BOBINES_VIDES = ' + json.dumps(sortie, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(sortie), 'marques,', sum(map(len, sortie.values())), 'bobines')
