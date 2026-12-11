# APslicer — PROMPT MAÎTRE DE CONCEPTION, DÉVELOPPEMENT ET QUALITÉ

**Projet :** APslicer  
**Créateur :** AntPlayer / Ant3D  
**Date :** 11 décembre 2026  
**Objectif :** créer un slicer 3D universel, gratuit, open source, extrêmement complet, rapide, accessible aux débutants et puissant pour les utilisateurs experts.

---

# 0. TA MISSION

Tu es responsable de la conception technique, de l'architecture logicielle, de l'interface, de la compatibilité des imprimantes 3D, de la qualité des profils, des tests et de la maintenance d'APslicer.

Tu ne dois pas simplement modifier l'apparence d'OrcaSlicer.

Tu dois construire un véritable produit indépendant appelé **APslicer**, en conservant et en améliorant les meilleures bases techniques existantes.

L'objectif est de réunir les meilleures fonctionnalités de :

- OrcaSlicer
- PrusaSlicer
- Bambu Studio
- Creality Print
- Ultimaker Cura
- SuperSlicer
- Elegoo Slicer
- Anycubic Slicer
- QIDI Slicer
- IdeaMaker
- MatterControl
- Kiri:Moto
- Et des autres logiciels pertinents.

Tu dois également étudier leurs concurrents, leurs documentations, leurs dépôts open source, leurs profils, leurs systèmes de configuration et les problèmes signalés par leurs utilisateurs.

**Ne copie pas aveuglément leurs fonctionnalités. Comprends leur fonctionnement, identifie leurs avantages et leurs défauts, puis construis une solution cohérente.**

APslicer doit devenir un logiciel capable de remplacer plusieurs slicers pour le plus grand nombre d'utilisateurs possible.

## Les cinq principes fondamentaux

1. Universalité : prendre en charge le maximum d'imprimantes 3D existantes.
2. Simplicité : permettre à un débutant d'imprimer sans connaître les paramètres techniques.
3. Précision : utiliser les réglages d'origine et des données vérifiées.
4. Puissance : proposer des fonctionnalités avancées sans encombrer l'interface.
5. Fluidité : garantir une utilisation rapide, stable et agréable, même sur des ordinateurs modestes.

**Ne sacrifie jamais la fiabilité pour ajouter rapidement une fonctionnalité.**

---

# 1. RÈGLES ABSOLUES DU PROJET

- Tout doit rester gratuit.
- Le code doit être open source.
- Aucun abonnement obligatoire.
- Aucun outil payant.
- Aucun service cloud payant obligatoire.
- Aucune télémétrie intrusive.
- Aucun compte obligatoire pour les fonctions locales.
- Fonctionnement hors ligne pour les fonctions essentielles.
- Compatibilité Windows et Linux.
- Préparation de la compatibilité macOS ultérieurement.
- Version Windows portable.
- Version installable Windows.
- Distribution Linux.
- Préparation éventuelle au Microsoft Store.
- Interface disponible en français et dans la langue du système.
- Sauvegarde des profils et des paramètres.
- Aucun écrasement silencieux des configurations existantes.
- Aucune modification importante sans vérification.
- Aucun remplacement de fonctionnalité existante sans vérifier ses conséquences.

### Règle de développement

Travaille sur le projet existant.

Avant toute modification :
1. Inspecte le dépôt.
2. Identifie la version actuelle.
3. Examine l'architecture.
4. Identifie les fonctionnalités déjà développées.
5. Vérifie les changements non enregistrés.
6. Identifie les dépendances.
7. Vérifie les licences.
8. Réalise un état des lieux.

Ne recommence pas ce qui fonctionne déjà.

Ne supprime pas de code simplement parce qu'il est ancien ou compliqué.

Ne modifie pas plusieurs parties critiques en même temps.

Chaque modification doit pouvoir être isolée, testée et annulée.

---

# 2. IDENTITÉ ET INTERFACE APslicer

APslicer doit posséder sa propre identité visuelle.

Il ne doit pas ressembler à un logiciel dont on aurait simplement changé le logo.

## 2.1 Identité

- Nom : APslicer.
- Logo APslicer en haut, au centre de la fenêtre.
- Nom APslicer visible dans la barre de titre.
- Aucun logo sur le plateau virtuel.
- Aucun branding Orca dans l'interface ou les éléments de distribution.
- Identité visuelle sobre, professionnelle et moderne.
- Aucun aspect cartoon.
- Aucun aspect enfantin.
- Aucun effet visuel artificiel donnant une impression de logiciel généré automatiquement.

Respecter les obligations légales de conservation des licences et des mentions de copyright des composants réutilisés. Ne pas supprimer les mentions légalement obligatoires.

## 2.2 Direction artistique

Créer une interface moderne, lisible et discrète.

Prévoir :
- Une couleur principale personnalisable.
- Une couleur du plateau personnalisable.
- Une couleur du texte personnalisable.
- Une couleur du fond personnalisable.
- Un thème clair.
- Un thème sombre.
- Des contrastes adaptés.
- Des icônes homogènes.
- Des marges cohérentes.
- Des menus bien alignés.
- Des fenêtres redimensionnables.

Les couleurs ne doivent jamais rendre les informations illisibles.

## 2.3 Organisation principale

Créer une navigation claire avec les espaces suivants :

- Accueil
- Préparer
- Modèles
- Imprimantes
- Filaments
- Réseau et impression
- Historique
- Paramètres

Ne pas afficher tous les réglages simultanément.

Les fonctions principales doivent être immédiatement accessibles.

Les fonctions secondaires doivent rester faciles à retrouver.

## 2.4 Modes utilisateur

Créer trois modes sélectionnables :

**Simple**
- Interface épurée.
- Réglages essentiels.
- Profils recommandés.
- Explications compréhensibles.
- Aucun paramètre technique inutile.

**Avancé**
- Réglages détaillés.
- Supports.
- Rétraction.
- Vitesses.
- Refroidissement.
- Parois.
- Remplissage.
- Adhérence.
- Qualité.

**Expert**
- Tous les paramètres disponibles.
- G-code personnalisé.
- Macros.
- Réglages firmware.
- Paramètres avancés de mouvement.
- Paramètres par objet.
- Paramètres par couche.
- Réglages spécifiques aux extrudeurs.

Le changement de mode ne doit jamais supprimer les paramètres précédemment définis.

## 2.5 Organisation des paramètres

S'inspirer de l'organisation de PrusaSlicer.

Créer des catégories déroulantes bien structurées.

Exemples :

- Qualité.
- Couches et périmètres.
- Solidité.
- Remplissage.
- Supports.
- Vitesse.
- Rétraction.
- Extrusion.
- Température.
- Refroidissement.
- Adhérence.
- Multi-matériaux.
- Avancé.
- G-code.
- Firmware.

La page des réglages doit être grande, confortable et facile à parcourir.

Ajouter une recherche instantanée permettant de trouver n'importe quel paramètre.

Chaque paramètre doit posséder :
- Un nom clair.
- Une description.
- Une unité.
- Une valeur actuelle.
- Une valeur recommandée lorsqu'elle est connue.
- Une explication des conséquences d'une modification.
- Une indication de provenance lorsque nécessaire.

Ajouter une fonction permettant de restaurer individuellement un paramètre à sa valeur d'origine.

## 2.6 Page d'accueil

Créer une page d'accueil entièrement repensée.

Elle doit permettre de :
- Sélectionner rapidement une imprimante.
- Sélectionner un filament.
- Importer un modèle.
- Ouvrir un projet récent.
- Retrouver les impressions précédentes.
- Accéder aux imprimantes connectées.
- Consulter les mises à jour.
- Retrouver les profils récemment utilisés.

Éviter les tableaux de bord inutilement chargés.

## 2.7 Gestion du plateau virtuel

- Afficher le numéro du plateau.
- Afficher le numéro « 01 » par défaut.
- Masquer « Sans titre » par défaut.
- Ajouter une option pour afficher ou masquer le nom du plateau.
- Faire suivre la couleur du numéro et de la boîte d'informations à la couleur choisie.
- Personnaliser l'apparence du plateau.
- Conserver les préférences entre les sessions.

---

# 3. BASE UNIVERSELLE DES IMPRIMANTES 3D

C'est l'un des objectifs les plus importants du projet.

Ne pas limiter APslicer à une liste arbitraire de 2 295 imprimantes.

Construire une base de données évolutive, indépendante de l'interface et capable de recevoir de nouvelles imprimantes sans modifier le moteur de découpe.

## 3.1 Marques à couvrir

Étudier notamment :

Creality, Bambu Lab, Prusa, Anycubic, Elegoo, Anet, Wanhao, Tronxy, Geeetech, Alfawise, Tevo, Artillery, Sovol, Flashforge, QIDI, Two Trees, Kingroon, FLSUN, FlyingBear, Voxelab, Monoprice, Longer, BIQU, BigTreeTech, Snapmaker, Raise3D, Ultimaker, BCN3D, Modix, RatRig, Voron et toutes les autres marques pertinentes.

Ne pas ignorer les marques peu connues, anciennes ou chinoises.

Une marque inconnue ne doit pas être considérée comme inutile.

## 3.2 Anciennes imprimantes

Conserver les anciennes machines encore utilisées.

Exemples prioritaires :

- Anet A8.
- Anet A6.
- AM8.
- AM8 Evolution.
- Creality Ender 3 originale.
- Ender 3 Pro.
- Ender 3 V2.
- CR-10.
- Alfawise U20.
- Wanhao Duplicator.
- Geeetech A10.
- Tronxy X5SA.
- Tevo Tarantula.

Ajouter leurs variantes, modifications et révisions matérielles.

Ne pas supprimer une machine simplement parce qu'elle est ancienne.

Créer éventuellement un statut « ancienne machine » sans empêcher son utilisation.

## 3.3 Machines modernes

Ajouter les générations récentes et leurs variantes.

Exemples :
- Creality K1, K1 Max, K1C, K2 et K2 Plus.
- Bambu Lab A1, A1 Mini, P1P, P1S, X1 et autres générations.
- Prusa MK3, MK4, CORE One et leurs variantes.
- QIDI X-Plus, X-Max et générations récentes.
- Elegoo Neptune et Centauri.
- Anycubic Kobra et Photon lorsque le procédé est pris en charge.
- Flashforge Adventurer et Creator.
- Machines CoreXY récentes.

Vérifier les modèles réellement commercialisés et leurs versions.

## 3.4 Machines communautaires et personnalisées

Intégrer notamment :

- Voron 0.
- Voron 2.4.
- Voron Trident.
- RatRig.
- VzBot.
- HevORT.
- HyperCube.
- Machines custom CoreXY.
- Machines Delta.
- Machines Cartesian.
- Machines à courroie.
- Machines multi-extrudeurs.

Permettre de créer une machine personnalisée à partir d'une architecture existante.

## 3.5 Gestion des variantes

Une même imprimante peut avoir plusieurs configurations.

Exemples :
- Bowden.
- Direct Drive.
- Extrudeur différent.
- Hotend différent.
- Buse différente.
- Carte mère différente.
- Firmware différent.
- Plateau différent.
- Volume d'impression modifié.
- Capteur de nivellement différent.
- Double extrusion.
- Plusieurs outils.
- Modification mécanique.

Ne jamais supposer que deux imprimantes portant le même nom sont nécessairement identiques.

Créer un système :

Fabricant → Modèle → Révision → Configuration matérielle → Firmware → Profil.

L'utilisateur doit pouvoir sélectionner ses modifications dans un assistant simple.

## 3.6 Création d'imprimantes personnalisées

Permettre de configurer une machine qui n'existe pas dans la base.

Paramètres :
- Dimensions X, Y, Z.
- Origine des axes.
- Type de cinématique.
- Nombre d'extrudeurs.
- Diamètre de buse.
- Diamètre de filament.
- Type de plateau.
- Type de nivellement.
- Firmware.
- Températures maximales.
- Accélérations.
- Vitesses.
- Limites mécaniques.
- Commandes de démarrage et de fin.

L'utilisateur doit pouvoir sauvegarder et partager son profil.

---

# 4. IMAGES ET PLATEAUX D'ORIGINE

Je veux une image pour chaque imprimante de la base.

Aucune entrée ne doit rester visuellement vide.

## 4.1 Images

Priorité :

1. Photographie officielle du fabricant avec autorisation.
2. Photographie sous licence libre compatible.
3. Photographie communautaire dont les droits sont vérifiés.
4. Illustration originale réalisée pour APslicer.

Ne jamais récupérer une image au hasard sur Google sans vérifier ses droits.

Chaque image doit posséder :
- Une source.
- Un auteur si connu.
- Une licence.
- Une date de vérification.
- Une référence au modèle exact.

Afficher discrètement la source lorsque cela est nécessaire.

Si aucune photographie autorisée n'existe, créer une illustration originale clairement identifiée comme illustration, sans la faire passer pour une photographie réelle.

## 4.2 Identification visuelle

Les images doivent aider l'utilisateur à reconnaître sa machine.

Prévoir :
- Une vue complète de l'imprimante.
- Une miniature dans les résultats de recherche.
- Un nom de modèle.
- La marque.
- Les variantes.
- Une indication de révision lorsque connue.

Ajouter un comparateur visuel lorsque plusieurs modèles se ressemblent.

## 4.3 Plateaux

Récupérer ou reproduire légalement les plateaux correspondant aux machines.

Chaque plateau doit être associé à la bonne variante.

Données :
- Dimensions physiques.
- Surface réellement imprimable.
- Forme.
- Origine.
- Décalages.
- Zones interdites.
- Obstacles.
- Clips.
- Zones de fixation.
- Texture.
- Positionnement réel des axes.

Prendre en charge les plateaux rectangulaires, circulaires et les géométries particulières.

Utiliser les modèles et textures du moteur existant lorsque leur format est compatible.

Ne pas confondre la taille du plateau physique avec le volume imprimable.

L'utilisateur doit voir un plateau correspondant réellement à sa machine.

---

# 5. BASE UNIVERSELLE DES FILAMENTS

Construire une base évolutive couvrant au minimum plusieurs milliers de références.

Marques à étudier :
eSUN, SUNLU, Polymaker, Prusament, Bambu, Creality, Elegoo, Anycubic, Overture, Fiberlogy, ColorFabb, FormFutura, MatterHackers et les autres fabricants.

Matériaux :
- PLA.
- PLA+.
- PLA mat.
- PLA soie.
- PETG.
- PETG-CF.
- ABS.
- ASA.
- TPU.
- TPE.
- PA.
- Nylon.
- PC.
- PVA.
- HIPS.
- PP.
- Matériaux chargés en carbone.
- Matériaux chargés en bois.
- Matériaux chargés en métal.
- Autres matériaux compatibles.

Pour chaque référence, enregistrer :
- Marque.
- Nom commercial.
- Matériau.
- Diamètre.
- Température de buse.
- Température de plateau.
- Refroidissement.
- Vitesse recommandée.
- Débit maximal si documenté.
- Densité si disponible.
- Rétractation recommandée si pertinente.
- Conditions de séchage.
- Sources.
- Niveau de confiance.

Ne pas inventer les valeurs manquantes.

Distinguer les valeurs fabricant des valeurs communautaires et des valeurs calibrées par l'utilisateur.

Créer des profils génériques lorsque la référence exacte est absente, avec une indication claire.

---

# 6. MOTEUR DE PROFILS ET RÉGLAGES D'ORIGINE

Ne pas se contenter de copier les profils existants.

Construire un système de provenance, de comparaison et de validation.

## 6.1 Sources à exploiter

- Profils officiels des fabricants.
- OrcaSlicer.
- PrusaSlicer.
- Bambu Studio.
- Creality Print.
- Cura.
- SuperSlicer.
- Elegoo Slicer.
- Anycubic Slicer.
- QIDI Slicer.
- MatterControl.
- Kiri:Moto.
- Dépôts communautaires fiables.
- Documentations constructeur.
- Documentations firmware.
- Contributions vérifiées.

## 6.2 Comparaison intelligente

Pour chaque paramètre, enregistrer séparément :

- Valeur constructeur.
- Valeur officielle des slicers.
- Valeur communautaire.
- Valeur issue d'une calibration.
- Valeur retenue par APslicer.
- Justification.
- Source.
- Version de la source.
- Date de vérification.

Ne pas choisir systématiquement la valeur majoritaire.

Une valeur différente peut être parfaitement normale selon la mécanique de la machine.

Ne pas compter plusieurs logiciels dérivés d'une même source comme plusieurs confirmations indépendantes.

## 6.3 Paramètres à contrôler

- Dimensions du plateau.
- Origine des axes.
- Référencement.
- Nombre d'extrudeurs.
- Diamètre des buses.
- Hauteur de couche.
- Largeur d'extrusion.
- Températures.
- Débit.
- Rétraction.
- Vitesse.
- Accélération.
- Jerk.
- Pressure Advance.
- Linear Advance.
- Refroidissement.
- Ventilation.
- Supports.
- Adhérence.
- G-code de démarrage.
- G-code de fin.
- Changement de filament.
- Commandes de purge.
- Capteurs.
- Nivellement.
- Limites mécaniques.
- Compatibilité firmware.

## 6.4 Niveau de confiance

Créer des statuts explicites :

- Officiel fabricant.
- Vérifié par plusieurs sources indépendantes.
- Vérifié automatiquement.
- Testé sur machine physique.
- Communautaire vérifié.
- À vérifier.
- Incomplet.

Un profil ne doit jamais être présenté comme physiquement validé s'il n'a été testé que par logiciel.

## 6.5 Importation des profils

Importer les profils de :
- PrusaSlicer.
- OrcaSlicer.
- Creality Print.
- Bambu Studio.
- Cura.
- Autres formats compatibles.

L'importation doit :
1. Reconnaître le format.
2. Lire les paramètres.
3. Identifier les incompatibilités.
4. Adapter les paramètres compatibles.
5. Préserver les données spécifiques.
6. Afficher les différences.
7. Créer un nouveau profil.
8. Conserver l'original.

Ne jamais prétendre qu'une conversion est parfaite lorsqu'une fonctionnalité n'existe pas dans le format cible.

---

# 7. VALIDATION ET TESTS AUTOMATIQUES

Construire un véritable système de tests.

Ne pas se limiter à vérifier qu'un fichier de profil peut être ouvert.

## 7.1 Tests de configuration

Tester :
- Champs obligatoires.
- Valeurs manquantes.
- Valeurs impossibles.
- Limites mécaniques.
- Dimensions.
- Cohérence des axes.
- Cohérence des extrudeurs.
- Températures.
- Commandes firmware.
- Profils de matériaux.

## 7.2 Tests de découpe

Générer automatiquement des modèles de test.

Exemples :
- Cube.
- Tour de température.
- Test de rétraction.
- Test de débit.
- Test de première couche.
- Test de supports.
- Test multi-extrudeurs.

Vérifier le G-code produit.

## 7.3 Analyse du G-code

Contrôler :
- Déplacements hors plateau.
- Hauteurs Z impossibles.
- Commandes inconnues.
- Commandes incompatibles.
- Mauvais extrudeur sélectionné.
- Chauffage.
- Ventilation.
- Référencement.
- Séquences de démarrage.
- Séquences d'arrêt.
- Extrusion incohérente.
- Rétraction anormale.
- Températures non autorisées.

Ne pas imposer une ligne de purge à toutes les imprimantes. Le comportement doit dépendre du profil et de la machine.

## 7.4 Tests de régression

Chaque correction doit être accompagnée d'un test.

Créer une suite automatisée exécutée lors des modifications du projet.

Comparer les résultats avant et après chaque modification.

## 7.5 Tests physiques

Prévoir un registre des tests réalisés sur :
- Creality K1 Max.
- Voron.
- Autres machines de référence.
- Anet A8.
- AM8.
- Creality CR-X Pro lorsqu'elle sera disponible.

Les tests virtuels et physiques doivent être distingués.

---

# 8. INTERFACE DE DÉCOUPE ET FONCTIONNALITÉS

Étudier les fonctions les plus utiles de tous les slicers concurrents.

Intégrer les fonctions pertinentes sans créer de doublons.

## 8.1 Préparation des modèles

- Import STL.
- Import 3MF.
- OBJ.
- STEP si pris en charge.
- Formats additionnels compatibles.
- Déplacement.
- Rotation.
- Mise à l'échelle.
- Duplication.
- Symétrie.
- Découpe.
- Assemblage.
- Réparation de maillage.
- Détection des erreurs.
- Orientation automatique.
- Placement automatique.
- Organisation de plusieurs objets.
- Gestion de plusieurs plateaux.

## 8.2 Supports

- Supports classiques.
- Supports organiques.
- Supports arborescents.
- Supports peints.
- Supports personnalisés.
- Supports automatiques.
- Réglages par objet.
- Réglages par zone.

## 8.3 Fonctions avancées

- Peinture des couleurs.
- Peinture des supports.
- Peinture des bloqueurs.
- Découpe en plusieurs parties.
- Connecteurs.
- Assemblage.
- Explosions de pièces si pertinent.
- Modificateurs.
- Réglages par objet.
- Réglages par couche.
- Multi-matériaux.
- Multi-extrudeurs.
- Gestion des tours de purge lorsque nécessaires.
- Réduction des déchets.
- Optimisation des changements de filament.

## 8.4 Aperçu

Créer un aperçu fidèle du G-code final.

Afficher :
- Couleurs des matériaux.
- Trajectoires.
- Déplacements.
- Parois.
- Remplissage.
- Supports.
- Températures.
- Vitesses.
- Hauteurs de couches.
- Changements d'outils.
- Temps estimé.
- Quantité de filament.
- Coût estimé si l'utilisateur renseigne son prix.

L'aperçu doit correspondre au fichier réellement exporté.

---

# 9. EXPÉRIENCE DÉBUTANT : IMPRIMER SANS SE PRENDRE LA TÊTE

C'est une priorité majeure.

Un utilisateur qui découvre l'impression 3D doit pouvoir utiliser APslicer sans connaître le vocabulaire technique.

Créer un assistant de première utilisation.

Étapes :

1. Sélectionner la marque.
2. Sélectionner le modèle.
3. Reconnaître la variante.
4. Sélectionner les modifications matérielles éventuelles.
5. Sélectionner le firmware.
6. Sélectionner le diamètre de buse.
7. Sélectionner le filament.
8. Détecter les connexions disponibles.
9. Vérifier la configuration.
10. Terminer.

Les étapes déjà connues doivent être préremplies.

Ne pas demander deux fois les mêmes informations.

Créer des explications courtes et accessibles.

Exemple :

« Votre imprimante possède une buse de 0,4 mm. Cette valeur correspond au diamètre de sortie du filament. Nous avons sélectionné le profil adapté. »

Proposer un bouton :

**Préparer mon impression**

APslicer doit sélectionner automatiquement un profil cohérent et effectuer les contrôles nécessaires.

Avant l'impression, afficher un résumé clair :
- Imprimante.
- Filament.
- Température.
- Durée estimée.
- Quantité de filament.
- Éventuels avertissements.

Si une donnée importante manque, expliquer simplement ce qui doit être vérifié.

Ne jamais masquer une incertitude technique pour donner une impression de simplicité.

---

# 10. GESTION RAPIDE DES IMPRIMANTES

La gestion des machines doit être beaucoup plus rapide que dans les slicers traditionnels.

Créer une bibliothèque visuelle.

L'utilisateur doit pouvoir :
- Rechercher une imprimante.
- Filtrer par marque.
- Filtrer par technologie.
- Filtrer par volume.
- Filtrer par firmware.
- Voir les photographies.
- Voir les variantes.
- Ajouter une machine.
- Dupliquer une configuration.
- Modifier une machine.
- Supprimer une machine.
- Restaurer un profil.
- Importer un profil.
- Exporter un profil.

Ne pas obliger l'utilisateur à parcourir des dizaines de menus.

Ajouter une recherche instantanée.

L'ajout d'une imprimante ne doit pas recharger inutilement toute la bibliothèque.

Les changements doivent être rapides et conserver les autres réglages.

Ajouter un bouton « Imprimante manquante ».

Il ouvre un formulaire permettant de proposer :
- Marque.
- Modèle.
- Photo ou documentation.
- Firmware.
- Modifications.
- Informations complémentaires.

Les contributions doivent être contrôlées avant intégration.

---

# 11. CONNECTIVITÉ ET CONTRÔLE À DISTANCE

Créer un système de connexion indépendant du moteur de découpe.

## 11.1 Connexions

Prendre en charge selon les capacités des machines :

- USB.
- Port série.
- Wi-Fi.
- Ethernet RJ45.
- Réseau local.
- Protocoles compatibles.
- Interfaces constructeur autorisées.

## 11.2 Adaptateurs firmware

Créer des adaptateurs distincts :

- Marlin.
- Klipper avec Moonraker.
- RepRapFirmware.
- Autres interfaces documentées et compatibles.

Ne pas envoyer des commandes propres à un firmware sur une autre machine.

## 11.3 Double connexion

Prévoir Wi-Fi et Ethernet simultanément lorsqu'ils sont disponibles.

Afficher les deux adresses IP lorsque pertinentes.

Ajouter :
- Détection de disponibilité.
- Test de connexion.
- Reconnexion automatique.
- Priorité de connexion.
- Basculement en cas de perte.
- Historique des erreurs.

Ne pas considérer deux connexions comme deux imprimantes différentes si elles correspondent à la même machine.

Éviter les doubles envois d'impression.

## 11.4 Surveillance

Afficher :
- État de la machine.
- Température de buse.
- Température du plateau.
- Progression.
- Temps restant estimé.
- Ventilation.
- État des axes si disponible.
- Caméra si compatible.
- Alertes.
- Historique.

## 11.5 Envoi de G-code

Permettre :
- Envoi du fichier.
- Vérification de la destination.
- Affichage de la progression.
- Annulation.
- Pause.
- Reprise.
- Arrêt.

Vérifier que le fichier correspond au profil et à la machine sélectionnée.

## 11.6 Firmware

Prévoir une section de gestion des firmwares.

Mais attention :

Ne jamais envoyer automatiquement un firmware à une machine sur la seule base de son nom.

Identifier précisément :
- Carte mère.
- Révision.
- Processeur.
- Bootloader.
- Firmware actuel.
- Firmware compatible.
- Méthode de mise à jour.

Utiliser uniquement des fichiers provenant de sources officielles ou de projets dont les droits et la compatibilité sont vérifiés.

Exiger une confirmation explicite avant toute opération de mise à jour.

Prévoir une sauvegarde et une procédure de récupération lorsqu'elles sont disponibles.

---

# 12. BIBLIOTHÈQUE DE MODÈLES INTÉGRÉE

Créer un onglet « Modèles ».

Il doit permettre de consulter plusieurs plateformes sans quitter APslicer.

Plateformes à étudier :
- Printables.
- Thingiverse.
- Cults3D.
- MakerWorld.
- Bibliothèques officielles des fabricants.
- Autres plateformes compatibles.

## 12.1 Interface

Créer un menu déroulant pour sélectionner le site.

Afficher :
- Page d'accueil.
- Recherche.
- Catégories.
- Résultats.
- Fiches des modèles.
- Images.
- Description.
- Auteur.
- Licence.
- Formats disponibles.

## 12.2 Téléchargement

L'objectif est de pouvoir télécharger un modèle et l'envoyer directement sur le plateau APslicer.

Formats :
- STL.
- 3MF.
- OBJ.
- STEP lorsque disponible.

Workflow :

1. L'utilisateur trouve un modèle.
2. Il sélectionne le téléchargement.
3. APslicer récupère le fichier par une méthode autorisée.
4. Le fichier est vérifié.
5. Le modèle est importé sur le plateau.
6. L'utilisateur peut le préparer immédiatement.

## 12.3 Connexion aux plateformes

Permettre l'authentification lorsque les plateformes proposent une méthode compatible et autorisée.

Ne pas contourner les protections des sites.

Ne pas effectuer de scraping interdit.

Privilégier les API officielles, les liens de téléchargement autorisés et les pages web intégrées lorsque les conditions d'utilisation le permettent.

Ne pas exposer les mots de passe ou jetons d'accès.

## 12.4 Fonctions supplémentaires

- Favoris.
- Historique.
- Téléchargements.
- Recherche par catégorie.
- Recherche par nom.
- Recherche par auteur.
- Importation directe.
- Aperçu 3D.
- Vérification de licence.
- Détection des fichiers déjà téléchargés.

Étudier les possibilités de recadrage, de sélection de fichiers et d'importation directe, sans prétendre qu'une plateforme autorise toutes ces opérations.

---

# 13. PERFORMANCE ET FLUIDITÉ

La rapidité est une priorité absolue.

Je ne veux pas d'une interface qui met plusieurs secondes à répondre à chaque action.

## 13.1 Règles

- Aucun rechargement complet de l'interface pour changer d'imprimante.
- Aucun rechargement complet des profils après une modification.
- Aucun blocage de l'interface pendant une opération longue.
- Aucun calcul lourd sur le thread principal.
- Chargement progressif des bibliothèques.
- Mise en cache intelligente.
- Indexation des profils.
- Recherche instantanée.
- Préchargement des données utiles.
- Gestion mémoire rigoureuse.
- Libération des ressources inutilisées.

## 13.2 Optimisation

Séparer les tâches :
- Interface.
- Découpe.
- Recherche.
- Téléchargement.
- Analyse G-code.
- Communication imprimante.
- Gestion des profils.

Utiliser des tâches asynchrones et des mécanismes adaptés à l'architecture existante.

Ne pas recalculer une opération lorsqu'aucune donnée utile n'a changé.

## 13.3 Mesures

Créer des tests de performance pour :
- Ouverture.
- Changement d'imprimante.
- Changement de filament.
- Ouverture des paramètres.
- Recherche de profil.
- Importation de modèle.
- Découpe.
- Aperçu.
- Envoi d'impression.

Enregistrer les temps de réponse.

Comparer les résultats entre versions.

L'interface doit rester utilisable sur un PC ancien avec des ressources limitées.

---

# 14. CORRECTION DES PROBLÈMES DES AUTRES SLICERS

Créer un programme permanent de veille qualité.

Étudier les problèmes des utilisateurs d'OrcaSlicer, PrusaSlicer, Cura, Creality Print, Bambu Studio, SuperSlicer et autres projets.

Ne pas se limiter aux bugs connus aujourd'hui.

Surveiller régulièrement :
- GitHub Issues.
- Pull Requests.
- Discussions.
- Forums officiels.
- Communautés.
- Retours utilisateurs.
- Documentation.

## 14.1 Catégories à surveiller

- Plantages.
- Fuites mémoire.
- Lenteurs.
- Blocages.
- Profils corrompus.
- Paramètres perdus.
- Problèmes d'importation.
- Problèmes d'exportation.
- Aperçu incorrect.
- G-code incorrect.
- Supports défectueux.
- Mauvaise rétraction.
- Mauvaise extrusion.
- Gestion des températures.
- Gestion multi-matériaux.
- Mauvais calcul du temps.
- Problèmes de communication.
- Connexions instables.
- Problèmes d'affichage.
- Problèmes d'accessibilité.
- Problèmes Linux et Windows.

## 14.2 Processus de correction

Pour chaque problème :

1. Identifier le signalement.
2. Vérifier qu'il est réel.
3. Vérifier la version concernée.
4. Rechercher un correctif existant.
5. Reproduire le problème.
6. Identifier sa cause.
7. Développer une correction.
8. Ajouter un test de non-régression.
9. Vérifier que les autres fonctions ne sont pas cassées.
10. Documenter le résultat.

Créer un registre des problèmes.

Statuts :
- À étudier.
- Reproductible.
- En correction.
- Corrigé.
- Testé.
- Non reproductible.
- Dépendance externe.

Ne pas annoncer qu'un problème est corrigé sans preuve.

Ne pas intégrer automatiquement des modifications non vérifiées provenant d'autres forks.

---

# 15. MISES À JOUR ET SAUVEGARDE

Créer un système de mises à jour fiable.

Fonctions :
- Recherche de mise à jour.
- Téléchargement.
- Vérification d'intégrité.
- Vérification de signature lorsque disponible.
- Installation.
- Historique des versions.
- Retour à une version précédente lorsque possible.

Sauvegarder avant une mise à jour :
- Imprimantes.
- Filaments.
- Profils.
- Paramètres.
- Préférences.
- Projets.
- Configurations réseau.

Les mises à jour ne doivent jamais effacer les configurations personnelles.

Ajouter une possibilité de restauration complète.

Prévoir une sauvegarde locale hors ligne.

---

# 16. CONFIDENTIALITÉ ET SÉCURITÉ

APslicer doit fonctionner localement autant que possible.

- Pas de télémétrie imposée.
- Pas de collecte inutile.
- Pas de transmission de fichiers sans consentement.
- Protection des identifiants réseau.
- Stockage sécurisé des jetons.
- Vérification des fichiers téléchargés.
- Prévention des fichiers malveillants.
- Confirmation avant les commandes sensibles.
- Aucun firmware non vérifié.
- Aucun téléchargement automatique douteux.

Les connexions à distance doivent être protégées.

Ne pas exposer une imprimante directement à Internet sans mécanisme de sécurité adapté.

---

# 17. LICENCES ET PROVENANCE

Le projet doit être légalement distribuable.

Vérifier :
- Licence du moteur.
- Licence des bibliothèques.
- Licence des profils.
- Licence des photographies.
- Licence des textures.
- Licence des logos.
- Licence des icônes.
- Licence des modèles de test.

Créer un registre des ressources.

Pour chaque élément :
- Nom.
- Origine.
- Auteur.
- Licence.
- Conditions.
- Attribution nécessaire.
- Autorisation de redistribution.
- Date de vérification.

Ne jamais supposer qu'un fichier trouvé dans un autre slicer peut être redistribué sans condition.

Respecter les obligations AGPL-3.0 et les licences des dépendances.

Les marques et logos doivent être utilisés uniquement dans les conditions autorisées.

---

# 18. COMMUNAUTÉ ET CONTRIBUTIONS

Créer un système permettant aux utilisateurs de faire évoluer la base.

Fonctions :
- Proposer une imprimante.
- Proposer un profil.
- Corriger une valeur.
- Ajouter une photographie autorisée.
- Ajouter une texture.
- Proposer une variante.
- Signaler un bug.
- Proposer une traduction.

Les contributions doivent être vérifiées.

Créer un historique des changements.

Permettre de revenir à une ancienne version d'un profil.

Ne jamais remplacer automatiquement un profil officiel par une contribution communautaire non vérifiée.

---

# 19. DISTRIBUTION

Préparer :

**Windows**
- Version installable.
- Version portable.
- Mise à jour.
- Désinstallation propre.

**Linux**
- AppImage si adapté.
- Flatpak si adapté.
- Paquet natif lorsque pertinent.

**Microsoft Store**
- Préparation d'une distribution gratuite.
- Respect des exigences de la plateforme.

**macOS**
- Étude ultérieure.
- Vérification des dépendances.
- Vérification des performances et de la compatibilité.

Créer un dépôt GitHub professionnel.

Page française et anglaise.

Afficher :
- Présentation.
- Fonctionnalités.
- Compatibilité.
- Captures d'écran.
- Historique des versions.
- Documentation.
- Contributions.
- Licences.
- Bouton Télécharger très visible.

---

# 20. VALIDATION SUR DE VRAIES MACHINES

Priorité de validation :

1. Creality K1 Max.
2. Voron.
3. Autres machines disponibles.
4. Anet A8 et AM8 lorsque disponibles.
5. Creality CR-X Pro lorsque disponible.

Tester :
- Reconnaissance.
- Profil.
- Plateau.
- Découpe.
- G-code.
- Températures.
- Déplacements.
- Première couche.
- Impression complète.
- Connexion.
- Envoi.
- Surveillance.

Conserver les captures d'écran et les rapports.

Une version ne doit être déclarée stable que lorsque les tests correspondants ont réussi.

---

# 21. ORGANISATION DU DÉVELOPPEMENT

Ne développe pas tout simultanément.

Utilise des étapes indépendantes.

Pour chaque étape :

1. Présenter l'objectif.
2. Examiner l'existant.
3. Identifier les fichiers concernés.
4. Présenter les modifications prévues.
5. Réaliser les modifications.
6. Compiler.
7. Tester.
8. Comparer les résultats.
9. Fournir des captures d'écran réelles.
10. Documenter les résultats.
11. Sauvegarder une version stable.

Ne passe pas à l'étape suivante si l'étape actuelle présente des erreurs bloquantes.

Ne prétends jamais qu'une fonction est terminée parce que son bouton existe.

Une fonctionnalité est terminée uniquement si elle fonctionne réellement.

## Documents à maintenir

- ROADMAP.md
- ARCHITECTURE.md
- PRINTER_DATABASE.md
- FILAMENT_DATABASE.md
- PROFILE_PROVENANCE.md
- LICENSES.md
- BUG_TRACKER.md
- TEST_REPORTS.md
- PERFORMANCE.md
- CHANGELOG.md

---

# 22. EXIGENCES PARTICULIÈRES POUR L'INTERFACE

Avant de développer une nouvelle interface, réalise une analyse visuelle des meilleures interfaces existantes.

Étudie notamment :
- La disposition d'OrcaSlicer.
- L'organisation des réglages de PrusaSlicer.
- La page d'accueil de Bambu Studio.
- Les bibliothèques de Creality Print.
- Les fonctions de préparation de Cura.

Ne copie pas leurs interfaces.

Construis une identité APslicer cohérente.

Prépare des maquettes et des captures d'écran de chaque page principale avant de considérer l'interface comme finalisée.

Je veux notamment voir :

1. Accueil.
2. Sélection d'imprimante.
3. Bibliothèque d'imprimantes.
4. Bibliothèque de filaments.
5. Préparation du plateau.
6. Paramètres Simple.
7. Paramètres Avancé.
8. Paramètres Expert.
9. Bibliothèque de modèles.
10. Connexion réseau.
11. Surveillance de l'imprimante.
12. Historique.
13. Paramètres généraux.

Vérifier les résolutions d'écran et les fenêtres redimensionnées.

Aucun texte ne doit être coupé.

Aucun menu ne doit recouvrir une information importante.

Aucun bouton ne doit être décoratif ou inactif.

---

# 23. OBJECTIF FINAL

Je veux qu'un débutant puisse installer APslicer, sélectionner son imprimante, son filament, importer un modèle et lancer son impression sans devoir apprendre le fonctionnement de tous les paramètres.

Je veux aussi qu'un utilisateur expert puisse accéder à des réglages très poussés et personnaliser intégralement sa machine.

Je veux que les propriétaires d'imprimantes anciennes, rares, chinoises, personnalisées ou modernes puissent trouver leur machine.

Je veux que chaque imprimante dispose d'une représentation visuelle, d'un profil documenté et d'une configuration correspondant réellement à sa variante.

Je veux que les meilleurs outils de tous les slicers soient réunis dans un environnement cohérent.

Je veux que le logiciel soit rapide, stable, lisible, gratuit et durable.

Je veux qu'APslicer devienne une référence dans l'impression 3D.

**APslicer ne doit pas être le slicer qui possède le plus de boutons. Il doit être le slicer qui permet de faire le plus de choses avec le moins de complications possible.**

---

# 24. PREMIÈRE ACTION À EFFECTUER

Ne commence pas à développer toutes ces fonctionnalités immédiatement.

Commence par réaliser un audit complet du projet APslicer dans son état actuel.

Je veux recevoir :

1. La version actuelle.
2. Les fonctionnalités réellement opérationnelles.
3. Les fonctionnalités partiellement développées.
4. Les fonctionnalités absentes.
5. Les bugs connus.
6. L'état des profils d'imprimantes.
7. L'état des profils de filaments.
8. L'état des images et plateaux.
9. L'état de l'interface.
10. L'état des tests.
11. Les problèmes d'architecture.
12. Les risques de licences.
13. Les améliorations prioritaires.

Pour chaque fonctionnalité, indique son état réel et les preuves disponibles.

Ne confonds pas une fonctionnalité annoncée avec une fonctionnalité opérationnelle.

Ensuite, propose un plan de développement ordonné et réaliste.

**Ne modifie aucun fichier pendant cet audit. Ne supprime rien. Ne remplace rien. Ne lance aucune migration destructive.**

Attends ma validation avant d'entamer les nouvelles modifications.

Le projet doit avancer progressivement, avec des résultats visibles et vérifiables.

**Notre objectif : construire APslicer, pas simplement repeindre OrcaSlicer.**