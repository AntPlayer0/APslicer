## APslicer 3.1.0 (version de test)

**Nouveau : la ferme d'imprimantes (onglet Appareil)** — avec **une seule** imprimante, tu gardes sa page habituelle (Klipper, Creality…), avec juste « + Connecter une imprimante » en haut. **À partir de deux**, l'onglet devient une ferme : en **Atelier 3D** (des étagères, une imprimante dessinée par place ; quand elle imprime, la tête fait ses allers-retours et la pièce monte ; on tourne autour à la souris ; plus tu as d'imprimantes, plus l'atelier grandit) ou en **Grille**. Le nom sous chaque imprimante change de couleur : **blanc** = libre, **bleu** = en impression, **vert** = terminé, orange = en pause, gris = hors ligne. Un clic ouvre sa fiche : adresse, type (Klipper, OctoPrint, Creality), températures, progression, fichier, temps d'impression, boutons **Pause**, **Reprendre**, **Arrêter** (l'imprimante fait sa procédure d'arrêt normale : sur la plupart des machines la tête se lève et le chauffage s'arrête), **Ouvrir** (contrôles et caméra) et **Ouvrir dans une fenêtre** pour la poser sur un 2e écran ; « Ferme dans une fenêtre » fait pareil pour toute la ferme. L'imprimante du plateau ne change pas. Les Creality K1/K2 sont en version d'essai.

**Nouveau : connecter une imprimante en un clic** — comme PrusaSlicer : un bouton **« + Connecter une imprimante »** (adresse Wi-Fi et/ou câble), dans l'onglet Appareil et dans l'atelier. L'ancienne icône Wi-Fi au-dessus de l'imprimante disparaît.

**Nouveau : téléchargements de l'onglet Modèles** — après un téléchargement (Printables, Thingiverse, Cults3D, Creality Cloud), une petite fenêtre propose **« Ouvrir dans APslicer »**, **« Enregistrer sur mon PC »** ou **« Les deux »**. Coche « Retenir mon choix » pour ne plus la voir ; le choix se change en haut de l'onglet Modèles (« Après un téléchargement »).

**Nouveau : « Mon imprimante est modifiée » plus complet** — de nouvelles questions : tête (hotend), macros de démarrage Klipper, châssis et mouvements (rails linéaires, châssis renforcé comme Anet A8 → AM8). Chaque question a un choix **« Autre »** avec une case pour écrire la référence exacte, et un dernier écran pour tes notes. Les vitesses ne sont jamais augmentées toutes seules : tout est noté dans les notes de l'imprimante.

**Klipper sans macro PRINT_START** — si ton printer.cfg n'a pas les macros PRINT_START / PRINT_END (l'impression ne démarrait pas), choisis « Je ne sais pas / pas de macros » : APslicer met un démarrage et une fin universels qui marchent sur toutes les Klipper. Ou donne le nom de ta macro (ex. START_PRINT).

**Supports faciles à enlever pour toutes les imprimantes** — les supports en arbres validés sur la K1 Max (posés seulement sur le plateau, 0,8 mm d'écart sur les côtés, 2 couches d'interface) sont maintenant les supports de toutes les marques. Seule leur forme change, les vitesses restent celles de chaque imprimante.

**Nouveau : le plan 2D de ton atelier** — bouton **« Plan 2D »** dans l'onglet Appareil : tu donnes les dimensions de ta pièce, tu poses tes meubles (bureau, table, étagère/armoire, chaise, porte), chacun avec ses dimensions, et tes imprimantes (posées sur un meuble, ou sur l'étage choisi d'une étagère). Glisser pour déplacer, « Tourner » pour un quart de tour, « Tout ranger sur des étagères » (ou dos à dos) pour placer d'un coup les imprimantes. Le nom de chaque imprimante a la couleur de son état. Dès que le plan n'est pas vide, l'**Atelier 3D** devient ta pièce en 3D, avec tes meubles et tes imprimantes au bon endroit ; plan vide = les étagères automatiques comme avant. Le plan reste sur ton ordinateur.

**Atelier plus beau** — vraies matières (parquet, murs, bois, métal), ombres et lumière d'atelier. Les imprimantes ont maintenant **4 silhouettes** selon leur modèle : **ouverte** (Ender, Prusa MK, Anet…), **fermée** (K1, Bambu X1/P1S, Voron…), **avec boîte de bobines** (AMS, CFS, MMU, « Combo ») et **plusieurs têtes** (Prusa XL, IDEX, CR-X…). La tête bouge seulement pendant l'impression. Sous chaque imprimante, une étiquette compacte (témoin de couleur + nom raccourci) qui ne déborde plus sur la voisine, et un témoin lumineux en façade. La fiche d'une imprimante montre l'**aperçu de sa caméra** (rafraîchi toutes les 2 s) ; « Ouvrir » affiche sa vraie page (Klipper, Creality…). Dans le plan 2D, chaque imprimante est dessinée vue de dessus selon sa silhouette, et « Valider le plan → 3D » passe à la pièce en 3D.

**Voron : accélération 5000 au maximum et jerk 5** — réglages plus doux donnés par un testeur Voron (avant : jusqu'à 7000 en déplacement et jerk de 7 à 12). Rien n'est augmenté.

**Statistique anonyme (au choix)** — APslicer te demande une fois si tu veux aider en envoyant seulement le nombre d'imprimantes (« 1 », « 2 à 3 », « 4 à 5 »…), au plus une fois par semaine. Ni nom, ni adresse, ni cookie. « Non merci » = rien n'est jamais envoyé.

**À propos d'APslicer** — liens vers Discord, YouTube, Twitch, TikTok, Instagram et GitHub.

---

## APslicer 3.0.0

APslicer est un logiciel gratuit et libre qui transforme tes modèles 3D (STL, 3MF, OBJ, STEP…) en fichier d'impression (G-code), pour toutes les imprimantes 3D FDM. Il est basé sur OrcaSlicer.

### Nouveau dans la 3.0.0

**Démarrage et imprimantes**
- **Assistant de démarrage refait** : les marques dans une liste à gauche, ton imprimante en image, tes filaments, puis « Ton imprimante est-elle modifiée ? » (extrudeur, micrologiciel, capteur de nivellement, diamètre de buse), avec Retour et Suivant. La fenêtre s'agrandit et la page suit.
- **Plus de 2 500 imprimantes et 5 000 filaments**, testés : chaque version découpe un modèle sur chaque imprimante (2 314 sur 2 314 réussies).
- **Couture « la plus proche »** pour toutes les marques, pour une couture plus discrète.
- **Supprimer une imprimante en un clic** : corbeille à côté de l'imprimante, ou « Supprimer cette imprimante » dans sa liste.
- **Ton imprimante reste la tienne** : un 3MF fait pour une autre imprimante (Bambu Lab, Prusa…) n'apporte que les pièces ; tes réglages ne changent pas.
- **Import de réglages** : PrusaSlicer, Cura, Creality Print et Bambu Studio (fichiers et ZIP), rattachés au réglage le plus proche.

**Préparer et découper**
- **Barre d'outils complète** : les outils d'OrcaSlicer, Bambu Studio, Creality Print et PrusaSlicer réunis (supprimer, tout supprimer, copier, coller, cloner, annuler, rétablir…).
- **Réglages rangés comme dans PrusaSlicer** : Couches et périmètres, Remplissage, Jupe et bordure, Supports, Vitesse, Multi-matériaux, Avancé, Options de sortie.
- **Recherche des réglages toujours visible**.
- Le numéro du plateau prend **la couleur du filament**.

**Modèles**
- **Onglet Modèles** : Printables, Thingiverse, Cults3D, Creality Cloud. « Télécharger » pose le modèle directement sur ton plateau, autant de fois que tu veux ; les ZIP sont déballés ; les boutons « Ouvrir dans PrusaSlicer / Bambu Studio / Creality Print » ouvrent le modèle dans APslicer.

**Imprimante connectée**
- **Caméra en direct des Creality K1 / K2** dans l'onglet Appareil, avec les contrôles de l'imprimante à côté.
- **Wi-Fi et câble (RJ45)** : deux adresses, chacune avec « Parcourir » et « Tester » ; APslicer utilise celle qui répond.
- Tutoriel de connexion en images.

**Apparence et confort**
- **Tes couleurs** : couleur principale, texte, fond, plateau et fond autour du plateau ; appliquées tout de suite, partout (cases à cocher, icônes, page d'accueil). Le texte reste lisible tout seul sur un fond sombre.
- **Toutes les fenêtres se redimensionnent**. Bouton **Appliquer** dans les Paramètres.
- **Aucun cloud, aucun compte** : APslicer fonctionne hors ligne. Plus de liens vers des sites extérieurs dans les réglages.
- Plusieurs plantages corrigés.

### Quel fichier télécharger ?
- **Windows** : `APslicer_3.0.0_Windows_x64_portable.zip` (sans installation : décompresse puis lance `APslicer.exe`) ou `APslicer_3.0.0_Windows_x64.zip` (à installer).
- **Linux** : le fichier `Linux` (AppImage).

Signale un bug ou une imprimante manquante dans Aide > Faire évoluer APslicer.
