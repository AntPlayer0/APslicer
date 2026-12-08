#!/usr/bin/env bash
# Vraies captures d'écran d'APslicer (Linux, écran virtuel Xvfb), pour montrer l'interface.
# Usage : captures.sh <AppRun> <dossier de sortie>
set -u
BIN="$1"; OUT="$2"; mkdir -p "$OUT"
M="python3 tools/mcp/orca_mcp.py"
D="$RUNNER_TEMP/datadir"; mkdir -p "$D"
BENCHY="$PWD/resources/handy_models/3DBenchy.drc"
shot() { $M screenshot "$OUT/$1.png" --target "${2:-main}" || echo "capture $1 ratée"; }

T0=$(date +%s)
$M launch --xvfb --bin "$BIN" --datadir "$D" -- || { cat "$D/mcp-launch.log" | tail -50; exit 1; }
echo "démarrage : $(( $(date +%s) - T0 )) s" > "$OUT/demarrage.txt"
$M call window_set '{"width":1600,"height":950}' || true
$M call app_wait '{"for":"idle"}' || true
shot 01_preparer_vide
$M tools > "$OUT/outils.txt" || true
$M call project_import "{\"paths\":[\"$BENCHY\"]}" --wait || true
$M call app_wait '{"for":"idle"}' || true
shot 02_preparer_benchy
$M call preferences_set '{"values":{"apslicer_accent":"#7C3AED"}}' > "$OUT/couleur.json" 2>&1 || true
$M call window_open '{"window":"preferences"}' || true
sleep 3; shot 03_preferences dialog
$M call preferences_get > "$OUT/preferences.json" || true
$M call window_list > "$OUT/fenetres.json" || true
$M stop || true

# 2e lancement : la couleur violette choisie doit s'appliquer
$M launch --xvfb --bin "$BIN" --datadir "$D" -- || exit 0
$M call window_set '{"width":1600,"height":950}' || true
$M call project_import "{\"paths\":[\"$BENCHY\"]}" --wait || true
$M call app_wait '{"for":"idle"}' || true
shot 04_couleur_violette
$M call preferences_set '{"values":{"dark_color_mode":true}}' > "$OUT/sombre.json" 2>&1 || true
sleep 3; shot 05_sombre_violet
$M stop || true
ls -la "$OUT"
