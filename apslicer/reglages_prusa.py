"""APslicer : réglage d'impression officiel de PrusaSlicer pour les imprimantes de notre catalogue qui y existent.
Avant, elles partageaient nos réglages communs (sûrs, mais pas faits pour elles). Rien n'est inventé : chaque valeur vient du
réglage par défaut du profil stable le plus récent (prusa3d/PrusaSlicer-settings-prusa-fff et -non-prusa-fff).
Retire aussi les imprimantes en double, dont la vraie version est déjà dans la marque d'origine avec son G-code officiel.
usage : reglages_prusa.py <resources/profiles> <dossier des dépôts PrusaSlicer-settings-*>"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prusa_officiel import charger, norm

AP = os.path.join(sys.argv[1], 'APslicer'); MD, PD = os.path.join(AP, 'machine'), os.path.join(AP, 'process')
officiel = charger(sys.argv[2])
if not officiel: sys.exit('réglages PrusaSlicer : sources absentes, rien changé')
def lire(p): return json.load(open(p, encoding='utf-8'))
def ecrire(p, d): open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent=4) + '\n')
commun = lire(os.path.join(PD, 'fdm_process_apslicer_common.json'))

# --- 1) doublons : la marque d'origine a déjà cette imprimante, avec son vrai G-code de départ
DOUBLONS = ['Original Prusa MK4S', 'Original Prusa MK4S MMU3', 'Original Prusa MK4', 'Original Prusa MK4 MMU3', 'Original Prusa XL',
            'Original Prusa XL - 5T', 'Prusa i3 MK2S', 'Prusa i3 MK2S Klipper', 'Flsun Super Racer', 'Ultimaker Ultimaker2']
retires = set()
for f in glob.glob(MD + '/*.json'):
    j = lire(f)
    if j.get('name') in DOUBLONS or j.get('printer_model') in DOUBLONS: retires.add(j['name']); os.remove(f)
for nom in DOUBLONS:
    for f in glob.glob(glob.escape(os.path.join(AP, nom)) + '_cover.png'): os.remove(f)
for genre in ('process', 'filament'):
    for f in glob.glob(f'{AP}/{genre}/*.json'):
        j = lire(f); c = j.get('compatible_printers')
        if c and retires & set(c): j['compatible_printers'] = [x for x in c if x not in retires]; ecrire(f, j)

# --- 2) réglage officiel
SIMPLES = {'layer_height': 'layer_height', 'first_layer_height': 'initial_layer_print_height', 'perimeters': 'wall_loops', 'top_solid_layers': 'top_shell_layers',
           'bottom_solid_layers': 'bottom_shell_layers', 'top_solid_min_thickness': 'top_shell_thickness', 'bottom_solid_min_thickness': 'bottom_shell_thickness',
           'elefant_foot_compensation': 'elefant_foot_compensation'}
LARGEURS = {'extrusion_width': 'line_width', 'perimeter_extrusion_width': 'inner_wall_line_width', 'external_perimeter_extrusion_width': 'outer_wall_line_width',
            'infill_extrusion_width': 'sparse_infill_line_width', 'solid_infill_extrusion_width': 'internal_solid_infill_line_width',
            'top_infill_extrusion_width': 'top_surface_line_width', 'first_layer_extrusion_width': 'initial_layer_line_width', 'support_material_extrusion_width': 'support_line_width'}
# vitesse -> (nom chez nous, vitesse de référence quand c'est un pourcentage)
VITESSES = {'perimeter_speed': ('inner_wall_speed', None), 'external_perimeter_speed': ('outer_wall_speed', 'perimeter_speed'), 'infill_speed': ('sparse_infill_speed', None),
            'solid_infill_speed': ('internal_solid_infill_speed', 'infill_speed'), 'top_solid_infill_speed': ('top_surface_speed', 'solid_infill_speed'),
            'gap_fill_speed': ('gap_infill_speed', None), 'bridge_speed': ('bridge_speed', None), 'first_layer_speed': ('initial_layer_speed', None),
            'first_layer_infill_speed': ('initial_layer_infill_speed', 'infill_speed'), 'travel_speed': ('travel_speed', None), 'small_perimeter_speed': ('small_perimeter_speed', 'perimeter_speed'),
            'support_material_speed': ('support_speed', None), 'support_material_interface_speed': ('support_interface_speed', 'support_material_speed')}
ACCEL = {'default_acceleration': 'default_acceleration', 'perimeter_acceleration': 'inner_wall_acceleration', 'external_perimeter_acceleration': 'outer_wall_acceleration',
         'top_solid_infill_acceleration': 'top_surface_acceleration', 'first_layer_acceleration': 'initial_layer_acceleration', 'travel_acceleration': 'travel_acceleration'}

def nombre(p, k, refs=()):
    v = str(p.get(k, '')).split(',')[0].strip()
    if re.fullmatch(r'[\d.]+', v): return float(v)
    if re.fullmatch(r'[\d.]+%', v) and refs and refs[0]:
        b = vitesse(p, refs[0]); return b * float(v[:-1]) / 100 if b else None
def vitesse(p, k): return nombre(p, k, (VITESSES.get(k, (None, None))[1],))
def texte(x): return f'{round(x, 3):g}'
def forme(cle, v): r = commun.get(cle); return [v] * len(r) if isinstance(r, list) else v

faits, sans = 0, []
for f in sorted(glob.glob(MD + '/*.json')):
    m = lire(f)
    if m.get('type') != 'machine' or m.get('instantiation') != 'true' or m.get('nozzle_diameter', [''])[0] != '0.4' or 'Klipper' in m['name']: continue
    if m.get('default_print_profile', '').split('@')[-1].strip() not in ('APslicer', 'APslicer Rapide') and 'PrusaSlicer]' not in m.get('default_print_profile', ''): continue  # a déjà un réglage à elle
    n = norm(m['printer_model']); o = next((v for (mq, nn), v in officiel.items() if n in (nn, mq + nn)), None)
    if not o: continue
    fic, nom_o, mo, p = o
    d = {}
    for a, b in SIMPLES.items():
        v = nombre(p, a)
        if v is not None: d[b] = texte(v)
    for a, b in LARGEURS.items():
        v = nombre(p, a)
        if v: d[b] = texte(v)
    for a, (b, _) in VITESSES.items():
        v = vitesse(p, a)
        if v: d[b] = forme(b, texte(v))
    for a, b in ACCEL.items():
        v = nombre(p, a) or (nombre(p, 'default_acceleration') if a != 'travel_acceleration' else None)
        if v: d[b] = forme(b, texte(v))
    if not {'layer_height', 'inner_wall_speed', 'outer_wall_speed', 'sparse_infill_speed'} <= set(d): sans.append(m['name']); continue
    # jamais plus vite que ce que la machine accepte
    limite = max(float(x) for x in m.get('machine_max_speed_x', ['500'])) if m.get('machine_max_speed_x') else 1e9
    for a, (b, _) in VITESSES.items():
        if b in d and float(d[b][0] if isinstance(d[b], list) else d[b]) > limite: d[b] = forme(b, texte(limite))
    if 'initial_layer_speed' in d and 'initial_layer_infill_speed' not in d: d['initial_layer_infill_speed'] = d['initial_layer_speed']
    nom = f"{float(d['layer_height']):.2f}mm Standard @{m['name']}"
    chemin = os.path.join(PD, nom + '.json')
    pr = {'type': 'process', 'name': nom, 'inherits': 'fdm_process_apslicer_common', 'from': 'system', 'instantiation': 'true'}
    if os.path.exists(chemin): pr['setting_id'] = lire(chemin).get('setting_id', ''); 
    if not pr.get('setting_id'): pr.pop('setting_id', None)
    pr.update({k: v for k, v in sorted(d.items()) if v != commun.get(k)}); pr['compatible_printers'] = [m['name']]
    ecrire(chemin, pr)
    m['default_print_profile'] = nom; ecrire(f, m); faits += 1
print(f'réglages officiels PrusaSlicer : {faits} imprimantes ; {len(retires)} fichiers en double retirés ; sans réglage lisible : {sans}')
