"""APslicer : Creality K3 (4 hotends interchangeables), à partir du profil officiel de Creality Print.
Leur fichier donne 16 valeurs par réglage : 4 têtes x 4 tailles de buse (0,4 / 0,2 / 0,6 / 0,8), les mêmes pour chaque tête.
APslicer range ça comme OrcaSlicer : une imprimante par taille de buse, avec 4 têtes. Rien n'est inventé.
usage : ajout_k3.py <resources/profiles> <resources/profiles de Creality Print>"""
import glob, json, os, re, shutil, sys

dest, src = os.path.join(sys.argv[1], 'Creality'), os.path.join(sys.argv[2], 'Creality')
ICI = os.path.dirname(os.path.abspath(__file__))
config = open(os.path.join(ICI, '..', 'src/libslic3r/PrintConfig.cpp'), encoding='utf-8').read()
OPTIONS = set(re.findall(r'add(?:_nullable)?\("([a-z0-9_]+)"', config))
for l in re.findall(r'for \([^)]*:\s*(?:std::vector<[^>]*>)?\s*\{([^}]*)\}', config): OPTIONS |= set(re.findall(r'"([a-z0-9_]+)"', l))
# réglages du filament qui remplacent ceux de la tête (déclarés en boucle dans PrintConfig.cpp)
OPTIONS |= {'filament_' + k for k in ('retraction_length', 'z_hop', 'z_hop_types', 'retract_lift_above', 'retract_lift_below', 'retract_lift_enforce', 'retraction_speed',
            'deretraction_speed', 'retract_restart_extra', 'retraction_minimum_travel', 'retract_when_changing_layer', 'wipe', 'wipe_distance',
            'retract_before_wipe', 'long_retractions_when_cut', 'retraction_distances_when_cut')}
OPTIONS |= {f'machine_max_{q}_{a}' for q in ('speed', 'acceleration', 'jerk') for a in 'xyze'}
BUSES = ['0.4', '0.2', '0.6', '0.8']
NOM = 'Creality K3'


def lire(p): return json.load(open(p, encoding='utf-8'))


def ecrire(genre, d):
    open(os.path.join(dest, genre, d['name'] + '.json'), 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent='\t') + '\n')


def parents(racine, genre, n):
    d = lire(os.path.join(racine, genre, n + '.json'))
    return {**(parents(racine, genre, d['inherits']) if d.get('inherits') else {}), **d}


# K3 : noms propres à Creality Print, inconnus d'OrcaSlicer, ou décrivant leurs 16 variantes
IGNORE = {'adaptive_layer_height', 'type', 'name', 'from', 'instantiation', 'inherits', 'setting_id', 'filament_id', 'compatible_printers', 'version', 'printer_model', 'printer_variant',
          'printer_extruder_id', 'printer_extruder_variant', 'extruder_variant_list', 'extruder_type', 'default_nozzle_volume_type', 'extruder_colour',
          'extruder_offset', 'default_print_profile', 'default_filament_profile', 'print_extruder_id', 'print_extruder_variant', 'filament_extruder_variant',
          'filename_format', 'post_process', 'small_area_infill_flow_compensation_model', 'thumbnails_format', 'bed_mesh_max', 'bed_mesh_min',
          'default_filament_colour', 'filament_nozzle_variant', 'printer_structure', 'nozzle_type', 'machine_min_extruding_rate', 'machine_min_travel_rate'}


def valeurs(genre, d, i, herite):
    """les réglages de la buse n° i, sans ceux déjà identiques chez le parent"""
    out = {}
    for k, v in d.items():
        if k in IGNORE or k not in OPTIONS: continue
        par = herite.get(k)
        if k in ('printable_area', 'bed_exclude_area', 'bed_mesh_probe_distance', 'thumbnails'):
            v = [x.strip() for x in v.split(',')] if k in ('printable_area', 'thumbnails') and isinstance(v, str) else v
            if k == 'bed_exclude_area': v = ['0x0']
            out[k] = v; continue
        if isinstance(v, list) and len(v) == 16: assert v[:4] == v[4:8] == v[8:12] == v[12:], k; v = v[i]
        elif isinstance(v, list) and len(v) == 4 and genre == 'filament': v = v[i]
        elif isinstance(v, list): v = v[0] if v else ''
        v = str(v)
        if v in ('', 'nil', '""'): continue
        if genre == 'machine':
            if k == 'nozzle_diameter': v = [BUSES[i]] * 4
            elif k in TETES: v = [v] * 4
            elif k.startswith('machine_max_'): v = [v] * 8  # normal et silencieux, pour chaque tête
            elif isinstance(par, list): v = [v] * len(par)
        elif isinstance(par, list): v = [v] * len(par)
        if v != par: out[k] = v
    return out


TETES = {'nozzle_diameter', 'min_layer_height', 'max_layer_height', 'retraction_length', 'retraction_speed', 'deretraction_speed', 'retraction_minimum_travel',
         'retract_length_toolchange', 'retract_before_wipe', 'retract_lift_above', 'retract_lift_below', 'retract_lift_enforce', 'retract_restart_extra',
         'retract_restart_extra_toolchange', 'retract_when_changing_layer', 'retraction_distances_when_cut', 'long_retractions_when_cut', 'wipe', 'wipe_distance',
         'z_hop', 'z_hop_types', 'nozzle_volume', 'nozzle_flush_dataset'}
STD = 'Direct Drive Standard'
machine = lire(os.path.join(src, 'machine', NOM + '.json'))
if 'min_layer_height' not in machine:
    # Depuis le 28/12/2026 Creality range lui-même la K3 par taille de buse (comme nous), avec des codes que seul son logiciel
    # comprend (startup_prime_filament) : on garde nos profils, faits avec son fichier d'avant et déjà testés.
    print('K3 : nouveau format chez Creality, profils gardés tels quels'); sys.exit(0)
pm = parents(dest, 'machine', 'fdm_creality_common'); pp = parents(dest, 'process', 'fdm_process_creality_common')
for d in (dest,):  # on repart de zéro : noms de buses ou de filaments qui auraient changé
    for f in glob.glob(os.path.join(d, '*', '*Creality K3*.json')): os.remove(f)
ecrire('machine', dict(type='machine_model', name=NOM, model_id='Creality_K3', nozzle_diameter='0.2;0.4;0.6;0.8', machine_tech='FFF', family='Creality',
                       bed_model='', bed_texture='', hotend_model='', default_bed_type='Textured PEI Plate',
                       default_materials='Hyper PLA @Creality K3;CR-PETG @Creality K3;HP-TPU @Creality K3'))
shutil.copy(os.path.join(src, NOM + '_cover.png'), dest)
imprimantes = [f'{NOM} {b} nozzle' for b in BUSES]

# réglages d'impression : seulement les hauteurs que la buse accepte
faits = {b: [] for b in BUSES}
mn, mx = machine['min_layer_height'], machine['max_layer_height']
for f in sorted(glob.glob(os.path.join(src, 'process', '*@Creality K3.json'))):
    x = lire(f); x = {**parents(src, 'process', x['inherits']), **x}; h = float(x['layer_height'])
    for i, b in enumerate(BUSES):
        if not float(mn[i]) <= h <= float(mx[i]): continue
        d = dict(type='process', name=f'{x["name"].split("@")[0].strip()} @{imprimantes[i]}', inherits='fdm_process_creality_common')
        d['from'] = 'system'; d['instantiation'] = 'true'
        d.update(valeurs('process', x, i, pp)); d['compatible_printers'] = [imprimantes[i]]
        ecrire('process', d); faits[b].append((abs(h - float(b) / 2), d['name']))

for i, b in enumerate(BUSES):
    d = dict(type='machine', name=imprimantes[i], inherits='fdm_creality_common')
    d['from'] = 'system'; d['instantiation'] = 'true'; d['printer_model'] = NOM; d['printer_variant'] = b
    d.update(valeurs('machine', machine, i, pm))
    d.update(extruder_type=['Direct Drive'] * 4, extruder_variant_list=[STD] * 4, printer_extruder_id=['1', '2', '3', '4'], printer_extruder_variant=[STD] * 4,
             default_nozzle_volume_type=['Standard'] * 4, extruder_colour=['#FCE94F'] * 4, extruder_offset=['0x0'] * 4, nozzle_type=['hardened_steel'] * 4,
             printer_structure='corexy', default_print_profile=min(faits[b])[1], default_filament_profile=['Hyper PLA @Creality K3' + ('' if b in ('0.4', '0.6') else f' {b} nozzle')],
             printer_notes='APslicer - source : Creality Print. Confiance : profil officiel du fabricant. G-code d origine.')
    ecrire('machine', d)

# filaments : la buse 0,4 garde le nom d'origine ; les autres buses, seulement si leurs valeurs changent
for f in sorted(glob.glob(os.path.join(src, 'filament', '*@Creality K3.json'))):
    x = lire(f); base = x['name'].split('@')[0].strip(); inh = x['inherits']
    if not os.path.exists(os.path.join(dest, 'filament', inh + '.json')): print('parent absent :', x['name'], inh); continue
    y = {**parents(src, 'filament', inh), **x}; pf = parents(dest, 'filament', inh)
    lots = []
    for i, b in enumerate(BUSES):
        v = valeurs('filament', y, i, pf)
        for l in lots:
            if l[0] == v: l[1].append(i); break
        else: lots.append((v, [i]))
    for v, idx in lots:
        nom = f'{base} @{NOM}' if 0 in idx else f'{base} @{NOM} {BUSES[idx[0]]} nozzle'
        d = dict(type='filament', name=nom, inherits=inh); d['from'] = 'system'; d['instantiation'] = 'true'
        d.update(v); d['compatible_printers'] = [imprimantes[i] for i in idx]
        ecrire('filament', d)
print('K3 :', {b: len(l) for b, l in faits.items()}, len(glob.glob(os.path.join(dest, 'filament', '*K3*'))), 'filaments')
