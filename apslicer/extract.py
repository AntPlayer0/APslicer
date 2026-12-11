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
                                  quality_def=meta(k, 'quality_definition'),
                                  retract=num('retraction_amount'), retract_speed=num('retraction_speed'),
                                  accel=num('machine_acceleration'), max_x=num('machine_max_feedrate_x'),
                                  max_y=num('machine_max_feedrate_y'), max_z=num('machine_max_feedrate_z'),
                                  max_e=num('machine_max_feedrate_e'), max_acc=num('machine_max_acceleration_x'))))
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


# ---------------- FIRMWARES (Marlin et Klipper : configurations d'exemple officielles) ----------------
def _num(x):
    try: return float(re.sub(r'[^0-9.\-]', '', x))
    except ValueError: return None

def marlin():
    res, seen = [], set()
    base = os.path.join(SRC, 'marlin/config/examples')
    for f in sorted(glob.glob(base + '/**/Configuration.h', recursive=True)):
        parts = os.path.relpath(f, base).split(os.sep)[:-1]
        if len(parts) < 2: continue
        brand, model = parts[0], parts[1]
        if brand.lower() in ('bigtreetech', 'fysetc', 'mks', 'stm32', 'reprapworld', 'ultimachine', 'cnc', 'linear_axes',
                             'foamcutter', 'azteeg', 'gtm32', 'opulo', 'tpara', 'delta', 'hms434', 'einstart-s', 'tinymachines'): continue
        key = (brand, model)
        if key in seen: continue
        txt = open(f, encoding='utf-8', errors='ignore').read()
        act = {}
        for m in re.finditer(r'^\s*#define\s+(\w+)(?:[ \t]+(.+?))?\s*(?://.*)?$', txt, re.M):
            act[m.group(1)] = (m.group(2) or '').strip()
        delta = 'DELTA' in act
        if delta:
            r = _num(act.get('DELTA_PRINTABLE_RADIUS', '') or '')
            w = d = 2 * r if r else None
            h = _num(act.get('DELTA_HEIGHT', '') or act.get('Z_MAX_POS', '') or '')
        else:
            w, d, h = (_num(act.get(k, '') or '') for k in ('X_BED_SIZE', 'Y_BED_SIZE', 'Z_MAX_POS'))
        if not w or not d or not h or w < 50 or h < 30 or h > 3000: continue
        seen.add(key)
        name = model if model.lower().startswith(brand.lower()) else f'{brand} {model}'
        st = 'delta' if delta else 'corexy' if ('COREXY' in act or 'COREYX' in act) else ''
        res.append(dict(source='Marlin', vendor=brand, model=name, family='', width=w, depth=d, height=h,
                        structure=st, flavor='marlin2', nozzles='0.4', tech='FFF', fw=True))
    return res

def klipper():
    res = []
    for f in sorted(glob.glob(os.path.join(SRC, 'klipper/config/printer-*.cfg'))):
        txt = open(f, encoding='utf-8', errors='ignore').read()
        base = os.path.basename(f)[8:-4]
        base = re.sub(r'-(19|20)\d\d$', '', base)
        words = base.split('-')
        brand = {'anycubic': 'Anycubic', 'creality': 'Creality', 'tronxy': 'Tronxy', 'twotrees': 'TwoTrees',
                 'flashforge': 'Flashforge', 'elegoo': 'Elegoo', 'sovol': 'Sovol', 'artillery': 'Artillery',
                 'biqu': 'BIQU', 'prusa': 'Prusa', 'monoprice': 'Monoprice', 'wanhao': 'Wanhao', 'anet': 'Anet',
                 'qidi': 'Qidi', 'voxelab': 'Voxelab', 'kingroon': 'Kingroon', 'longer': 'LONGER',
                 'flsun': 'FLSun', 'geeetech': 'Geeetech', 'sunlu': 'SUNLU', 'eryone': 'Eryone'}.get(words[0], words[0].capitalize())
        name = brand + ' ' + ' '.join(w.upper() if len(w) <= 3 and any(ch.isdigit() for ch in w) else w.capitalize() for w in words[1:])
        def sect(s):
            mm = re.search(r'^\[' + s + r'\](.*?)(?=^\[|\Z)', txt, re.M | re.S)
            return mm.group(1) if mm else ''
        def val(sec, k):
            mm = re.search(r'^' + k + r'\s*[:=]\s*([\-0-9.]+)', sec, re.M)
            return float(mm.group(1)) if mm else None
        pr = sect('printer'); kin = (re.search(r'^kinematics\s*[:=]\s*(\w+)', pr, re.M) or [None, ''])[1]
        if kin == 'delta':
            r = val(pr, 'print_radius') or val(pr, 'delta_radius')
            w = d = 2 * r if r else None
            h = val(sect('stepper_a'), 'position_endstop') or val(sect('stepper_a'), 'position_max')
        else:
            w, d, h = val(sect('stepper_x'), 'position_max'), val(sect('stepper_y'), 'position_max'), val(sect('stepper_z'), 'position_max')
        if not w or not d or not h or w < 50 or h < 30 or h > 3000: continue
        res.append(dict(source='Klipper', vendor=brand, model=name, family='', width=w, depth=d, height=h,
                        structure={'corexy': 'corexy', 'delta': 'delta', 'cartesian': 'i3'}.get(kin, ''),
                        flavor='klipper', nozzles='0.4', tech='FFF', fw=True))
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
    lambda: marlin(),
    lambda: klipper(),
    lambda: manuelle(),
]

if __name__ == '__main__':
    allp = [p for f in SOURCES for p in f() if p['vendor'] not in ('Other', 'Custom', 'Generic')]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(allp, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(p['source'] for p in allp))
