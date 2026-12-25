#!/usr/bin/env python3
"""APslicer : crée le fabricant « APslicer » au format des profils système d'OrcaSlicer
(toutes les imprimantes qu'OrcaSlicer n'a pas), plus les ZIP à importer à la main.

Sortie :
  tree/APslicer.json + tree/APslicer/...   -> à copier dans OrcaSlicer\\resources\\profiles
  zips/<Marque>.zip                          -> Fichier > Importer > Importer des configurations
  statut.json                                -> pour le catalogue (profil créé ou raison)
"""
import unicodedata
import json, os, re, glob, math, shutil, zipfile, hashlib, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge
import build_pack as bp

SRC = os.environ.get('ANT_SRC', '/home/claude/src')
B = os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(B, 'v2')
VENDOR = 'APslicer'
import datetime as _dt
_now = _dt.datetime.utcnow()
VERSION = f'01.{_now:%y%m}.{_now:%d}.{_now:%H%M}'   # augmente à chaque fabrication : les utilisateurs reçoivent la mise à jour
FORKS = {'OrcaSlicer': 'orca', 'Creality Print': 'crealityprint', 'ElegooSlicer': 'elegoo', 'Anycubic Slicer Next': 'anycubic',
         'QIDI Studio': 'qidi', 'Snapmaker Orca': 'snapmaker', 'Bambu Studio': 'bambu'}
ORDER = ['Creality Print', 'ElegooSlicer', 'Anycubic Slicer Next', 'QIDI Studio', 'Snapmaker Orca', 'Bambu Studio',
         'PrusaSlicer', 'SuperSlicer', 'Cura', 'MatterControl', 'Kiri:Moto', 'Recherche web', 'Marlin', 'Klipper']
IDENT = {'type', 'name', 'inherits', 'from', 'setting_id', 'instantiation', 'printer_model', 'printer_settings_id',
         'default_print_profile', 'default_filament_profile', 'bed_model', 'bed_texture', 'bed_custom_texture',
         'bed_custom_model', 'thumbnails', 'upward_compatible_machine', 'renamed_from', 'description',
         'print_host', 'printhost_apikey', 'host_type', 'print_host_webui', 'compatible_printers', 'version',
         'printer_extruder_variant', 'extruder_variant_list', 'default_nozzle_volume_type', 'printer_extruder_id',
         'extruder_type', 'nozzle_volume_type', 'printer_agent', 'nozzle_type', 'support_multi_bed_types'}

# ---------- clés acceptées par OrcaSlicer (tirées de son code et de ses profils) ----------
ORCA_KEYS = set(open(f'{B}/orca_keys.txt').read().split())
for f in glob.glob(f'{SRC}/orca/resources/profiles/*/machine/**/*.json', recursive=True):
    try: ORCA_KEYS |= set(json.load(open(f, encoding='utf-8')).keys())
    except Exception: pass

# ---------- réglages imprimante qu'OrcaSlicer accepte, et valeurs permises des listes à choix ----------
# (orca_options.json est produit par orca_options.py à partir du code d'OrcaSlicer)
_opt = json.load(open(f'{B}/orca_options.json', encoding='utf-8')) if os.path.exists(f'{B}/orca_options.json') else {}
PRINTER_OPTS = set(_opt.get('printer', []))
ENUMS = {k: set(v) for k, v in _opt.get('enums', {}).items()}
PER_EXTRUDER = set(_opt.get('per_extruder', []))
for f in glob.glob(f'{SRC}/orca/resources/profiles/*/machine/**/*.json', recursive=True):
    try:
        for k, v in json.load(open(f, encoding='utf-8')).items():   # valeurs déjà utilisées par Orca : acceptées
            if k in ENUMS: ENUMS[k].update(v if isinstance(v, list) else [v])
    except Exception: pass

def nettoie_machine(d):
    """Retire ce qu'OrcaSlicer refuserait : réglage inconnu pour une imprimante, ou valeur hors liste."""
    for k in list(d):
        if k in IDENT or k in ('printer_notes',): continue
        if PRINTER_OPTS and k not in PRINTER_OPTS: d.pop(k); continue
        if k in ENUMS:
            vals = d[k] if isinstance(d[k], list) else [d[k]]
            if any(str(x) not in ENUMS[k] for x in vals): d.pop(k); continue
    # réglages « un par buse » : autant de valeurs que de buses, sinon OrcaSlicer peut planter
    nd = d.get('nozzle_diameter')
    n = len(nd) if isinstance(nd, list) else 1
    for k in list(d):
        v = d[k]
        if k in PER_EXTRUDER and isinstance(v, list) and len(v) != n:
            if len(v) > n: d[k] = v[:n]
            else: d.pop(k)
    if any('x' not in str(o) for o in (d.get('extruder_offset') or [])) and isinstance(d.get('extruder_offset'), list):
        d.pop('extruder_offset')
    return d

# ---------- presets des slicers dérivés d'OrcaSlicer ----------
_fork_cache = {}
def fork_presets(source, vendor_dir):
    key = (source, vendor_dir)
    if key not in _fork_cache:
        pres = {}
        for f in glob.glob(f'{vendor_dir}/machine/**/*.json', recursive=True):
            try: d = json.load(open(f, encoding='utf-8')); pres[d['name']] = d
            except Exception: pass
        _fork_cache[key] = pres
    return _fork_cache[key]

def from_fork(p):
    base = os.path.join(SRC, FORKS[p['source']], 'resources/profiles')
    for vdir in [os.path.join(base, p['vendor'])] + glob.glob(base + '/*/'):
        pres = fork_presets(p['source'], vdir.rstrip('/'))
        def res(n, depth=0):
            d = pres.get(n)
            if not d or depth > 20: return {}
            r = dict(res(d['inherits'], depth + 1)) if d.get('inherits') else {}
            # « include » : morceaux de G-code partagés (Bambu…) posés sur le parent, sous les clés du preset
            for inc in d.get('include') or []:
                r.update({k: v for k, v in res(inc, depth + 1).items() if k not in IDENT and k != 'include'})
            r.update(d); r.pop('include', None); return r
        insts = [res(n) for n, d in pres.items() if d.get('type') == 'machine' and str(d.get('instantiation', 'true')) == 'true'
                 and res(n).get('printer_model') == p['model']]
        if insts: break
    if not insts: return None
    full = next((x for x in insts if '0.4' in str(x.get('nozzle_diameter', ''))), insts[0])
    cfg = {k: v for k, v in full.items() if k in ORCA_KEYS and k not in IDENT}
    area = cfg.get('printable_area') or []
    if len(area) < 3: return None
    for g in ('machine_start_gcode', 'machine_end_gcode', 'change_filament_gcode', 'layer_change_gcode',
              'before_layer_change_gcode', 'machine_pause_gcode', 'time_lapse_gcode', 'template_custom_gcode'):
        if g in cfg and (not isinstance(cfg[g], str) or not bp.gcode_ok(cfg[g])):
            cfg.pop(g)
    noz = cfg.get('nozzle_diameter', ['0.4'])
    noz = float(str(noz[0] if isinstance(noz, list) else noz).split(',')[0])
    fl = cfg.get('gcode_flavor', 'marlin2')
    return dict(cfg=cfg, area=area, height=float(cfg.get('printable_height', 250) if not isinstance(cfg.get('printable_height'), list) else cfg['printable_height'][0]),
                nozzle=noz, flavor=fl if fl in bp.FLAVOR_ORCA else 'marlin2',
                start=cfg.get('machine_start_gcode'), end=cfg.get('machine_end_gcode'),
                relative=cfg.get('use_relative_e_distances', '1'), retract=None, retract_speed=None, zhop=None,
                delta=cfg.get('printer_structure') == 'delta')

KIRI_MAP = {'temp': '[nozzle_temperature_initial_layer]', 'bed_temp': '[bed_temperature_initial_layer_single]',
            'temp_bed': '[bed_temperature_initial_layer_single]'}
def from_kiri(p):
    if p.get('belt'): return None
    k = p['kiri']; w, d, h = p['width'] or 200, p['depth'] or 200, p['height'] or 200
    def conv(g):
        g = re.sub(r'\{(\w+)\}', lambda m: KIRI_MAP.get(m.group(1), m.group(0)), g or '')
        return g if g and '{' not in g and bp.gcode_ok(g) else None
    start, end = conv(k['start']), conv(k['end'])
    if not (start and end): start = end = None
    if k.get('center'):
        area = ['%gx%g' % (-w/2, -d/2), '%gx%g' % (w/2, -d/2), '%gx%g' % (w/2, d/2), '%gx%g' % (-w/2, d/2)]
    else: area = ['0x0', '%gx0' % w, '%gx%g' % (w, d), '0x%g' % d]
    return dict(area=area, height=h, nozzle=0.4, flavor='marlin', start=start, end=end,
                relative=('0' if k.get('abs_e', True) else '1') if start else '1', retract=None, retract_speed=None, zhop=None, delta=False)

def from_mc(p):
    m = p['mc']; w, d, h = p['width'] or 200, p['depth'] or 200, p['height'] or 200
    if 'makerbot' in (p.get('flavor') or '').lower(): return None
    try: cx, cy = [float(x) for x in (m.get('center') or f'{w/2},{d/2}').split(',')[:2]]
    except ValueError: cx, cy = w / 2, d / 2
    delta = p.get('structure') == 'delta'
    if delta: area = bp.circle(min(w, d) / 2, cx - w/2 if abs(cx) > 1 else 0, cy - d/2 if abs(cy) > 1 else 0)
    else:
        x0, y0 = cx - w / 2, cy - d / 2
        area = ['%gx%g' % (x0, y0), '%gx%g' % (x0 + w, y0), '%gx%g' % (x0 + w, y0 + d), '%gx%g' % (x0, y0 + d)]
    start, end = m.get('start'), m.get('end')
    ok = bp.gcode_ok(start) and bp.gcode_ok(end) and start and end
    fl = (p.get('flavor') or 'marlin').lower()
    flavor = bp.FLAVOR_ORCA.get(fl, 'reprapfirmware' if 'rrf' in fl or 'duet' in fl else 'marlin')
    return dict(area=area, height=h, nozzle=bp.num(m.get('nozzle'), 0.4), flavor=flavor,
                start=start if ok else None, end=end if ok else None,
                relative=str(m.get('relative', '0')) if ok else '1', retract=bp.num(m.get('retract')),
                retract_speed=None, zhop=None, delta=delta)

def from_manual(p):
    if p.get('genre') != 'filament': return None
    w, d, h = p['width'], p['depth'], p['height']
    delta = p['structure'] == 'delta'
    area = bp.circle(min(w, d) / 2) if delta else ['0x0', '%gx0' % w, '%gx%g' % (w, d), '0x%g' % d]
    fl = p['flavor'] if p['flavor'] in bp.FLAVOR_ORCA else 'marlin2'
    return dict(area=area, height=h, nozzle=0.4, flavor=fl, start=None, end=None, relative='1',
                retract=None, retract_speed=None, zhop=None, delta=delta)

def from_firmware(p):
    w, d, h = p['width'], p['depth'], p['height']
    delta = p.get('structure') == 'delta'
    area = bp.circle(min(w, d) / 2) if delta else ['0x0', '%gx0' % w, '%gx%g' % (w, d), '0x%g' % d]
    return dict(area=area, height=h, nozzle=0.4, flavor=p['flavor'], start=None, end=None, relative='1',
                retract=None, retract_speed=None, zhop=None, delta=delta)

KLIPPER_START = '''; Démarrage Klipper (APslicer) : marche sans macro. Si tu as une macro PRINT_START, mets-la ici à la place.
G90
M83
M140 S[bed_temperature_initial_layer_single]
M104 S150
G28
; BED_MESH_CALIBRATE ; enlève le « ; » au début pour palper le plateau à chaque impression
M190 S[bed_temperature_initial_layer_single]
M109 S[nozzle_temperature_initial_layer]
G92 E0
G1 Z2.0 F3000
G1 X5 Y20 Z0.3 F5000
G1 X5 Y100 E10 F1500 ; ligne de purge
G1 X5.4 Y100 F5000
G1 X5.4 Y20 E10 F1500
G92 E0
G1 Z2.0 F3000'''
KLIPPER_START_DELTA = '''; Démarrage Klipper delta (APslicer)
G90
M83
M140 S[bed_temperature_initial_layer_single]
G28
M190 S[bed_temperature_initial_layer_single]
M109 S[nozzle_temperature_initial_layer]
G92 E0
G1 Z5 F3000'''
KLIPPER_END = '''; Fin Klipper (APslicer). Si tu as une macro PRINT_END, mets-la ici à la place.
G91
G1 E-2 F2700
G1 Z10 F3000
G90
M104 S0
M140 S0
M106 S0
M84'''

# Pas de variante Klipper pour :
# - les machines fermées ou à carte maison où Klipper ne s'installe pas ;
KLIPPER_IMPOSSIBLE = re.compile(r'bambu|makerbot|raise ?3d|flash ?forge|xyz ?printing|zortrax|dremel|snapmaker|weedo|cubicon|'
    r'sindoh|\bmmu|tiertime|\bup (mini|plus|box|300)|polar ?3d|da ?vinci|markforged|eazao|'   # MMU : réglage Klipper spécial
    r'ultimaker (s\d|s-line|factor|3|2\+ ?connect|method)|'
    r'prusa.*(mk4|mk3\.5|mk3\.9|mini|\bxl\b|core ?one)|'
    r'creality (cr-10 smart|gs-0|mbox|sermoon)', re.I)
# - celles qui tournent déjà sous Klipper d'origine (une variante « Klipper » ne sert à rien).
KLIPPER_DEJA = re.compile(r'klipper|voron|rat ?rig|vz ?bot|annex|'
    r'creality (k1|k2|hi\b|ender-3 v3( |$|.*(plus|ke))|ender-5 max)|'
    r'sovol (sv08|sv07|sv06 (plus )?ace)|elegoo neptune 4|'
    r'qidi (x-(plus|max|smart) ?3|q1|plus ?4|max ?4)|anycubic kobra (3|s1)|'
    r'flsun (v400|sr|t1|s1)|artillery sidewinder x4|artillery genius pro|biqu hurakan|two ?trees sk1|kingroon (klp1|kp3s pro v2)', re.I)

def klipper_ok(info, marque, modele=''):
    """Pas de variante Klipper quand Klipper est impossible ou déjà là, ni pour les machines à plusieurs buses."""
    nom = f'{marque} {modele}' if not str(modele).lower().startswith(str(marque).lower()) else str(modele)
    if KLIPPER_IMPOSSIBLE.search(nom) or KLIPPER_DEJA.search(nom): return False
    cfg = info.get('cfg', {})
    for k in ('nozzle_diameter', 'physical_extruder_map', 'extruder_type', 'nozzle_volume', 'extruder_variant_list'):
        v = cfg.get(k, info.get(k))
        n = len(v) if isinstance(v, list) else len(str(v).split(',')) if v else 0
        if n > 1: return False
    return True

def _purge_bornee(start, area):
    """La purge fixe des modèles Klipper (Y20 → Y100) reste dans les petits plateaux."""
    try:
        ys = [float(a.split('x')[1]) for a in area]
    except (TypeError, ValueError, IndexError):
        return start
    y1 = max(ys) - 10
    if y1 >= 100 or 'Y100' not in start: return start
    if y1 - 20 < 30:
        return re.sub(r'G1 X5 Y20 Z0\.3 F5000\n.*?\nG92 E0\n', '', start, flags=re.S)
    return start.replace('Y100', 'Y%g' % y1)

def klipper_variant(info):
    k = dict(info); k['cfg'] = {kk: vv for kk, vv in info.get('cfg', {}).items()
                                if kk not in ('machine_start_gcode', 'machine_end_gcode', 'gcode_flavor', 'machine_pause_gcode')}
    k.update(flavor='klipper', start=KLIPPER_START_DELTA if info.get('delta') else _purge_bornee(KLIPPER_START, info.get('area') or []), end=KLIPPER_END, relative='1')
    return k

# ---------- Creality CR-X / CR-X Pro faits à la main ----------
CRX_START = """; {nom} - démarrage (APslicer)
G90
M83
M140 S[bed_temperature_initial_layer_single]
M104 S150 ; préchauffe douce : la buse ne bave pas pendant le réglage
G28 ; origine de tous les axes (le firmware refuse « G28 Z » seul)
M190 S[bed_temperature_initial_layer_single]
{palpage}M109 S[nozzle_temperature_initial_layer]
T[initial_extruder]
G92 E0
G1 Z2.0 F3000
G1 X5 Y20 Z0.3 F5000
G1 X5 Y200 E15 F1500 ; ligne de purge
G1 X5.4 Y200 F5000
G1 X5.4 Y20 E15 F1500
G92 E0
G1 Z2.0 F3000"""
CRX_END = """; fin (APslicer)
G91
G1 E-3 F2400
G1 Z10 F3000
G90
G1 X0 Y280 F3000 ; plateau vers l'avant
M104 S0
M140 S0
M106 S0
M84"""

def crx(nom, pro, deux):
    palpage = 'G29 ; palpage BLTouch\n' if pro else ''
    info = dict(area=['0x0', '300x0', '300x300', '0x300'], height=400, nozzle=0.4, flavor='marlin',
                start=CRX_START.format(nom=nom, palpage=palpage), end=CRX_END, relative='1',
                retract=5.0, retract_speed=45.0, zhop=0.2, delta=False, structure='i3', cfg={})
    info['cfg'].update({'machine_max_acceleration_x': ['500'], 'machine_max_acceleration_y': ['500'],
                        'machine_max_speed_x': ['180'], 'machine_max_speed_y': ['180'],
                        'machine_max_jerk_x': ['5'], 'machine_max_jerk_y': ['5']})  # taille, accélération, à-coups : Cura
    if deux:
        info['cfg'].update({'single_extruder_multi_material': '1', 'wipe_tower_type': 'type2',
                            'parking_pos_retraction': '92', 'cooling_tube_length': '0', 'cooling_tube_retraction': '0',
                            'extra_loading_move': '-2', 'high_current_on_filament_swap': '0',
                            'extruder_colour': ['#FF6A1A'], 'change_filament_gcode': ''})
    return info

# ---------- fabrication ----------
def num_list(v): return v if isinstance(v, list) else [v]


# ---------- APslicer 2 : réglages croisés entre les slicers ----------
FAMILLES = {'OrcaSlicer': 'orca', 'Bambu Studio': 'orca', 'Creality Print': 'orca', 'ElegooSlicer': 'orca',
            'Anycubic Slicer Next': 'orca', 'QIDI Studio': 'orca', 'Snapmaker Orca': 'orca',
            'PrusaSlicer': 'prusa', 'SuperSlicer': 'prusa', 'Cura': 'cura', 'MatterControl': 'mc',
            'Kiri:Moto': 'kiri', 'Marlin': 'firmware', 'Klipper': 'firmware', 'Recherche web': 'web'}

def _n(v):
    try: return float(str(v).split(',')[0])
    except (TypeError, ValueError): return None

def croise(info, ps):
    """Complète les réglages manquants avec les autres sources (sans écraser la source principale)."""
    cfg = info.setdefault('cfg', {})
    for p in ps:
        ini, cu = p.get('ini') or {}, p.get('cura') or {}
        if info.get('retract') is None:
            info['retract'] = _n(ini.get('retract_length')) if ini else (cu.get('retract') if cu else None)
        if info.get('retract_speed') is None:
            info['retract_speed'] = _n(ini.get('retract_speed')) if ini else (cu.get('retract_speed') if cu else None)
        if info.get('zhop') is None and ini:
            info['zhop'] = _n(ini.get('retract_lift'))
        # limites de la machine (accélérations et vitesses maximales)
        for orca_k, prusa_k, cura_k in (('machine_max_speed_x', 'machine_max_feedrate_x', 'max_x'),
                                        ('machine_max_speed_y', 'machine_max_feedrate_y', 'max_y'),
                                        ('machine_max_speed_z', 'machine_max_feedrate_z', 'max_z'),
                                        ('machine_max_speed_e', 'machine_max_feedrate_e', 'max_e'),
                                        ('machine_max_acceleration_extruding', 'machine_max_acceleration_extruding', 'max_acc'),
                                        ('machine_max_acceleration_x', 'machine_max_acceleration_x', 'max_acc'),
                                        ('machine_max_acceleration_y', 'machine_max_acceleration_y', 'max_acc')):
            if orca_k in cfg: continue
            v = _n(ini.get(prusa_k)) if ini.get(prusa_k) else (cu.get(cura_k) if cu else None)
            if v and v > 0: cfg[orca_k] = ['%g' % v, '%g' % v]
    # bornes de sécurité : une valeur aberrante d'une source ne passe pas
    if info.get('retract') is not None and not (0 <= info['retract'] <= 15): info['retract'] = None
    if info.get('retract_speed') is not None and not (5 <= info['retract_speed'] <= 150): info['retract_speed'] = None
    if info.get('zhop') is not None and not (0 <= info['zhop'] <= 2): info['zhop'] = None
    fam = {FAMILLES.get(p['source'], p['source']) for p in ps}
    fiables = fam - {'web', 'firmware'}
    if len(fiables) >= 2: conf = f'vérifié par {len(fiables)} sources indépendantes'
    elif fiables: conf = 'une seule source (slicer reconnu)'
    else: conf = 'À VÉRIFIER : aucune source de slicer, seulement le firmware ou une recherche web'
    info['confiance'] = conf
    return info

def purge_adaptee(start, area, delta):
    """Ajoute une ligne de purge dans le plateau quand le G-code de départ n'amorce pas la buse."""
    if not start or delta: return start
    u = start.upper()
    if 'START_PRINT' in u or 'PRINT_START' in u or 'PURGE' in u or re.search(r'G1[^\n;]*\bE[0-9.]*[1-9]', u):
        return start
    try:
        xs = [float(a.split('x')[0]) for a in area]; ys = [float(a.split('x')[1]) for a in area]
    except (ValueError, IndexError):
        return start
    x0, y0, y1 = min(xs) + 3, min(ys) + 10, max(ys) - 10
    if y1 - y0 < 30: return start
    long_ = min(y1 - y0, 100.0)
    return start.rstrip() + ('\n; Ligne de purge APslicer (amorce la buse, dans le plateau)\n'
        f'G92 E0\nG1 Z2.0 F3000\nG1 X{x0:g} Y{y0:g} Z0.3 F5000\nG1 X{x0:g} Y{y0 + long_:g} E10 F1500\n'
        f'G1 X{x0 + 0.4:g} Y{y0 + long_:g} F5000\nG1 X{x0 + 0.4:g} Y{y0:g} E10 F1500\nG92 E0\nG1 Z2.0 F3000')

def main():
    raw = json.load(open(f'{B}/printers_raw.json', encoding='utf-8'))
    cat = json.load(open(f'{B}/catalogue.json', encoding='utf-8'))
    groups = defaultdict(list)
    for p in raw:
        p['brand'] = merge.brand_of(p['vendor'])
        groups[merge.model_key(p['brand'], p['model'])].append(p)

    orca_names = set()
    for f in glob.glob(f'{SRC}/orca/resources/profiles/*/**/*.json', recursive=True):
        try: orca_names.add(json.load(open(f, encoding='utf-8'))['name'])
        except Exception: pass

    printers, statut, used, klip = [], {}, set(), []
    for c in cat:
        if c['dans_orca']:
            statut[c['key']] = ('orca', '')
            if c['firmware'] == 'Marlin':
                op = next((p for p in groups[c['key']] if p['source'] == 'OrcaSlicer'), None)
                info = from_fork(op) if op else None
                if info and klipper_ok(info, c['marque'], c['modele']):
                    info['structure'] = c['structure_code'] or info['cfg'].get('printer_structure', '')
                    klip.append(dict(name=bp.safe_name(c['modele']) + ' Klipper', brand=c['marque'], info=klipper_variant(info),
                                     src='OrcaSlicer + Klipper', cat=c, note='Variante Klipper du profil officiel.'))
            continue
        ps = sorted(groups[c['key']], key=lambda p: ORDER.index(p['source']) if p['source'] in ORDER else 99)
        info, src, why = None, '', ''
        if c['modele'] in ('Creality CR-X Pro', 'Creality CR-X'):
            pro = c['modele'].endswith('Pro')
            for deux in (False, True):
                nom = c['modele'] + (' double extrudeur' if deux else '')
                printers.append(dict(name=nom, brand='Creality', info=crx(c['modele'], pro, deux), src='APslicer (fait main)',
                                     cat=c, note='Taille, accélération et à-coups confirmés par Cura. ' + ('Mode double extrudeur (2 filaments, 1 buse) : expérimental, à tester sur une petite pièce.' if deux else '')))
            statut[c['key']] = ('ant', 'fait main, 1 et 2 couleurs'); continue
        if any('makerbot' in (p.get('flavor') or '').lower() or 'x3g' in (p.get('flavor') or '').lower() for p in ps):
            statut[c['key']] = ('non', 'format x3g (MakerBot) : pas de G-code standard'); continue
        for p in ps:
            if p['source'] in FORKS: info = from_fork(p)
            elif p['source'] in ('PrusaSlicer', 'SuperSlicer'): info = bp.from_prusa(p)
            elif p['source'] == 'Cura': info = bp.from_cura(p)
            elif p['source'] == 'MatterControl': info = from_mc(p)
            elif p['source'] == 'Kiri:Moto': info = from_kiri(p)
            elif p['source'] == 'Recherche web': info = from_manual(p)
            elif p['source'] in ('Marlin', 'Klipper'): info = from_firmware(p)
            if info: src = p['source']; break
        if not info:
            if any(p.get('belt') for p in ps): why = 'imprimante à tapis : pas encore gérée'
            elif any(p.get('genre') == 'granules' for p in ps): why = 'granulés (pellets) : réglages trop spécifiques'
            elif any(p.get('genre') == 'fermee' for p in ps): why = 'système fermé : son propre logiciel obligatoire'
            elif any('makerbot' in (p.get('flavor') or '').lower() for p in ps): why = 'format x3g (MakerBot) : pas de G-code standard'
            else: why = 'pas assez d\'informations'
            statut[c['key']] = ('non', why); continue
        name = bp.safe_name(c['modele'])
        base = name; i = 2
        while f'{name} 0.4 nozzle' in orca_names or name in orca_names or name in used:
            name = f'{base} (APslicer)' if i == 2 else f'{base} (APslicer {i})'; i += 1
        used.add(name)
        info.setdefault('cfg', {})
        croise(info, ps)
        info['structure'] = c['structure_code'] or ('delta' if info.get('delta') else info.get('cfg', {}).get('printer_structure', ''))
        printers.append(dict(name=name, brand=c['marque'], info=info, src=src, cat=c,
                             note=f"G-code {'d origine' if info.get('start') else 'générique (simple et sûr)'}."))
        statut[c['key']] = ('ant', src)

    for pr in list(printers):
        if pr['info'].get('flavor') in ('marlin', 'marlin2', 'reprap', 'repetier') and klipper_ok(pr['info'], pr['brand'], pr['name']):
            klip.append(dict(name=pr['name'] + ' Klipper', brand=pr['brand'], info=klipper_variant(pr['info']), src=pr['src'] + ' + Klipper',
                             cat=pr['cat'], note=pr['note'] + ' Variante Klipper.'))
    names = {p['name'] for p in printers} | orca_names
    for k in klip:
        if k['name'] in names or f"{k['name']} 0.4 nozzle" in orca_names: continue
        names.add(k['name']); printers.append(k)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    tree = os.path.join(OUT, 'tree'); vd = os.path.join(tree, VENDOR)
    for sub in ('machine', 'process'): os.makedirs(os.path.join(vd, sub))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resources/profiles/Custom/apslicer_bed_texture.png'), vd)

    # bases communes (copiées des profils « Custom » d'OrcaSlicer)
    mcommon = json.load(open(f'{SRC}/orca/resources/profiles/Custom/machine/fdm_machine_common.json', encoding='utf-8'))
    mcommon.update({'name': 'fdm_apslicer_common', 'from': 'system', 'instantiation': 'false'})
    mcommon.pop('setting_id', None); mcommon.pop('inherits', None)
    pcommon = bp.load_custom('process', '0.20mm Standard @MyMarlin')
    pcommon = {k: v for k, v in pcommon.items() if k not in bp.DROP}
    pcommon.update({'type': 'process', 'name': 'fdm_process_apslicer_common', 'from': 'system', 'instantiation': 'false'})
    json.dump(mcommon, open(f'{vd}/machine/fdm_apslicer_common.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    json.dump(pcommon, open(f'{vd}/process/fdm_process_apslicer_common.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)

    # Photos et plateaux d'origine : ceux que les fabricants publient eux-mêmes dans leurs slicers
    # open source (OrcaSlicer, Creality Print, Elegoo, Anycubic, Qidi, Snapmaker, Prusa).
    looks = {}
    for src in ['orca', 'crealityprint', 'elegoo', 'anycubic', 'qidi', 'snapmaker', 'bambu']:
        for mf in glob.glob(f'{SRC}/{src}/resources/profiles/*/machine/**/*.json', recursive=True):
            try: m = json.load(open(mf, encoding='utf-8'))
            except Exception: continue
            if m.get('type') != 'machine_model' or not m.get('name'): continue
            vdir = os.path.dirname(mf.split('/machine/')[0] + '/machine/')
            vdir = os.path.dirname(vdir)
            brand = merge.brand_of(os.path.basename(vdir))
            k = merge.model_key(brand, m['name'])
            if k in looks: continue
            cover = os.path.join(vdir, m['name'] + '_cover.png')
            look = {'cover': cover if os.path.exists(cover) else None}
            for key in ('bed_model', 'bed_texture'):
                f = m.get(key) or ''
                look[key] = os.path.join(vdir, f) if f and os.path.exists(os.path.join(vdir, f)) else None
            if any(look.values()): looks[k] = look
    def habille(model, brand, name):
        """Copie la photo et le plateau d'origine du modèle, s'ils existent."""
        look = looks.get(merge.model_key(brand, re.sub(r' Klipper$', '', name)))
        if not look or not look['cover']:
            # sinon : photo libre de droit trouvée sur Wikimedia Commons (photos_wikimedia.py, crédits dans photos/)
            k = re.sub(r'[^a-z0-9]+', '_', ' '.join(re.split(r'[^a-z0-9+]+', unicodedata.normalize('NFKD', re.sub(r' Klipper$', '', name)).encode('ascii', 'ignore').decode().lower()))).strip('_')
            libre = os.path.join(B, 'photos', k + '.png')
            if os.path.exists(libre):
                shutil.copy(libre, os.path.join(vd, name.replace('/', '_') + '_cover.png'))
                if not look: return True
        if not look: return False
        if look['cover']: shutil.copy(look['cover'], os.path.join(vd, name.replace('/', '_') + '_cover.png'))
        for key in ('bed_model', 'bed_texture'):
            if look[key]:
                dest = 'bed_' + re.sub(r'[^A-Za-z0-9._-]', '_', brand + '_' + os.path.basename(look[key]))
                shutil.copy(look[key], os.path.join(vd, dest)); model[key] = dest
        return bool(look['cover'])
    nb_photos = 0
    fpl = os.path.join(B, 'plateaux', 'plateaux.json')
    plateaux_libres = json.load(open(fpl, encoding='utf-8')) if os.path.exists(fpl) else {}

    nozzle_groups = defaultdict(list)
    models, machines = [], []
    for pr in printers:
        info, name = pr['info'], pr['name']
        big = max(bp.num(x.split('x')[0], 0) for x in info['area']) - min(bp.num(x.split('x')[0], 0) for x in info['area']) > 600
        nozzles = [info['nozzle']] + ([0.6, 0.8, 1.0] if big and info['nozzle'] == 0.4 else [])
        model = {'type': 'machine_model', 'name': name, 'nozzle_diameter': ';'.join('%g' % n for n in nozzles),
                 'machine_tech': 'FFF', 'family': pr['brand'], 'bed_model': '', 'bed_texture': 'apslicer_bed_texture.png',
                 'hotend_model': '', 'default_materials': 'Generic PLA @System;Generic PETG @System;Generic ABS @System;Generic ASA @System;Generic TPU @System'}
        nb_photos += habille(model, pr['brand'], name)
        if not model['bed_model']:
            # sinon : plateau d'origine repris des profils de PrusaSlicer (photos_slicers.py)
            pk = re.sub(r'[^a-z0-9]+', '_', ' '.join(re.split(r'[^a-z0-9+]+', unicodedata.normalize('NFKD', re.sub(r' Klipper$', '', name)).encode('ascii', 'ignore').decode().lower()))).strip('_')
            for cle_json, fichier in plateaux_libres.get(pk, {}).items():
                if os.path.exists(os.path.join(B, 'plateaux', fichier)):
                    shutil.copy(os.path.join(B, 'plateaux', fichier), os.path.join(vd, fichier)); model[cle_json] = fichier
        fn = re.sub(r'[\\/:*?"<>|]', '_', name)
        json.dump(model, open(f'{vd}/machine/{fn}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
        models.append((name, f'machine/{fn}.json'))
        for n in nozzles:
            pname = f'{name} {n:g} nozzle'
            d = dict(info.get('cfg', {}))
            d.update({'type': 'machine', 'name': pname, 'inherits': 'fdm_apslicer_common', 'from': 'system',
                      'instantiation': 'true', 'printer_model': name, 'printer_variant': '%g' % n,
                      'nozzle_diameter': ['%g' % n], 'printable_area': info['area'], 'printable_height': '%g' % info['height'],
                      'gcode_flavor': info['flavor'],
                      'machine_start_gcode': purge_adaptee(info.get('start'), info['area'], info.get('delta')) or bp.generic_start(info.get('delta'), info['area']),
                      'machine_end_gcode': info.get('end') or bp.generic_end(info.get('delta')),
                      'use_relative_e_distances': str(info.get('relative', '1')),
                      'printer_structure': info.get('structure') or 'undefine',
                      'max_layer_height': ['%g' % round(n * 0.75, 2)], 'min_layer_height': ['%g' % round(n * 0.2, 2)],
                      'printer_notes': f"APslicer - source : {pr['src']}. Confiance : {info.get('confiance', 'non évaluée')}. {pr['note']} Vérifie la 1re couche et la rétraction avant une longue impression."})
            if info.get('retract') is not None: d['retraction_length'] = ['%g' % info['retract']]
            elif 'retraction_length' not in d: d['retraction_length'] = ['5' if info.get('delta') else '2']
            if info.get('retract_speed') is not None: d['retraction_speed'] = ['%g' % info['retract_speed']]
            if info.get('zhop') is not None: d['z_hop'] = ['%g' % info['zhop']]
            q = {0.4: '0.20mm Standard @APslicer', 0.6: '0.30mm Standard @APslicer 0.6',
                 0.8: '0.40mm Standard @APslicer 0.8', 1.0: '0.50mm Standard @APslicer 1.0'}.get(round(n, 1), '0.20mm Standard @APslicer')
            d['default_print_profile'] = q
            pfn = re.sub(r'[\\/:*?"<>|]', '_', pname)
            # garde-fous : seules les valeurs que le slicer accepte (sinon la découpe est refusée)
            if d.get('gcode_flavor') not in ('marlin', 'marlin2', 'klipper', 'reprapfirmware', 'repetier'):
                d['gcode_flavor'] = 'marlin'
            if isinstance(d.get('retraction_distances_when_cut'), list):
                d['retraction_distances_when_cut'] = [str(min(18.0, max(10.0, float(v)))) if re.match(r'^[0-9.]+$', str(v)) else v
                                                      for v in d['retraction_distances_when_cut']]
            nettoie_machine(d)
            json.dump(d, open(f'{vd}/machine/{pfn}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
            machines.append((pname, f'machine/{pfn}.json'))
            nozzle_groups[round(n, 1) if round(n, 1) in (0.6, 0.8, 1.0) else 0.4].append(pname)

    procs = []
    qual = {0.4: [('0.08mm Extra Fine @APslicer', 0.08), ('0.12mm Fine @APslicer', 0.12), ('0.16mm Optimal @APslicer', 0.16),
                  ('0.20mm Standard @APslicer', 0.20), ('0.24mm Draft @APslicer', 0.24), ('0.28mm Extra Draft @APslicer', 0.28)],
            0.6: [('0.30mm Standard @APslicer 0.6', 0.30)], 0.8: [('0.40mm Standard @APslicer 0.8', 0.40)],
            1.0: [('0.50mm Standard @APslicer 1.0', 0.50)]}
    for nz, lst in qual.items():
        for pname, lh in lst:
            if not nozzle_groups.get(nz): continue
            d = {'type': 'process', 'name': pname, 'inherits': 'fdm_process_apslicer_common', 'from': 'system',
                 'instantiation': 'true', 'layer_height': '%g' % lh,
                 'initial_layer_print_height': '%g' % max(lh, round(nz * 0.5, 2)),
                 'compatible_printers': sorted(nozzle_groups[nz])}
            if nz >= 0.6:
                w = '%g' % round(nz * 1.125, 2)
                d.update({'line_width': w, 'outer_wall_line_width': w, 'inner_wall_line_width': w,
                          'sparse_infill_line_width': w, 'internal_solid_infill_line_width': w,
                          'top_surface_line_width': w, 'initial_layer_line_width': w, 'support_line_width': w})
            pfn = re.sub(r'[\\/:*?"<>|]', '_', pname)
            json.dump(d, open(f'{vd}/process/{pfn}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
            procs.append((pname, f'process/{pfn}.json'))

    vendor = {'name': VENDOR, 'version': VERSION, 'force_update': '0',
              'description': 'APslicer : imprimantes absentes d\'OrcaSlicer (anciennes, grand format, nouveautés)',
              'machine_model_list': [{'name': n, 'sub_path': s} for n, s in models],
              'process_list': [{'name': 'fdm_process_apslicer_common', 'sub_path': 'process/fdm_process_apslicer_common.json'}] +
                              [{'name': n, 'sub_path': s} for n, s in procs],
              'filament_list': [],
              'machine_list': [{'name': 'fdm_apslicer_common', 'sub_path': 'machine/fdm_apslicer_common.json'}] +
                              [{'name': n, 'sub_path': s} for n, s in machines]}
    json.dump(vendor, open(f'{tree}/{VENDOR}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
    json.dump({k: list(v) for k, v in statut.items()}, open(f'{B}/statut.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump([dict(name=p['name'], brand=p['brand'], src=p['src']) for p in printers], open(f'{B}/v2_printers.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(models), 'modèles,', nb_photos, 'photos d origine,', len(machines), 'variantes de buse,', len(procs), 'qualités;',
          Counter(v[0] for v in statut.values()), Counter(v[1] for v in statut.values() if v[0] == 'non'))

if __name__ == '__main__':
    main()
