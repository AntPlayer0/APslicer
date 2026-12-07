#!/usr/bin/env python3
"""AntSlicer : ajoute à la bibliothèque de filaments d'OrcaSlicer (OrcaFilamentLibrary)
toutes les marques et tous les filaments trouvés dans PrusaSlicer, SuperSlicer, Cura,
Creality Print, ElegooSlicer, Anycubic Slicer Next, QIDI Studio et les dossiers des fabricants d'OrcaSlicer.
Chaque filament est compatible avec toutes les imprimantes.

usage : build_filaments.py <dossier profiles OrcaSlicer à compléter>"""
import json, os, re, sys, glob, unicodedata
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import parse_ini, _vkey

SRC = os.environ.get('ANT_SRC', '/home/claude/src')
TREE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'tt', 'profiles')
LIB = os.path.join(TREE, 'OrcaFilamentLibrary')

TYPES = set('ABS ABS-CF ABS-GF ASA ASA-CF ASA-GF ASA-AERO BVOH CoPE EVA FLEX HIPS PA PA-CF PA-GF PA6 PA6-CF PA6-GF PA11 PA11-CF '
            'PA11-GF PA12 PA12-CF PA12-GF PAHT PAHT-CF PAHT-GF PC PC-ABS PC-CF PC-PBT PCL PCTG PE PE-CF PE-GF PEI-1010 '
            'PEI-1010-CF PEI-1010-GF PEI-9085 PEI-9085-CF PEI-9085-GF PEEK PEEK-CF PEEK-GF PEKK PEKK-CF PES PET PET-CF PET-GF '
            'PETG PETG-CF PETG-GF PHA PI PLA PLA-AERO PLA-CF POM PP PP-CF PP-GF PPA-CF PPA-GF PPS PPS-CF PPSU PSU PVA PVB '
            'PVDF SBS TPI TPS TPU'.split())
TYPE_ALIAS = {'NYLON': 'PA', 'CPE': 'PETG', 'EDGE': 'PETG', 'NGEN': 'PETG', 'PEBA': 'TPU', 'PLA+': 'PLA', 'PLA PLUS': 'PLA',
              'PEI': 'PEI-1010', 'TPE': 'TPU', 'PET-G': 'PETG', 'PCABS': 'PC-ABS', 'PA-12': 'PA12', 'PA-6': 'PA6',
              'ASA+': 'ASA', 'ABS+': 'ABS', 'PETG+': 'PETG', 'SILK': 'PLA', 'WOOD': 'PLA', 'PVOH': 'PVA', 'TPU95A': 'TPU'}
BASE = {'PLA': 'pla', 'PLA-CF': 'pla', 'PLA-AERO': 'pla', 'PETG': 'pet', 'PETG-CF': 'pet', 'PETG-GF': 'pet', 'PET': 'pet',
        'PET-CF': 'pet', 'PET-GF': 'pet', 'ABS': 'abs', 'ABS-CF': 'abs', 'ABS-GF': 'abs', 'ASA': 'asa', 'ASA-CF': 'asa',
        'ASA-GF': 'asa', 'ASA-AERO': 'asa', 'TPU': 'tpu', 'FLEX': 'tpu', 'PC': 'pc', 'PC-CF': 'pc', 'PC-ABS': 'pc',
        'PC-PBT': 'pc', 'PCTG': 'pctg', 'HIPS': 'hips', 'PVA': 'pva', 'BVOH': 'bvoh', 'PP': 'pp', 'PP-CF': 'pp',
        'PP-GF': 'pp', 'PPS': 'pps', 'PPS-CF': 'pps', 'PE': 'pe', 'PE-CF': 'pe', 'PE-GF': 'pe', 'EVA': 'eva',
        'SBS': 'sbs', 'CoPE': 'cope', 'PHA': 'pha', 'PAHT': 'paht', 'PAHT-CF': 'paht', 'PAHT-GF': 'paht'}
for t in TYPES:
    if t.startswith('PA') and t not in BASE: BASE[t] = 'pa'
    if t.startswith('PPA') and t not in BASE: BASE[t] = 'ppa'

VENDORS = {'esun': 'eSUN', 'sunlu': 'SUNLU', 'prusapolymers': 'Prusament', 'prusament': 'Prusament', 'polymaker': 'Polymaker',
           'overture': 'Overture', 'elegoo': 'Elegoo', 'creality': 'Creality', 'anycubic': 'Anycubic', 'qidi': 'QIDI',
           'qiditech': 'QIDI', 'bambulab': 'Bambu Lab', 'bambu': 'Bambu Lab', 'colorfabb': 'colorFabb', 'fiberlogy': 'Fiberlogy',
           'spectrum': 'Spectrum', 'extrudr': 'Extrudr', 'fillamentum': 'Fillamentum', 'rosa3dfilaments': 'ROSA3D',
           'rosa3d': 'ROSA3D', 'devildesign': 'Devil Design', 'hatchbox': 'Hatchbox', 'formfutura': 'FormFutura',
           'ultimaker': 'UltiMaker', 'ultimakerbv': 'UltiMaker', 'basf': 'BASF Forward AM', 'forwardam': 'BASF Forward AM',
           'addnorth': 'addnorth', '3dfuel': '3D-Fuel', 'numakers': 'Numakers', 'eolasprints': 'Eolas Prints',
           'jayo': 'JAYO', 'geeetech': 'Geeetech', 'eryone': 'Eryone', 'kingroon': 'Kingroon', 'wanhao': 'Wanhao',
           'generic': 'Generic', 'verbatim': 'Verbatim', '3djake': '3DJAKE', 'amazonbasics': 'AmazonBasics',
           'fiberthree': 'Fiberthree', 'taulman': 'Taulman', 'ninjatek': 'NinjaTek', 'printwithsmile': 'Print With Smile'}

def clean(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())

VENDORS.update({'goofoo': 'Goofoo', '3dxtech': '3DXTECH', 'prusa': 'Prusament', 'ultrafuse': 'BASF Forward AM'})
_SEEN = {}
def vendor_name(v):
    c = clean(v)
    if c in VENDORS: return VENDORS[c]
    return _SEEN.setdefault(c, v.strip())

def norm_type(t):
    t = (t or '').strip().upper().replace(' ', '')
    t = {k.replace(' ', ''): v for k, v in TYPE_ALIAS.items()}.get(t, t)
    for good in TYPES:
        if good.upper() == t: return good
    return None

def product_name(vendor, name):
    n = re.sub(r'\s*@.*$', '', name).strip()
    for pre in sorted({vendor, vendor.replace(' ', ''), vendor.split()[0]}, key=len, reverse=True):
        if n.lower().startswith(pre.lower() + ' '): n = n[len(pre) + 1:]
    n = re.sub(r'\s+', ' ', n).strip(' -')
    return n

def first(v):
    if isinstance(v, list): v = v[0] if v else None
    if isinstance(v, str) and ',' in v and not v.startswith('#'): v = v.split(',')[0]
    if isinstance(v, str) and ';' in v and not v.startswith('#'): v = v.split(';')[0]
    return v

def num(v):
    try: return float(first(v))
    except (TypeError, ValueError): return None

products = {}
def add(vendor, name, data, source):
    vendor = vendor_name(vendor or '')
    if not vendor or clean(vendor) in ('', 'generic', 'unknown', 'other', 'custom', 'otherbrand', 'orcaarena', 'mybrand'): return
    t = norm_type(data.get('type'))
    if not t: return
    diam = num(data.get('diameter')) or 1.75
    if diam > 2: return                     # 2,85 mm : pas pour les imprimantes courantes
    pn = product_name(vendor, name)
    if not pn or len(pn) > 70: return
    key = (clean(vendor), clean(pn))
    if key in products: return              # la première source (la plus précise) gagne
    data['type'] = t; data['source'] = source
    products[key] = dict(vendor=vendor, product=pn, **data)

# ---------- 1) PrusaSlicer + SuperSlicer (.ini) ----------
def from_ini(path, source):
    secs = parse_ini(path)
    fil = {k[9:]: v for k, v in secs.items() if k.startswith('filament:')}
    def res(n, d=0):
        x = fil.get(n)
        if x is None or d > 30: return {}
        r = {}
        for p in [y.strip() for y in x.get('inherits', '').split(';') if y.strip()]: r.update(res(p, d + 1))
        r.update(x); return r
    names = sorted((n for n in fil if not n.startswith('*')), key=lambda n: ('@' in n, len(n)))
    for n in names:
        r = res(n)
        add(r.get('filament_vendor', ''), n, dict(
            type=r.get('filament_type'), temp=num(r.get('temperature')), temp0=num(r.get('first_layer_temperature')),
            bed=num(r.get('bed_temperature')), bed0=num(r.get('first_layer_bed_temperature')),
            density=num(r.get('filament_density')), cost=num(r.get('filament_cost')), diameter=num(r.get('filament_diameter')),
            flow=num(r.get('extrusion_multiplier')), mvs=num(r.get('filament_max_volumetric_speed')),
            fan_min=num(r.get('min_fan_speed')), fan_max=num(r.get('max_fan_speed')),
            nofan=num(r.get('disable_fan_first_layers')), colour=first(r.get('filament_colour')),
            soluble=first(r.get('filament_soluble'))), source)

inis = []
for base in (f'{SRC}/prusa_own', f'{SRC}/prusa'):
    for vdir in glob.glob(base + '/*/'):
        files = sorted(glob.glob(vdir + '*.ini'), key=_vkey)
        if files: inis.append(files[-1])
inis += glob.glob(f'{SRC}/superslicer/*.ini')
for p in sorted(inis, key=lambda p: 'PrusaResearch' not in p):
    from_ini(p, 'PrusaSlicer' if '/prusa' in p else 'SuperSlicer')

# ---------- 2) Slicers au format OrcaSlicer (fabricants) ----------
def from_orca_tree(base, source):
    for vdir in glob.glob(base + '/*/'):
        if os.path.basename(vdir.rstrip('/')) in ('OrcaFilamentLibrary', 'Custom', 'AntSlicer'): continue
        pres = {}
        for f in glob.glob(vdir + 'filament/**/*.json', recursive=True):
            try: d = json.load(open(f, encoding='utf-8')); pres[d['name']] = d
            except Exception: pass
        def res(n, depth=0):
            d = pres.get(n)
            if not d or depth > 30: return {}
            r = dict(res(d.get('inherits', ''), depth + 1)) if d.get('inherits') else {}
            r.update(d); return r
        for n, d in sorted(pres.items(), key=lambda x: len(x[0])):
            if str(d.get('instantiation', 'true')) != 'true': continue
            r = res(n)
            vend = first(r.get('filament_vendor')) or ''
            add(vend, n, dict(type=first(r.get('filament_type')), temp=num(r.get('nozzle_temperature')),
                              temp0=num(r.get('nozzle_temperature_initial_layer')), bed=num(r.get('hot_plate_temp')),
                              bed0=num(r.get('hot_plate_temp_initial_layer')), density=num(r.get('filament_density')),
                              cost=num(r.get('filament_cost')), diameter=num(r.get('filament_diameter')),
                              flow=num(r.get('filament_flow_ratio')), mvs=num(r.get('filament_max_volumetric_speed')),
                              fan_min=num(r.get('fan_min_speed')), fan_max=num(r.get('fan_max_speed')),
                              nofan=num(r.get('close_fan_the_first_x_layers')), colour=first(r.get('default_filament_colour')),
                              soluble=first(r.get('filament_soluble')),
                              tlow=num(r.get('nozzle_temperature_range_low')), thigh=num(r.get('nozzle_temperature_range_high'))), source)

for base, source in ((f'{SRC}/orca/resources/profiles', 'OrcaSlicer (fabricants)'), (f'{SRC}/crealityprint/resources/profiles', 'Creality Print'),
                     (f'{SRC}/elegoo/resources/profiles', 'ElegooSlicer'), (f'{SRC}/anycubic/resources/profiles', 'Anycubic Slicer Next'),
                     (f'{SRC}/qidi/resources/profiles', 'QIDI Studio')):
    from_orca_tree(base, source)

# ---------- 3) Cura (fdm_materials) ----------
NS = {'m': 'http://www.ultimaker.com/material'}
for f in sorted(glob.glob(f'{SRC}/fdm_materials/*.xml.fdm_material')):
    try: root = ET.parse(f).getroot()
    except ET.ParseError: continue
    g = lambda p: (root.findtext(p, namespaces=NS) or '').strip()
    brand, mat = g('m:metadata/m:name/m:brand'), g('m:metadata/m:name/m:material')
    color = g('m:metadata/m:name/m:color')
    sett = {s.get('key'): s.text for s in root.findall('m:settings/m:setting', NS)}
    name = f'{mat} {color}' if color and color.lower() not in ('generic', 'natural', 'neutral') else mat
    add(brand, name, dict(type=mat.split()[0] if mat else '', temp=num(sett.get('print temperature')),
                          temp0=num(sett.get('print temperature')), bed=num(sett.get('heated bed temperature')),
                          bed0=num(sett.get('heated bed temperature')), density=num(g('m:properties/m:density')),
                          cost=None, diameter=num(g('m:properties/m:diameter')), flow=None, mvs=None, fan_min=None,
                          fan_max=None, nofan=None, colour=g('m:metadata/m:color_code') or None, soluble=None), 'Cura')

# ---------- écriture ----------
existing = set()
for f in glob.glob(f'{LIB}/filament/**/*.json', recursive=True):
    try:
        d = json.load(open(f, encoding='utf-8'))
        existing.add(clean(re.sub(r'\s*@.*$', '', d['name'])))
    except Exception: pass

def arr(v, fmt='%g'): return [fmt % v]
written = 0; brands = set()
for (vk, pk), p in sorted(products.items()):
    full = f"{p['vendor']} {p['product']}"
    if clean(full) in existing: continue
    existing.add(clean(full))
    if not p.get('temp'): continue
    folder = re.sub(r'[\\/:*?"<>|]', '_', p['vendor'])
    os.makedirs(f'{LIB}/filament/{folder}', exist_ok=True)
    t = p['type']; temp = p['temp']; temp0 = p.get('temp0') or temp
    bed = p.get('bed'); bed0 = p.get('bed0') or bed
    base = {'type': 'filament', 'name': f'{full} @base', 'inherits': f"fdm_filament_{BASE.get(t, 'common')}" if BASE.get(t) else 'fdm_filament_common',
            'from': 'system', 'instantiation': 'false',
            'filament_vendor': [p['vendor']], 'filament_type': [t],
            'nozzle_temperature': arr(temp), 'nozzle_temperature_initial_layer': arr(temp0),
            'nozzle_temperature_range_low': arr(p.get('tlow') or max(170, min(temp, temp0) - 15)),
            'nozzle_temperature_range_high': arr(p.get('thigh') or max(temp, temp0) + 15)}
    if not os.path.exists(f"{LIB}/filament/base/{base['inherits']}.json"): base['inherits'] = 'fdm_filament_common'
    if bed is not None:
        for k in ('hot_plate_temp', 'textured_plate_temp', 'eng_plate_temp'):
            base[k] = arr(bed); base[k + '_initial_layer'] = arr(bed0)
    for k, src in (('filament_density', 'density'), ('filament_cost', 'cost'), ('filament_flow_ratio', 'flow'),
                   ('filament_max_volumetric_speed', 'mvs'), ('fan_min_speed', 'fan_min'), ('fan_max_speed', 'fan_max'),
                   ('close_fan_the_first_x_layers', 'nofan')):
        v = p.get(src)
        if v is not None and v > 0 or (src == 'nofan' and v is not None):
            if src == 'mvs' and v < 2: continue
            base[k] = arr(v)
    if p.get('soluble') in ('1', 1, True): base['filament_soluble'] = ['1']
    if isinstance(p.get('colour'), str) and re.fullmatch(r'#[0-9A-Fa-f]{6}', p['colour']):
        base['default_filament_colour'] = [p['colour'].upper()]
    base['description'] = f"AntSlicer - réglages repris de {p['source']}."
    sysp = {'type': 'filament', 'name': f'{full} @System', 'inherits': f'{full} @base', 'from': 'system',
            'instantiation': 'true', 'compatible_printers': []}
    fn = re.sub(r'[\\/:*?"<>|]', '_', full)
    json.dump(base, open(f'{LIB}/filament/{folder}/{fn} @base.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    json.dump(sysp, open(f'{LIB}/filament/{folder}/{fn} @System.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    written += 1; brands.add(p['vendor'])
lib = json.load(open(f'{LIB}.json', encoding='utf-8'))
a, b, c, d = (lib['version'].split('.') + ['0', '0', '0', '0'])[:4]
lib['version'] = f'{a}.{b}.{int(c) + 50:02d}.{d}'          # plus haut que la version d'origine : AntSlicer s'installe
json.dump(lib, open(f'{LIB}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
print(len(products), 'filaments trouvés ;', written, 'ajoutés,', len(brands), 'marques ajoutées ou complétées')
