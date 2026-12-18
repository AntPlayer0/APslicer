#!/usr/bin/env python3
"""Lit le code d'OrcaSlicer et écrit orca_options.json :
- printer : les réglages qu'un preset d'imprimante a le droit de contenir (Preset.cpp) ;
- enums   : pour chaque réglage à choix, les valeurs permises (PrintConfig.cpp).
usage : orca_options.py <dossier source OrcaSlicer> <fichier de sortie>"""
import json, re, sys

src, out = sys.argv[1], sys.argv[2]
preset = open(f'{src}/src/libslic3r/Preset.cpp', encoding='utf-8').read()
printer = set()
for nom in ('s_Preset_printer_options', 's_Preset_machine_limits_options'):
    m = re.search(nom + r'\s*\{(.*?)\};', preset, re.S)
    if m: printer |= set(re.findall(r'"([a-zA-Z0-9_]+)"', m.group(1)))

cfg = open(f'{src}/src/libslic3r/PrintConfig.cpp', encoding='utf-8').read()
m = re.search(r'm_extruder_option_keys\s*=\s*\{(.*?)\};', cfg, re.S)   # réglages par buse (nozzle_options)
per_extruder = sorted(set(re.findall(r'"([a-zA-Z0-9_]+)"', m.group(1)))) if m else []
printer |= set(per_extruder)
enums = {}
blocs = re.split(r'\bdef\s*=\s*this->add(?:_nullable)?\(', cfg)
for b in blocs[1:]:
    m = re.match(r'"([a-z0-9_]+)"\s*,\s*(co\w+)', b)
    if not m or 'Enum' not in m.group(2): continue
    vals = re.findall(r'def->enum_values\.push_back\("([^"]*)"\)', b)
    if vals: enums[m.group(1)] = sorted(set(vals))

if len(printer) < 50:
    sys.exit('orca_options : liste des réglages imprimante introuvable dans Preset.cpp')
json.dump({'printer': sorted(printer), 'per_extruder': per_extruder, 'enums': enums}, open(out, 'w', encoding='utf-8'), indent=1)
print(f'orca_options : {len(printer)} réglages imprimante, {len(enums)} listes à choix')
