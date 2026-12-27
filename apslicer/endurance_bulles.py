#!/usr/bin/env python3
# Les bulles d'aide s'accumulent-elles ? endurance_bulles.py <APslicer.exe> <dossier> : ouvre les Paramètres 25 fois et compte les bulles.
import ctypes, os, sys, time
from ctypes import wintypes as w
sys.argv += ['0', '0']
sys.path.insert(0, 'apslicer')
src = open('apslicer/endurance_windows.py', encoding='utf-8').read().split("tour = 0\nfaire('app_wait'")[0]
exec(compile(src, 'endurance', 'exec'))


def ouvrir():
    d = []
    for _ in range(2):
        t = time.time(); faire('window_open', attendre=False, window='preferences', tab='general'); d.append(round(time.time() - t, 2))
        time.sleep(.5); faire('dialog_answer', button='close'); time.sleep(.5)
    return d


def onglet(nom): return lambda: (faire('view_set', tab=nom), time.sleep(.4), faire('view_set', tab='prepare'), time.sleep(.4))


faire('app_wait', **{'for': 'idle'})
print('départ', ouvrir(), flush=True)
faire('project_import', paths=[os.path.abspath('resources/handy_models/3DBenchy.drc')])
print('objet ajouté', ouvrir(), flush=True)
essais = [(o, onglet(o)) for o in ('home', 'apslicer_communaute', 'apslicer_print_settings', 'apslicer_filament', 'apslicer_printer')]
essais += [('tailles', tailles), ('souris', souris), ('découpe seule', lambda: faire('plate_slice')), ('aperçu', onglet('preview')), ('rien', lambda: time.sleep(1))]
for nom, f in essais:
    a = ouvrir()
    for _ in range(12): f()
    print(f'{nom:26} avant {a}, après 12 fois {ouvrir()}', flush=True)
print(echecs)
