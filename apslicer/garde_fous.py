"""Derniers garde-fous sur les profils d'imprimantes APslicer (après les outils d'OrcaSlicer) :
valeurs que le slicer refuserait à la découpe, et coquilles connues dans les G-codes d'origine.
usage : garde_fous.py <resources/profiles>"""
import glob, json, os, re, sys

LIMITES = {'retraction_distances_when_cut': (10.0, 18.0)}
COQUILLES = [(re.compile(r'Z0\.3\[first_layer_height\]'), 'Z[first_layer_height]')]
n = 0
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
    if change:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4); n += 1
print('garde-fous :', n, 'profils corrigés')
