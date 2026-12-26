"""Compare nos imprimantes (buse 0,4) aux profils officiels de PrusaSlicer : plateau, hauteur, rétraction, limites, vitesses.
Préparer : cloner prusa3d/PrusaSlicer-settings-prusa-fff et -non-prusa-fff dans /tmp/src ; lancer depuis la racine du dépôt."""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prusa_officiel import charger, norm
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/src'
officiel = charger(SRC)
nous = {}
for V in sorted(glob.glob('resources/profiles/*/')):
    vend = os.path.basename(V[:-1]); L = {}
    for k in ('machine', 'process'):
        for f in glob.glob(f'{V}{k}/**/*.json', recursive=True):
            try: j = json.load(open(f, encoding='utf-8')); L[(k, j.get('name'))] = j
            except Exception: pass
    def r(k, n, d=0):
        j = L.get((k, n))
        if not j or d > 14: return {}
        x = r(k, j['inherits'], d + 1) if j.get('inherits') else {}; return {**x, **j}
    for (k, n), j in L.items():
        if k == 'machine' and j.get('instantiation') == 'true':
            m = r(k, n); z = m.get('nozzle_diameter'); z = z[0] if isinstance(z, list) else z
            if str(z) == '0.4' and m.get('printer_model'): nous.setdefault(norm(m['printer_model']), []).append((vend, n, m, r('process', m.get('default_print_profile'))))

un = lambda x: x[0] if isinstance(x, list) and x else x
def num(x, base=None):
    x = str(un(x) or '').split(',')[0].strip()
    if x.endswith('%'): return round(float(x[:-1]) / 100 * base, 2) if base and re.match(r'^[\d.]+%$', x) else None
    try: return float(x)
    except ValueError: return None
def plateau(t):
    p = [tuple(map(float, q.split('x'))) for q in (t if isinstance(t, list) else str(t).split(',')) if re.match(r'^-?[\d.]+x-?[\d.]+$', q.strip())]
    return tuple(round(max(c) - min(c)) for c in zip(*p)) if p else None
cles_m = [('max_print_height', 'printable_height'), ('retract_length', 'retraction_length'), ('retract_speed', 'retraction_speed'),
          ('machine_max_acceleration_x', 'machine_max_acceleration_x'), ('machine_max_acceleration_extruding', 'machine_max_acceleration_extruding'), ('machine_max_feedrate_x', 'machine_max_speed_x'), ('machine_max_feedrate_z', 'machine_max_speed_z')]
cles_p = [('perimeter_speed', 'inner_wall_speed'), ('external_perimeter_speed', 'outer_wall_speed'), ('infill_speed', 'sparse_infill_speed'), ('first_layer_speed', 'initial_layer_speed'), ('elefant_foot_compensation', 'elefant_foot_compensation'), ('perimeter_acceleration', 'inner_wall_acceleration')]
C, communs, absents = collections.Counter(), 0, []
for (mq, n), (fic, nom, m, p) in sorted(officiel.items()):
    ici = nous.get(n) or nous.get(mq + n) or nous.get(n[len(mq):] if n.startswith(mq) else '?')
    if not ici: absents.append(f'{mq}/{nom}'); continue
    communs += 1
    for vend, nn, a, b in ici:
        e = []
        pa, pb = plateau(a.get('printable_area')), plateau(m.get('bed_shape', ''))
        if pa and pb and any(abs(x - y) > 1 for x, y in zip(pa, pb)): e.append(f'plateau {pa}→{pb}'); C['plateau'] += 1
        for (ko, kn), x, y in [(c, a, m) for c in cles_m] + [(c, b, p) for c in cles_p]:
            base = num(y.get('perimeter_speed'))
            u, w = num(x.get(kn), num(x.get('inner_wall_speed'))), num(y.get(ko), base)
            if u is not None and w and abs(u - w) > 0.02 * max(abs(w), .01) and (u > w * 1.3 or u < w * 0.6): e.append(f'{kn} {u:g}→{w:g}'); C[kn] += 1
        if e: print(f'{vend} | {nn} | ' + ' ; '.join(e))
print('officiels', len(officiel), 'communs', communs, C.most_common()); print('absents ici :', absents)
