#!/usr/bin/env python3
"""Fabrique, depuis le fabricant AntSlicer validé, les ZIP à importer à la main dans OrcaSlicer
(Fichier > Importer > Importer des configurations) : un ZIP par marque."""
import json, os, re, sys, glob, zipfile, shutil
from collections import defaultdict

TREE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'tt', 'profiles')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'v2', 'zips')
V = os.path.join(TREE, 'AntSlicer')
USERVER = '2.4.0.0'

pres = {}
for f in glob.glob(f'{V}/*/*.json'):
    d = json.load(open(f, encoding='utf-8')); pres[d['name']] = d

def flat(name):
    d = pres[name]
    r = dict(flat(d['inherits'])) if d.get('inherits') else {}
    r.update(d); return r

def safe(s): return re.sub(r'[^\w .+\-]', '', s, flags=re.UNICODE).strip()

models = {n: d for n, d in pres.items() if d.get('type') == 'machine_model'}
procs = [d for d in pres.values() if d.get('type') == 'process' and d.get('instantiation') == 'true']
by_brand = defaultdict(list)
for n, d in pres.items():
    if d.get('type') != 'machine' or d.get('instantiation') != 'true': continue
    by_brand[models[d['printer_model']]['family']].append(n)

if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
total = 0
for brand, names in sorted(by_brand.items()):
    with zipfile.ZipFile(os.path.join(OUT, safe(brand) + '.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        later = []
        for n in sorted(names):
            m = flat(n)
            uname = n + ' (AntSlicer)'
            m.update({'name': uname, 'from': 'User', 'inherits': '', 'version': USERVER, 'printer_settings_id': uname,
                      'printer_model': '', 'instantiation': 'true'})
            for k in ('model_id', 'setting_id'): m.pop(k, None)
            for p in procs:
                if n in p.get('compatible_printers', []):
                    q = flat(p['name']); qn = f"{p['name'].split(' @')[0]} @{uname}"
                    q.pop('setting_id', None)
                    q.update({'name': qn, 'from': 'User', 'inherits': '', 'version': USERVER, 'print_settings_id': qn,
                              'compatible_printers': [uname], 'compatible_printers_condition': '', 'instantiation': 'true'})
                    if p['name'] == m.get('default_print_profile'): m['default_print_profile'] = qn
                    later.append((qn, q))
            z.writestr(f'{safe(uname)}.json', json.dumps(m, ensure_ascii=False, indent=4))
            total += 1
        for qn, q in later:
            z.writestr(f'{safe(qn)}.json', json.dumps(q, ensure_ascii=False, indent=4))
print(total, 'imprimantes dans', len(by_brand), 'ZIP')
