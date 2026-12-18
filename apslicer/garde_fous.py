"""Derniers garde-fous sur les profils d'imprimantes APslicer (après les outils d'OrcaSlicer) :
valeurs que le slicer refuserait à la découpe, et coquilles connues dans les G-codes d'origine.
usage : garde_fous.py <resources/profiles>"""
import glob, json, os, re, sys

LIMITES = {'retraction_distances_when_cut': (10.0, 18.0)}
# tailles de plateau vérifiées (fiche du fabricant) ou, si les sources ne sont pas d'accord, la plus petite (sûre)
TAILLES = {
    'MakerBot Replicator 2': (285, 153),  # manuel MakerBot : 28,5 x 15,3 x 15,5 cm
    'Printrbot Simple': (88, 88),          # Simple en bois (2013) : les slicers donnent 88 ou 150 (150 = Simple Metal, profil à part)
    '3D Cloner DH Plus': (320, 210),       # les slicers donnent 210 ou 320 en profondeur : on garde la plus sûre
}
COQUILLES = [(re.compile(r'Z0\.3\[first_layer_height\]'), 'Z[first_layer_height]')]
n = 0
commun = json.load(open(os.path.join(sys.argv[1], 'APslicer', 'machine', 'fdm_apslicer_common.json'), encoding='utf-8'))


def champ(d, k, prof=0):
    """valeur d'un réglage, en remontant les profils parents (inherits)"""
    if k in d or prof > 8: return d.get(k)
    parent = d.get('inherits')
    if not parent: return commun.get(k)
    f = os.path.join(sys.argv[1], 'APslicer', 'machine', parent + '.json')
    if not os.path.exists(f): return commun.get(k)
    return champ(json.load(open(f, encoding='utf-8')), k, prof + 1)


def purge_pour(zone):
    """ligne de purge sûre, toujours à l'intérieur du plateau (rectangle ou rond des delta)"""
    try:
        pts = [tuple(float(v) for v in p.split('x')) for p in zone]
    except Exception:
        return None
    if len(pts) < 3: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if len(pts) <= 4:  # plateau rectangulaire
        x0, y0 = min(xs) + 10, min(ys) + 5
        x1 = x0 + min(80.0, (max(xs) - min(xs)) - 20)
    else:              # plateau rond (delta) : ligne sur une corde à 80 % du rayon
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        r = min(((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 for x, y in pts)
        y0 = cy - 0.8 * r; x0 = cx - 0.4 * r; x1 = cx + 0.4 * r
    if x1 - x0 < 15: return None
    e = (x1 - x0) * 0.05
    return ('; ligne de purge (ajoutée par APslicer)\n'
            'G92 E0\n'
            f'G1 X{x0:.1f} Y{y0:.1f} Z5 F6000\n'
            f'G1 Z0.3 F600\n'
            f'G1 X{x1:.1f} E{e:.2f} F1200\n'
            'G92 E0\n'
            'G1 Z2 F600\n')

for f in glob.glob(os.path.join(sys.argv[1], 'APslicer', 'machine', '*.json')):
    s = open(f, encoding='utf-8').read(); o = s
    d = json.loads(s); change = False
    base = re.sub(r'( Klipper)?( [0-9.]+ nozzle)?$', '', d.get('printer_model', '') or '')
    if d.get('instantiation') == 'true' and base in TAILLES:
        w, p = TAILLES[base]
        zone = ['0x0', f'{w}x0', f'{w}x{p}', f'0x{p}']
        if d.get('printable_area') != zone:
            d['printable_area'] = zone; change = True
    for k, (lo, hi) in LIMITES.items():
        v = d.get(k)
        if isinstance(v, list):
            nv = [('%g' % min(hi, max(lo, float(x)))) if re.match(r'^[0-9.]+$', str(x)) else x for x in v]
            if nv != v: d[k] = nv; change = True
    for k, v in d.items():
        if k.endswith('_gcode') and isinstance(v, str):
            nv = v
            for rx, rep in COQUILLES: nv = rx.sub(rep, nv)
            if nv != v: d[k] = nv; change = True
    # extrusion absolue (M82) : le slicer refuse « G92 E0 » aux changements de couche
    if str(d.get('use_relative_e_distances', commun.get('use_relative_e_distances', '1'))) == '0':
        for k in ('before_layer_change_gcode', 'layer_change_gcode'):
            v = d.get(k, commun.get(k, ''))
            if isinstance(v, str) and re.search(r'G92\s+E0', v, re.I):
                d[k] = '\n'.join(l for l in v.split('\n') if not re.match(r'\s*G92\s+E0', l, re.I)); change = True
    # pas de mise à zéro au départ (et pas de macro qui la fait) : on l'ajoute en tête
    st = d.get('machine_start_gcode')
    if isinstance(st, str) and st and not re.search(r'^\s*(G28|G32|M98|START_PRINT|PRINT_START)', st, re.I | re.M):
        d['machine_start_gcode'] = 'G28 ; mise à zéro des axes (ajoutée par APslicer)\n' + st; change = True
    # ligne de purge du G-code de départ qui sort du plateau (modèle copié d'une plus grande machine) : ramenée dedans
    st = champ(d, 'machine_start_gcode')
    if isinstance(st, str) and st and d.get('instantiation') == 'true':
        try:
            pts = [tuple(float(v) for v in q.split('x')) for q in champ(d, 'printable_area')]
            lim = {'X': max(q[0] for q in pts), 'Y': max(q[1] for q in pts)}
            bas = {'X': min(q[0] for q in pts), 'Y': min(q[1] for q in pts)}
        except Exception:
            lim = None
        if lim and not re.search(r'^\s*G91', st, re.M):  # pas en coordonnées relatives
            vals = {'X': set(), 'Y': set()}
            for l in st.split('\n'):
                c = l.split(';')[0]
                if re.match(r'\s*G[01]\b', c) and re.search(r'\bE-?[\d.]', c):
                    for ax in 'XY':
                        m = re.search(r'(?<![\w.])' + ax + r'(-?[\d.]+)', c)
                        if m: vals[ax].add(m.group(1))
            remplace = {}
            for ax in 'XY':
                nums = [float(v) for v in vals[ax]]
                if not nums or (min(nums) >= bas[ax] - 5 and max(nums) <= lim[ax] + 5): continue
                if max(nums) - min(nums) <= (lim[ax] - bas[ax]) - 10:   # la ligne tient : on la décale
                    dec = (bas[ax] + 5 - min(nums)) if min(nums) < bas[ax] - 5 else (lim[ax] - 5 - max(nums))
                    for v in vals[ax]: remplace[(ax, v)] = '%g' % (float(v) + dec)
                else:                                                  # trop longue : on la raccourcit
                    for v in vals[ax]:
                        remplace[(ax, v)] = '%g' % min(lim[ax] - 5, max(bas[ax] + 5, float(v)))
            if remplace:
                def ramene(l):
                    c, sep, com = l.partition(';')
                    if re.match(r'\s*G[01]\b', c):
                        c = re.sub(r'(?<![\w.])([XY])(-?[\d.]+)(?![\d.])', lambda m: m.group(1) + remplace.get((m.group(1), m.group(2)), m.group(2)), c)
                    return c + sep + com
                d['machine_start_gcode'] = '\n'.join(ramene(l) for l in st.split('\n')); change = True
    # pas de ligne de purge au départ : petite ligne tracée en bord de plateau, à l'intérieur, après la chauffe
    st = d.get('machine_start_gcode')
    if isinstance(st, str) and st and d.get('instantiation') == 'true' and not re.search(r'G1[^\n]*E\d', st) \
            and not re.search(r'START_PRINT|PRINT_START|purge', st, re.I):
        ligne = purge_pour(champ(d, 'printable_area'))
        if ligne:
            d['machine_start_gcode'] = st.rstrip('\n') + '\n' + ligne; change = True
    if change:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4); n += 1
print('garde-fous :', n, 'profils corrigés')
