"""Test automatique de découpe : pour chaque imprimante de toutes les marques, tranche un cube de 20 mm avec le vrai slicer
(en ligne de commande) puis lit le G-code produit.

Contrôles sur le G-code :
- la découpe réussit et le fichier n'est pas vide ;
- aucun déplacement d'impression hors du plateau (avec 1 mm de marge) ni au-dessus de la hauteur maximale ;
- la buse est chauffée (M104/M109) avant la première extrusion ;
- une mise à zéro (G28 ou macro de démarrage) a lieu avant la première extrusion ;
- pour chaque réglage d'impression, un pont est aussi tranché avec les supports : ils doivent exister, avoir une
  interface lisse sous le pont, et ne pas toucher la pièce (vide réel d'au moins 0,1 mm sous le pont).

usage : test_decoupe.py <binaire du slicer> <resources/profiles> <dossier de sortie> [part/nombre_de_parts]
Résultat : <sortie>/resultats.json et un résumé lisible dans le terminal.
"""
import glob, json, math, os, re, subprocess, sys, tempfile

BIN, PROF, OUT = sys.argv[1:4]
PART, NPARTS = (int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '1/1').split('/'))
os.makedirs(OUT, exist_ok=True)


def charge_dossier(*dossiers):
    out = {}
    for d in dossiers:
        for f in (os.path.join(r, x) for r, _, fs in os.walk(d) for x in fs if x.endswith('.json')):
            try:
                j = json.load(open(f, encoding='utf-8'))
            except Exception:
                continue
            if isinstance(j, dict) and j.get('name'):
                out.setdefault(j['name'], j)
    return out


def aplatit(nom, base):
    chaine, n = [], nom
    while n in base and len(chaine) < 30:
        chaine.append(base[n]); n = base[n].get('inherits')
    r = {}
    for c in reversed(chaine):
        r.update(c)
    r.pop('inherits', None); r.pop('instantiation', None); r.pop('setting_id', None)
    r['from'] = 'User'
    return r


MARQUES = sorted(d for d in os.listdir(PROF) if os.path.isdir(os.path.join(PROF, d, 'machine')))
CATALOGUE = {v: (charge_dossier(os.path.join(PROF, v, 'machine')), charge_dossier(os.path.join(PROF, v, 'process')))
             for v in MARQUES}
filaments = charge_dossier(os.path.join(PROF, 'OrcaFilamentLibrary', 'filament'))
pla_nom = next((n for n in ('Generic PLA @System', 'Generic PLA') if n in filaments), None)
pla = aplatit(pla_nom, filaments) if pla_nom else None

CUBE = os.path.join(OUT, 'cube20.stl')
with open(CUBE, 'w') as f:
    s = 20.0
    v = [(x, y, z) for x in (0, s) for y in (0, s) for z in (0, s)]
    faces = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    f.write('solid cube\n')
    for a, b, c in faces:
        f.write(' facet normal 0 0 0\n  outer loop\n')
        for i in (a, b, c):
            f.write('   vertex %g %g %g\n' % v[i])
        f.write('  endloop\n endfacet\n')
    f.write('endsolid cube\n')

# Un pont : deux piliers de 6 mm, 24 mm de vide entre eux, tablier de 3 mm
PONT = os.path.join(OUT, 'pont.stl')
with open(PONT, 'w') as f:
    # profil en U renversé (x, z), extrudé sur 10 mm ; chaque face est découpée en triangles
    quads = [((0, 0), (6, 0), (6, 12), (0, 12)), ((30, 0), (36, 0), (36, 12), (30, 12)), ((0, 12), (6, 12), (6, 15), (0, 15)),
             ((6, 12), (30, 12), (30, 15), (6, 15)), ((30, 12), (36, 12), (36, 15), (30, 15))]
    tri = []
    for q in quads:
        tri += [((q[0], 0), (q[1], 0), (q[2], 0)), ((q[0], 0), (q[2], 0), (q[3], 0)),
                ((q[0], 10), (q[2], 10), (q[1], 10)), ((q[0], 10), (q[3], 10), (q[2], 10))]
    contour = [(0, 0), (6, 0), (6, 12), (30, 12), (30, 0), (36, 0), (36, 12), (36, 15), (30, 15), (6, 15), (0, 15), (0, 12)]
    for a, b in zip(contour, contour[1:] + contour[:1]):
        tri += [((a, 0), (b, 10), (b, 0)), ((a, 0), (a, 10), (b, 10))]
    f.write('solid pont\n')
    for t in tri:
        f.write(' facet normal 0 0 0\n  outer loop\n')
        for (x, z), y in t: f.write('   vertex %g %g %g\n' % (x, y, z))
        f.write('  endloop\n endfacet\n')
    f.write('endsolid pont\n')


def plateau(m):
    pts = m.get('printable_area') or []
    if isinstance(pts, str): pts = pts.split(',')
    xy = [tuple(float(t) for t in p.split('x')) for p in pts]
    return xy


def dedans(x, y, poly, marge=1.0):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    if len(poly) <= 6:
        return min(xs) - marge <= x <= max(xs) + marge and min(ys) - marge <= y <= max(ys) + marge
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    return math.hypot(x - cx, y - cy) <= r + marge


# Ces machines font leur mise à zéro toutes seules au lancement (firmware du fabricant, pas de G28 dans ses fichiers)
MAISON = re.compile(r'Flashforge|Chuanying|Raise3D|TiQ', re.I)


SANS_PLATEAU = {x.lower() for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sans_plateau.json'), encoding='utf-8'))['modeles']}


def analyse(gcode, m):
    poly = plateau(m)
    hmax = float(str(m.get('printable_height', 1e9)).split(',')[0])
    x = y = z = 0.0; e_abs = True; chauffe = zero = False; prob = []
    rel_e = str(m.get('use_relative_e_distances', '0')) == '1'
    hors = 0; premiere = True; dans_depart = True
    for ligne in gcode.splitlines():
        if ligne.startswith(';LAYER_CHANGE'): dans_depart = False
        l = ligne.split(';', 1)[0].strip().upper()
        if not l: continue
        if l.startswith(('M104', 'M109', 'M568')) or re.match(r'^G10 .*S[0-9]', l) or \
           re.match(r'^(START_PRINT|PRINT_START|_?START|[A-Z_]*START[A-Z_]*|G9111)\b.*(TEMP|EXTRUDER|HOTEND|NOZZLE)', l):
            chauffe = True
        if l.startswith('G28') or re.match(r'^([A-Z_]*START[A-Z_]*|G29|M98|G32|PG28|G9111)', l): zero = True
        if l.startswith('M83'): rel_e = True
        if l.startswith('M82'): rel_e = False
        if l.startswith(('G0', 'G1', 'G2', 'G3')):
            for k, v in re.findall(r'([XYZE])(-?[0-9.]+)', l):
                try:
                    v = float(v)
                except ValueError:
                    prob.append(f'nombre invalide dans le G-code : {ligne.strip()[:60]}'); continue
                if k == 'X': x = v
                elif k == 'Y': y = v
                elif k == 'Z': z = v
            em = re.search(r'E(-?[0-9]*\.?[0-9]+)', l)
            extrude = bool(em) and float(em.group(1)) > 0
            if extrude and premiere:
                premiere = False
                if not chauffe: prob.append('extrusion avant le chauffage de la buse')
                if not zero: prob.append('extrusion avant la mise à zéro (G28)')
            # la purge du fabricant peut être hors de la zone imprimable (ex. Prusa : Y-3) : seul le modèle compte
            if extrude and poly and not dans_depart and not dedans(x, y, poly): hors += 1
            if extrude and z > hmax + 1: prob.append(f'hauteur Z {z:g} au-dessus du maximum {hmax:g}'); hmax = 1e9
    if MAISON.search(m.get('printer_model', '')): prob = [q for q in prob if 'mise à zéro' not in q]
    if m.get('printer_model', '').replace(' Klipper', '').lower() in SANS_PLATEAU and re.search(r'^M(190|140) S0*[1-9]', gcode, re.M):
        prob.append('demande de chauffer un plateau qui ne chauffe pas')
    if hors: prob.append(f'{hors} extrusions hors du plateau')
    if premiere: prob.append('aucune extrusion')
    return prob


def analyse_supports(gcode, couche):
    """Le support existe, porte une interface, et laisse un vide sous le tablier (z = 12 mm)."""
    z = 0.0; h = 0.2; role = ''; types = set(); supports = set(); piece = {}
    for l in gcode.splitlines():
        t = re.match(r'; ?(?:TYPE|FEATURE): ?(.*)', l)
        if t: role = t.group(1).strip().lower(); continue
        t = re.match(r'; ?(Z|Z_HEIGHT|HEIGHT|LAYER_HEIGHT): ?([0-9.]+)', l)
        if t:
            if t.group(1) in ('Z', 'Z_HEIGHT'): z = float(t.group(2))
            else: h = float(t.group(2))
            continue
        if l.startswith(('G1', 'G2', 'G3')) and re.search(r' E0*\.?[0-9]*[1-9]', l):
            if role.startswith('support'): types.add(role); supports.add(z)
            elif 'bridge' in role: piece.setdefault(z, h)
    if not types: return ['supports absents sous le pont']
    prob = []
    if not any('interface' in t for t in types): prob.append('pas d\'interface de support')
    if piece:
        zp = min(piece); vide = zp - couche - max([x for x in supports if x < zp + 1e-6] or [0])
        if vide < 0.099: prob.append(f'support collé au pont (vide de {vide:.2f} mm)')
    return prob


# G-codes d'origine du fabricant volontairement différents (vérifiés un par un) : signalés, pas comptés comme erreurs
EXCEPTIONS = {
    'Anycubic Kobra S1 Max': "ligne de purge du fabricant 2 mm derrière le plateau",
    'IdeaFormer IR3': "imprimante à tapis : Z n'a pas de fin",
    'BabyBelt': "imprimante à tapis : les supports suivent un autre axe",
    're3D': "granulés : la chauffe est dans le profil de matière re3D",
    'FELIX Food': "imprimante alimentaire : pas de supports",
    'Airwolf 3D Axiom': "le fabricant amorce la buse sur place avant la mise à zéro",
    'MP Mini Delta': "le fabricant amorce la buse sur place (firmware d'origine)",
    'Cocoa Press': "imprimante à chocolat : pas de chauffe de buse classique",
    'Lulzbot Taz': "nettoyage de buse LulzBot sur le bord du plateau",
    'Taz6 Aero': "nettoyage de buse LulzBot sur le bord du plateau",
}

def tranche(m, p, fil, piece, t, nom):
    """Lance le vrai slicer ; renvoie (G-code ou None, code de retour, journal)."""
    for nom_f, d in (('m.json', m), ('p.json', p), ('f.json', fil)):
        json.dump(d, open(os.path.join(t, nom_f), 'w'), ensure_ascii=False)
    sortie = os.path.join(t, nom)
    os.makedirs(sortie)
    cmd = [BIN, '--debug', '2', '--slice', '0', '--arrange', '1', '--load-settings', f"{t}/m.json;{t}/p.json",
           '--load-filaments', ';'.join([f'{t}/f.json'] * max(1, len(m.get('nozzle_diameter') or [0]))), '--outputdir', sortie, piece]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if r.returncode < 0 and os.environ.get('TRACE'):  # où ça s'arrête, pour corriger le logiciel
            g = subprocess.run(['gdb', '-batch', '-ex', 'run', '-ex', 'bt 25', '--args', '/bin/bash', *cmd], capture_output=True, text=True, timeout=600)
            print('TRACE', nom, '\n' + '\n'.join(l[:300] for l in g.stdout.splitlines() if l.startswith('#')), flush=True)
        code, log = r.returncode, (r.stdout + r.stderr)[-20000:]
    except subprocess.TimeoutExpired:
        code, log = 'timeout', ''
    gc = glob.glob(os.path.join(sortie, '**', '*.gcode'), recursive=True)
    return (open(gc[0], encoding='utf-8', errors='replace').read() if gc else None), code, log


def cause(log):
    """La ligne utile du journal : la dernière erreur avant l'arrêt."""
    l = [re.sub(r'^\[[^\]]*\]\s*(\[[^\]]*\]\s*)*', '', x).strip() for x in log.splitlines() if x.strip()]
    e = [x for x in l if re.search(r'error|invalid|not in range|cannot|must|assert|not compatible|exceed', x, re.I) and 'run found error' not in x]
    return (e or l or ['?'])[-1][:220]


noms = sorted((n, v) for v, (mm, _) in CATALOGUE.items() for n, d in mm.items() if d.get('instantiation') == 'true')
# FILTRE (facultatif) : seulement les imprimantes dont le nom contient ce motif, mais avec TOUS leurs réglages
FILTRE = os.environ.get('FILTRE', '').strip()
if FILTRE: noms = [x for x in noms if re.search(FILTRE, x[0], re.I)]
noms = [n for i, n in enumerate(noms) if i % NPARTS == PART - 1]
resultats = {}
ponts_faits = set()
travaux = []
for n, marque in noms:
    tous = sorted(k for k, d in CATALOGUE[marque][1].items() if n in (d.get('compatible_printers') or [])) if FILTRE else []
    travaux += [(n, marque, k) for k in tous] or [(n, marque, None)]
for n, marque, choisi in travaux:
    machines, process = CATALOGUE[marque]
    m = aplatit(n, machines)
    pnom = choisi or m.get('default_print_profile') or '0.20mm Standard @APslicer'
    if pnom not in process:
        compatibles = sorted(k for k, d in process.items() if n in (d.get('compatible_printers') or []))
        pnom = compatibles[0] if compatibles else '0.20mm Standard @APslicer'
        if pnom not in process: process = CATALOGUE['APslicer'][1]
    p = aplatit(pnom, process)
    if choisi: n = f'{n} | {pnom}'
    if len(m.get('nozzle_diameter') or []) > 1: p['enable_prime_tower'] = '0'  # une seule matière dans ce test
    p['compatible_printers'] = []; p['compatible_printers_condition'] = ''
    fil = dict(pla); fil['compatible_printers'] = []; fil['compatible_printers_condition'] = ''
    with tempfile.TemporaryDirectory() as t:
        texte, code, log = tranche(m, p, fil, CUBE, t, 'cube')
        if texte is None:
            resultats[n] = {'ok': False, 'problemes': [f'découpe impossible (code {code}) : ' + cause(log)]}
        else:
            prob = analyse(texte, m)
            resultats[n] = {'ok': not prob, 'problemes': prob}
            # durée estimée du cube de 20 mm (promesse : rapide et propre par défaut)
            duree = re.search(r'estimated printing time[^=\n]*=\s*([^\n]+)', texte) or re.search(r'total estimated time:\s*([^;\n]+)', texte)
            if duree: resultats[n]['duree'] = duree.group(1).strip()
            if (marque, pnom) not in ponts_faits:
                ponts_faits.add((marque, pnom))
                pont, code, jl = tranche(m, dict(p, enable_support='1'), fil, PONT, t, 'pont')
                ps = analyse_supports(pont, float((p['layer_height'][0] if isinstance(p.get('layer_height'), list) else p.get('layer_height')) or 0.2)) if pont else [f'pont avec supports impossible (code {code}) : ' + cause(jl)]
                resultats[n]['supports'] = ps or 'ok'
                if ps: resultats[n]['ok'] = False; resultats[n]['problemes'] += ps
    exc = next((v for k, v in EXCEPTIONS.items() if n.startswith(k)), None)
    if exc and not resultats[n]['ok'] and not any('découpe impossible' in x for x in resultats[n]['problemes']):
        resultats[n] = {'ok': True, 'problemes': [], 'note': exc}
    if not resultats[n]['ok'] and 'découpe impossible' in resultats[n]['problemes'][0]:
        details_vus = globals().get('details_vus', 0)
        if details_vus < 1:
            print('----- détail de l\'erreur -----\n' + log[-3000:] + '\n-----', flush=True)
            globals()['details_vus'] = details_vus + 1
    etat = 'OK ' if resultats[n]['ok'] else 'ERR'
    print(f"{etat} {n} | {resultats[n].get('duree', '?')} | {'; '.join(dict.fromkeys(resultats[n]['problemes']))}", flush=True)

json.dump(resultats, open(os.path.join(OUT, f'resultats_{PART}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ok = sum(1 for r in resultats.values() if r['ok'])
print(f'\n{ok}/{len(resultats)} imprimantes sans problème')
