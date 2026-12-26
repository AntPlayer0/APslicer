"""APslicer : imprimantes absentes des autres slicers, ajoutées avec leur source, et départ sans attente du plateau pour
les machines qui n'ont pas de plateau chauffant (sinon certaines attendent sans fin qu'il chauffe).
usage : ajouts_imprimantes.py <resources/profiles>"""
import copy, json, os, re, sys

dest = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(dest, 'APslicer', 'machine'); PD = os.path.join(dest, 'APslicer', 'process')
MODELE = 'Raise3D N2 Single'  # sert de liste des réglages d'impression compatibles

A_VERIFIER = 'À VÉRIFIER'
UNE = 'une seule source'
AJOUTS = [
    dict(nom='Raise3D Pro2', marque='Raise3D', x=305, y=305, z=300, retraction=1, confiance=A_VERIFIER,
         note='Dimensions : fiche du fabricant (1 tête). G-code générique (simple et sûr).'),
    dict(nom='Raise3D Pro2 Plus', marque='Raise3D', x=305, y=305, z=605, retraction=1, confiance=A_VERIFIER,
         note='Dimensions : fiche du fabricant (1 tête). G-code générique (simple et sûr).'),
    dict(nom='Dagoma Discovery200', marque='Dagoma', x=203, y=211, z=211, retraction=3.5, confiance=A_VERIFIER,
         note='Dimensions et rétraction : Cura by Dagoma. Le décalage Z du capteur est propre à chaque machine : règle-le avant.'),
    dict(nom='Bresser Raptor', marque='Bresser', x=100, y=105, z=100, retraction=3, confiance=A_VERIFIER,
         note='Dimensions : fiche du vendeur. Même famille que la WEEDO TINA2.'),
    dict(nom='EasyThreeD K10', marque='EasyThreeD', x=100, y=100, z=100, retraction=4.5, vitesse_retraction=40, vitesse=40,
         vitesse_z=5, acceleration=500, matieres='Generic PLA @System;Generic TPU @System', confiance=UNE,
         note="Manuel du fabricant et réglages d'usine relus dans son fichier d'exemple (MoheyElbaz, licence MIT). PLA et TPU seulement.",
         depart='''G90
M82
M104 S[nozzle_temperature_initial_layer]
G28
M109 S[nozzle_temperature_initial_layer]
G92 E0
; purge le long du bord avant
G1 X10 Y2 Z0.3 F1200
G1 X90 Y2 E9 F600
G1 X90 Y3.5 F1200
G1 X10 Y3.5 E18 F600
G92 E0
G1 Z1.0 F600''', fin='''G91
G1 E-1 F300
G1 Z5 F600
G90
M104 S0
M107
G1 X0 Y95 F2000
M84''', absolue=True),
    dict(nom='QIDI X-one2', marque='QIDI', x=150, y=150, z=145, retraction=1, confiance=UNE,
         note="Dimensions et G-code : logiciel d'origine QIDI, relevés par un utilisateur (jpstanley, 2018).",
         depart='''G92 A0 B0
G28
G1 X0 Y0 Z50 F3600
M140 S[bed_temperature_initial_layer_single]
M104 S[nozzle_temperature_initial_layer] T0
M190 S[bed_temperature_initial_layer_single]
M109 S[nozzle_temperature_initial_layer] T0
G92 E0
G92 A0 B0
G0 X0 Y4 Z0.3 F3600
G1 X150 Y5 F2400
G1 X5 A14 F2400
G1 X5 F2400
G92 A0 B0
G92 E0''', fin='''M104 S0
M140 S0
G92 E0
G1 Z145 F900
G28 X0 Y0
M84''', absolue=True),
]


def lire(p): return json.load(open(p, encoding='utf-8'))


def ecrire(p, d):
    open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent=4) + '\n')


base_m = lire(os.path.join(MD, MODELE + '.json')); base = lire(os.path.join(MD, 'Dagoma DiscoEasy200 0.4 nozzle.json'))
nouveaux = []
for a in AJOUTS:
    nom = a['nom']; profil = nom + ' 0.4 nozzle'
    if os.path.exists(os.path.join(MD, profil + '.json')): continue
    m = copy.deepcopy(base_m)
    m.update(name=nom, family=a['marque'], model_id='apslicer-' + re.sub(r'[^a-z0-9]+', '-', nom.lower()).strip('-'), bed_model='', bed_texture='')
    if 'matieres' in a: m['default_materials'] = a['matieres']
    d = copy.deepcopy(base); d.pop('setting_id', None)
    d.update(name=profil, printer_model=nom, printable_height=str(a['z']),
             printable_area=['0x0', f"{a['x']}x0", f"{a['x']}x{a['y']}", f"0x{a['y']}"],
             printer_notes=f"APslicer - {a['note']} Confiance : {a['confiance']}. Vérifie la 1re couche et la rétraction avant une longue impression.")
    d['retraction_length'] = [f"{a['retraction']:g}"] * len(d['retraction_length'])
    d['retraction_speed'] = [f"{a.get('vitesse_retraction', 40)}"] * len(d['retraction_speed'])
    for cle, v in (('machine_max_speed_x', 'vitesse'), ('machine_max_speed_y', 'vitesse'), ('machine_max_speed_z', 'vitesse_z'),
                   ('machine_max_acceleration_x', 'acceleration'), ('machine_max_acceleration_y', 'acceleration'),
                   ('machine_max_acceleration_extruding', 'acceleration')):
        if v in a: d[cle] = [str(a[v])] * len(d[cle])
        elif cle.startswith('machine_max') and 'depart' not in a: d.pop(cle, None)  # pas de source : limites communes
    if 'depart' in a: d['machine_start_gcode'] = a['depart']; d['machine_end_gcode'] = a['fin']
    if a['y'] < 115 and 'depart' not in a: d['machine_start_gcode'] = d['machine_start_gcode'].replace('Y110', f"Y{a['y'] - 10}")
    if a.get('absolue'):
        d['use_relative_e_distances'] = '0'; d['before_layer_change_gcode'] = ';BEFORE_LAYER_CHANGE\n;[layer_z]\n'
    ecrire(os.path.join(MD, nom + '.json'), m); ecrire(os.path.join(MD, profil + '.json'), d)
    nouveaux.append(profil)
if nouveaux:
    for f in os.listdir(PD):
        p = os.path.join(PD, f); d = lire(p)
        if MODELE + ' 0.4 nozzle' in d.get('compatible_printers', []):
            brut = open(p, encoding='utf-8').read()
            d['compatible_printers'] = sorted(set(d['compatible_printers']) | set(nouveaux))
            open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent='\t' if '\n\t"' in brut else 4) + ('\n' if brut.endswith('\n') else ''))

# Machines sans plateau chauffant
sans = {x.lower() for x in lire(os.path.join(ICI, 'sans_plateau.json'))['modeles']}
n = 0
for f in os.listdir(MD):
    p = os.path.join(MD, f); brut = open(p, encoding='utf-8').read(); d = json.loads(brut)
    if d.get('instantiation') != 'true' or d.get('printer_model', '').replace(' Klipper', '').lower() not in sans: continue
    s = d.get('machine_start_gcode', '')
    t = re.sub(r'(?m)^[ \t]*M(?:190|140)\b[^\n]*\n?', '', s)
    # « M140 S0 » : le slicer voit que le plateau est géré et n'ajoute pas lui-même d'attente
    t = 'M140 S0 ; pas de plateau chauffant\n' + t
    if s == t or s.startswith('M140 S0 ; pas de plateau'): continue
    d['machine_start_gcode'] = t
    open(p, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent='\t' if '\n\t"' in brut else 4) + ('\n' if brut.endswith('\n') else ''))
    n += 1
print('imprimantes ajoutées :', nouveaux, '; départs sans attente du plateau :', n)
