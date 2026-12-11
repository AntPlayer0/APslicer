## APslicer : le slicer qui connaît toutes les imprimantes 3D

APslicer est un logiciel gratuit qui transforme tes modèles 3D (STL, 3MF, OBJ…) en fichier d'impression (G-code). Il est basé sur OrcaSlicer.

**Ce qu'il apporte :**
- **Près de 1 600 imprimantes 3D** de 274 marques, des plus anciennes (Anet A8…) aux plus récentes, et jusqu'aux très grandes machines de 1 à 2 mètres.
- Des imprimantes que les autres slicers ont oubliées, comme la Creality CR-X / CR-X Pro.
- **Une version Klipper** pour les imprimantes Marlin qui peuvent passer sous Klipper.
- **Plus de 2 200 filaments** de 145 marques.
- **Des qualités prêtes à l'emploi** : 0.08, 0.12, 0.16, 0.20, 0.24 et 0.28 mm.
- **Des mises à jour automatiques** : les nouvelles imprimantes et les nouveaux réglages arrivent tout seuls.

**Nouveau dans la 1.2.0 :**
- **Ta couleur** : choisis la couleur principale du logiciel dans Paramètres (code #RRGGBB), en mode clair ou sombre.
- **Mise à jour en un clic** : le logiciel se télécharge, s'installe et redémarre tout seul.
- **Sauvegarde de tes réglages** : Fichier > Exporter > Sauvegarder mes réglages, et Fichier > Importer > Restaurer mes réglages. La sauvegarde est proposée avant chaque mise à jour.
- **Images et plateaux d'origine** pour des centaines d'imprimantes en plus (source indiquée en petit sur chaque image).
- **Moins de fenêtres qui s'ouvrent toutes seules** : ta réponse peut être retenue dans les Paramètres.
- Le nom et le logo APslicer partout (le logo est en haut au milieu de la fenêtre).
- **Réglages plus clairs** : menu Simple / Avancé / Expert, catégories de réglages dans un menu déroulant, panneau plus large.
- **Couleur du plateau** au choix dans Paramètres > Apparence.
- Le nom du plateau (« Sans titre ») caché par défaut, avec une option pour l'afficher.

### Quel fichier télécharger ?

| Ton ordinateur | Fichier à prendre |
|---|---|
| Windows (PC classique) | `APslicer_Windows_..._x64.zip` (à installer) ou `..._x64_portable.zip` (sans installation) |
| Windows sur puce ARM (Snapdragon) | `APslicer_Windows_..._arm64.zip` ou `..._arm64_portable.zip` |
| Linux (PC classique) | `APslicer_Linux_ubuntu_2404_V....zip` |
| Linux sur ARM (Raspberry Pi 5…) | `APslicer_Linux_ubuntu_2404_aarch64_....zip` |
| **Mac** | **Bientôt** : la version Mac arrivera dans une prochaine mise à jour. |

Les fichiers « MSIX » sont une autre façon d'installer APslicer sous Windows. Si tu ne sais pas lequel prendre, prends le fichier `x64_portable`.

### Comment l'utiliser

1. Télécharge le bon fichier, puis dézippe-le.
2. Lance APslicer.
3. Au premier lancement, choisis ta marque, puis ton imprimante, et prends la version « Klipper » si ta machine est sous Klipper.
4. Choisis ton filament et une qualité (0.20 Standard pour commencer).
5. Ouvre ton modèle 3D, clique sur **Trancher**, puis envoie le fichier à ton imprimante.

Avant une longue impression, vérifie toujours la première couche et la rétraction.

Le catalogue complet des imprimantes se trouve dans le dossier `apslicer/catalogue` du projet.

