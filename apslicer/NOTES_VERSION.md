## APslicer 3.1.0 (version de test)

**Nouveau : la ferme d'imprimantes (onglet Appareil)** — avec **une seule** imprimante, tu gardes sa page habituelle (Klipper, Creality…), avec juste « + Connecter une imprimante » en haut. **À partir de deux**, l'onglet devient une ferme : en **Atelier 3D** (des étagères, une imprimante dessinée par place ; quand elle imprime, la tête fait ses allers-retours et la pièce monte ; on tourne autour à la souris ; plus tu as d'imprimantes, plus l'atelier grandit) ou en **Grille**. Le nom sous chaque imprimante change de couleur : **blanc** = libre, **bleu** = en impression, **vert** = terminé, orange = en pause, gris = hors ligne. Un clic ouvre sa fiche : adresse, type (Klipper, OctoPrint, Creality), températures, progression, fichier, temps d'impression, boutons **Pause**, **Reprendre**, **Arrêter** (l'imprimante fait sa procédure d'arrêt normale : sur la plupart des machines la tête se lève et le chauffage s'arrête), **Ouvrir** (contrôles et caméra) et **Ouvrir dans une fenêtre** pour la poser sur un 2e écran ; « Ferme dans une fenêtre » fait pareil pour toute la ferme. L'imprimante du plateau ne change pas. Les Creality K1/K2 sont en version d'essai.

**Nouveau : connecter une imprimante en un clic** — comme PrusaSlicer : un bouton **« + Connecter une imprimante »** (adresse Wi-Fi et/ou câble), dans l'onglet Appareil et dans l'atelier. L'ancienne icône Wi-Fi au-dessus de l'imprimante disparaît.

**Nouveau : téléchargements de l'onglet Modèles** — après un téléchargement (Printables, Thingiverse, Cults3D, Creality Cloud), une petite fenêtre propose **« Ouvrir dans APslicer »**, **« Enregistrer sur mon PC »** ou **« Les deux »**. Coche « Retenir mon choix » pour ne plus la voir ; le choix se change en haut de l'onglet Modèles (« Après un téléchargement »).

**Nouveau : « Mon imprimante est modifiée » plus complet** — de nouvelles questions : tête (hotend), macros de démarrage Klipper, châssis et mouvements (rails linéaires, châssis renforcé comme Anet A8 → AM8). Chaque question a un choix **« Autre »** avec une case pour écrire la référence exacte, et un dernier écran pour tes notes. Les vitesses ne sont jamais augmentées toutes seules : tout est noté dans les notes de l'imprimante.

**Klipper sans macro PRINT_START** — si ton printer.cfg n'a pas les macros PRINT_START / PRINT_END (l'impression ne démarrait pas), choisis « Je ne sais pas / pas de macros » : APslicer met un démarrage et une fin universels qui marchent sur toutes les Klipper. Ou donne le nom de ta macro (ex. START_PRINT).

**Supports faciles à enlever pour toutes les imprimantes** — les supports en arbres validés sur la K1 Max (posés seulement sur le plateau, 0,8 mm d'écart sur les côtés, 2 couches d'interface) sont maintenant les supports de toutes les marques. Seule leur forme change, les vitesses restent celles de chaque imprimante.

**Nouveau : la vue « Mur » (par défaut à partir de 2 imprimantes)** — un grand mur de casiers éclairés, une imprimante par casier, comme une vraie ferme : bleu = imprime (la tête bouge), vert = fini, blanc = libre, gris = éteinte, orange = pause, rouge = erreur. Casiers libres avec un « + », rangement en faisant glisser une imprimante dans un autre casier, plusieurs panneaux côte à côte, zoom. **Recherche** en haut : propositions pendant la frappe, Entrée = le mur glisse jusqu'à l'imprimante, qui clignote, puis sa fiche s'ouvre.

**Nouveau : la vue « Surveillance »** — toutes les caméras en même temps avec l'état et les températures ; clic = en grand, « ← Retour » ; « Fenêtre à part » pour un 2e écran.

**« Ouvrir dans OrcaSlicer » depuis Brave ou Chrome** — ouvre de nouveau OrcaSlicer (APslicer ne prend plus ce lien ; il garde ses propres liens apslicer://). Dans l'onglet Modèles d'APslicer, « Ouvrir dans… » s'ouvre toujours dans APslicer.

**L'Atelier personnalisé en 3D** — à la première ouverture, tu choisis **Bureau**, **Garage** ou **Hangar** et le nombre d'imprimantes : APslicer prépare une pièce à la bonne taille (étagères, bureau, chaise), sans chevauchement. Avec **« ✎ Aménager »**, tout se fait directement en 3D : ajouter un bureau, une table, un établi, une étagère, une armoire ou une chaise, **attraper un objet et le faire glisser** (un quadrillage apparaît, l'objet s'aimante et se pose sur le sol, un meuble ou l'étage d'une étagère ; s'il n'y a pas la place, il devient rouge et revient), le **tourner** (90° ou 15°), le **déplacer au millimètre** (flèches, pas de 1 mm, 1 cm ou 10 cm), changer ses dimensions, le dupliquer ou le supprimer. Les imprimantes posées sur un meuble le suivent. **Clic droit sur un objet** : menu Déplacer, Rotation (boutons et curseur 0-359°), Basculer (X/Z), Redimensionner avec des **poignées** (une table plus basse fait baisser les chaises autour), Ajouter une imprimante ici, Dupliquer, Supprimer. Des **« + » flottants** au-dessus des étages libres permettent de poser une imprimante (choisie dans la liste, avec le nom affiché de son choix). Décor : plante, écran + clavier (vraies touches, souris qui bouge, APslicer à l'écran avec le curseur), **tour de PC vitrée aux ventilateurs RVB qui tournent**, lampe, tabouret, boîte de bobines, posters au mur. « + » sur les côtés pour agrandir la pièce. **« 👁 Visite »** : se promener dans l'atelier à hauteur d'yeux (Z/Q/S/D ou flèches, souris pour regarder). Couleurs justes (plus délavées). Reflets réalistes sur le métal et les vitres. Vraies matières (parquet, béton, murs, bois, métal), ombres et lumière d'atelier. Les imprimantes ont **4 silhouettes** selon leur modèle : **ouverte** (Ender, Prusa MK, Anet…), **fermée** (K1, Bambu X1/P1S, Voron…), **avec boîte de bobines** (AMS, CFS, MMU, « Combo ») et **plusieurs têtes** (Prusa XL, IDEX, CR-X…) ; la tête bouge seulement pendant l'impression. Sous chaque imprimante, une étiquette compacte (témoin de couleur + nom raccourci) et un témoin lumineux en façade. Un clic sur une imprimante ouvre sa fiche avec l'**aperçu de sa caméra** ; « Ouvrir » affiche sa vraie page (Klipper, Creality…). Avec une seule imprimante, rien de tout ça : sa page habituelle.

**Réglages sur toute la largeur** — sur un écran large, les pages de réglages (impression, filament, imprimante) rangent leurs groupes sur 2 ou 3 colonnes au lieu d'une longue colonne ; les colonnes suivent la taille de la fenêtre.

**Plateau : boutons comme PrusaSlicer** — en bas à gauche du plateau : « Préparer » / « Aperçu » et les vues Iso, Dessus, Face, Gauche, Droite en un clic.

**Fenêtre « Modifier le G-code »** — une poignée en bas à droite pour l'agrandir à la souris.

**Voron : accélération 5000 au maximum et jerk 5** — réglages plus doux donnés par un testeur Voron (avant : jusqu'à 7000 en déplacement et jerk de 7 à 12). Rien n'est augmenté.

**Statistique anonyme (au choix)** — APslicer te demande une fois si tu veux aider en envoyant chaque semaine, de façon anonyme, seulement le nombre d'imprimantes (« 1 », « 2 à 3 », « 4 à 5 »…). « Non merci » = rien n'est jamais envoyé.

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
