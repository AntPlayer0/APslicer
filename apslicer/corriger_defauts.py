"""APslicer : corrige, pour toutes les marques, les réglages qui empêchent de découper dès le premier essai.
Trouvés par apslicer/test_decoupe.py. Aucune valeur d'impression n'est inventée :
- supports : la pointe et les branches ne sont jamais plus fines que le trait de la buse (grosses buses) ;
- réglage par défaut : jamais une couche plus haute que ce que la buse accepte ; on prend un autre réglage déjà fait
  pour cette imprimante, sinon on limite la couche dans une copie du réglage ;
- rétraction faite par l'imprimante : l'essuyage du slicer, incompatible, est coupé ;
- compteur d'extrusion : remis à zéro à chaque couche quand le slicer l'exige, jamais en extrusion absolue ;
- fichiers du fabricant marqués « à vérifier » par lui-même (KINARB) : APslicer prévient la personne.
usage : corriger_defauts.py <resources/profiles> [--essai]"""
import collections, json, math, os, re, sys

dest = sys.argv[1]; ESSAI = '--essai' in sys.argv
bilan = collections.Counter(); restes = []


def premier(v, defaut=0.0):
    if isinstance(v, list): v = v[0] if v else defaut
    try: return float(str(v).split(',')[0].rstrip('%'))
    except ValueError: return defaut


def texte(v):
    # certains fabricants rangent leur G-code dans une liste
    return '\n'.join(map(str, v)) if isinstance(v, list) else str(v or '')


for marque in sorted(os.listdir(dest)):
    base = os.path.join(dest, marque)
    if not os.path.isdir(os.path.join(base, 'machine')): continue
    lot = {}
    for genre in ('machine', 'process'):
        lot[genre] = {}
        # os.walk et non glob : des fichiers commencent par un point (« .20mm Standard … »)
        for f in (os.path.join(r, x) for r, _, fs in os.walk(os.path.join(base, genre)) for x in fs if x.endswith('.json')):
            brut = open(f, encoding='utf-8').read()
            try: d = json.loads(brut)
            except ValueError: continue
            if d.get('name'): lot[genre][d['name']] = (d, f, brut)
    machines, process = lot['machine'], lot['process']

    def val(table, nom, cle):
        for _ in range(20):
            if nom not in table: return None
            d = table[nom][0]
            if cle in d: return d[cle]
            nom = d.get('inherits')

    modifies = set()
    imprimantes = [n for n, (d, _, _) in machines.items() if d.get('instantiation') == 'true']
    reglages = [n for n, (d, _, _) in process.items() if d.get('instantiation') == 'true']
    buses = collections.defaultdict(float)
    pour = collections.defaultdict(list)
    for r in reglages:
        for m in val(process, r, 'compatible_printers') or []:
            pour[m].append(r)
    for m in imprimantes:
        b = premier(val(machines, m, 'nozzle_diameter'))
        for r in pour[m] + [val(machines, m, 'default_print_profile')]:
            if r: buses[r] = max(buses[r], b)

    # 1. supports des grosses buses
    for r in reglages:
        b = buses[r]
        l = val(process, r, 'support_line_width')
        largeur = premier(l) * (b / 100 if '%' in str(l) else 1) if l is not None else 0
        largeur = max(largeur, b)
        pointe, branche = premier(val(process, r, 'tree_support_tip_diameter'), 1.2), premier(val(process, r, 'tree_support_branch_diameter_organic'), 4)
        # 5 % de plus : le slicer compare à la largeur réelle du trait
        p2 = max(pointe, math.ceil(largeur * 10.5) / 10); b2 = max(branche, math.ceil(largeur * 21) / 10, p2)
        d = process[r][0]
        if b2 > 10:  # trait trop gros pour des branches (limite du slicer : 10 mm) : supports classiques
            if val(process, r, 'support_type') != 'normal(auto)':
                d['support_type'] = 'normal(auto)'; d['support_style'] = 'default'
                d['tree_support_tip_diameter'] = '10'; d['tree_support_branch_diameter_organic'] = '10'
                modifies.add(('process', r)); bilan['supports classiques (très grosse buse)'] += 1
        elif p2 > pointe or b2 > branche:
            d['tree_support_tip_diameter'] = f'{p2:g}'; d['tree_support_branch_diameter_organic'] = f'{b2:g}'
            modifies.add(('process', r)); bilan['pointes de support élargies'] += 1

    for m in imprimantes:
        d = machines[m][0]
        # 2. rétraction faite par l'imprimante et essuyage
        if premier(val(machines, m, 'use_firmware_retraction')) and any(premier(x) for x in (val(machines, m, 'wipe') or ['1'])):
            d['wipe'] = ['0'] * max(1, len(val(machines, m, 'nozzle_diameter') or [0])); modifies.add(('machine', m)); bilan['essuyage coupé'] += 1
        # 3. extrusion relative : le compteur doit repartir de zéro à chaque couche, sinon le slicer refuse de découper
        relatif = val(machines, m, 'use_relative_e_distances')
        relatif = relatif is None or premier(relatif) != 0
        avant, apres = (texte(val(machines, m, c)) for c in ('before_layer_change_gcode', 'layer_change_gcode'))
        marlin = str(val(machines, m, 'gcode_flavor') or 'marlin') in ('marlin', 'marlin2')  # seul cas où le slicer l'exige
        if relatif and marlin and not re.search(r'^\s*G92 E0', avant + '\n' + apres, re.M) and 'bambu' not in marque.lower() and marque != 'BBL':
            d['before_layer_change_gcode'] = avant.rstrip('\n') + ('\n' if avant else '') + 'G92 E0\n'
            modifies.add(('machine', m)); bilan['remise à zéro du compteur ajoutée'] += 1
        elif not relatif and re.search(r'^G92 E0', avant, re.M):
            d['before_layer_change_gcode'] = re.sub(r'^G92 E0[^\n]*\n?', '', avant, flags=re.M)
            modifies.add(('machine', m)); bilan['remise à zéro retirée (extrusion absolue)'] += 1
        depart = texte(val(machines, m, 'machine_start_gcode'))
        if marque == 'Pragostroj' and 'G28' not in depart and 'Confiance' not in str(d.get('printer_notes', '')):
            d['printer_notes'] = 'APslicer - Confiance : À VÉRIFIER. Le G-code de départ du fabricant ne contient pas la mise à zéro (G28).'
            modifies.add(('machine', m)); bilan['à vérifier signalé'] += 1
        # 3 bis. bord interdit dessiné en anneau (Kobra 3) : le slicer le prend pour le plateau entier et refuse toute pièce.
        # Mêmes 2 mm de bord, en quatre bandes.
        zone = [tuple(map(float, q.split('x'))) for q in (val(machines, m, 'bed_exclude_area') or []) if re.fullmatch(r'-?[\d.]+x-?[\d.]+', str(q))]
        pts = [tuple(map(float, q.split('x'))) for q in (val(machines, m, 'printable_area') or []) if re.fullmatch(r'-?[\d.]+x-?[\d.]+', str(q))]
        if len(zone) == 10 and len(pts) >= 4 and zone[:4] == pts[:4] and zone[4] == zone[0] and zone[5] == zone[9]:
            (gx, gy), (dx, dy) = pts[0], pts[2]; xs, ys = sorted({q[0] for q in zone[5:]}), sorted({q[1] for q in zone[5:]})
            rect = lambda a, b, c, e: f'{a:g}x{b:g},{c:g}x{b:g},{c:g}x{e:g},{a:g}x{e:g}'
            d['bed_exclude_area'] = []
            d['bed_exclude_volumes'] = '|'.join([rect(gx, gy, dx, ys[0]), rect(gx, ys[1], dx, dy), rect(gx, gy, xs[0], dy), rect(xs[1], gy, dx, dy)])
            modifies.add(('machine', m)); bilan['bord interdit réparé'] += 1
        # 4. réglage par défaut trop épais pour la buse
        buse = premier(val(machines, m, 'nozzle_diameter')); defaut = val(machines, m, 'default_print_profile')
        limite = premier(val(machines, m, 'max_layer_height')) or 0.75 * buse
        limite = min(limite, 0.8 * buse) if buse else limite
        couche = premier(val(process, defaut, 'layer_height')) if defaut in process else 0
        if buse and (defaut not in process or couche > limite + 1e-6):
            # au plus près de ce que le nom demandait ; à égalité, « Standard » puis « Optimal »
            nom = str(defaut or '').split(';')[0]
            t = re.match(r'\s*(0?\.\d+)\s*mm', nom)
            vise = float(t.group(1)) if t and float(t.group(1)) <= limite else min(buse / 2, limite)
            candidats = [(round(abs(premier(val(process, r, 'layer_height')) - vise), 4), 'Standard' not in r, 'Optimal' not in r, r) for r in pour[m]
                         if 0 < premier(val(process, r, 'layer_height')) <= limite + 1e-6]
            if candidats:
                d['default_print_profile'] = min(candidats)[-1]; modifies.add(('machine', m)); bilan['réglage par défaut adapté'] += 1
            else:
                restes.append(f'{marque} | {m} | buse {buse:g} | {defaut} | couche {couche:g} > {limite:g} | {len(pour[m])} réglages')

    if modifies and not ESSAI:
        for genre, n in modifies:
            d, f, brut = lot[genre][n]
            retrait = '\t' if re.search(r'\n\t"', brut) else len(re.search(r'\n( +)"', brut).group(1)) if re.search(r'\n( +)"', brut) else 4
            open(f, 'w', encoding='utf-8', newline='').write(json.dumps(d, ensure_ascii=False, indent=retrait) + ('\n' if brut.endswith('\n') else ''))
        vj = base + '.json'
        s = open(vj, encoding='utf-8').read()
        m = re.search(r'("version"\s*:\s*"\d+\.\d+\.\d+\.)(\d+)"', s)
        if m: open(vj, 'w', encoding='utf-8', newline='').write(s[:m.start()] + m.group(1) + f'{int(m.group(2)) + 1:0{len(m.group(2))}d}"' + s[m.end():])
print(dict(bilan)); print('\n'.join(restes))
