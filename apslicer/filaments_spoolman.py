"""Ajoute à la bibliothèque de filaments APslicer les filaments de SpoolmanDB (base libre, licence MIT,
github.com/Donkie/SpoolmanDB) qui n'y sont pas encore : une marque + un produit + une matière, en 1,75 mm,
avec la température de buse, la température du plateau et la densité données par la base.
usage : filaments_spoolman.py <resources/profiles> <dossier SpoolmanDB>
Ensuite : orca_profile_tool.py normalize / update-index / generate-id / check."""
import glob, json, os, re, sys

PROF, SDB = sys.argv[1], sys.argv[2]
LIB = os.path.join(PROF, 'OrcaFilamentLibrary', 'filament')

# matière SpoolmanDB → profil de base d'OrcaSlicer, et plage de buse (± autour de la valeur de la base)
BASES = [
    (r'^PLA.*SILK|SILK', 'fdm_filament_pla_silk'), (r'^PLA', 'fdm_filament_pla'), (r'^PETG|^PET-?G', 'fdm_filament_pet'),
    (r'^PET', 'fdm_filament_pet'), (r'^PCTG', 'fdm_filament_pctg'), (r'^ABS', 'fdm_filament_abs'), (r'^ASA', 'fdm_filament_asa'),
    (r'^TPU|^TPE|^FLEX', 'fdm_filament_tpu'), (r'^PC', 'fdm_filament_pc'), (r'^PA|^NYLON', 'fdm_filament_pa'),
    (r'^HIPS', 'fdm_filament_hips'), (r'^PVA', 'fdm_filament_pva'), (r'^BVOH', 'fdm_filament_bvoh'), (r'^PP', 'fdm_filament_pp'),
    (r'^PHA', 'fdm_filament_pha'), (r'^SBS', 'fdm_filament_sbs'), (r'^EVA', 'fdm_filament_eva'), (r'^PE', 'fdm_filament_pe'),
]
TYPE_ORCA = {'fdm_filament_pla': 'PLA', 'fdm_filament_pla_silk': 'PLA', 'fdm_filament_pet': 'PETG', 'fdm_filament_pctg': 'PCTG',
             'fdm_filament_abs': 'ABS', 'fdm_filament_asa': 'ASA', 'fdm_filament_tpu': 'TPU', 'fdm_filament_pc': 'PC',
             'fdm_filament_pa': 'PA', 'fdm_filament_hips': 'HIPS', 'fdm_filament_pva': 'PVA', 'fdm_filament_bvoh': 'BVOH',
             'fdm_filament_pp': 'PP', 'fdm_filament_pha': 'PHA', 'fdm_filament_sbs': 'SBS', 'fdm_filament_eva': 'EVA',
             'fdm_filament_pe': 'PE'}
# matières chargées (CF/GF) : Orca les marque avec leur type exact quand il existe
TYPES_EXACTS = {'PLA-CF', 'PETG-CF', 'PETG-GF', 'PA-CF', 'PA-GF', 'PA6-CF', 'PA12-CF', 'PC-CF', 'ABS-GF', 'ASA-CF', 'PET-CF', 'PPS-CF', 'PAHT-CF', 'PA6-GF'}


def base_de(mat):
    m = mat.upper()
    for rx, b in BASES:
        if re.search(rx, m): return b
    return None


def propre(s):
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'[\\/:*?"<>|@]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def cle(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


# ce qui existe déjà (toutes marques confondues)
deja = set()
for vj in glob.glob(os.path.join(PROF, '*.json')):
    for e in json.load(open(vj, encoding='utf-8')).get('filament_list', []):
        deja.add(cle(re.sub(r'@.*$', '', e['name'])))

ajouts = 0
for f in sorted(glob.glob(os.path.join(SDB, 'filaments', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    marque = propre(d['manufacturer'])
    vus = set()
    for x in d.get('filaments', []):
        if 1.75 not in x.get('diameters', []): continue
        mat = propre(x.get('material', ''))
        base = base_de(mat)
        if not base or not x.get('extruder_temp'): continue
        produit = propre(x.get('name', ''))
        # nom : marque + produit + matière, sans répéter un mot déjà présent
        mots = [marque]
        if produit and cle(produit) != cle(mat): mots.append(produit)
        if cle(mat) not in cle(' '.join(mots)): mots.append(mat)
        nom = ' '.join(mots)
        k = cle(nom)
        if k in deja or k in vus: continue
        vus.add(k); deja.add(k)
        t = int(x['extruder_temp'])
        lit = int(x.get('bed_temp') or 0)
        typ = mat.upper() if mat.upper() in TYPES_EXACTS else TYPE_ORCA[base]
        couleur = '#' + (x.get('color_hex') or (x.get('colors') or [{}])[0].get('hex') or 'AAAA7F')[:6].upper()
        dossier = os.path.join(LIB, marque)
        os.makedirs(dossier, exist_ok=True)
        tv = lambda v: [str(v)]
        b = {
            'type': 'filament', 'name': f'{nom} @base', 'inherits': base, 'from': 'system', 'instantiation': 'false',
            'filament_vendor': [marque], 'filament_type': [typ],
            'nozzle_temperature': tv(t), 'nozzle_temperature_initial_layer': tv(t),
            'nozzle_temperature_range_low': tv(t - 15), 'nozzle_temperature_range_high': tv(t + 15),
            'filament_density': tv(x.get('density') or 1.24), 'default_filament_colour': [couleur],
            'description': 'APslicer - réglages repris de SpoolmanDB (base libre, licence MIT).',
        }
        if lit:
            for p in ('hot_plate_temp', 'textured_plate_temp', 'eng_plate_temp'):
                b[p] = tv(lit); b[p + '_initial_layer'] = tv(lit)
        s = {'type': 'filament', 'name': f'{nom} @System', 'inherits': f'{nom} @base', 'from': 'system',
             'instantiation': 'true', 'compatible_printers': []}
        json.dump(b, open(os.path.join(dossier, f'{nom} @base.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
        json.dump(s, open(os.path.join(dossier, f'{nom} @System.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
        ajouts += 1
print('filaments SpoolmanDB ajoutés :', ajouts)
