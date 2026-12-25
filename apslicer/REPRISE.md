> **À lire en premier : apslicer/PLAN_4_0.md** (plan à jour, 25/12/2026).

# Reprise automatique du chantier APslicer 2

À lire en premier par toute session qui reprend le travail (Antho a donné toutes les autorisations le 11/12/2026 :
travailler seul, sans questions, jusqu'à ce qu'APslicer 2 soit complet ; objectif : version de test complète le 12/12 vers midi).

## Où
- Dépôt GitHub AntPlayer0/APslicer, **branche `apslicer-2`** (la copie). Ne jamais pousser sur `main` (la 1.2.0 y est mise de côté).
- Tout changement du code passe par `apslicer/rebrand.py` et `apslicer/patch_*.py` (idempotents : lancer rebrand.py 2 fois, le 2e passage ne doit rien rajouter), puis commit + push des fichiers patchés.
- Fichiers propres à APslicer : `src/slic3r/GUI/APslicer*.hpp`, `src/slic3r/Utils/APslicerNetwork.hpp` (en-têtes seuls, pas de CMake à toucher).
- Profils : `ANT_SRC=<sources> bash apslicer/pipeline.sh resources/profiles --sans-telechargement` (sources : `bash apslicer/recuperer_sources.sh`).
- Pas de mention de Claude dans les commits. Messages à Antho : français, très courts, sans jargon.

## Fabrication et contrôle
- Push sur `apslicer-2` qui touche `src/`, `resources/`… → workflow « APslicer 2 - version de test Windows (rapide) » (Windows + Linux, sans Mac ni tests). Mettre `[skip ci]` dans le message pour accumuler sans relancer.
- Test de découpe de toutes les imprimantes : workflow « APslicer - test de découpe de toutes les imprimantes » (lancé quand les profils changent) ; lire les lignes `ERR` dans les journaux des jobs.
- Captures de contrôle : `gh workflow run apslicer_captures.yml -R AntPlayer0/APslicer --ref apslicer-2 -f run_id=<run rapide>` puis branche `captures`. Regarder les images AVANT d'envoyer une version à Antho.
- Pour Antho : lien de la page du run rapide, artifact « …_x64_portable » en bas, à dézipper sur D ou I. Le lien de téléchargement expire en 10 minutes.

## Ce qu'Antho veut (tout doit y être)
Lire `apslicer/A_FAIRE.md` (cases à cocher) et `apslicer/PROMPT_MAITRE.md` (cahier des charges complet). En résumé :
- Images de toutes les imprimantes : de vraies photos partout où c'est possible (sources des autres slicers, fabricants, Wikimedia, Openverse… source écrite en petit) ; dessins seulement en dernier recours ; jamais une image qui ne montre pas l'imprimante (liste `apslicer/photos/refusees.json`).
- Réglages fiables pour toutes les imprimantes (test de découpe à 100 %).
- Préparer façon PrusaSlicer : plateau en grand, un seul panneau à droite ; réglages impression / filament / imprimante en pages entières ; pas de fenêtres pop-up.
- Tous les réglages et outils d'Orca, PrusaSlicer, Creality Print, Bambu Studio, Cura réunis, sans doublon (outils du plateau, clic droit, curseur des couches, résumé de l'aperçu, multicolore).
- Import des profils des autres slicers ; onglet Modèles ; Wi-Fi + câble ; connexion Creality / Klipper (Moonraker) / OctoPrint bien visible.
- Assistant de premier démarrage, bibliothèque d'imprimantes avec recherche et filtres, « Imprimante manquante », « Faire évoluer APslicer ».
- Couleurs : tout suit la couleur principale (plus de vert/turquoise d'origine) ; couleurs du texte, du fond, du plateau.
- Jamais « on ne peut pas » : toujours une solution de remplacement.
- Le graphisme fin vient plus tard : d'abord que tout marche.
