#!/usr/bin/env python3
"""Crée les profils OrcaSlicer (imprimante + 3 qualités) pour les imprimantes absentes d'OrcaSlicer.
Une archive .zip par marque, importable via Fichier > Importer > Importer des configurations."""
import json, os, re, sys, glob, math, zipfile, hashlib
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge

SRC = os.environ.get('ANT_SRC', '/home/claude/src')
B = os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(B, 'pack')
VERSION = '2.4.0.0'
SUFFIX = ' (APslicer)'   # évite tout conflit avec les profils système d'Orca

CUSTOM = os.path.join(SRC, 'orca/resources/profiles/Custom')

def load_custom(kind, name):
    presets = {}
    for f in glob.glob(f'{CUSTOM}/{kind}/*.json'):
        d = json.load(open(f, encoding='utf-8')); presets[d['name']] = d
    def res(n, depth=0):
        d = presets[n]
        r = dict(res(d['inherits'], depth + 1)) if d.get('inherits') else {}
        r.update(d); return r
    return res(name)

DROP = {'type', 'from', 'setting_id', 'instantiation', 'inherits', 'name', 'printer_model',
        'printer_settings_id', 'print_settings_id', 'compatible_printers', 'compatible_printers_condition',
        'default_print_profile', 'renamed_from', 'filament_id', 'description'}

BASE_PRINTER = {fl: {k: v for k, v in load_custom('machine', n).items() if k not in DROP}
                for fl, n in [('marlin', 'MyMarlin 0.4 nozzle'), ('klipper', 'MyKlipper 0.4 nozzle'), ('reprapfirmware', 'MyRRF 0.4 nozzle')]}
QUALITIES = [('0.12mm Fine', '0.12mm Fine @MyMarlin'), ('0.20mm Standard', '0.20mm Standard @MyMarlin'),
             ('0.28mm Extra Draft', '0.28mm Extra Draft @MyMarlin')]
BASE_PROCESS = {q: {k: v for k, v in load_custom('process', n).items() if k not in DROP} for q, n in QUALITIES}

# --- noms connus d'OrcaSlicer, pour vérifier le G-code ---
KNOWN = set(open(f'{B}/orca_keys.txt').read().split()) | set(open(f'{B}/orca_ph.txt').read().split())
# (pas les clés des profils d'Orca : certains contiennent des variables d'autres slicers qu'Orca ignore)
KNOWN |= {'if', 'elsif', 'else', 'endif', 'and', 'or', 'not', 'min', 'max', 'int', 'round', 'digits', 'zdigits',
          'is_nil', 'true', 'false', 'interpolate_table', 'one_of', 'local', 'global', 'size', 'empty', 'regex',
          'current_extruder', 'initial_extruder', 'initial_tool', 'layer_num', 'layer_z', 'max_layer_z',
          'first_layer_print_min', 'first_layer_print_max', 'first_layer_print_size', 'print_bed_min', 'print_bed_max',
          'print_bed_size', 'first_layer_temperature', 'first_layer_bed_temperature', 'bed_temperature_initial_layer_single',
          'is_extruder_used', 'total_toolchanges', 'filament_type', 'has_wipe_tower', 'num_extruders', 'timestamp',
          'year', 'month', 'day', 'hour', 'minute', 'second', 'input_filename_base', 'physical_printer_preset',
          'printer_preset', 'print_preset', 'filament_preset', 'max_print_height', 'z_offset', 'nozzle_diameter',
          'extruded_volume', 'total_layer_count', 'chamber_temperature', 'bed_temperature', 'temperature'}

def gcode_ok(g):
    if not g: return False
    if re.search(r'\{\s*(\w+)\s*,\s*\w+\s*\}', g): return False  # syntaxe Cura {var, extruder}
    for tok in re.findall(r'\[([^\[\]\n]+)\]', g) + re.findall(r'\{([^{}\n]+)\}', g):
        for ident in re.findall(r'[A-Za-z_][A-Za-z0-9_]*', re.sub(r'"[^"]*"', '', tok)):
            if ident not in KNOWN: return False
    return True

CURA_MAP = {
    'material_bed_temperature_layer_0': '[bed_temperature_initial_layer_single]',
    'material_bed_temperature': '[bed_temperature_initial_layer_single]',
    'print_bed_temperature': '[bed_temperature_initial_layer_single]',
    'material_print_temperature_layer_0': '[nozzle_temperature_initial_layer]',
    'material_print_temperature': '[nozzle_temperature_initial_layer]',
    'print_temperature': '[nozzle_temperature_initial_layer]',
    'material_initial_print_temperature': '[nozzle_temperature_initial_layer]',
    'initial_extruder_nr': '[initial_extruder]',
}

def cura_to_orca(g, w, d, h):
    if not g: return None
    nums = {'machine_width': w, 'machine_depth': d, 'machine_height': h}
    def rep(m):
        k = m.group(1)
        if k in CURA_MAP: return CURA_MAP[k]
        if k in nums: return ('%g' % nums[k])
        return m.group(0)
    g = re.sub(r'\{\s*([a-z_0-9]+)\s*\}', rep, g)
    return g if '{' not in g and gcode_ok(g) else None

def generic_start(delta, area=None):
    s = ['; Démarrage générique (APslicer)', 'G90', 'M83',
         'M140 S[bed_temperature_initial_layer_single]', 'M104 S[nozzle_temperature_initial_layer]', 'G28',
         'M190 S[bed_temperature_initial_layer_single]', 'M109 S[nozzle_temperature_initial_layer]', 'G92 E0']
    if delta:
        s += ['G1 Z5 F3000']
    else:
        x0, y0, y1 = 5.0, 20.0, 100.0
        try:
            xs = [float(a.split('x')[0]) for a in area]; ys = [float(a.split('x')[1]) for a in area]
            x0, y0 = min(xs) + 3, min(ys) + 10; y1 = min(max(ys) - 10, y0 + 100)
        except (TypeError, ValueError, IndexError):
            pass
        if y1 - y0 >= 30:
            s += ['G1 Z2.0 F3000', f'G1 X{x0:g} Y{y0:g} Z0.3 F5000', f'G1 X{x0:g} Y{y1:g} E10 F1500 ; ligne de purge',
                  f'G1 X{x0 + 0.4:g} Y{y1:g} F5000', f'G1 X{x0 + 0.4:g} Y{y0:g} E10 F1500', 'G92 E0', 'G1 Z2.0 F3000']
        else:
            s += ['G1 Z2.0 F3000']
    return '\n'.join(s)

def generic_end(delta):
    s = ['; Fin générique (APslicer)', 'G91', 'G1 E-2 F2700', 'G1 Z10 F3000', 'G90',
         'M104 S0', 'M140 S0', 'M106 S0', 'G28 X Y' if not delta else 'G28', 'M84']
    return '\n'.join(s)

def circle(r, cx=0.0, cy=0.0, n=64):
    return ['%gx%g' % (round(cx + r * math.cos(2 * math.pi * i / n), 2), round(cy + r * math.sin(2 * math.pi * i / n), 2)) for i in range(n)]

def safe_name(s):
    return re.sub(r'[^\w .+\-]', '', s, flags=re.UNICODE).strip()

def num(v, dflt=None):
    try: return float(str(v).split(',')[0])
    except (TypeError, ValueError): return dflt

FLAVOR_ORCA = {'marlin': 'marlin', 'marlin2': 'marlin2', 'klipper': 'klipper', 'reprapfirmware': 'reprapfirmware',
               # le slicer n'accepte que marlin, marlin2, klipper, reprapfirmware et repetier :
               # RepRap/Sprinter, Smoothie et Teacup comprennent le G-code Marlin classique
               'reprap': 'marlin', 'repetier': 'repetier', 'smoothie': 'marlin', 'teacup': 'marlin',
               'makerware': 'makerware', 'sailfish': 'sailfish'}

def from_prusa(p):
    ini = p['ini']
    if not ini: return None
    pts = [x.strip() for x in ini.get('bed_shape', '').split(',') if 'x' in x]
    if len(pts) < 3: return None
    fl = FLAVOR_ORCA.get(ini.get('gcode_flavor', 'marlin2'), 'marlin2')
    start, end = ini.get('start_gcode', '').replace('\\n', '\n'), ini.get('end_gcode', '').replace('\\n', '\n')
    ok = gcode_ok(start) and gcode_ok(end)
    return dict(area=pts, height=num(ini.get('max_print_height'), 200), nozzle=num(ini.get('nozzle_diameter'), 0.4),
                flavor=fl, start=start if ok else None, end=end if ok else None,
                relative=ini.get('use_relative_e_distances', '1') if ok else '1',
                retract=num(ini.get('retract_length')), retract_speed=num(ini.get('retract_speed')),
                zhop=num(ini.get('retract_lift')), delta=len(pts) > 8)

def from_cura(p):
    c = p['cura']; w, d, h = p['width'] or 200, p['depth'] or 200, p['height'] or 200
    delta = c['shape'] == 'elliptic'
    if delta: area = circle(min(w, d) / 2)
    elif c.get('center_zero') in (True, 'True', 'true'):
        area = ['%gx%g' % (-w/2, -d/2), '%gx%g' % (w/2, -d/2), '%gx%g' % (w/2, d/2), '%gx%g' % (-w/2, d/2)]
    else: area = ['0x0', '%gx0' % w, '%gx%g' % (w, d), '0x%g' % d]
    fl = (p.get('flavor') or '').lower()
    flavor = 'reprapfirmware' if 'reprapfirmware' in fl else 'repetier' if 'repetier' in fl else 'marlin'
    start = cura_to_orca(c.get('start'), w, d, h); end = cura_to_orca(c.get('end'), w, d, h)
    if not (start and end): start = end = None
    return dict(area=area, height=h, nozzle=0.4, flavor=flavor, start=start, end=end,
                relative='0' if start else '1', retract=None, retract_speed=None, zhop=None, delta=delta)

def printer_json(name, info, notes):
    base_key = 'klipper' if info['flavor'] == 'klipper' else 'reprapfirmware' if info['flavor'] == 'reprapfirmware' else 'marlin'
    d = json.loads(json.dumps(BASE_PRINTER[base_key]))
    nvar = len(d.get('retraction_length', ['x']))
    def arr(v): return [str(v)] * nvar
    d.update({'type': 'machine', 'name': name, 'from': 'User', 'inherits': '', 'version': VERSION,
              'setting_id': hashlib.md5(name.encode()).hexdigest()[:16], 'instantiation': 'true',
              'printer_settings_id': name, 'printer_model': '', 'printer_variant': '%g' % info['nozzle'],
              'printable_area': info['area'], 'printable_height': '%g' % info['height'],
              'nozzle_diameter': ['%g' % info['nozzle']], 'gcode_flavor': info['flavor'],
              'machine_start_gcode': info['start'] or generic_start(info['delta']),
              'machine_end_gcode': info['end'] or generic_end(info['delta']),
              'use_relative_e_distances': info['relative'],
              'default_print_profile': '0.20mm Standard @' + name, 'printer_notes': notes,
              'printer_structure': info.get('structure') or 'undefine',
              'max_layer_height': ['%g' % round(info['nozzle'] * 0.75, 2)],
              'min_layer_height': ['0.08']})
    if info.get('retract') is not None: d['retraction_length'] = arr('%g' % info['retract'])
    if info.get('retract_speed') is not None: d['retraction_speed'] = arr('%g' % info['retract_speed'])
    if info.get('zhop') is not None: d['z_hop'] = arr('%g' % info['zhop'])
    # Cura sans réglage de rétraction : valeur prudente selon le type (bowden probable sur les vieilles i3)
    if info.get('retract') is None: d['retraction_length'] = arr('5' if info['delta'] else '2')
    return d

def process_json(q, printer_name):
    d = json.loads(json.dumps(BASE_PROCESS[q]))
    name = f'{q} @{printer_name}'
    d.update({'type': 'process', 'name': name, 'from': 'User', 'inherits': '', 'version': VERSION,
              'setting_id': hashlib.md5(name.encode()).hexdigest()[:16], 'instantiation': 'true',
              'print_settings_id': name, 'compatible_printers': [printer_name], 'compatible_printers_condition': ''})
    return name, d

def main():
    raw = json.load(open(f'{B}/printers_raw.json', encoding='utf-8'))
    cat = {c['key']: c for c in json.load(open(f'{B}/catalogue.json', encoding='utf-8'))}
    groups = defaultdict(list)
    for p in raw:
        p['brand'] = merge.brand_of(p['vendor'])
        groups[merge.model_key(p['brand'], p['model'])].append(p)
    os.makedirs(OUT, exist_ok=True)
    per_brand = defaultdict(list); report = []
    for key, c in cat.items():
        if c['dans_orca']: continue
        ps = groups[key]
        pr = next((p for p in ps if p['source'] == 'PrusaSlicer'), None)
        cu = next((p for p in ps if p['source'] == 'Cura'), None)
        info, src = None, ''
        if pr: info, src = from_prusa(pr), 'PrusaSlicer'
        if not info and cu: info, src = from_cura(cu), 'Cura'
        if not info: report.append((c['marque'], c['modele'], 'ignorée (pas assez d\'infos)')); continue
        info['structure'] = c['structure_code'] or ('delta' if info['delta'] else '')
        name = safe_name(c['modele']) + SUFFIX
        notes = f"Profil APslicer généré depuis {src}. G-code {'d origine' if info['start'] else 'générique'}. " \
                f"Vérifie la 1re couche et la rétraction avant une longue impression."
        files = [(f'{name}.json', printer_json(name, info, notes))]
        for q, _ in QUALITIES:
            pname, pj = process_json(q, name); files.append((f'{pname}.json', pj))
        per_brand[c['marque']].append(files)
        report.append((c['marque'], c['modele'], f"OK ({src}, G-code {'origine' if info['start'] else 'générique'})"))
    total = 0
    for brand, items in per_brand.items():
        zpath = os.path.join(OUT, 'par_marque', safe_name(brand) + '.zip')
        os.makedirs(os.path.dirname(zpath), exist_ok=True)
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
            for files in items:                       # imprimantes d'abord
                z.writestr(files[0][0], json.dumps(files[0][1], ensure_ascii=False, indent=4))
            for files in items:
                for fn, d in files[1:]: z.writestr(fn, json.dumps(d, ensure_ascii=False, indent=4))
        total += len(items)
    json.dump(report, open(f'{B}/pack_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(total, 'imprimantes dans le pack,', len(per_brand), 'marques;',
          sum(1 for r in report if 'générique' in r[2]), 'avec G-code générique;',
          sum(1 for r in report if 'ignorée' in r[2]), 'ignorées')

if __name__ == '__main__':
    main()
