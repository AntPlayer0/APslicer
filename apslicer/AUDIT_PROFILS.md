# Vérification des profils APslicer (nuit du 19 au 20/12/2026)

## Ce qui a été vérifié
- 73 marques, 3 515 imprimantes (2 314 créées par APslicer), 2 613 modèles, tous les filaments.
- Outil officiel OrcaSlicer (`orca_profile_tool.py check`) : 0 erreur, 0 avertissement.
- Chaque imprimante a un modèle et une buse valides → la suppression marche pour toutes.
- G-code de démarrage / fin : 0 variable inconnue, 0 ligne de purge APslicer hors du plateau, chauffe ajoutée automatiquement si le G-code n'en a pas.
- Rétraction, hauteur de Z-hop, diamètres de buse, tailles de plateau : aucune valeur folle.

## Ce qui a été corrigé
- Limites machine : plus envoyées à l'imprimante par défaut (le firmware garde les siennes). Les vitesses d'APslicer restent bridées par les limites du profil.
- Pause : bonne commande selon le firmware (Klipper `PAUSE`, RepRap `M226`, Repetier `@pause`) sur 1 227 imprimantes.
- Hauteurs de couche : 172 associations retirées (couche hors des limites de la machine ou plus grande que 80 % de la buse) ; 16 profils par défaut changés.
- Réglages « Rapide » : seulement pour les 95 CoreXY dont les vraies limites sont connues. Les 105 autres démarrent en « Standard » (accélération 1000, sûr partout).
- Filaments : températures fausses retirées (Anycubic ABS/ASA/PA/PC/PC-CF à 205–220 °C, Extrudr PLA plateau 110 °C) → elles reprennent celles du matériau générique.
- Nouvelle question à l'ajout et dans « Modifier » : G-code d'origine, universel ou le mien.

## Laissé tel quel (valeurs du fabricant)
- Voron : accélération 5000, jerk 5.
- 87 G-codes de fabricant qui sortent un peu du plateau (purge, essuyage) : voulu par le fabricant.
- MP Mini Delta, Airwolf Axiom : purge avant mise à zéro, voulu par le fabricant.
