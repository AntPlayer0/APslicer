#!/usr/bin/env python3
"""Extrait la liste des imprimantes depuis OrcaSlicer, PrusaSlicer (non-Prusa) et Cura.
Sortie : printers_raw.json (une entrée par imprimante et par source)."""
import json, glob, os, re, sys, configparser

SRC = os.environ.get('ANT_SRC', '/home/claude/src')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'printers_raw.json')

def area_from_pts(pts):
    xs, ys = [], []
    for p in pts:
        p = p.strip()
        if 'x' not in p: continue
        a, b = p.split('x')[:2]
        try: xs.append(float(a)); ys.append(float(b))
        except ValueError: pass
    if not xs: return None, None, None
    return max(xs) - min(xs), max(ys) - min(ys), (min(xs), min(ys))

# ---------------- ORCA ----------------
def orca(base=None, source='OrcaSlicer', vendor_override=None):
    res = []
    base = base or os.path.join(SRC, 'orca/resources/profiles')
    for vjson in sorted(glob.glob(base + '/*.json')):
        vendor = os.path.basename(vjson)[:-5]
        if vendor in ('OrcaFilamentLibrary', 'blacklist', 'Custom', 'OrcaArena', 'CrealityUserMode'): continue
        vdir = os.path.join(base, vendor, 'machine')
        if not os.path.isdir(vdir): continue
        presets = {}
        for f in glob.glob(vdir + '/**/*.json', recursive=True):
            try: d = json.load(open(f, encoding='utf-8'))
            except Exception: continue
            presets[d.get('name')] = d
        def resolve(name, depth=0):
            d = presets.get(name)
            if not d or depth > 20: return {}
            r = dict(resolve(d.get('inherits', ''), depth + 1)) if d.get('inherits') else {}
            r.update(d); return r
        for d in presets.values():
            if d.get('type') != 'machine_model': continue
            name = d['name']
            # preset instanciable de ce modèle
            insts = [resolve(n) for n, p in presets.items()
                     if p.get('type') == 'machine' and str(p.get('instantiation', 'true')) == 'true']
            insts = [i for i in insts if i.get('printer_model') == name]
            i = next((x for x in insts if '0.4' in str(x.get('nozzle_diameter', ''))), insts[0] if insts else {})
            w, dp, _ = area_from_pts(i.get('printable_area', [])) if i else (None, None, None)
            h = i.get('printable_height')
            if isinstance(h, list): h = h[0] if h else None
            try: h = float(h) if h else None
            except ValueError: h = None
            res.append(dict(source=source, vendor=vendor_override or vendor, model=name, family=d.get('family', ''),
                            width=w, depth=dp, height=h,
                            structure=i.get('printer_structure', ''), flavor=i.get('gcode_flavor', ''),
                            nozzles=d.get('nozzle_diameter', ''), tech=d.get('machine_tech', 'FFF')))
    return res

# ---------------- PRUSA (fabricants tiers) ----------------
def parse_ini(path):
    secs, cur = {}, None
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        if line.startswith('#') or line.startswith(';'): continue
        m = re.match(r'^\[(.+)\]\s*$', line)
        if m: cur = m.group(1); secs[cur] = {}; continue
        if cur is None or '=' not in line: continue
        k, v = line.split('=', 1)
        secs[cur][k.strip()] = v.strip()
    return secs

def _vkey(p):
    return [int(x) if x.isdigit() else 0 for x in re.split(r'[.\-]', os.path.basename(p)[:-4])]

def prusa(base=None, source='PrusaSlicer'):
    res = []
    base = base or os.path.join(SRC, 'prusa')
    items = []
    for vdir in sorted(glob.glob(base + '/*/')):
        vendor = os.path.basename(vdir.rstrip('/'))
        inis = sorted(glob.glob(vdir + '*.ini'), key=_vkey)
        if inis: items.append((vendor, inis[-1]))
    for f in sorted(glob.glob(base + '/*.ini')):
        items.append((os.path.basename(f)[:-4], f))
    for vendor, ini in items:
        if vendor in ('Templates', 'Basic'): continue
        secs = parse_ini(ini)
        printers = {k.split(':', 1)[1]: v for k, v in secs.items() if k.startswith('printer:')}
        def resolve(name, depth=0):
            d = printers.get(name)
            if d is None or depth > 20: return {}
            r = {}
            for par in [x.strip() for x in d.get('inherits', '').split(';') if x.strip()]:
                r.update(resolve(par, depth + 1))
            r.update(d); return r
        for k, v in secs.items():
            if not k.startswith('printer_model:'): continue
            mid = k.split(':', 1)[1]
            if v.get('technology', 'FFF') != 'FFF': continue
            cands = [n for n in printers if not n.startswith('*') and printers[n].get('printer_model') == mid]
            if not cands:
                cands = [n for n in printers if not n.startswith('*') and resolve(n).get('printer_model') == mid]
            full = {}
            for n in cands:
                r = resolve(n)
                if r.get('printer_model') != mid: continue
                if not full or '0.4' in r.get('nozzle_diameter', '') and '0.4' not in full.get('nozzle_diameter', ''):
                    full = r; full['_preset_name'] = n
            w, dp, _ = area_from_pts(full.get('bed_shape', '').split(',')) if full else (None, None, None)
            h = full.get('max_print_height')
            res.append(dict(source=source, vendor=vendor, model=v.get('name', mid), family=v.get('family', ''),
                            width=w, depth=dp, height=float(h) if h else None, structure='',
                            flavor=full.get('gcode_flavor', ''), nozzles=v.get('variants', ''), tech='FFF',
                            ini=full))
    return res

# ---------------- CURA ----------------
def cura():
    res = []
    base = os.path.join(SRC, 'cura/resources/definitions')
    defs = {}
    for f in glob.glob(base + '/*.def.json'):
        try: defs[os.path.basename(f)[:-9]] = json.load(open(f, encoding='utf-8'))
        except Exception: pass
    def chain(k):
        out, d, n = [], defs.get(k), 0
        while d and n < 30:
            out.append(d); d = defs.get(d.get('inherits')); n += 1
        return out
    def meta(k, key, default=None):
        for d in chain(k):
            if key in d.get('metadata', {}): return d['metadata'][key]
        return default
    def setting(k, key):
        for d in chain(k):
            o = d.get('overrides', {}).get(key)
            if o is not None:
                if 'default_value' in o: return o['default_value']
                if 'value' in o: return o['value']
        return None
    for k, d in defs.items():
        if k in ('fdmprinter', 'fdmextruder'): continue
        if d.get('metadata', {}).get('visible', True) is False: continue
        def num(key, dflt=None):
            v = setting(k, key)
            try: return float(v)
            except (TypeError, ValueError): return dflt
        shape = setting(k, 'machine_shape') or 'rectangular'
        res.append(dict(source='Cura', vendor=meta(k, 'manufacturer', 'Inconnu') or 'Inconnu', model=d.get('name', k),
                        family='', width=num('machine_width', 200.0), depth=num('machine_depth', 200.0),
                        height=num('machine_height', 200.0), structure='delta' if shape == 'elliptic' else '',
                        flavor=str(setting(k, 'machine_gcode_flavor') or 'RepRap (Marlin/Sprinter)'), nozzles='', tech='FFF',
                        cura=dict(id=k, start=setting(k, 'machine_start_gcode'), end=setting(k, 'machine_end_gcode'),
                                  heated_bed=setting(k, 'machine_heated_bed'), center_zero=setting(k, 'machine_center_is_zero'),
                                  shape=shape, extruders=num('machine_extruder_count', 1.0),
                                  quality_def=meta(k, 'quality_definition'))))
    return res


# ---------------- MATTERCONTROL ----------------
def mattercontrol():
    res = []
    for f in sorted(glob.glob(os.path.join(SRC, 'mc/StaticData/Profiles/*/*.printer'))):
        try: d = json.load(open(f, encoding='utf-8-sig'))
        except Exception: continue
        o = d.get('OemLayer', {})
        try:
            w, dp = [float(x) for x in o.get('bed_size', '0,0').split(',')[:2]]
            h = float(o.get('build_height', 0) or 0)
        except ValueError: continue
        make = o.get('make') or os.path.basename(os.path.dirname(f))
        model = o.get('model') or os.path.basename(f)[:-8]
        name = model if model.lower().startswith(make.lower()) else f'{make} {model}'
        circ = o.get('bed_shape', 'rectangular') == 'circular'
        fl = o.get('gcode_flavor', '') or o.get('firmware_type', '')
        if o.get('gcode_output_type', '').upper() == 'X3G': fl = 'makerbot'
        unesc = lambda g: (g or '').replace('\\n', '\n')
        res.append(dict(source='MatterControl', vendor=make, model=name, family='', width=w, depth=dp, height=h or None,
                        structure='delta' if circ else '', flavor=fl, nozzles=o.get('nozzle_diameter', ''), tech='FFF',
                        mc=dict(start=unesc(o.get('start_gcode')), end=unesc(o.get('end_gcode')),
                                nozzle=o.get('nozzle_diameter', '0.4'), retract=o.get('retract_length'),
                                center=o.get('print_center'), relative=o.get('use_relative_e_distances', '0'),
                                extruders=o.get('extruder_count', '1'), heated=o.get('has_heated_bed', '1'))))
    return res

# ---------------- KIRI:MOTO ----------------
def kiri():
    res = []
    for f in sorted(glob.glob(os.path.join(SRC, 'kiri/src/kiri/dev/fdm/*.json'))):
        b = os.path.basename(f)[:-5]
        if b.startswith('Any.') or b.startswith('My.'): continue
        try: d = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        st = d.get('settings', {})
        parts = b.split('.')
        make, model = parts[0], ' '.join(parts[1:])
        res.append(dict(source='Kiri:Moto', vendor=make, model=f'{make} {model}', family='',
                        width=st.get('bed_width'), depth=st.get('bed_depth'), height=st.get('build_height'),
                        structure='', flavor='', nozzles='', tech='FFF', belt=bool(st.get('bed_belt')),
                        kiri=dict(start='\n'.join(d.get('pre', [])), end='\n'.join(d.get('post', [])),
                                  center=st.get('origin_center'), abs_e=st.get('extrude_abs'))))
    return res

# ---------------- LISTE MANUELLE (recherche web) ----------------
def manuelle():
    import csv
    res = []
    for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'liste_manuelle.csv'), encoding='utf-8'), delimiter=';'):
        res.append(dict(source='Recherche web', vendor=r['marque'], model=r['modele'], family='',
                        width=float(r['x']), depth=float(r['y']), height=float(r['z']), structure=r['structure'],
                        flavor=r['firmware'], nozzles='0.4', tech='FFF', genre=r['genre'], origine=r['origine'], note=r['note']))
    return res

SOURCES = [
    lambda: orca(),
    lambda: orca(os.path.join(SRC, 'crealityprint/resources/profiles'), 'Creality Print'),
    lambda: orca(os.path.join(SRC, 'elegoo/resources/profiles'), 'ElegooSlicer'),
    lambda: orca(os.path.join(SRC, 'anycubic/resources/profiles'), 'Anycubic Slicer Next'),
    lambda: orca(os.path.join(SRC, 'qidi/resources/profiles'), 'QIDI Studio', vendor_override='Qidi'),
    lambda: orca(os.path.join(SRC, 'snapmaker/resources/profiles'), 'Snapmaker Orca'),
    lambda: orca(os.path.join(SRC, 'bambu/resources/profiles'), 'Bambu Studio'),
    lambda: prusa(),
    lambda: prusa(os.path.join(SRC, 'prusa_own'), 'PrusaSlicer'),
    lambda: prusa(os.path.join(SRC, 'superslicer'), 'SuperSlicer'),
    lambda: cura(),
    lambda: mattercontrol(),
    lambda: kiri(),
    lambda: manuelle(),
]

if __name__ == '__main__':
    allp = [p for f in SOURCES for p in f() if p['vendor'] not in ('Other', 'Custom', 'Generic')]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(allp, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(p['source'] for p in allp))
