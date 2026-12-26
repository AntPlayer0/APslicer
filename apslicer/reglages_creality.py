"""APslicer : réglages d'impression officiels Creality pour les modèles qui utilisaient nos réglages communs.
Le fichier de l'imprimante (dimensions, G-code) venait déjà de Creality Print ; ici on reprend aussi ses réglages d'impression,
toutes ses tailles de buse, et le SPARKX i8. Rien n'est inventé : chaque valeur vient du dépôt CrealityOfficial/CrealityPrint.
Règles d'APslicer gardées par les étapes suivantes : couture la plus proche, supports faciles à enlever.
usage : reglages_creality.py <resources/profiles> <resources/profiles de Creality Print>"""
import copy, glob, json, os, re, shutil, sys

dest, src = sys.argv[1], os.path.join(sys.argv[2], 'Creality'); ICI = os.path.dirname(os.path.abspath(__file__))
MODELES = ['Creality CR-30', 'Creality Ender-3 V3 Mega', 'Creality Ender-3 V3 Neo', 'Creality GS-01', 'Creality GS-02', 'Creality GS-03',
           'Creality GS-04', 'Creality mBox', 'Creality Z2', 'Creality K1C 2025_CFS-C', 'Creality K1 Max 2025_CFS-C', 'SPARKX i8']
# K3 : 4 têtes avec des réglages différents selon la tête, à faire à part.
AP = os.path.join(dest, 'APslicer'); MD, PD = os.path.join(AP, 'machine'), os.path.join(AP, 'process')
if not os.path.isdir(src): sys.exit(f'réglages Creality : sources absentes ({src}), rien changé')


def lire(p): return json.load(open(p, encoding='utf-8'))


def ecrire(p, d):
    open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent=4) + '\n')


def charger(genre):
    D = {}
    for f in glob.glob(os.path.join(src, genre, '*.json')):
        j = lire(f); D[j.get('name') or os.path.basename(f)[:-5]] = j

    def r(n, k=0):
        j = D.get(n)
        if not j or k > 12: return {}
        x = r(j['inherits'], k + 1) if j.get('inherits') else {}
        return {**x, **j}
    return D, r


options = lire(os.path.join(ICI, 'orca_options.json'))
_preset = open(os.path.join(ICI, '..', 'src/libslic3r/Preset.cpp'), encoding='utf-8').read()


def liste_cpp(nom):
    return set(re.findall(r'"([a-z0-9_]+)"', _preset[_preset.index(nom):].split('};', 1)[0]))


CP = liste_cpp('s_Preset_print_options'); CM = set(options['printer']) | set(options['per_extruder']) | liste_cpp('s_Preset_machine_limits_options')
DP, rp = charger('process'); DM, rm = charger('machine')
commun_p = lire(os.path.join(PD, 'fdm_process_apslicer_common.json')); commun_m = lire(os.path.join(MD, 'fdm_apslicer_common.json'))
IDENT = {'name', 'type', 'from', 'instantiation', 'inherits', 'setting_id', 'compatible_printers', 'compatible_printers_condition',
         'print_settings_id', 'printer_settings_id', 'version', 'is_custom_defined'}
# le profil reste muet : valeurs propres à Creality Print ou réglées par les étapes d'APslicer
ICI_SEULEMENT = {'filename_format', 'print_extruder_id', 'print_extruder_variant', 'post_process',
                 'small_area_infill_flow_compensation_model'}  # table abîmée dans leurs fichiers, et l'option est coupée


def forme(v, ref):
    """Même forme que nos profils : une valeur par type de tête quand notre réglage commun en a plusieurs."""
    if isinstance(ref, list) and len(ref) > 1:
        v = v if isinstance(v, list) else [v]
        return [str(v[0])] * len(ref) if len(set(map(str, v))) == 1 else [str(x) for x in (v * len(ref))[:len(ref)]]
    if isinstance(v, list) and not isinstance(ref, list) and ref is not None: return str(v[0])
    return v


machines, cree, ajoutees = {}, 0, []
for modele in MODELES:
    marque_nom = modele if modele.startswith('Creality') else 'Creality ' + modele
    fm = os.path.join(MD, marque_nom + '.json')
    officielles = {n: rm(n) for n, j in DM.items() if j.get('instantiation') == 'true' and rm(n).get('printer_model') == modele}
    if not officielles: print('introuvable chez Creality :', modele); continue
    if not os.path.exists(fm):  # nouveau modèle
        m = lire(os.path.join(MD, 'Creality Z2.json'))
        m.update(name=marque_nom, model_id='apslicer-' + re.sub(r'[^a-z0-9]+', '-', marque_nom.lower()))
        ecrire(fm, m)
        img = os.path.join(src, modele + '_cover.png')
        if os.path.exists(img): shutil.copy(img, os.path.join(AP, marque_nom + '_cover.png'))
    base = lire(os.path.join(MD, (marque_nom if os.path.exists(os.path.join(MD, marque_nom + ' 0.4 nozzle.json')) else 'Creality Z2') + ' 0.4 nozzle.json'))
    buses = []
    for n, o in sorted(officielles.items()):
        b = str(o['nozzle_diameter'][0]); buses.append(b); nom = f'{marque_nom} {b} nozzle'; machines[n] = nom
        p = os.path.join(MD, nom + '.json')
        if os.path.exists(p): continue
        d = copy.deepcopy(base); d.pop('setting_id', None); repli = False
        for k, v in o.items():
            if k not in CM or k in IDENT or k in ('default_filament_profile', 'default_print_profile', 'printer_model', 'host_type', 'printer_notes'): continue
            if k in ('printer_extruder_id', 'printer_extruder_variant', 'extruder_type', 'default_nozzle_volume_type'): continue
            ref = d.get(k, commun_m.get(k))
            if k == 'printable_area' and isinstance(v, str): v = v.split(',')
            if k not in ('printable_area', 'bed_exclude_area', 'thumbnails', 'nozzle_diameter'): v = forme(v, ref)
            if '_gcode' in k and 'multicolor_method' in str(v): repli = True; continue
            if k == 'thumbnails_format' or k == 'thumbnails' and 'CR_PNG' in str(v): continue
            d[k] = v
        d.update(name=nom, printer_model=marque_nom, printer_variant=b, nozzle_diameter=[b])
        # « multicolor_method » n'existe que dans Creality Print : on garde alors le G-code sûr de la buse 0,4, déjà adapté
        if repli:
            for k in ('machine_start_gcode', 'machine_end_gcode', 'change_filament_gcode', 'layer_change_gcode', 'before_layer_change_gcode'):
                if k in base: d[k] = base[k]
                else: d.pop(k, None)
        else: d['printer_notes'] = 'APslicer - source : Creality Print. Confiance : profil officiel du fabricant. G-code d origine.'
        ecrire(p, d); ajoutees.append(nom)
    m = lire(fm); m['nozzle_diameter'] = ';'.join(sorted(set(buses), key=float)); ecrire(fm, m)

for n, j in sorted(DP.items()):
    if j.get('instantiation') != 'true' or 'SpecialFilament' in n: continue
    x = rp(n); cibles = [machines[c] for c in x.get('compatible_printers') or [] if c in machines]
    if not cibles: continue
    titre = n.split('@')[0].strip(); d = dict(type='process', name=f'{titre} @{cibles[0]}', inherits='fdm_process_apslicer_common')
    d['from'] = 'system'; d['instantiation'] = 'true'
    for k in sorted(x):
        if k not in CP or k in IDENT or k in ICI_SEULEMENT: continue
        v = forme(x[k], commun_p.get(k))
        if v != commun_p.get(k): d[k] = v
    marque_k = cibles[0].replace(' 0.4 nozzle', ' Klipper 0.4 nozzle')
    d['compatible_printers'] = cibles + ([marque_k] if os.path.exists(os.path.join(MD, marque_k + '.json')) else [])
    p = os.path.join(PD, d['name'] + '.json')
    if os.path.exists(p) and lire(p).get('setting_id'): d['setting_id'] = lire(p)['setting_id']
    ecrire(p, d); cree += 1

# ces imprimantes n'utilisent plus nos réglages communs ; réglage par défaut = celui de Creality
tous = {f[:-5]: lire(os.path.join(PD, f)) for f in os.listdir(PD) if f.endswith('.json')}
officiels = {n: d for n, d in tous.items() if any(n.endswith('@' + m) for m in machines.values())}
servies = {c for d in officiels.values() for c in d['compatible_printers']}
for n, d in tous.items():
    c = d.get('compatible_printers')
    if n in officiels or not c or not servies & set(c): continue
    p = os.path.join(PD, n + '.json'); brut = open(p, encoding='utf-8').read(); d['compatible_printers'] = [y for y in c if y not in servies]
    open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent='\t' if '\n\t"' in brut else 4) + ('\n' if brut.endswith('\n') else ''))
for c in servies:
    p = os.path.join(MD, c + '.json'); d = lire(p)
    choix = [(abs(float(o['layer_height'] if 'layer_height' in o else commun_p['layer_height']) - float(d['nozzle_diameter'][0]) / 2), 'Standard' not in n, n)
             for n, o in officiels.items() if c in o['compatible_printers']]
    d['default_print_profile'] = min(choix)[-1]; ecrire(p, d)
print(f'réglages officiels Creality : {cree} réglages, {len(servies)} imprimantes ; buses ou modèles ajoutés :', ajoutees)
