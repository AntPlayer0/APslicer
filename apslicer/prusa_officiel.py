"""Lecture des profils officiels de PrusaSlicer (fichiers .ini avec héritage)."""
import glob, os, re
norm = lambda s: re.sub(r'[^a-z0-9+]', '', re.sub(r'original|3d|\(.*?\)|nozzle|0\.4 ?mm|0\.4|&', '', s.lower()))

def lire_ini(p):
    d, cur = {}, None
    for l in open(p, encoding='utf-8', errors='replace'):
        l = l.rstrip('\n')
        if m := re.match(r'\[(.+)\]\s*$', l): cur = d.setdefault(m[1], {})
        elif cur is not None and (m := re.match(r'([a-z0-9_]+)\s*=\s?(.*)$', l)): cur[m[1]] = m[2]
    return d

def plat(D, k, s=()):
    if k not in D or k in s: return {}
    t = k.split(':')[0]; r = {}
    for h in filter(None, map(str.strip, D[k].get('inherits', '').split(';'))): r.update(plat(D, f'{t}:{h}', s + (k,)))
    r.update({a: b for a, b in D[k].items() if a != 'inherits'}); return r

def compatible(cond, m):
    """Condition de compatibilité de PrusaSlicer, traduite en Python ; faux si elle utilise autre chose que l'imprimante."""
    if not cond: return False
    morceaux = []
    def valeur(x):
        k = re.match(r'(\w+)(\[0\])?$', x); v = m.get(k[1])
        if v is None: raise KeyError(x)
        v = v.split(',')[0] if k[2] else v
        return repr(float(v)) if re.fullmatch(r'[\d.]+', v) else repr(v)
    try:
        t = re.sub(r'(\w+(?:\[0\])?)\s*([=!])~\s*/((?:[^/\\]|\\.)*)/', lambda g: f" ({'' if g[2] == '=' else 'not '}bool(re.fullmatch({g[3]!r}, {m.get(g[1].split('[')[0], '')!r}, re.S))) ", cond)
        t = re.sub(r"('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")|\b(printer_\w+|nozzle_diameter|single_extruder_multi_material|num_extruders)(\[0\])?", lambda g: g[1] or valeur(g[2] + (g[3] or '')), t)
        t = t.replace('&&', ' and ').replace('||', ' or '); t = re.sub(r'!(?!=)', ' not ', t)
        if re.search(r'\b(import|exec|eval|open|__)', t): return False
        return bool(eval(t, {'re': re, '__builtins__': {'bool': bool}}))
    except Exception: return False


def reglage(D, m):
    """Réglage par défaut de l'imprimante ; sinon, le premier réglage officiel compatible en couche de 0,20 mm."""
    if p := plat(D, 'print:' + m.get('default_print_profile', '')): return p
    for k in D:
        if k.startswith('print:') and not k.startswith('print:*'):
            p = plat(D, k)
            if p.get('layer_height') in ('0.2', '0.20') and compatible(p.get('compatible_printers_condition', ''), m): return p
    return {}


def charger(SRC, buse='0.4'):
    """(marque, modèle) -> (fichier, nom, imprimante, réglage par défaut), profils stables les plus récents"""
    officiel, derniers = {}, {}
    for f in glob.glob(f'{SRC}/PrusaSlicer-settings-*/*/*.ini'):
        v = tuple(int(x) for x in re.findall(r'\d+', os.path.basename(f))[:3]); d = os.path.dirname(f)
        if 'alpha' in f or 'beta' in f: continue
        if v >= derniers.get(d, ((), ''))[0]: derniers[d] = (v, f)
    for v, f in derniers.values():
        D = lire_ini(f); marque = D.get('vendor', {}).get('name', '')
        for k in D:
            if k.startswith('printer:') and not k.startswith('printer:*'):
                m = plat(D, k)
                if m.get('printer_technology', 'FFF') != 'FFF' or m.get('nozzle_diameter', '').split(',')[0] != buse or 'printer_model' not in m: continue
                nom = D.get('printer_model:' + m['printer_model'], {}).get('name', m['printer_model'])
                officiel.setdefault((norm(marque), norm(nom)), (os.path.basename(f), k[8:], m, reglage(D, m)))
    return officiel
