"""APslicer : tri de ce que le robot du lundi rapporte dans la marque « APslicer ».

Nos imprimantes ont été corrigées à la main (sources officielles, essais) : le robot ne les réécrit plus et n'en efface aucune.
Il ajoute seulement les imprimantes vraiment nouvelles :
- pas de simulateur, traceur ni laser ;
- pas de double d'une imprimante déjà présente, dans n'importe quelle marque (« Original Prusa MK4 » = « Prusa MK4 »).
Ce qui a été écarté, et pourquoi, est écrit dans le résumé.

usage : trier_nouveautes.py <resources/profiles> <référence git de la version actuelle>
"""
import json, os, re, subprocess, sys

PROF, REF = sys.argv[1:3]
MARQUE = 'APslicer'
HORS_SUJET = re.compile(r'\b(simulator|plotter|laser|cnc|engraver)\b', re.I)
MOTS_VIDES = {'original', 'klipper', 'marlin', 'stock', 'i3', '3d', 'printer', 'the'}


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, check=True).stdout


def cle(nom):
    """« Ultimaker Ultimaker2 » -> « ultimaker2 » ; « Original Prusa MK4 MMU3 » -> « mk4mmu3prusa »"""
    n = re.sub(r'\([^)]*\)', ' ', nom.lower())
    mots = [m for m in re.split(r'[\s\-_+/.]+', n) if m and m not in MOTS_VIDES]
    mots = [m for i, m in enumerate(mots) if not any(j != i and a.startswith(m) and a != m for j, a in enumerate(mots))]
    return ''.join(sorted(set(mots)))


racine = git('rev-parse', '--show-toplevel').decode().strip()
rel = os.path.relpath(os.path.abspath(PROF), racine)
neuf = json.load(open(f'{PROF}/{MARQUE}.json', encoding='utf-8'))
ancien = json.loads(git('show', f'{REF}:{rel}/{MARQUE}.json'))
listes = [k for k, v in ancien.items() if isinstance(v, list)]
avait = {k: {x['name'] for x in ancien[k]} for k in listes}
fichier = {x['name']: x['sub_path'] for k in listes for x in neuf[k]}
contenu = {n: json.load(open(f'{PROF}/{MARQUE}/{p}', encoding='utf-8')) for n, p in fichier.items() if os.path.exists(f'{PROF}/{MARQUE}/{p}')}

# toutes les imprimantes connues, toutes marques
connues = {}
for f in sorted(os.listdir(PROF)):
    if f.endswith('.json') and f != f'{MARQUE}.json':
        for x in json.load(open(f'{PROF}/{f}', encoding='utf-8')).get('machine_model_list', []): connues.setdefault(cle(x['name']), x['name'])
for n in avait['machine_model_list']: connues.setdefault(cle(n), n)

ecartees, gardees = [], []
for x in neuf['machine_model_list']:
    n = x['name']
    if n in avait['machine_model_list']: continue
    if HORS_SUJET.search(n): ecartees.append((n, 'ce n\'est pas une imprimante 3D réelle'))
    elif cle(n) in connues: ecartees.append((n, f'déjà là : {connues[cle(n)]}'))
    else: connues[cle(n)] = n; gardees.append(n)

# fichiers de chaque imprimante gardée : le modèle, ses variantes, les réglages d'impression et ce dont ils héritent
prendre = set(gardees)
machines = {x['name'] for x in neuf['machine_list'] if contenu.get(x['name'], {}).get('printer_model') in prendre}
prendre |= machines
for x in neuf['process_list']:
    if machines & set(contenu.get(x['name'], {}).get('compatible_printers') or []): prendre.add(x['name'])
a_voir = list(prendre)
while a_voir:
    p = contenu.get(a_voir.pop(), {}).get('inherits')
    if p and p in fichier and p not in prendre: prendre.add(p); a_voir.append(p)
en_plus = {k: [x for x in neuf[k] if x['name'] in prendre and x['name'] not in avait[k]] for k in listes}
garder = {f'{PROF}/{MARQUE}/{x["sub_path"]}' for l in en_plus.values() for x in l}
for n in gardees:  # images et plateaux cités par le modèle
    garder.add(f'{PROF}/{MARQUE}/{n}_cover.png')
    garder |= {f'{PROF}/{MARQUE}/{contenu[n][k]}' for k in ('bed_model', 'bed_texture') if contenu[n].get(k)}

suivis = {os.path.join(racine, p) for p in git('ls-tree', '-r', '--name-only', '-z', '--full-tree', REF, f'{rel}/{MARQUE}').decode().split('\0') if p}
garder = {os.path.abspath(p) for p in garder}
for d, _, fs in os.walk(f'{PROF}/{MARQUE}'):
    for f in fs:
        p = os.path.abspath(os.path.join(d, f))
        if p not in suivis and p not in garder: os.remove(p)
subprocess.run(['git', '-C', racine, 'checkout', '-q', REF, '--', f'{rel}/{MARQUE}', f'{rel}/{MARQUE}.json'], check=True)  # nos fichiers, tels quels

if any(en_plus.values()):
    for k in listes: ancien[k] = sorted(ancien[k] + en_plus[k], key=lambda x: x['name']) if k == 'machine_model_list' else ancien[k] + en_plus[k]
    ancien['version'] = neuf['version']
    with open(f'{PROF}/{MARQUE}.json', 'w', encoding='utf-8', newline='\n') as f: json.dump(ancien, f, ensure_ascii=False, indent=4); f.write('\n')

print(f'## Marque APslicer : {len(gardees)} vraie(s) nouveauté(s), {len(ecartees)} écartée(s)')
for n in gardees: print(f'- ajoutée, à contrôler : {n}')
for n, raison in ecartees: print(f'- écartée : {n} ({raison})')
