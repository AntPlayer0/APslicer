#!/usr/bin/env python3
# Captures d'écran d'APslicer langue par langue (Linux, écran virtuel), pour voir si un texte est coupé ou déborde.
# Usage : captures_langues.py <AppRun> <dossier de sortie> <langue> [<langue>…]   (langues : codes de localization/i18n)
import json, os, subprocess, sys, tempfile, time

app, sortie, langues = sys.argv[1], sys.argv[2], sys.argv[3:]
CODES = {'ca': 'ca_ES', 'cs': 'cs_CZ', 'de': 'de_DE', 'en': 'en_US', 'es': 'es_ES', 'eu': 'eu_ES', 'fr': 'fr_FR', 'hu': 'hu_HU',
         'it': 'it_IT', 'ja': 'ja_JP', 'ko': 'ko_KR', 'lt': 'lt_LT', 'nl': 'nl_NL', 'pl': 'pl_PL', 'pt_BR': 'pt_BR', 'ru': 'ru_RU',
         'sv': 'sv_SE', 'th': 'th_TH', 'tr': 'tr_TR', 'uk': 'uk_UA', 'vi': 'vi_VN', 'zh_CN': 'zh_CN', 'zh_TW': 'zh_TW'}
OUTIL = [sys.executable, 'tools/mcp/orca_mcp.py']


def mcp(*args, delai=150):
    try:
        r = subprocess.run([*OUTIL, *args], capture_output=True, text=True, timeout=delai)
        if r.returncode:
            print('  ÉCHEC', args[:3], (r.stdout + r.stderr)[-300:], flush=True); return r.stdout + r.stderr
        return r.stdout
    except subprocess.TimeoutExpired:
        print('  TROP LONG', args[:3], flush=True)
        return ''


def appel(outil, **args):
    return mcp('call', outil, json.dumps(args))


# « fr-dyslexie » : même langue, avec les réglages d'accessibilité
ACCES = {'dyslexie': {'apslicer_police': 'dyslexie', 'apslicer_taille_texte': '110'},
         'vue': {'apslicer_police': 'lisible', 'apslicer_taille_texte': '120', 'apslicer_contraste': 'true', 'apslicer_vision': 'rouge_vert'},
         'ordre': {'apslicer_ordre_onglets': 'apslicer_filament|home|prepare|preview|project', 'apslicer_onglets_caches': 'apslicer_models',
                   'apslicer_largeur_barre': '35', 'apslicer_taille_resume': '80'},
         'jaune': {'apslicer_accent': '#FFD400', 'dark_color_mode': '0'}, # pire cas : texte sur une couleur très claire
         'encre': {'apslicer_accent': '#0B1233', 'apslicer_bg_color': '#2D2D31'}, # bleu encre presque noir
         'fondencre': {'apslicer_bg_color': '#0A1030', 'apslicer_accent': '#39FF14', 'dark_color_mode': '0'}, # fond très foncé, mode clair coché
         'noir': {'apslicer_bg_color': '#000000', 'apslicer_accent': '#1A1A1A', 'dark_color_mode': '1'},
         'fondjaune': {'apslicer_bg_color': '#FFF176', 'apslicer_accent': '#FFEB3B', 'dark_color_mode': '1'},
         'violet': {'apslicer_accent': '#7C3AED', 'apslicer_bg_color': '#2D2D31', 'dark_color_mode': '1', 'aps_onglets': 'droite', 'apslicer_icones_plateau': 'haut', 'apslicer_place_outils': 'gauche', 'apslicer_gcode_petit': 'oui',
                    'apslicer_gcode_taille': '260|120'}}

for langue in langues:
    print('==', langue, flush=True)
    donnees = tempfile.mkdtemp(prefix=f'ap_{langue}_')
    dossier = os.path.join(sortie, langue)
    os.makedirs(dossier, exist_ok=True)

    def capture(nom, cible='main', attente=3):
        time.sleep(attente)
        mcp('screenshot', os.path.join(dossier, nom + '.png'), '--target', cible)

    lancer = ['launch', '--xvfb', '--width', '1366', '--height', '768', '--bin', app, '--datadir', donnees,
              '--vendor', 'Creality', '--printer', 'Creality K1 Max@0.4', '--']
    # 1er lancement : crée les réglages ; puis on choisit la langue et on relance, comme le fait le logiciel
    mcp(*lancer, delai=240)
    mcp('stop')
    conf = os.path.join(donnees, 'APslicer.conf')
    texte = open(conf, encoding='utf-8').read()
    reglages, _ = json.JSONDecoder().raw_decode(texte)
    reglages.setdefault('app', {})['language'] = CODES[langue.split('-')[0]]
    reglages['app'].update(ACCES.get(langue.partition('-')[2], {}))
    if langue.startswith('fr'): reglages['app']['apslicer_visite_vue'] = 'montrer'  # la visite de bienvenue, à photographier aussi
    with open(conf, 'w', encoding='utf-8') as f:
        json.dump(reglages, f, indent=2, ensure_ascii=False)
        f.write('\n')
    mcp(*lancer, delai=240)
    appel('window_set', width=1366, height=768)
    appel('app_wait', **{'for': 'idle'})
    appel('settings_set_mode', mode='expert')
    if langue.startswith('fr'):
        capture('00_visite', attente=6)  # fenêtre non bloquante : elle est sur l'image principale
        appel('widget_click', target={'label': 'Sauter'})
    appel('view_set', tab='prepare')
    capture('01_preparer', attente=6)
    mcp('call', 'project_import', json.dumps({'paths': [os.path.abspath('resources/handy_models/3DBenchy.drc')]}), '--wait')
    appel('window_set', width=1100, height=768)
    capture('01b_preparer_etroit', attente=6)
    appel('window_set', width=1366, height=768)
    for i, onglet in enumerate(('apslicer_print_settings', 'apslicer_filament', 'apslicer_printer', 'apslicer_communaute', 'home'), 2):
        appel('view_set', tab=onglet)
        capture(f'{i:02d}_{onglet}', attente=5)
    if langue in ('fr', 'fr-noir', 'fr-violet', 'fr-fondjaune', 'fr-jaune'):  # réglages modifiés : dans la couleur choisie, plus jamais en orange
        print(appel('settings_set', type='printer', values={'printable_height': '250'})[:300], flush=True)
        print(appel('settings_set', type='print', values={'layer_height': '0.16', 'wall_loops': '4'})[:300], flush=True)
        for n, onglet in ((21, 'apslicer_printer'), (22, 'apslicer_print_settings')):
            appel('view_set', tab=onglet)
            capture(f'{n}_modifie_{onglet}', attente=4)
    appel('view_set', tab='prepare')
    for onglet in (os.environ.get('ONGLETS_PREFS') or 'general,control').split(','):
        appel('window_open', window='preferences', tab=onglet)
        capture(f'10_preferences_{onglet}', 'dialog')
        appel('keyboard_press', keys='Escape')
        appel('dialog_answer', button='close')
    if langue.endswith(('-violet', '-ordre')):
        # le projet doit rester là quand l'affichage change, et l'aperçu suivre la couleur principale
        appel('window_open', window='preferences', tab='general')
        case = {'fr': 'Contraste renforcé'}[langue.split('-')[0]]
        print(appel('widget_click', target={'label': case})[:600], flush=True)
        liste = appel('widget_list')
        print('\n'.join(l for l in liste.splitlines() if 'ontraste' in l)[:900], flush=True)
        print(appel('dialog_answer', button='close')[:400], flush=True)
        capture('13_projet_garde', attente=25)
        print(mcp('call', 'plate_slice', '{}', '--wait')[-600:], flush=True)
        appel('view_set', tab='preview')
        capture('14_apercu', attente=8)
        appel('view_set', tab='prepare')
        print('\n'.join(l for l in appel('widget_list').splitlines() if 'alibration' in l or 'mpressions' in l)[:1500], flush=True)
        print(appel('widget_click', target={'menu': 'Calibration>Améliorer mes impressions...'})[:400], flush=True)
        capture('15_guide', 'dialog')
        appel('keyboard_press', keys='Escape')
    if langue.split('-')[0] in ('fr', 'en', 'de', 'ja', 'ru'):  # nouveautés de la 3.4.4
        try:
            import polib
            po = polib.pofile(f"localization/i18n/{langue.split('-')[0]}/OrcaSlicer_{langue.split('-')[0]}.po")
            T = lambda s: (po.find(s) and po.find(s).msgstr) or s
        except ImportError:
            T = lambda s: s
        appel('view_set', tab='home')
        time.sleep(3)
        r = [l for l in appel('widget_list').splitlines() if T('My clouds') in l and '[' in l]
        print(r[:3], flush=True)
        if r:
            print(appel('widget_click', target={'ref': r[0].split('[', 1)[1].split(']', 1)[0]})[:300], flush=True)
        else:
            print(appel('webview_run_javascript', code="GotoMenu('aps_clouds')")[:300], flush=True)
        capture('16_clouds', attente=3)
        for o in ('device',):
            if 'no_such_tab' not in mcp('call', 'view_set', json.dumps({'tab': o})): break
        capture('17_connexion', attente=6)
        appel('view_set', tab='apslicer_printer')
        time.sleep(2)
        r = [l for l in appel('widget_list').splitlines() if T('Set') + ' ' in l and '[' in l]
        print(r[:4], flush=True)
        if len(r) > 1: print(appel('widget_click', target={'ref': r[1].split('[', 1)[1].split(']', 1)[0]})[:300], flush=True)
        capture('18_bord', 'dialog')
        appel('keyboard_press', keys='Escape')
        appel('view_set', tab='prepare')
    if langue in ('fr', 'fr-noir', 'fr-violet', 'fr-fondjaune'):  # pastilles : blanc, noir, couleurs du fond ; résumé de l'aperçu
        for c in ('#1E1E1E', '#2D2D31', '#FFF176', '#D62828'): appel('filament_add')
        for n, c in enumerate(('#FFFFFF', '#000000', '#2D2D31', '#FFF176', '#808080'), 1):
            print(appel('filament_set_colour', filament_slot=n, colour=c)[:160], flush=True)
        appel('view_set', tab='prepare')
        capture('19_pastilles', attente=4)
        print(mcp('call', 'plate_slice', '{}', '--wait')[-200:], flush=True)
        appel('view_set', tab='preview')
        capture('20_apercu_pastilles', attente=8)
        appel('view_set', tab='prepare')
    appel('window_open', window='about')
    capture('11_a_propos', 'dialog')
    appel('keyboard_press', keys='Escape')
    appel('window_open', window='setup_wizard')
    capture('12_assistant', 'dialog', 8)
    mcp('stop')
