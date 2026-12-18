"""APslicer : accélération et jerk des Voron, donnés par le testeur Voron d'Antho (18/12/2026).
  - accélération : 5000 mm/s² au maximum (au lieu de 7000 à 20000 selon les réglages) ;
  - jerk : 5 partout (c'est aussi la valeur par défaut de Klipper, « square_corner_velocity: 5 »).
Seules les valeurs trop hautes sont baissées (rien n'est augmenté), donc l'imprimante va au plus aussi vite
qu'avant, en plus doux. Le numéro de version de la marque Voron augmente si un fichier change
(sinon les ordinateurs déjà installés ne rechargent pas les profils).
usage : voron_reglages.py <resources/profiles>"""
import json, os, re, sys

ACCEL_MAX = 5000
JERK = 5
MACHINE_ACCEL = ('machine_max_acceleration_x', 'machine_max_acceleration_y',
                 'machine_max_acceleration_extruding', 'machine_max_acceleration_travel')
MACHINE_JERK = ('machine_max_jerk_x', 'machine_max_jerk_y')


def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def corriger(data):
    change = False
    for cle, val in list(data.items()):
        if cle in MACHINE_ACCEL and isinstance(val, list):
            neuf = [str(ACCEL_MAX) if (nombre(x) or 0) > ACCEL_MAX else x for x in val]
            if neuf != val:
                data[cle] = neuf; change = True
        elif cle in MACHINE_JERK and isinstance(val, list):
            neuf = [str(JERK) if (nombre(x) or 0) > JERK else x for x in val]
            if neuf != val:
                data[cle] = neuf; change = True
        elif cle.endswith('_acceleration') and not cle.startswith('machine_') and isinstance(val, str):
            n = nombre(val)
            if n is not None and n > ACCEL_MAX:
                data[cle] = str(ACCEL_MAX); change = True
        elif cle.endswith('_jerk') and not cle.startswith('machine_') and isinstance(val, str):
            n = nombre(val)
            if n is not None and n > JERK:
                data[cle] = str(JERK); change = True
    return change


dest = sys.argv[1]
racine = os.path.join(dest, 'Voron')
total = 0
for sous in ('machine', 'process'):
    dossier = os.path.join(racine, sous)
    if not os.path.isdir(dossier):
        continue
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith('.json'):
            continue
        chemin = os.path.join(dossier, nom)
        with open(chemin, encoding='utf-8') as f:
            data = json.load(f)
        if corriger(data):
            with open(chemin, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
                f.write('\n')
            total += 1

if total:
    vendeur = os.path.join(dest, 'Voron.json')
    with open(vendeur, encoding='utf-8') as f:
        s = f.read()
    m = re.search(r'"version"\s*:\s*"(\d+)\.(\d+)\.(\d+)\.(\d+)"', s)
    if m:
        a, b, c, n = m.groups()
        s = s[:m.start()] + f'"version": "{a}.{b}.{c}.{int(n) + 1:0{len(n)}d}"' + s[m.end():]
        with open(vendeur, 'w', encoding='utf-8') as f:
            f.write(s)
print(f'Voron : {total} fichier(s) ajusté(s) (accélération {ACCEL_MAX} max, jerk {JERK})')
