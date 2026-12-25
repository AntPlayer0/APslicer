# APslicer : plan vers la 4.0 (à relire à chaque reprise)

Mis à jour le 25/12/2026 à 23 h 20. ✅ fait et vu à l'écran · 🟡 codé, pas encore vu · ❌ à faire · ⏸️ plus tard

## Règles à ne jamais oublier
- Rien n'est rendu public (GitHub main, Microsoft Store) sans le « oui » d'Antho. Les versions de test restent privées.
- Rien sur les disques C, E, F, G. Fichiers sur I:\CLAUDE, logiciel dans D:\Program Files\APslicer.
- L'installateur demande un clic d'Antho (droits administrateur). Ne pas insister, le prévenir.
- Valeurs d'imprimantes : seulement avec une source sûre, sinon garder celles du fabricant.
- Chaque changement : textes dans les 22 langues, puis captures automatiques de toutes les langues.
- Toutes les fonctions doivent servir à tout le monde, pas seulement à lui. Tout gratuit, images libres de droit.
- Français simple et court avec lui. Pas d'autorisation à demander pour les choses courantes.

## Méthode
- Dépôt de travail : branche locale dev33 ; envoyée sur apslicer-2 (Windows, environ 75 min) et apslicer-langues (captures).
- Envoyer d'abord sur apslicer-langues : si Linux compile et que les images sont bonnes, envoyer sur apslicer-2.
- Captures sans reconstruire : numéro du run dans apslicer/langues_run.txt.
- Livraison : installateur coupé en morceaux de 24 Mo + .bat, dans I:\CLAUDE\APslicer_test_<version>.

## Version 3.3.6 (en construction : langues 51851103392, Windows 51851103489)
- 🟡 cloud rétabli sur les anciennes installations, flèches sans débordement, accueil avec raccourcis

## Version 3.3.7 (codée, à envoyer après la 3.3.6)
- 🟡 Peser ma bobine : neuve ou entamée, marque, poids de la bobine vide (82 marques, SpoolmanDB)
- 🟡 Onglet Communauté « À venir »
- 🟡 Bouton « i » dans la barre du haut : demandes et problèmes sur GitHub
- 🟡 Réglages : valeur plus près du nom, pointillés, listes assez larges
- 🟡 Outils du plateau : barre courte et centrée, flèches
- 🟡 Images dans la liste des imprimantes
- 🟡 Alerte et retrait des commandes cachées dans un projet 3MF
- 🟡 Archive piégée refusée (3MF, AMF), coordonnées impossibles refusées (STL, OBJ…)
- 🟡 Mise à jour : fichier vérifié par son empreinte SHA-256 avant installation ; mise à jour Linux réparée (elle prenait le mauvais fichier)

## Ensuite, dans cet ordre
1. ❌ Sécurité : relire tout ce qui ouvre un fichier (3MF, ZIP, STL, STEP, configurations), limites de taille,
   tests avec des fichiers piégés, reprendre les correctifs d'OrcaSlicer, empreinte SHA-256 publiée avec chaque
   téléchargement, vérification de la mise à jour avant installation.
2. ❌ Réglages de chaque imprimante : comparer à PrusaSlicer, Bambu Studio, Creality Print et Cura ; tranchage automatique
   d'un cube de 20 mm par imprimante et contrôle du G-code (chauffe, prise d'origine, limites, vitesse).
3. ❌ Klipper et Voron : lire les macros de l'imprimante connectée et prévenir avant l'impression si le G-code de départ
   appelle une macro absente (PRINT_START…), avec un bouton « départ universel ».
4. ❌ Imprimante modifiée avec des pièces d'une autre marque : ne montrer que les fonctions que la pièce permet.
5. ❌ Outils des autres slicers qui manquent encore (liste à comparer avec Bambu Studio, Creality Print, PrusaSlicer).
6. ❌ Mini-usine : éjection de la pièce plateau froid, file d'attente, répétition jusqu'à la fin de la bobine.
   Seulement pour les imprimantes où c'est sans danger ; jamais activé d'office.
7. ❌ Catégories trop longues en allemand, espagnol, ukrainien ; message de l'installateur encore en anglais.
8. ❌ À tester chez lui sur la K1 Max : filament restant, vidéo accélérée et son téléchargement.
9. ⏸️ Communauté complète (serveur, modération, connexion), IA, appli téléphone, Microsoft Store, contrôle à distance.
