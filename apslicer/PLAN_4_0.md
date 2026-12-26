# APslicer : plan vers la 4.0 (à relire à chaque reprise)

Mis à jour le 26/12/2026 à 15 h. ✅ fait et vu à l'écran · 🟡 codé, pas encore vu · ❌ à faire · ⏸️ plus tard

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
- Décision d'Antho (26/12) : comme d'habitude. Windows (apslicer-2) pour ses essais, et Linux (apslicer-langues) en même temps
  pour les contrôles : captures de toutes les langues, test de découpe. Mac et Linux publics : à la fin, une fois Windows validé.
- Captures sans reconstruire : numéro du run dans apslicer/langues_run.txt.
- Livraison : installateur coupé en morceaux de 24 Mo + .bat, dans I:\CLAUDE\APslicer_test_<version>.

## Version 3.3.6 (en construction : langues 51851103392, Windows 51851103489)
- 🟡 cloud rétabli sur les anciennes installations, flèches sans débordement, accueil avec raccourcis

## Version 3.4.2 (à construire avec les prochains retours, pour économiser)
- 🟡 Onglets sur le côté : icônes centrées, noms avec une petite marge
- 🟡 Fenêtre du G-code : numéros de ligne et ligne en cours à la couleur principale
- 🟡 Nom du projet jamais enregistré gardé en haut quand l'affichage change

## Oublis retrouvés en relisant les demandes depuis le 07/12 (26/12, 21 h)
- ❌ Guide de connexion à l'imprimante avec images et flèches (« c'est là qu'il faut cliquer ») : vérifier et compléter
- ❌ Remplacer peu à peu les illustrations d'imprimantes par de vraies photos libres ; réponses de MatterHackers, Wanhao, Tronxy, Modix
- ❌ Réunir ce qui manque des autres slicers : menus clic droit, curseur des couches, résumé de l'aperçu, sans doublon

## Version 3.4.1 (Linux réussi, projet gardé et aperçu compact VUS sur les captures, test de découpe 3503/3531 ; retours d'Antho sur la 3.3.10, 26/12 à 19 h 13, photos sur un portable 15 pouces)
- 🟡 Aperçu étouffé sur petit écran : le modèle doit rester visible. Mêmes informations, mais compactes ; s'adapter à la taille de la
  fenêtre (10 à 27 pouces) ; le cadre du G-code doit aussi se redimensionner et se replier
- 🟡 Prises pour redimensionner : à la couleur principale, bien visibles ; elles se bloquent après un moment (corrigé en 3.4.0 ? à vérifier)
- 🟡 Barre d'onglets aussi à gauche ou à droite, collée contre le panneau des réglages quand il est du même côté (pas derrière)
- 🟡 Outils de la barre : bouton « Modifier » ; déplacer les outils en les glissant, comme de vraies icônes ; garder l'autre fenêtre
- 🟡 Icônes à côté du plateau : les cacher (œil) ou les mettre à droite, à gauche, au-dessus ou en dessous
- 🟡 Passage du sombre au clair : « Supports », « Remplissage », « Bordure » presque invisibles, traits noirs autour de « Découper » ;
  pointillés trop pâles en clair. Vérifier clair et sombre avec toutes les couleurs
- 🟡 Liste des filaments : au-delà de 5, faire défiler dans son cadre, comme pour les imprimantes ; la liste des objets reste utilisable
- 🟡 Coche de « Découpe terminée » à la couleur principale (corrigé en 3.4.0 ? à vérifier)
- ❌ « Préparer » long à s'afficher la première fois : mesurer
- ✅ ~~Il aime : la barre d'outils au-dessus du plateau, Découper et Exporter qui remontent quand le panneau est replié~~

## Version 3.4.0 (à venir)
- 🟡 GRAVE, trouvé en testant la 3.3.10 : changer le contraste, les couleurs, la police, la langue ou la place des onglets vidait le
  projet non enregistré. Il est maintenant mis de côté puis rouvert (même nom, toujours marqué « non enregistré »)
- 🟡 Résumé de l'aperçu : le coin ne répondait pas à la souris ; prise plus grande et plus visible
- 🟡 Aperçu et vue 3D : curseurs, yeux et petites images suivent la couleur principale (ils restaient orange)
- 🟡 Mode sombre : icônes fines, « Expert » et numéros de couche éclaircis si la couleur choisie est trop foncée
- 🟡 « Éditer » : « Rétablir par défaut » remet aussi le panneau et la barre d'onglets ; liste des onglets sans défilement
- 🟡 « Simple / Avancé / Expert » : cadre à la taille du texte (russe + police dyslexie)

## Version 3.3.10 (commencée ; à construire avec les prochains retours d'Antho, pour économiser)
- ✅ Bouton « Éditer » à côté de Paramètres (idée d'Antho) : ordre des onglets et des imprimantes en glissant, œil pour cacher un onglet,
  choix des outils de la barre, côté du panneau, barre d'onglets en haut ou en bas ; tout de suite, sans fermer la fenêtre
- ✅ Barre d'outils : tirer une flèche (curseur ↔) pour l'élargir ou la réduire ; taille retenue
- 🟡 Aperçu : le résumé (durée, grammes) s'agrandit ou se réduit par son coin en bas à gauche ; taille retenue
- ✅ Mode sombre : outils grisés, catégories de gauche, pointillés, traits et bords plus clairs ; plus de voile blanc au survol avec le contraste
- ❌ « Éditer », étape 2 : déplacer directement dans l'interface (barres à gauche ou à droite, outils à côté du plateau), ordre des
  imprimantes dans l'onglet Appareil, ordre des filaments
- 🟡 « Peser ma bobine » et les autres boutons des pages de réglages : jamais plus petits que leur texte

- 🟡 Ender-3 V2, CR-6 SE et Ender-3 V3 SE : patte d'éléphant 0,15 comme chez Creality (elle était à 0)
- Comparaison avec Creality Print (`comparer_officiel.py`, 26/12) : 43 modèles communs ; les 29 autres que ceux ci-dessous sont identiques
  ou presque. 14 modèles plus anciens viennent d'OrcaSlicer et diffèrent (CR-10 SE, CR-6 SE, CR-M4, Ender-3, S1, S1 Plus, S1 Pro, V2, V3,
  V3 KE, V3 Plus, V3 SE, Ender-5 Plus, Ender-5 S1) : les deux versions sont valables, ne pas changer sans essai réel
- 🟡 (3.4.0, 26/12 au soir) Réglages officiels Creality (`reglages_creality.py`) : CR-30, Ender-3 V3 Mega et V3 Neo, GS-01 à 04, mBox, Z2,
  K1C 2025, K1 Max 2025 : 77 réglages, 9 tailles de buse en plus, SPARKX i8 ajouté. Le Sermoon D3 Pro y était déjà. Test de découpe avec
  l'option `filtre` (tous les réglages de ces imprimantes)
- ❌ Creality K3 : 4 têtes avec des réglages différents selon la tête, à faire à part
- ❌ Ensuite, même comparaison avec PrusaSlicer, Bambu Studio et les autres fabricants
- Essais réels sur la K1 Max : dimanche 27 ou lundi 28 (Antho est chez ses grands-parents d'ici là). Cube 20 mm : photos du bas et d'un coin

## Version 3.3.9 (Windows et Linux réussis, livrée sur I:\CLAUDE\APslicer_test_3.3.9 le 26/12 à 15 h, à tester à l'écran)
- Contrôle complet (run 51956040007) : 3493/3521 (99,2 %) ; les 53 Klipper sans plateau sont réglées. Restent 28 : KINARB (14),
  Snapmaker U1 et Prusa INDX (7), Kobra 3 (4), Ginger (3)
- À vérifier à l'écran : contraste renforcé en mode sombre (les captures Linux restent en clair, donc pas encore vu)
- 🟡 53 imprimantes Klipper sans plateau chauffant : la demande de chauffe du plateau est enfin retirée (elle ne l'était que hors Klipper)
- 🟡 Espace plus grand entre le nom d'un réglage et sa case ; cadre « Variante », recherche et « Peser ma bobine » entiers en grand texte
- 🟡 Linux : police dyslexie affichée partout (elle ne marchait que dans la vue 3D)
- 🟡 Barre d'outils : plus aucun outil coupé par une flèche ; chaque clic montre une page d'outils entiers
- 🟡 Contraste renforcé vraiment visible en mode sombre (fonds presque noirs, titres clairs)
- 🟡 QUALITÉ D'ABORD (règle d'Antho, 26/12) : 2 320 variantes sans profil officiel allaient plus vite que chez les fabricants et sans
  correction de patte d'éléphant. Alignées sur Creality Print et PrusaSlicer (`reglages_qualite.py`, sources dedans) :
  mur extérieur 40 mm/s, intérieur 60, accélération des murs 500, 1re couche 20, patte d'éléphant 0,1 ; remplissage inchangé
- ✅ ~~K1 Max comparée au profil officiel Creality Print : identique (vitesses, accélérations, patte d'éléphant 0,15)~~
- ❌ Coins gonflés ou « pincés » : dépend du « Pressure Advance » (anticipation de la pression dans la buse), propre à chaque machine et
  filament, impossible à deviner : préparer un guide de calibration simple, étape par étape
- ❌ WEMAKE3D : patte d'éléphant de 1 mm dans le profil du fabricant, sans doute une erreur ; vérifier avant de toucher
- ❌ Comparer automatiquement chaque imprimante au profil officiel (Creality Print, PrusaSlicer, Bambu…) et noter le niveau de confiance
- ✅ ~~GitHub : README, sécurité, contribution, formulaires et étiquettes en français et en anglais (en ligne)~~
- ❌ Notes de la version 3.2.0 : l'anglais complet n'a pas pu être ajouté (Claude n'a pas le droit de modifier une version publiée)
- Contrôle du 26/12 (run 51934770378) : 3440/3521 imprimantes sans problème ; restent ces 53, KINARB (14), Snapmaker U1 et INDX (7),
  Kobra 3 (4), Ginger (3)

## Version 3.3.8 (installée et testée chez Antho et à l’écran le 26/12)
- ✅ Accessibilité : police pour la dyslexie, police plus lisible, taille du texte, contraste, daltonisme (Paramètres > Général)
- ✅ Bouton « Partager mes réglages » (sans adresse, clés ni mots de passe) ; une clé remplace le crayon « imprimante modifiée »
- ✅ Bug vu chez Antho : passer d'Imprimantes à Filaments gardait les réglages de l'autre page. Corrigé
- ✅ Image générique sur sa « CR-X Pro v2 » : l'image est maintenant trouvée d'après le nom
- ✅ Nom d'un réglage qui touchait la case à cocher (capture d'Antho) : il passe à la ligne plus tôt, partout. À vérifier page par page
- ✅ « argent/kg » remplacé par « €/kg »

## Version 3.3.7 (installée et testée à l'écran chez Antho le 26/12)
- ✅ ~~Peser ma bobine : neuve ou entamée, marque, poids de la bobine vide (82 marques, SpoolmanDB)~~
- ✅ ~~Onglet Communauté « À venir »~~
- ✅ ~~Bouton « i » dans la barre du haut : demandes et problèmes sur GitHub~~
- ✅ ~~Réglages : valeur plus près du nom, pointillés, listes assez larges~~
- ✅ ~~Outils du plateau : barre courte et centrée, flèches~~
- 🟡 Images dans la liste des imprimantes
- 🟡 Alerte et retrait des commandes cachées dans un projet 3MF
- 🟡 Archive piégée refusée (3MF, AMF), coordonnées impossibles refusées (STL, OBJ…)
- 🟡 Mise à jour : fichier vérifié par son empreinte SHA-256 avant installation ; mise à jour Linux réparée (elle prenait le mauvais fichier)

## Aussi dans la 3.3.7
- ✅ ~~Creality Cloud : l'onglet Modèles ouvrait une page 404, il ouvre maintenant l'accueil~~
- 🟡 Téléchargement de plusieurs pièces : « une plaque par pièce » ou « toutes ensemble » (rangement automatique)
- 🟡 Liens « Ouvrir dans… » d'un navigateur : APslicer répond quand le logiciel demandé n'est pas installé (Windows ; à tester chez Antho)

## Toutes les imprimantes (nuit du 25 au 26/12) — règle : ce qui est demandé pour une machine vaut pour TOUTES
- Test automatique (apslicer/test_decoupe.py, toutes marques) : un cube, puis un pont avec supports, G-code relu ligne par ligne.
  1er passage 3208/3515 sans problème ; 3e passage 3458/3515. Durée médiane du cube de 20 mm : 15 min 30.
- 🟡 Supports : un pont restait sans support sur certaines marques (deux options cachées), grosses buses, tête 2 vide : corrigé
- 🟡 Réglage par défaut inexistant ou trop épais pour la buse (96 imprimantes) : corrigé
- 🟡 Message « réglages non confirmés » (une fois par modèle) ; KINARB : pas de mise à zéro dans le fichier du fabricant, signalé
- 🟡 CR-X : trouvée dans Cura (taille, accélération et à-coups confirmés) ; son changement de filament à 2 couleurs
  (sortir 98 mm, entrer 93 mm) à comparer avec sa tête modifiée, chez lui
- 🟡 Formulaire GitHub « Partager mes réglages » : photo et vidéo obligatoires (visible à la prochaine publication)
- ❌ Reste : refaire le test avec le nouveau logiciel (limites élargies : Creality K2, SPARKX i7, SeeMeCNC 500) ;
  Snapmaker U1 et Prusa CORE One INDX (8) non testables ainsi ; Anycubic Kobra 3 : zone interdite trop large au test ;
  Ginger (granulés, buse 3 mm et plus) sans supports ; Prusa MINI buse 0,25 : couche 0,20 un peu épaisse
- ❌ Imprimantes vues par Antho et absentes : Raise3D Pro2, XYZ da Vinci miniMaker, EasyThreed K10 (chercher une source sûre) ;
  3D Systems Cube / CubeX et Tiertime UP Box (format fermé, vérifier si c'est possible)
- ❌ Questions du début (« ton imprimante est modifiée ? ») à rendre plus claires
- Journal sur I: : seulement avec une livraison, pour ne pas demander d'accord à Antho à chaque fois. Le reste : ce fichier.

## Rythme (l'utilisation de la semaine repart le vendredi à 14 h)
- Le 25/12 à 23 h 40 : 24 % déjà pris en 10 h. Rester vers 11 % par jour : grouper les changements, une seule construction
  à la fois, ne relire que les fichiers utiles, attendre une construction sans la surveiller.
- Quand un point est vu à l'écran et validé : le passer en ✅ et le barrer (~~texte~~).

## Ajouts demandés le 25/12 au soir
- ❌ Modèle plus grand que le plateau : vérifier que la réduction proposée est claire (taille d'origine, taille réduite)
- ❌ Bande de purge dessinée par la machine (K1 Max : environ 2,5 cm à gauche, à mesurer chez lui) : réglage simple
  « bord réservé » en mm (gauche, droite, avant, arrière) qui remplit la zone exclue du plateau et guide le rangement
- ❌ Relever les plaintes fréquentes sur les autres slicers (GitHub, forums) et vérifier qu'APslicer les évite
- ❌ Aide pour débutants : son beau-père bloque sur des choses simples
- ⏸️ Microsoft Store : après validation de la version finale

## Contrôle de TOUTES les imprimantes (nuit du 25 au 26/12)
- ✅ `test_decoupe.py` passe maintenant sur les 3 515 imprimantes (73 marques) : cube + pont avec supports.
  Départ : 3 208 bonnes (91 %). Le 26/12 à 1 h 12 : 3 468 (98,7 %), et 19 de plus attendues avec la version compilée.
  `gh workflow run apslicer_test_decoupe.yml --ref apslicer-reprise -f run_id=<run avec une version Linux>`
- Corrigé partout : ponts laissés sans support (Anycubic, SeeMeCNC, TwoTrees…), pointes trop fines sur grosses buses,
  réglage par défaut absent ou trop épais, extrusion relative sans remise à zéro, support demandé sur la 2e tête.
- 🟡 Bornes agrandies dans le logiciel (Creality K2, SPARKX i7, SeeMeCNC 2 m) : à revérifier avec la version 3.3.7 compilée
- 🟡 (3.3.8) Machines sans plateau chauffant : 121 réglages demandaient d'attendre un plateau qui ne chauffe pas (blocage possible).
  Corrigé d'après Cura et Dagoma (`sans_plateau.json`). Le logiciel est corrigé aussi pour la 2e couche (Klipper) : à compiler,
  puis relancer le test ; 53 erreurs « plateau » attendues tant que la nouvelle version Linux n'est pas utilisée.
- ❌ KINARB : le départ du fabricant n'a pas de G28 ; la personne est prévenue. Chercher le vrai fichier
- ❌ Snapmaker U1 et Prusa INDX : le test en ligne de commande s'arrête ; vérifier dans la vraie fenêtre
- ❌ Anycubic Kobra 3 : zone interdite tout autour du plateau, voir si le test est trop sévère
- ❌ Cube de 20 mm : 15 min en général ; regarder les 1 % au-dessus de 37 min
- ❌ 562 imprimantes sans source sûre : message affiché ; chercher une 2e source, une par une

## Accessibilité (demandé le 26/12, à faire dans la 3.3.8, avant la communauté)
- ❌ Paramètres > Accessibilité, appliqué tout de suite :
  - mode dyslexie : police adaptée et libre (ex. OpenDyslexic, vérifier sa licence et les langues couvertes), lettres et lignes plus espacées ;
  - texte plus grand (myopie), contraste renforcé ;
  - daltonisme : couleurs adaptées aux trois formes courantes, partout où une couleur porte un sens (mur d'imprimantes,
    aperçu, erreurs), et toujours un mot ou une icône en plus de la couleur ;
  - utilisable au clavier. À vérifier avec les captures de toutes les langues.

## Communauté : cahier des charges d'Antho (26/12). Serveur prêté par son beau-père, à préparer avec lui
- Compte : un seul, le plus simple possible. À vérifier : le cloud actuel de l'accueil est celui d'Orca, il ne nous appartient pas.
- Connexion, au choix : compte APslicer, Google ou GitHub. Double vérification réglable dans les Paramètres : application
  de codes (gratuit, le plus sûr) + codes de secours ; mail possible mais plus faible ; SMS payant à l'envoi, donc pas au début.
  Exiger la double vérification pour les modérateurs. Mot de passe jamais gardé en clair.
- Bouton « Partager » près de l'image et du nom de l'imprimante (à la place de l'ancien crayon ; vérifier le crayon encore
  visible dans la barre « Imprimante » sur les captures). Au clic : partager quoi ? Imprimante / Impression / Filament / Tout.
  Sans compte : proposer d'en créer un. Puis fiche : titre*, photo*, vidéo*, d'origine ou modifiée* (questions à choix,
  « Autre » avec texte), description facultative mais recommandée.
  ÉTAPE 1 SANS SERVEUR (3.3.8) : le bouton prépare le fichier des réglages (sans données personnelles : adresse IP,
  clés, mots de passe) et ouvre le formulaire GitHub « Partager mes réglages » déjà rempli.
- L'interface ne doit pas ressembler à WhatsApp : style propre à APslicer. Traduite partout, adaptée aux petits écrans,
  panneaux que l'on peut agrandir ou réduire.
- Partage de réglages : photo et vidéo obligatoires (étoile rouge). Contrôle automatique des valeurs (températures, vitesses,
  G-code, aucune commande cachée), essai de découpe, puis validation humaine avant d'être visible. Un détecteur d'images IA
  n'est pas fiable : demander une vidéo continue de la machine avec un code du jour écrit sur un papier.
- Profils façon YouTube : photo, bannière, chaîne. Apparence modifiable. Interface propre à APslicer.
- Messages et groupes façon WhatsApp (pas de serveurs façon Discord).
- Modifier un message : libre tant que personne n'a répondu ; après une réponse, encore 1 minute. Suppression possible.
- Bloquer, signaler, refuser les invitations de groupe, masquer des contenus. Modération des insultes par défaut.
- Ajouts du 26/12, 16 h 40 :
  - Versions : après la 3.3.10, on passe à la 3.4.0 puis 3.4.1… (tests de la communauté compris ; plusieurs comptes d'essai)
  - Compte : pseudo au choix, modifiable ; suppression du compte dans les Paramètres (données effacées), export de ses données
  - Amis : on entre l'identifiant de la personne, elle reçoit une demande et accepte. Personne n'est ajouté à un groupe sans son accord
  - Groupes : administrateur, modérateurs désignés, expulser, bannir, réglages de sécurité du groupe
  - Sujet : impression 3D et ce qui s'y rapporte. Hors-sujet : rappel poli, pas de blocage dur ; orienter vers le Discord d'Antho
  - Contenu sexuel ou pornographique : interdit, contrôlé, signalable. Liens partagés autorisés mais vérifiés
  - Taille maximale des fichiers : à fixer selon la place du serveur du beau-père
- Sécurité : aucune arnaque ; fichiers analysés, liens signalés, limites d'envoi, sauvegardes, données minimales, règles
  pour les mineurs et RGPD à prévoir avant l'ouverture.

## Description complète pour GitHub et le Microsoft Store (demandé le 26/12 ; à écrire quand la version finale est validée, FR + EN)
- Comment marche APslicer, simplement : choisir son imprimante, le filament, d'origine ou modifiée, découper, envoyer.
- Toutes les fonctions, dont l'accessibilité (dyslexie, vue, daltonisme), la sécurité des fichiers, les langues.
- Combien d'imprimantes, comment elles sont vérifiées, ce que veut dire « réglages non confirmés ».
- Pourquoi certaines imprimantes manquent : fichiers fermés du fabricant (Zortrax, Cube, UP), résine, ou aucune source sûre ;
  et comment en demander une.

## Prévenir Antho
- Pour une autorisation ou une version prête : notification sur le téléphone. Pas la nuit (avant 9 h), il dort.

## Imprimantes vues par Antho sur Le Bon Coin et absentes du catalogue
- 🟡 Ajoutées pour la 3.3.8 (`ajouts_imprimantes.py`) : Raise3D Pro2 et Pro2 Plus, Dagoma Discovery200, Bresser Raptor (à vérifier),
  EasyThreeD K10 et QIDI X-one2 (une source). Images : illustrations.
- Fermées, à dire clairement dans la recherche au lieu de ne rien afficher :
  Zortrax (.zcode) ; 3D Systems Cube et CubePro (fichiers chiffrés ; un module Cura libre existe : mirdoc/Cura-CubePrinterPlugin,
  à étudier) ; CubeX (accepte aussi le .bfb non chiffré) ; UP Box / UP Mini (G-code seulement en passant par UP Studio 2).
- ❌ Sans source trouvée : FoldaRap, Totem / Sentry (nom à confirmer).
- 13 modèles sans image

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

## Idées d'Antho du 26/12, 16 h 24 (après la 4.0, sauf la veille)
- 🟡 Veille automatique : le robot passe chaque lundi dans les slicers officiels. Ses 2 passages du 21/12 ont échoué à la fin (GitHub
  refusait l'envoi) : corrigé, à confirmer au prochain passage. Sur la version de test, les nouveautés attendent sur la branche
  `apslicer-nouveautes` et sont contrôlées avant d'entrer
- ❌ « Envoyer vers l'application du fabricant » selon l'imprimante choisie, pour éviter une application mobile à nous :
  - Bambu Lab : seulement par Bambu Connect (voie autorisée, lien d'ouverture du fichier). Ne JAMAIS contourner leur cloud : un
    dérivé d'OrcaSlicer a dû être retiré en mai 2026 après une pression de Bambu Lab
  - Creality Cloud : pas de porte officielle trouvée pour un autre slicer ; leur site accepte l'import de G-code. Piste : exporter,
    puis ouvrir la page d'import de la personne. Demander l'autorisation à Creality pour un envoi direct
- Communauté : à voir avec le beau-père dimanche soir ou lundi
