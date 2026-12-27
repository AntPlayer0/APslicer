#!/usr/bin/env python3
# Les bulles d'aide s'accumulent-elles ? endurance_bulles.py <APslicer.exe> <dossier> : ouvre les Paramètres 25 fois et compte les bulles.
import ctypes, os, sys, time
from ctypes import wintypes as w
sys.argv += ['0', '0']
sys.path.insert(0, 'apslicer')
src = open('apslicer/endurance_windows.py', encoding='utf-8').read().split("tour = 0\nfaire('app_wait'")[0]
exec(compile(src, 'endurance', 'exec'))
u.SendMessageW.restype = ctypes.c_ssize_t
PROC = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)


def bulles():
    r = []
    def une(hwnd, _):
        p = w.DWORD(); u.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        n = ctypes.create_unicode_buffer(64); u.GetClassNameW(hwnd, n, 64)
        if p.value == s['pid'] and 'tooltips' in n.value.lower(): r.append(u.SendMessageW(hwnd, 0x40D, 0, 0))
        return True
    u.EnumWindows(PROC(une), 0)
    return r


faire('app_wait', **{'for': 'idle'})
print('départ', bulles(), flush=True)
for i in range(25):
    t = time.time(); faire('window_open', attendre=False, window='preferences', tab='general'); d1 = time.time() - t
    time.sleep(1); b = bulles(); faire('dialog_answer', button='close'); time.sleep(.5)
    print(f'ouverture {i + 1} : {d1:.2f} s, bulles ouvert {b}, fermé {bulles()}', flush=True)
for i in range(10):
    for o in ('apslicer_print_settings', 'apslicer_filament', 'apslicer_printer', 'prepare'): faire('view_set', tab=o); time.sleep(.3)
    print('onglets', i + 1, bulles(), flush=True)
print(echecs)
