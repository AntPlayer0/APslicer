# AntSlicer

AntSlicer = **OrcaSlicer** (libre et gratuit) + **toutes les imprimantes 3D** + **tous les filaments**, mis à jour tout seuls chaque semaine.

## Ce qu'il y a dedans

- **Toutes les fonctions d'OrcaSlicer** : réglages d'impression, de filament et d'imprimante, G-code de l'imprimante et du filament modifiables, multi-extrudeurs, calibrations, et pilotage en Wi-Fi des imprimantes qui le permettent (Klipper/Moonraker, OctoPrint, PrusaLink, Bambu Lab, Creality, Elegoo, Flashforge…).
- **1 457 imprimantes de 243 marques**, dont 987 qu'OrcaSlicer n'a pas : anciennes (Anet A8, Creality CR-X / CR-X Pro…), géantes (jusqu'à 2,5 m) et nouveautés.
- **Environ 2 200 filaments de 145 marques** (Prusament, Creality, Bambu Lab, SUNLU, eSUN, ROSA3D, Spectrum, Fiberlogy, Polymaker, colorFabb, filaments recyclés…), utilisables avec toutes les imprimantes.
- Le catalogue complet : `antslicer/catalogue/Catalogue_imprimantes_3D.html`.

## Comment ça se met à jour

Chaque lundi, le robot `AntSlicer - mise a jour automatique` :

1. reprend la dernière version d'OrcaSlicer ;
2. récupère les imprimantes et les filaments de 11 slicers : OrcaSlicer, Bambu Studio, Creality Print, ElegooSlicer, Anycubic Slicer Next, QIDI Studio, PrusaSlicer, SuperSlicer, Cura, MatterControl et Kiri:Moto. Une nouvelle imprimante sortie chez un fabricant arrive donc toute seule ;
3. vérifie tout avec les outils officiels d'OrcaSlicer, y compris un vrai tranchage ;
4. remet la marque AntSlicer (nom, logo, couleur) ;
5. lance la compilation Windows / Linux / Mac, puis publie la nouvelle version.

Au lancement, AntSlicer regarde les versions publiées ici et propose la mise à jour.

## Ajouter une imprimante à la main

Ajoute une ligne dans `antslicer/liste_manuelle.csv` (marque, modèle, taille, type, firmware), puis lance le robot à la main (onglet Actions > « AntSlicer - mise a jour automatique » > Run workflow).

## Licence

AntSlicer est un dérivé d'OrcaSlicer : licence **AGPL-3.0**. Le code source doit rester disponible pour tous ceux qui reçoivent le logiciel.
Profils repris de PrusaSlicer, SuperSlicer, Creality Print, ElegooSlicer, Anycubic Slicer Next, QIDI Studio, Bambu Studio (AGPL-3.0), Cura (LGPL-3.0), MatterControl (BSD) et Kiri:Moto (MIT).
