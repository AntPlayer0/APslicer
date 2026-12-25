"""APslicer : corrige, pour toutes les marques, les réglages qui empêchent de découper dès le premier essai.
Trouvés par apslicer/test_decoupe.py. Aucune valeur d'impression n'est inventée :
- supports : la pointe et les branches ne sont jamais plus fines que le trait de la buse (grosses buses) ;
- réglage par défaut : jamais une couche plus haute que ce que la buse accepte ; on prend un autre réglage déjà fait
  pour cette imprimante, sinon on limite la couche dans une copie du réglage ;
- rétraction faite par l'imprimante : l'essuyage du slicer, incompatible, est coupé ;
- rétraction à la coupe : 0 n'est pas une valeur valide, on remet celle du slicer (18 mm), utilisée seulement si activée.
usage : corriger_defauts.py <resources/profiles> [--essai]"""
import collections, json, math, os, re, sys

dest = sys.argv[1]; ESSAI = '--essai' in sys.argv
bilan = collections.Counter(); restes = []


def premier(v, defaut=0.0):
    if isinstance(v, list): v = v[0] if v else defaut
    try: return float(str(v).split(',')[0].rstrip('%'))
    except ValueError: return defaut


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
        if p2 > pointe or b2 > branche:
            d = process[r][0]
            d['tree_support_tip_diameter'] = f'{p2:g}'; d['tree_support_branch_diameter_organic'] = f'{b2:g}'
            modifies.add(('process', r)); bilan['pointes de support élargies'] += 1

    for m in imprimantes:
        d = machines[m][0]
        # 2. rétraction faite par l'imprimante et essuyage
        if premier(val(machines, m, 'use_firmware_retraction')) and any(premier(x) for x in (val(machines, m, 'wipe') or ['1'])):
            d['wipe'] = ['0'] * max(1, len(val(machines, m, 'nozzle_diameter') or [0])); modifies.add(('machine', m)); bilan['essuyage coupé'] += 1
        # 3. rétraction à la coupe
        v = val(machines, m, 'retraction_distances_when_cut')
        if isinstance(v, list) and any(x != 'nil' and premier(x) < 10 for x in v):
            d['retraction_distances_when_cut'] = ['18' if x != 'nil' and premier(x) < 10 else x for x in v]
            modifies.add(('machine', m)); bilan['rétraction à la coupe'] += 1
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
