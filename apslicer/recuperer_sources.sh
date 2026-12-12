#!/bin/bash
# Télécharge (ou met à jour) les profils libres de tous les slicers utilisés par APslicer.
set -uo pipefail
S="${ANT_SRC:?ANT_SRC manquant}"
mkdir -p "$S"; cd "$S" || exit 1
clone() { # dossier dépôt [chemins...]
  local d=$1 r=$2; shift 2
  rm -rf "$d"
  if [ $# -gt 0 ]; then
    git clone -q --depth 1 --filter=blob:none --sparse "https://github.com/$r.git" "$d" && (cd "$d" && git sparse-checkout set --no-cone "$@")
  else
    git clone -q --depth 1 "https://github.com/$r.git" "$d"
  fi || echo "ATTENTION : $r indisponible"
}
clone orca OrcaSlicer/OrcaSlicer '/resources/profiles/' '/resources/printers/' '/scripts/' '/src/libslic3r/'
clone crealityprint CrealityOfficial/CrealityPrint '/resources/profiles/'
clone elegoo ELEGOO-3D/ElegooSlicer '/resources/profiles/'
clone anycubic ANYCUBIC-3D/AnycubicSlicerNext '/resources/profiles/'
clone qidi QIDITECH/QIDIStudio '/resources/profiles/'
clone snapmaker Snapmaker/OrcaSlicer '/resources/profiles/Snapmaker.json' '/resources/profiles/Snapmaker/'
clone bambu bambulab/BambuStudio '/resources/profiles/BBL.json' '/resources/profiles/BBL/machine/'
clone prusa prusa3d/PrusaSlicer-settings-non-prusa-fff
clone prusa_own prusa3d/PrusaSlicer-settings-prusa-fff
clone superslicer slic3r/slic3r-profiles
clone cura Ultimaker/Cura '/resources/definitions/' '/resources/extruders/'
clone fdm_materials Ultimaker/fdm_materials
clone mc MatterHackers/MatterControl '/StaticData/Profiles/'
clone kiri GridSpace/grid-apps '/src/kiri/dev/fdm/'
clone marlin MarlinFirmware/Configurations '/config/examples/**/Configuration.h'
clone klipper Klipper3d/klipper '/config/printer-*.cfg'
clone cura_meshes Ultimaker/Cura '/resources/meshes/'
clone spoolmandb Donkie/SpoolmanDB '/filaments/'
echo "Sources prêtes dans $S"
