#!/usr/bin/env python3
"""Fusionne les 3 sources en un catalogue unique, rangé par marque et catégories."""
import os
import json, re, sys, unicodedata
from collections import defaultdict

RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'printers_raw.json')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get('ANT_WORK', os.path.dirname(os.path.abspath(__file__))), 'catalogue.json')

BRANDS = {  # nom brut (minuscule, sans ponctuation) -> marque propre
 'bbl': 'Bambu Lab', 'bambulab': 'Bambu Lab', 'creality3d': 'Creality', 'creality': 'Creality',
 'ultimakerbv': 'UltiMaker', 'ultimaker': 'UltiMaker', 'sovol3d': 'Sovol', 'sovol': 'Sovol',
 'elegoo': 'Elegoo', 'qiditechnology': 'Qidi', 'qidi': 'Qidi', 'vorondesign': 'Voron', 'voron': 'Voron',
 'ratrig': 'RatRig', 'flsun': 'FLSun', 'biqu': 'BIQU', 'twotrees': 'TwoTrees', 'goofoo': 'Goofoo',
 'ankermake': 'Anker', 'anker': 'Anker', 'flyingbear': 'FlyingBear', 'prusa3d': 'Prusa', 'prusa': 'Prusa',
 'prusaresearch': 'Prusa', 'lulzbot': 'LulzBot', 'fargoadditivemanufacturingequipment3dllc': 'LulzBot',
 'vzbot': 'Vzbot', 'longer': 'LONGER', 'folgertech': 'Folgertech', 'felix': 'FELIX Printers',
 'felixprinters': 'FELIX Printers', 'inatsro': 'INAT', 'inat': 'INAT', 'zboltco': 'Z-Bolt', 'zbolt': 'Z-Bolt',
 'seckit3dpdesign': 'SecKit', 'seckit': 'SecKit', 'vivedinoformbot': 'Vivedino', 'vivedino': 'Vivedino',
 'gcreate': 'gCreate', 'weedo': 'WEEDO', 'kingroon': 'Kingroon', 'mingda': 'Mingda', 'anet': 'Anet',
 'anycubic': 'Anycubic', 'artillery': 'Artillery', 'geeetech': 'Geeetech', 'tronxy': 'Tronxy',
 'flashforge': 'Flashforge', 'snapmaker': 'Snapmaker', 'raise3d': 'Raise3D', 'wanhao': 'Wanhao',
 'voxelab': 'Voxelab', 'eryone': 'Eryone', 'cubicon': 'Cubicon', 'blocks': 'Blocks', 'volumic': 'Volumic',
 'tevo': 'Tevo', 'jgaurora': 'JGAurora', 'monoprice': 'Monoprice', 'peopoly': 'Peopoly', 'seemecnc': 'SeeMeCNC',
 'lnl3d': 'LNL3D', 'rigid3d': 'Rigid3D', 'trimaker': 'Trimaker', 'positron3d': 'Positron3D',
 'makergear': 'MakerGear', 'bibo': 'BIBO', 'zonestar': 'Zonestar', 'xyzprinting': 'XYZprinting',
 'dagoma': 'Dagoma', 'hellbot': 'Hellbot', 'modix': 'Modix', 'atmatspzoo': 'ATMAT', 'renkforce': 'Renkforce',
 'srivignantechnologies': 'Sri Vignan', 'deltacomb3dprinters': 'Deltacomb', 'fusedform': 'Fused Form',
 'zavcoltd': 'ZAV', 'emotiontech': 'eMotionTech', 'bq': 'BQ', 'velleman nv': 'Velleman', 'vellemannv': 'Velleman',
 'winbosmarttechcoltd': 'Winbo', 'magicfirm': 'Magicfirm', 'joyplacecoltd': 'JOYPLACE', 'leapfrogbv': 'Leapfrog',
 'abax3dtechnologies': 'Abax 3D', 'katihalarge': 'Kati Hal ARGE', 'nwa3dllc': 'NWA 3D', 'zyyxlabsab': 'ZYYX',
 'stereotechllc': 'Stereotech', 'farm3dllc': 'Farm3D', 'ateamventurescoltd': 'Ateam', 'wanhaofrance': 'Wanhao France',
 'snakeoilxy': 'SnakeOil XY', 'syndaver3d': 'Syndaver', 'ideaformer': 'IdeaFormer', 'mellow': 'Mellow',
 'hartsmartproducts': 'HartSmart', 'infinity3d': 'Infinity3D', 'jubilee': 'Jubilee', 'papapiulab': 'PapapiuLab',
 'print4taste': 'Print4Taste', 'trilab': 'TriLAB', 'cocoapress': 'CocoaPress', 'caribou': 'Caribou', 'e2d': 'E2D',
}

def clean(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)

BRANDS.update({'bambu': 'Bambu Lab', 'bcn': 'BCN3D', 'bcn3d': 'BCN3D', 'imade3d': 'IMADE3D', 're3d': 're:3D',
               'robo3d': 'Robo 3D', 'rolohaun': 'RolohaunDesign', 'rolohaundesign': 'RolohaunDesign', 'taz': 'LulzBot',
               'tina2': 'WEEFUN', 'typea': 'Type A Machines', 'typeamachines': 'Type A Machines', 'xyz': 'XYZprinting',
               'beeverycreative': 'BeeVeryCreative', 'pulse': 'MatterHackers Pulse', 'makeit3d': 'MAKEiT', 'makeit': 'MAKEiT',
               'qseries': 'Qidi', 'x3series': 'Qidi', 'x4series': 'Qidi', 'x5series': 'Qidi', 'formbot': 'Formbot',
               'creatbot': 'CreatBot', 'intamsys': 'INTAMSYS'})
_SEEN = {}
def brand_of(v):
    c = clean(v)
    if c in BRANDS: return BRANDS[c]
    return _SEEN.setdefault(c, v.strip())

NOISE = ['3dprinter', 'printer', '3d', 'v1', 'bltouch']
def model_key(brand, model):
    m = clean(model.replace('+', ' plus'))
    for b in sorted({clean(brand), clean(brand).replace('lab', ''), 'creality', 'bambulab', 'bambu', 'prusa', 'qidi',
              'anycubic', 'sovol', 'elegoo', 'voron', 'ratrig', 'flsun', 'artillery', 'geeetech', 'anet',
              'flashforge', 'ultimaker', 'ankermake', 'anker', 'twotrees', 'biqu', 'tronxy', 'kingroon'}, key=lambda b: (-len(b), b)):  # ordre fixe
        if b and m.startswith(b): m = m[len(b):]
    m = m.replace('plus', '+')
    m = re.sub(r'(\d)mm', r'\1', m)
    if clean(brand) == 'voron':
        m = re.sub(r'^2(?!4)(\d{3})', r'24\1', m)
        if m in ('0', 'zero', '01'): m = '01'
        m = re.sub(r'^switchwire$', 'switchwire250', m)
    return clean(brand) + '|' + re.sub(r'[^a-z0-9+]', '', m)

COREXY_HINT = re.compile(r'(voron 2|trident|v0\b|x1|p1[ps]|p2s|h2d|h2s|k1|k2|qidi.*(x-|q1|plus4|max)|x-plus|x-max|'
                         r'x-smart|v-core|vzbot|sv08|ender-?5|ender-?7|corexy|core xy|kobra s1|centauri|'
                         r'ad5m|adventurer 5|snapmaker u1|tl-d3|elegoo.*carbon|positron|annex|mercury|hevort|'
                         r'k1c|k1 max|k2 plus|ultimaker [s23]|ultimaker s[357]|core one|xl\b)', re.I)
I3_HINT = re.compile(r'(ender-?3|ender-?2|cr-10|cr10|cr-6|kobra|neptune|sv0[1-7]|a8|a6|a1|i3|mk[234]|mini|'
                     r'sidewinder|genius|hornet|mega|vyper|chiron|m5\b|aquila|prusa|lk\d|a10|a20|a30|e180|'
                     r'tevo|cr-m4|ender-?6|x1 ?\(|sapphire|kp3|kp5)', re.I)

def structure(p):
    s = (p.get('structure') or '').lower()
    if s in ('corexy', 'i3', 'hbot', 'delta'): return s
    name = p['model']
    if re.search(r'delta|kossel|flsun (q5|qq|sr|v400|t1|s1)|rostock|monoprice mini delta|orion|predator|super racer', name, re.I):
        return 'delta'
    if COREXY_HINT.search(name): return 'corexy'
    if I3_HINT.search(name): return 'i3'
    return ''

STRUCT_FR = {'corexy': 'CoreXY (cube, rapide)', 'i3': 'Cartésienne lit mobile (type i3)', 'hbot': 'H-Bot',
             'delta': 'Delta (bras)', '': 'Non précisé'}

def size_cat(w, d, h):
    if not w or not d: return 'Inconnue'
    m = max(w, d)
    if m <= 150: return 'Mini (≤ 15 cm)'
    if m <= 260: return 'Standard (≤ 26 cm)'
    if m <= 400: return 'Grande (≤ 40 cm)'
    return 'Très grande (> 40 cm)'

def firmware(f):
    f = (f or '').lower()
    if f in ('autre', 'other', 'unknown'): return 'Inconnu'
    if 'klipper' in f: return 'Klipper'
    if 'reprapfirmware' in f or f == 'reprap' or 'rrf' in f or 'duet' in f: return 'RepRapFirmware'
    if 'griffin' in f or 'ultigcode' in f: return 'UltiMaker'
    if 'makerbot' in f or 'x3g' in f: return 'MakerBot'
    if 'repetier' in f: return 'Repetier'
    if 'smoothie' in f: return 'Smoothie'
    if f: return 'Marlin'
    return 'Inconnu'

def main():
    raw = json.load(open(RAW, encoding='utf-8'))
    groups = defaultdict(list)
    for p in raw:
        b = brand_of(p['vendor'])
        p['brand'] = b
        groups[model_key(b, p['model'])].append(p)
    cat = []
    # noms Cura combinés (« Ender-3 / Ender-3 v2 ») : on les rattache si une partie existe déjà
    for key in list(groups):
        ps = groups[key]
        if all(p['source'] == 'Cura' for p in ps) and re.search(r'[/&]', ps[0]['model']):
            parts = [x.strip() for x in re.split(r'[/&]', ps[0]['model']) if x.strip()]
            pk = [model_key(ps[0]['brand'], x) for x in parts]
            if any(k in groups and k != key for k in pk):
                groups[next(k for k in pk if k in groups and k != key)].extend(ps); del groups[key]
    for key, ps in groups.items():
        order = {k: i for i, k in enumerate(['OrcaSlicer', 'Bambu Studio', 'Creality Print', 'ElegooSlicer', 'Anycubic Slicer Next', 'QIDI Studio', 'Snapmaker Orca', 'PrusaSlicer', 'SuperSlicer', 'Cura', 'MatterControl', 'Kiri:Moto', 'Marlin', 'Klipper', 'Recherche web'])}
        ps.sort(key=lambda p: order[p['source']])
        best = ps[0]
        dims = next((p for p in ps if p.get('width')), best)
        st = next((s for s in (structure(p) for p in ps) if s), '')
        fl = next((p['flavor'] for p in ps if p.get('flavor')), '')
        srcs = sorted({p['source'] for p in ps}, key=lambda s: order[s])
        cat.append(dict(
            marque=best['brand'], modele=best['model'],
            largeur=dims.get('width'), profondeur=dims.get('depth'), hauteur=dims.get('height'),
            structure=STRUCT_FR[st], structure_code=st, taille=size_cat(dims.get('width'), dims.get('depth'), dims.get('height')),
            firmware=firmware(fl), sources=srcs, dans_orca='OrcaSlicer' in srcs, key=key))
    cat.sort(key=lambda c: (c['marque'].lower(), c['modele'].lower()))
    json.dump(cat, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(cat), 'imprimantes;', sum(c['dans_orca'] for c in cat), 'dans Orca;',
          sum(not c['dans_orca'] for c in cat), 'manquantes;', len({c['marque'] for c in cat}), 'marques')

if __name__ == '__main__':
    main()
