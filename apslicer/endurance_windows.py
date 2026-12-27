#!/usr/bin/env python3
# Test d'endurance sur Windows : endurance_windows.py <APslicer.exe> <dossier> <minutes d'usage> <minutes sans rien faire>
import csv, ctypes, json, os, subprocess, sys, time
from ctypes import wintypes as w

exe, dossier, usage, repos = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
os.makedirs(dossier, exist_ok=True)
donnees = os.path.join(dossier, 'donnees')
os.environ['ORCA_MCP_SESSION'] = os.path.join(dossier, 'session.json')
sys.path.insert(0, 'tools/mcp')
from orca_mcp import OrcaMcp  # noqa: E402

k, u, ps = ctypes.windll.kernel32, ctypes.windll.user32, ctypes.windll.psapi
k.OpenProcess.restype = w.HANDLE
u.GetGuiResources.argtypes = [w.HANDLE, w.DWORD]


class Memoire(ctypes.Structure):
    _fields_ = [('cb', w.DWORD), ('fautes', w.DWORD)] + [(n, ctypes.c_size_t) for n in ('pic', 'ws', 'a', 'b', 'c', 'd', 'page', 'pic_page', 'prive')]


r = subprocess.run([sys.executable, 'tools/mcp/orca_mcp.py', 'launch', '--bin', exe, '--datadir', donnees, '--timeout', '400',
                    '--vendor', 'Creality', '--printer', 'Creality K1 Max@0.4'], stderr=subprocess.STDOUT, stdout=open(os.path.join(dossier, 'lancement.txt'), 'w'))
if r.returncode:
    print(open(os.path.join(dossier, 'lancement.txt'), errors='replace').read()[-1500:])
    sys.exit('lancement raté')
s = json.load(open(os.environ['ORCA_MCP_SESSION']))
orca = OrcaMcp(s['port'], s['token'], timeout=240)
h = k.OpenProcess(0x0410, False, s['pid'])
lignes, debut, echecs = [], time.time(), {}


def bilan():
    with open(os.path.join(dossier, 'mesures.csv'), 'w', newline='') as f:
        c = csv.DictWriter(f, lignes[0]); c.writeheader(); c.writerows(lignes)
    print('ÉCHECS :', json.dumps(echecs, ensure_ascii=False, indent=1), flush=True)


def prive():
    m = Memoire(); m.cb = ctypes.sizeof(m)
    ps.GetProcessMemoryInfo(w.HANDLE(h), ctypes.byref(m), m.cb)
    return m.prive / 1e6


def mesure(etape):
    m = Memoire(); m.cb = ctypes.sizeof(m)
    ps.GetProcessMemoryInfo(w.HANDLE(h), ctypes.byref(m), m.cb)
    n = w.DWORD(); k.GetProcessHandleCount(w.HANDLE(h), ctypes.byref(n))
    code = w.DWORD(); k.GetExitCodeProcess(w.HANDLE(h), ctypes.byref(code))
    l = dict(minute=round((time.time() - debut) / 60, 1), etape=etape, gdi=u.GetGuiResources(h, 0), fenetres=u.GetGuiResources(h, 1),
             prive_mo=round(m.prive / 1e6), handles=n.value, vivant=code.value == 259)
    lignes.append(l); print(l, flush=True)
    if not l['vivant']:
        bilan(); sys.exit(f"APslicer s'est arrêté tout seul (code {code.value})")


def faire(outil, attendre=True, **args):
    t = time.time()
    cle_t = outil + ' ' + str(args.get('tab', ''))
    try:
        r = orca.call(outil, **args)
        return orca.await_job(r) if attendre and isinstance(r, dict) else r
    except Exception as e:  # noqa: BLE001
        cle = f'{outil} {str(e)[:160]}'
        echecs[cle] = echecs.get(cle, 0) + 1
    finally:
        temps.setdefault(cle_t, []).append(time.time() - t)
        if time.time() - t > 30: print('  lent :', outil, round(time.time() - t), 's', flush=True)


def image(nom):
    try:
        for i, png in enumerate(orca.images('window_screenshot', target='main')[1]):
            open(os.path.join(dossier, f'{nom}{i or ""}.png'), 'wb').write(png)
    except Exception as e:  # noqa: BLE001
        print('  image', nom, e, flush=True)


par_onglet = {}


temps = {}


def onglets():
    for o in ('apslicer_print_settings', 'apslicer_filament', 'apslicer_printer', 'apslicer_communaute', 'home', 'preview', 'prepare'):
        g, x, m = u.GetGuiResources(h, 0), u.GetGuiResources(h, 1), prive()
        faire('view_set', tab=o); time.sleep(.6)
        p = par_onglet.setdefault(o, [0, 0, 0, 0])
        if tour > 3:
            p[0] += 1; p[1] += u.GetGuiResources(h, 0) - g; p[2] += u.GetGuiResources(h, 1) - x; p[3] += prive() - m


def tailles():
    for l, t in ((1000, 700), (1300, 850), (1100, 768), (1366, 768)): faire('window_set', width=l, height=t)


def parametres():
    faire('window_open', attendre=False, window='preferences', tab='general'); time.sleep(1.5); faire('dialog_answer', button='close')


def decoupe():
    faire('plate_slice'); faire('view_set', tab='preview'); time.sleep(1); faire('view_set', tab='prepare')


def souris():
    for i in range(60): u.SetCursorPos(100 + i * 20, 30 + (i * 37) % 600); time.sleep(.02)


tour = 0
faire('app_wait', **{'for': 'idle'}); image('0_debut'); mesure('départ')
faire('project_import', paths=[os.path.abspath('resources/handy_models/3DBenchy.drc')])
tour = 0
while time.time() - debut < usage * 60:
    tour += 1
    detail = {}
    for f in (onglets, tailles, parametres, decoupe, souris):
        g, x, t0 = u.GetGuiResources(h, 0), u.GetGuiResources(h, 1), time.time()
        f(); dt = time.time() - t0; time.sleep(.5)
        detail[f.__name__] = (u.GetGuiResources(h, 0) - g, u.GetGuiResources(h, 1) - x, round(dt, 1))
    print('  tour', tour, detail, flush=True)
    mesure(f'tour {tour}')
image('1_apres_usage')
fin = time.time() + repos * 60
while time.time() < fin:
    time.sleep(60); mesure('repos')
image('2_apres_repos')
t = time.time(); faire('view_set', tab='apslicer_printer'); print('réveil :', round(time.time() - t, 2), 's', flush=True)
image('3_reveil'); mesure('réveil'); bilan()
tours = [l for l in lignes if l['etape'].startswith('tour')]
if len(tours) > 6:
    a, b = tours[len(tours) // 3], tours[-1]
    n = max(1, tours.index(b) - tours.index(a))
    print('PAR TOUR, une fois chaud :', {c: round((b[c] - a[c]) / n, 2) for c in ('gdi', 'fenetres', 'prive_mo', 'handles')}, 'sur', n, 'tours')
print('PAR ONGLET (fois, GDI, fenêtres, Mo) :', {o: [p[0]] + [round(v / max(1, p[0]), 2) for v in p[1:]] for o, p in par_onglet.items()})
print('DURÉES (s), 10 premières puis 10 dernières fois :', flush=True)
for c, v in temps.items():
    if len(v) > 24: print('  %-32s %.2f -> %.2f' % (c, sum(v[4:14]) / 10, sum(v[-10:]) / 10))

# Journal d'APslicer : ce qui revient de plus en plus souvent, ou prend de plus en plus de temps
import collections, datetime as d, glob, re
for j in glob.glob(os.path.join(donnees, 'log', 'debug*')):
    ev = []
    for l in open(j, errors='replace'):
        m = re.match(r'\[\w+\]\s+(\S+ \S{15})\s*(.*)', l)
        if m: ev.append((d.datetime.strptime(m[1], '%Y-%m-%d %H:%M:%S.%f'), re.sub(r'0x\w+|\d+', 'N', re.sub(r'\[Thread \w+\]', '', m[2]))[:100]))
    if len(ev) < 1000: continue
    def part(a, b):
        n, s = collections.Counter(), collections.Counter()
        for (t1, x), (t2, _) in zip(ev, ev[1:]):
            k0 = (t1 - ev[0][0]).total_seconds() / 60
            if a <= k0 < b: n[x] += 1; s[x] += (t2 - t1).total_seconds()
        return n, s
    (n1, s1), (n2, s2) = part(5, 12), part(31, 38)
    print('JOURNAL', os.path.basename(j), len(ev), 'lignes')
    for x in sorted(s2, key=lambda x: s1[x] - s2[x])[:14]: print('  temps %5.1f -> %5.1f s, nombre %d -> %d : %s' % (s1[x], s2[x], n1[x], n2[x], x))
    for x in sorted(n2, key=lambda x: -(n2[x] / (n1[x] + 1)))[:8]: print('  nombre %d -> %d : %s' % (n1[x], n2[x], x))
