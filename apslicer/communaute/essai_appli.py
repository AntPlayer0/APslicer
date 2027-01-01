#!/usr/bin/env python3
# Essai de l'onglet Communauté dans la vraie application : essai_appli.py <AppRun> <dossier resources extrait> <sortie>
import json, os, shutil, subprocess, sys, tempfile, time
app, res, sortie = sys.argv[1:4]
ici = os.path.dirname(os.path.abspath(__file__))
os.makedirs(sortie, exist_ok=True)
page = os.path.join(res, 'web/orca/communaute.html')
texte = open(page, encoding='utf-8').read()
open(page, 'w', encoding='utf-8').write(texte.replace('https://*.antplayer345.workers.dev', 'http://127.0.0.1:8799 https://*.antplayer345.workers.dev').replace('<script src="couleur.js">', '<script src="essai_appli.js"></script>\n<script src="couleur.js">'))
shutil.copy(os.path.join(ici, 'essai_appli.js'), os.path.join(res, 'web/orca/essai_appli.js'))
journal = open(os.path.join(sortie, 'serveur.txt'), 'w+')
serveur = subprocess.Popen(['node', '--no-warnings', os.path.join(ici, 'serveur_essai.mjs')], stdout=journal, stderr=subprocess.STDOUT)
outil = [sys.executable, 'tools/mcp/orca_mcp.py']
def mcp(*a):
    r = subprocess.run([*outil, *a], capture_output=True, text=True, timeout=260); print(a[:2], r.returncode, (r.stdout + r.stderr)[-200:], flush=True)
donnees = tempfile.mkdtemp()
mcp('launch', '--xvfb', '--width', '1366', '--height', '768', '--bin', app, '--datadir', donnees, '--vendor', 'Creality', '--printer', 'Creality K1 Max@0.4', '--')
mcp('call', 'dialog_answer', json.dumps({'button': 'close'}))
mcp('call', 'view_set', json.dumps({'tab': 'apslicer_communaute'}))
for _ in range(60):
    time.sleep(2); journal.seek(0); t = journal.read()
    if 'RESULTAT' in t: break
mcp('screenshot', os.path.join(sortie, 'communaute.png'), '--target', 'main')
mcp('call', 'view_set', json.dumps({'tab': 'prepare'})); time.sleep(3)
mcp('screenshot', os.path.join(sortie, 'preparer.png'), '--target', 'main')
mcp('stop'); serveur.terminate()
print(t)
r = json.loads(t.split('RESULTAT ', 1)[1].splitlines()[0]) if 'RESULTAT ' in t else {}
fautes = [n for n, bon in {
    'réponse': bool(r), 'erreur': 'erreur' not in r, 'rien de privé': r.get('prive') == [], 'publié': 'id' in (r.get('publie') or {}), 'appliqué': r.get('applique') == {'ok': True},
    'choisi': (r.get('apres') or [0] * 4)[1:] == ['Essai communauté 1', 'Essai communauté 1', '0.16'], 'deuxième nom': (r.get('apres2') or [0])[0] == 'Essai communauté 1 2', 'valeur illisible ignorée': isinstance(r.get('mauvais'), dict)}.items() if not bon]
print('FAUTES', fautes); sys.exit(bool(fautes))
