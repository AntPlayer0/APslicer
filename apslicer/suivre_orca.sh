#!/usr/bin/env bash
# APslicer : reprendre les nouveautés d'OrcaSlicer depuis le dernier point suivi (apslicer/BASE_ORCA).
# Le dépôt APslicer n'a pas l'historique d'OrcaSlicer (il n'est plus une « copie » GitHub) : on applique donc
# fichier par fichier ce qui a changé chez OrcaSlicer entre BASE_ORCA et sa dernière version.
#  - fichier qu'APslicer n'a pas touché : on prend la nouvelle version d'OrcaSlicer ;
#  - fichier modifié des deux côtés : fusion à trois, et en cas de conflit la version d'OrcaSlicer gagne
#    (comme avant avec « merge -X theirs ») ; rebrand.py remet ensuite la marque APslicer.
# usage : suivre_orca.sh   (dans le dépôt, avec un remote « upstream » vers OrcaSlicer)
set -euo pipefail
BASE=$(tr -d ' \n' < apslicer/BASE_ORCA)
git fetch --no-tags --quiet upstream main
git fetch --no-tags --quiet upstream "$BASE" 2>/dev/null || true
NEW=$(git rev-parse upstream/main)
if [ "$BASE" = "$NEW" ]; then echo "OrcaSlicer : rien de nouveau"; exit 0; fi
git cat-file -e "$BASE^{commit}" || { echo "::warning::BASE_ORCA introuvable chez OrcaSlicer"; exit 0; }
n=0; f=0
while IFS=$'\t' read -r st a b; do
  case "$st" in
    D)  [ -e "$a" ] && git rm -q -- "$a" && n=$((n+1)) ;;
    A)  mkdir -p "$(dirname "$a")"; git show "$NEW:$a" > "$a"; git add -- "$a"; n=$((n+1)) ;;
    R*) mkdir -p "$(dirname "$b")"; git show "$NEW:$b" > "$b"; git add -- "$b"; [ -e "$a" ] && git rm -q -- "$a"; n=$((n+1)) ;;
    M|T)
      if [ ! -e "$a" ]; then continue; fi
      if git show "$BASE:$a" | cmp -s - "$a"; then
        git show "$NEW:$a" > "$a"
      else
        git show "$BASE:$a" > /tmp/aps_base; git show "$NEW:$a" > /tmp/aps_new
        git merge-file -q --theirs "$a" /tmp/aps_base /tmp/aps_new || true
        f=$((f+1))
      fi
      git add -- "$a"; n=$((n+1)) ;;
  esac
done < <(git diff --name-status -M "$BASE" "$NEW")
echo "$NEW" > apslicer/BASE_ORCA
git add apslicer/BASE_ORCA
echo "OrcaSlicer : $n fichier(s) repris, dont $f fusionné(s) avec les changements d'APslicer"
