"""Derniers garde-fous sur les profils d'imprimantes APslicer (après les outils d'OrcaSlicer) :
valeurs que le slicer refuserait à la découpe, et coquilles connues dans les G-codes d'origine.
usage : garde_fous.py <resources/profiles>"""
import glob, json, os, re, sys

LIMITES = {'retraction_distances_when_cut': (10.0, 18.0)}
COQUILLES = [(re.compile(r'Z0\.3\[first_layer_height\]'), 'Z[first_layer_height]')]
n = 0
commun = json.load(open(os.path.join(sys.argv[1], 'APslicer', 'machine', 'fdm_apslicer_common.json'), encoding='utf-8'))
for f in glob.glob(os.path.join(sys.argv[1], 'APslicer', 'machine', '*.json')):
    s = open(f, encoding='utf-8').read(); o = s
    d = json.loads(s); change = False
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
    if change:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4); n += 1
print('garde-fous :', n, 'profils corrigés')
