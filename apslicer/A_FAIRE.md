> **Décision d'Antho (12/12, 10h42)** : APslicer 2 (branche apslicer-2) est maintenant la version principale. Toutes les fonctionnalités vont uniquement dedans. La 1.x (main) est oubliée pour le moment. Quand APslicer 2 sera fini, on le mettra sur main, puis la branche apslicer-2 sera supprimée ou gardée en privé.

# APslicer — liste des choses à faire

Journal relu à chaque étape. On coche quand c'est fini et vérifié sur de vraies captures.

## APslicer 2 (branche apslicer-2, copie de la 1.2.0)
- [x] Une image pour chaque imprimante (2 136/2 136) : photos libres ou des slicers, sinon illustration originale marquée « Illustration » (`apslicer/illustrations.py`, liste dans `apslicer/photos/ILLUSTRATIONS.md`).
- [x] Réglages croisés entre slicers (rétraction, vitesses et accélérations maximales), purge adaptée au plateau, note de confiance par imprimante, garde-fous finaux (`apslicer/garde_fous.py`).
- [x] Test automatique de découpe de toutes les imprimantes sur GitHub (`apslicer/test_decoupe.py`) : 2 295/2 295 (4 exceptions du fabricant vérifiées).
- [x] Menu Aide : Faire évoluer APslicer, Demander une imprimante manquante, Signaler un problème (pages GitHub).
- [x] Version de test Windows rapide (`.github/workflows/apslicer_windows_rapide.yml`).
- [x] Import des réglages PrusaSlicer / SuperSlicer (.ini) et Cura (.curaprofile) dans Fichier > Importer > Importer des configurations (Orca, Bambu, Creality : déjà au bon format). À tester.
- [x] Onglet Modèles (Printables, Thingiverse, Cults3D, MakerWorld) : lien direct vers un fichier ou fichier arrivé dans Téléchargements → importé sur le plateau. À tester.
- [x] Wi-Fi + câble : les deux adresses dans le champ de l'imprimante, séparées par « ; » ; la première qui répond est utilisée. À tester.
- [x] Assistant de premier démarrage et bibliothèque d'imprimantes avec recherche (assistant existant, champ « Rechercher » dans la sélection des imprimantes).
- [ ] Outils d'Orca + Creality Print + Bambu Studio réunis sans doublon.
- [x] Interface simple façon PrusaSlicer (plateau en grand, un panneau à droite, réglages en page entière).
- [x] Couleurs du texte et du fond (Paramètres > Apparence : couleur du texte, couleur du fond).
- [x] Pages de réglages façon PrusaSlicer (seulement les réglages imprimante / filament / impression).
- [ ] Tous les réglages de tous les slicers réunis (Orca, PrusaSlicer, Creality Print, Bambu Studio, Cura), sans doublon.
- [ ] Menus clic droit, curseur des couches, résumé de l'aperçu : combiner le meilleur de chaque slicer.
- [ ] Remplacer peu à peu les illustrations par des photos libres (chaque nuit) et les photos prises par Antho.

## En cours
- [ ] Version 1.2.0 : compilation en cours, puis captures, puis publication (Antho clique « Publier la version »).

## Ordre de priorité
1. [ ] **Tester la 1.2.0** sur la Creality K1 Max (avec le testeur) et noter chaque bug. — 1 jour
2. [ ] **Réglages vérifiés pour TOUTES les imprimantes** (règle obligatoire : les gens ouvrent APslicer et impriment, sans rien régler). On compare avec tous les slicers existants (Orca, PrusaSlicer, Cura, Creality Print, Bambu, Elegoo, Anycubic, QIDI, SuperSlicer, MatterControl, Kiri:Moto) et les firmwares (Marlin, Klipper).
   - [x] Outil de vérification `apslicer/verifier_imprimantes.py` (2 295 profils vérifiés en 2 secondes).
   - [x] Ligne de purge au départ pour les profils qui n'en ont pas, adaptée à la taille du plateau (aussi les petits plateaux et les delta).
   - [x] G-code de départ sans mise à zéro (G28) : corrigé (G28 ajouté) ; restent CaribouIDEX ×3 et Liquid, qui gardent le G-code du fabricant (firmware RepRap : mise à zéro faite par la machine / G32).
   - [x] 16 imprimantes où les slicers ne donnent pas la même taille de plateau : vérifiées (fiche fabricant quand elle existe, sinon taille sûre).
   - [ ] Reprendre aussi la vitesse, l'accélération, la rétraction et le type d'extrudeur (direct ou bowden) depuis le meilleur slicer, pas seulement la taille.
   - [ ] 229 profils connus seulement par le firmware et 144 seulement par recherche web : chercher une 2e source sûre, sinon les marquer « à vérifier ».
   - [ ] Test automatique : APslicer tranche un cube pour chaque imprimante et vérifie que tout reste dans le plateau, que la chauffe est faite avant d'imprimer et qu'il n'y a aucune erreur.
3. [ ] **Corriger les bugs** trouvés pendant le test. — selon les bugs
4. [x] **Couleurs du texte et du fond** au choix (la couleur du plateau est déjà faite). — court
5. [ ] **Importer les profils** de PrusaSlicer, Cura, Creality Print, Bambu Studio, adaptés automatiquement. — moyen
6. [ ] **Plus de plateaux et d'images d'origine** (sources libres, réponses des fabricants). — en continu
7. [ ] **Page d'accueil** refaite, simple et claire. — moyen
8. [ ] **Onglet « Modèles »** : Printables, Thingiverse, Cults, MakerWorld, téléchargement direct sur le plateau. — long
9. [ ] **Réseau** : Wi-Fi + câble (RJ45) avec bascule automatique, réglages réseau. — long, à tester avec de vraies imprimantes
10. [ ] **Corriger les plaintes connues** des utilisateurs d'Orca et de PrusaSlicer. — en continu
11. [ ] **Microsoft Store** (gratuit, open source ; Linux aussi ; Mac à la fin) : textes, captures, règles de confidentialité, paquet. — seulement après les tests
12. [ ] Tester la CR-X Pro plus tard.

## Petites choses à ne pas oublier
- [ ] Étiquettes vides v1.0.1 et v1.1.0 sur GitHub (à effacer si Antho le demande).
- [ ] Remplir « About » sur la page GitHub (description) — à faire par Antho, Claude n'a pas le droit.
- [ ] Vérifier que le script de captures trouve bien le menu des catégories.
- [ ] Réponses des fabricants (MatterHackers, Wanhao, Tronxy, Modix) pour les images.

## Fait
- [x] Nom et logo APslicer partout, logo en haut au milieu.
- [x] Couleur d'accent sur les icônes, le « 01 » et la barre d'infos.
- [x] Nom du plateau caché par défaut (avec option).
- [x] Menu Simple / Avancé / Expert, catégories en menu déroulant, panneau plus large.
- [x] Couleur du plateau au choix.
- [x] Page GitHub en français + anglais.
- [x] Prix 0 € réglé sur le Microsoft Store (rien envoyé).

## Direction de l'interface (Antho, 11/12)
- Le plateau en grand, avec UN seul panneau de réglages à droite (comme PrusaSlicer). Plus de liste Qualité / Solidité / Supports à gauche comme dans Orca.
- Les réglages détaillés (impression, filament, imprimante) dans une page entière, comme PrusaSlicer : le plateau disparaît, tout est clair, et ça s'adapte à l'imprimante choisie. Avec l'identité APslicer.
- Les outils (déplacer, tourner, couper, peindre les supports…) : mélange d'Orca (outils collés au plateau), Creality Print et Bambu Studio. Un seul outil quand ils font la même chose ; on ajoute tous ceux qui sont différents ou en plus.
- Pas de fenêtres pop-up. Des panneaux qu'on peut réduire ou ajouter.
- Maquettes ChatGPT : de bonnes idées, mais pas l'écran « Préparer » façon Orca (en bas à gauche). Ne pas copier bêtement : réfléchir aux menus et sous-menus.
- Dans Aide : « Faire évoluer APslicer » qui ouvre la page GitHub où les gens proposent des idées, des imprimantes, des corrections. Plus tard : lire ces propositions automatiquement et préparer les changements (avec l'accord d'Antho).
- Le prompt complet de ChatGPT est dans `apslicer/PROMPT_MAITRE.md`. On le suit après la 1.2.0, sur une copie, étape par étape. Première étape : l'audit, sans rien modifier.
