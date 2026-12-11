"""Vérifie chaque profil d'imprimante APslicer et liste ce qui doit être corrigé.
usage : verifier_imprimantes.py <resources/profiles> <printers_raw.json> <rapport.json>"""
import json, os, re, sys, collections
prof, rawf, out = sys.argv[1:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge
SLICERS = {'OrcaSlicer','Bambu Studio','Creality Print','ElegooSlicer','Anycubic Slicer Next','QIDI Studio','PrusaSlicer','SuperSlicer','Cura','MatterControl','Kiri:Moto'}
raw = json.load(open(rawf, encoding='utf-8'))
grp = collections.defaultdict(list)
for p in raw:
    grp[merge.model_key(merge.brand_of(p['vendor']), p['model'])].append(p)
mdir = os.path.join(prof, 'APslicer', 'machine')
files = {}
for f in os.listdir(mdir):
    if f.endswith('.json'):
        files[f[:-5]] = json.load(open(os.path.join(mdir, f), encoding='utf-8'))
def resolve(d):
    out = {}
    chain = [d]
    while chain[-1].get('inherits') in files:
        chain.append(files[chain[-1]['inherits']])
    for c in reversed(chain): out.update(c)
    return out
pb = collections.defaultdict(list)
for name, d in files.items():
    if d.get('instantiation') != 'true': continue
    r = resolve(d)
    m = r.get('printer_model', name)
    model = files.get(m, {})
    src = (r.get('printer_notes') or '')
    s = r.get('machine_start_gcode', '')
    def add(code, txt): pb[code].append(f"{name} : {txt}")
    if not re.search(r'^\s*G28', s, re.M) and 'START_PRINT' not in s.upper() and 'PRINT_START' not in s.upper():
        add('pas_de_mise_a_zero', 'le G-code de départ ne fait pas G28')
    if not re.search(r'G1[^\n]*E\d', s) and 'START_PRINT' not in s.upper() and 'PRINT_START' not in s.upper() and 'purge' not in s.lower():
        add('pas_de_ligne_de_purge', 'pas de ligne de purge au départ')
    area = r.get('printable_area', [])
    if isinstance(area, str): area = area.split(',')
    try:
        xs = [float(a.split('x')[0]) for a in area]; ys = [float(a.split('x')[1]) for a in area]
        w, dpt = max(xs) - min(xs), max(ys) - min(ys)
    except Exception:
        add('plateau_illisible', str(area)); continue
    if r.get('printer_structure') == 'delta' and min(xs) >= 0:
        add('delta_mal_centre', 'imprimante delta dont le plateau ne part pas du centre')
    key = None
    for k, ps in grp.items():
        if any(p['model'] == m or p['model'] == m.replace(' Klipper', '') for p in ps): key = k; break
    if key:
        sl = [p for p in grp[key] if p['source'] in SLICERS and p.get('width')]
        if len(sl) >= 2:
            ws = sorted({float(p['width']) for p in sl}); ds = sorted({float(p['depth']) for p in sl})
            if ws[-1] - ws[0] > 10 or ds[-1] - ds[0] > 10:
                add('tailles_differentes', f"les slicers ne sont pas d'accord : largeur {ws}, profondeur {ds} (APslicer {w:g}x{dpt:g})")
        srcs = {p['source'] for p in grp[key]}
        if srcs <= {'Recherche web'}:
            add('source_faible', 'seule source : recherche web')
        elif not (srcs & SLICERS):
            add('pas_de_slicer', 'aucun slicer ne la connaît (seulement le firmware)')
rep = {k: sorted(v) for k, v in sorted(pb.items())}
json.dump(rep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
total = sum(1 for d in files.values() if d.get('instantiation') == 'true')
print('profils vérifiés :', total)
for k, v in rep.items(): print(f'  {k} : {len(v)}')
