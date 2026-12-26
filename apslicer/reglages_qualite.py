"""Qualité d'abord : réglages communs des imprimantes classiques (vendeur APslicer) alignés sur les profils des fabricants.

Sources comparées le 26/12/2026 (profils officiels, dépôts publics) :
- Creality Print (CrealityOfficial/CrealityPrint), CR-10, CR-20 Pro, Ender-3 V2, Ender-3 Max, Ender-5 Plus :
  paroi extérieure 25 à 50 mm/s, paroi intérieure 30 à 60, accélération 500, 1re couche 15 mm/s, patte d'éléphant 0,15 mm.
- PrusaSlicer (prusa3d/PrusaSlicer-settings-non-prusa-fff), Creality, BIQU, Elegoo, LNL3D : paroi extérieure 25 mm/s,
  parois 40, accélération 500, 1re couche 20 mm/s, patte d'éléphant 0,1 mm. Geeetech et Sovol : parois à 800, reste à 1000.
Avant : 60 / 80 mm/s à 1000 mm/s², 1re couche 45 mm/s, aucune correction de patte d'éléphant.
Les lignes droites de remplissage gardent leur vitesse : seuls les murs visibles et la 1re couche ralentissent.
usage : reglages_qualite.py <resources/profiles>"""
import json, os, sys

PROF = sys.argv[1]
VALEURS = {
    'outer_wall_speed': 40, 'inner_wall_speed': 60, 'outer_wall_acceleration': 500, 'inner_wall_acceleration': 500,
    'top_surface_acceleration': 500, 'initial_layer_speed': 20, 'initial_layer_infill_speed': 30, 'overhang_2_4_speed': 40, 'elefant_foot_compensation': '0.1',
}
# CoreXY rapides : elles gardent leur 1re couche (45 mm/s, sous les 60 de Creality K1) mais reçoivent la patte d'éléphant
RAPIDE = {'initial_layer_speed': 45, 'initial_layer_infill_speed': 60}


def ecrire(chemin, valeurs):
    with open(chemin, encoding='utf-8') as f: d = json.load(f)
    modele = d.get('default_acceleration') or d.get('outer_wall_speed')
    avant = json.dumps(d)
    for cle, v in valeurs.items():
        d[cle] = v if isinstance(v, str) else ([str(v)] * len(modele) if isinstance(modele, list) else str(v))
    if json.dumps(d) == avant: return 0
    with open(chemin, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=4); f.write('\n')
    return 1


dossier = os.path.join(PROF, 'APslicer', 'process')
n = ecrire(os.path.join(dossier, 'fdm_process_apslicer_common.json'), VALEURS)
n += sum(ecrire(os.path.join(dossier, f), RAPIDE) for f in sorted(os.listdir(dossier)) if 'Rapide' in f)
n += ecrire(os.path.join(PROF, 'BIQU', 'process', 'fdm_process_biqu_common.json'), {'elefant_foot_compensation': '0.1'})  # comme BIQU chez PrusaSlicer
# Même valeur que le profil officiel Creality Print de l'imprimante (0 chez nous, 0,15 chez Creality)
creality = os.path.join(PROF, 'Creality', 'process')
OFFICIEL = [f for f in sorted(os.listdir(creality)) if f.endswith('@Creality Ender3V2.json') or f.endswith('@Creality CR-6 0.4.json')
            or f == '0.20mm Standard @Creality Ender3V3SE 0.4.json']
n += sum(ecrire(os.path.join(creality, f), {'elefant_foot_compensation': '0.15'}) for f in OFFICIEL)
print(f'réglages de qualité : {n} profil(s) changé(s)')
