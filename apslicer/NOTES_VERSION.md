## APslicer 3.2.0

> **Pour télécharger : va sur la page [antplayer0.github.io/APslicer](https://antplayer0.github.io/APslicer/)**, elle reconnaît ton ordinateur. Ou prends dans « Assets » ci-dessous **`APslicer_Windows_x64_Installateur.exe`** (Windows, installation + mises à jour automatiques), la version portable `.zip`, l'**AppImage** ou le **Flatpak** (Linux) ou le **.dmg** (Mac). Pas le bouton vert « Code », qui ne contient que le code source.
>
> **To download: go to [antplayer0.github.io/APslicer](https://antplayer0.github.io/APslicer/)**, it detects your computer. Or take under “Assets” **`APslicer_Windows_x64_Installateur.exe`** (Windows installer + automatic updates), the portable `.zip`, the **AppImage** or **Flatpak** (Linux) or the **.dmg** (Mac). Not the green “Code” button (source code only).

**Nouvelle identité** — nouveau logo AP (anneau orange, lignes de couches d'impression) et nouvel écran de démarrage : logo, version et infos à gauche, et à droite un dragon japonais fait de centaines de vraies images d'imprimantes, devant une forêt dont les troncs sont des imprimantes et le feuillage des bobines de filament.

**Ajouter une imprimante ou des filaments, en un clic** — un bouton **« + Ajouter »** à côté de « Imprimante » et un bouton **« + Filaments »** à côté de « Filament », dans la barre de gauche.

**Recherche d'imprimante plus tolérante** — « crx », « cr x » ou « CR-X Pro » trouvent la même imprimante.

**Plus d'images d'imprimantes** — 9 nouveaux modèles ont maintenant leur vraie image (reprise des slicers libres Creality Print et ElegooSlicer) au lieu d'un dessin.

**Windows, Linux et Mac** — APslicer existe pour Windows (installateur ou version portable), Linux (AppImage pour les distributions récentes, Flatpak pour toutes : Ubuntu, Mint, Debian, Kali, Fedora…) et Mac (un seul fichier .dmg pour les puces Apple et Intel). La page de téléchargement reconnaît ton ordinateur.

**Te faire entendre** — sur GitHub (onglet « Issues ») : « Signaler un problème », « Proposer une idée » ou « Il manque mon imprimante », en français ou en anglais, et un lien vers le Discord.

**Installateur Windows** — APslicer s'installe maintenant comme un vrai logiciel (fichier `.exe`) et propose tout seul ses nouvelles versions.

**Le mur d'imprimantes s'adapte** — les casiers suivent la largeur de la fenêtre : en dézoomant (curseur ou Ctrl + molette), les cases remontent à côté les unes des autres ; on fait défiler à la molette, et au-delà de 50 casiers il y a des pages. Il reste toujours un casier libre « + » à la fin (quand tu y mets une imprimante, un nouveau casier libre apparaît à côté), et le bouton **« + Ajouter une imprimante »** en ajoute une sans passer par les réglages.

**Imprimante choisie bien visible** — elle est entourée en orange, et sa fiche s'ouvre dans un panneau à droite : caméra, températures, état, **« ▶ Voir dans l'aperçu avec cette imprimante »** (met ses réglages sur le plateau et ouvre l'aperçu), **déplacements** (origine, X/Y/Z avec un pas de 0,1 à 50 mm ; bloqués pendant une impression), **dernière impression** avec son image et **« ↻ Réimprimer »** (pour les impressions en série), pause et arrêt. Déplacements et réimpression : imprimantes Klipper et OctoPrint.

**Plus simple** — un seul menu Atelier : le mur. L'atelier 3D personnalisé est mis de côté pour une prochaine version.

### Déjà dans la 3.1.0

**Nouveau : connecter une imprimante en un clic** — comme PrusaSlicer : un bouton **« + Connecter une imprimante »** (adresse Wi-Fi et/ou câble), dans l'onglet Appareil et dans l'atelier. L'ancienne icône Wi-Fi au-dessus de l'imprimante disparaît.

**Nouveau : téléchargements de l'onglet Modèles** — après un téléchargement (Printables, Thingiverse, Cults3D, Creality Cloud), une petite fenêtre propose **« Ouvrir dans APslicer »**, **« Enregistrer sur mon PC »** ou **« Les deux »**. Coche « Retenir mon choix » pour ne plus la voir ; le choix se change en haut de l'onglet Modèles (« Après un téléchargement »).

**Nouveau : « Mon imprimante est modifiée » plus complet** — de nouvelles questions : tête (hotend), macros de démarrage Klipper, châssis et mouvements (rails linéaires, châssis renforcé comme Anet A8 → AM8). Chaque question a un choix **« Autre »** avec une case pour écrire la référence exacte, et un dernier écran pour tes notes. Les vitesses ne sont jamais augmentées toutes seules : tout est noté dans les notes de l'imprimante.

**Klipper sans macro PRINT_START** — si ton printer.cfg n'a pas les macros PRINT_START / PRINT_END (l'impression ne démarrait pas), choisis « Je ne sais pas / pas de macros » : APslicer met un démarrage et une fin universels qui marchent sur toutes les Klipper. Ou donne le nom de ta macro (ex. START_PRINT).

**Supports faciles à enlever pour toutes les imprimantes** — les supports en arbres validés sur la K1 Max (posés seulement sur le plateau, 0,8 mm d'écart sur les côtés, 2 couches d'interface) sont maintenant les supports de toutes les marques. Seule leur forme change, les vitesses restent celles de chaque imprimante.

**Nouveau : l'Atelier (onglet Appareil, à partir de 2 imprimantes)** — un grand mur de casiers éclairés avec la vraie image de chaque imprimante, une imprimante par casier, comme une vraie ferme : bleu = imprime (la tête bouge), vert = fini, blanc = libre, gris = éteinte, orange = pause, rouge = erreur. Casiers libres avec un « + », rangement en faisant glisser une imprimante dans un autre casier, zoom. **Recherche** en haut : propositions pendant la frappe, Entrée = le mur glisse jusqu'à l'imprimante, qui clignote, puis sa fiche s'ouvre. Boutons **📷 Caméras**, **⚙ Réglages** (couleur de chaque état, fond, image importée pour une imprimante). Avec **une seule** imprimante : sa page habituelle (Klipper, Creality…), sans rien de plus.

**Caméras** — toutes les caméras en même temps avec l'état et les températures ; clic = en grand, « ← Retour » ; « Fenêtre à part » pour un 2e écran.

**« Ouvrir dans OrcaSlicer » depuis Brave ou Chrome** — ouvre de nouveau OrcaSlicer (APslicer ne prend plus ce lien ; il garde ses propres liens apslicer://). Dans l'onglet Modèles d'APslicer, « Ouvrir dans… » s'ouvre toujours dans APslicer.

**Réglages plus lisibles** — dans les pages de réglages (impression, filament, imprimante), chaque nom de réglage tient sur une seule ligne. Les champs de G-code et de notes ont une poignée en dessous pour changer leur hauteur à la souris, un par un.

**Panneau à droite ou à gauche** — le panneau des réglages est à droite du plateau par défaut ; Préférences → « Côté du panneau des réglages » pour le mettre à gauche.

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
