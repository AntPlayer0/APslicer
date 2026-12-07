#!/usr/bin/env python3
"""Transforme le code d'OrcaSlicer en APslicer : nom, logo, couleur, vérification des mises à jour.
Se relance sans risque (ne change que ce qui n'est pas déjà changé).
usage : python3 apslicer/rebrand.py   (depuis la racine du dépôt)"""
import os, re, sys, glob, shutil
from PIL import Image

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
BR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'branding')
DEPOT = os.environ.get('ANT_DEPOT', 'AntPlayer0/APslicer')
ORANGE_HEX, ORANGE_RGB = '#E8590C', '232, 89, 12'
changes = []

def patch(rel, pairs, required=True):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        if required: print(f'ATTENTION : {rel} introuvable')
        return
    s = open(p, encoding='utf-8', errors='surrogateescape').read(); o = s
    for a, b in pairs:
        if isinstance(a, re.Pattern): s = a.sub(b, s)
        elif a in s: s = s.replace(a, b)
    if s != o:
        open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s); changes.append(rel)

# 1) nom et version propre à APslicer
ver_file = os.path.join(BR, '..', 'VERSION')
ant_ver = open(ver_file).read().strip() if os.path.exists(ver_file) else '1.0.0'
patch('version.inc', [(re.compile(r'set\(SLIC3R_APP_NAME "[^"]*"\)'), 'set(SLIC3R_APP_NAME "APslicer")'),
                      (re.compile(r'set\(SLIC3R_APP_KEY "[^"]*"\)'), 'set(SLIC3R_APP_KEY "APslicer")'),
                      (re.compile(r'set\(ANTSLICER_VERSION "[^"]*"\)\n'), ''),
                      ('set(SoftFever_VERSION', f'set(ANTSLICER_VERSION "{ant_ver}")\nset(SoftFever_VERSION')])
patch('src/libslic3r/libslic3r_version.h.in', [('#define SoftFever_VERSION "@SoftFever_VERSION@"\n',
       '#define SoftFever_VERSION "@SoftFever_VERSION@"\n#define ANTSLICER_VERSION "@ANTSLICER_VERSION@"\n')])
p = os.path.join(ROOT, 'src/libslic3r/libslic3r_version.h.in')
if open(p).read().count('ANTSLICER_VERSION') > 1:
    s = open(p).read(); s = re.sub(r'(#define ANTSLICER_VERSION "@ANTSLICER_VERSION@"\n)+', '#define ANTSLICER_VERSION "@ANTSLICER_VERSION@"\n', s); open(p, 'w').write(s)

# 2) mises à jour : l'application regarde les versions publiées sur le GitHub d'APslicer
patch('src/libslic3r/AppConfig.cpp', [
    (re.compile(r'VERSION_CHECK_URL = "[^"]*"'), f'VERSION_CHECK_URL = "https://api.github.com/repos/{DEPOT}/releases"'),
    (re.compile(r'PROFILE_UPDATE_URL = "[^"]*"'), f'PROFILE_UPDATE_URL = "https://raw.githubusercontent.com/{DEPOT}/main/apslicer/profile_update.json"')])
patch('src/slic3r/GUI/GUI_App.cpp', [('Semver    current_version = get_version(SoftFever_VERSION, matcher);',
                                      'Semver    current_version = get_version(ANTSLICER_VERSION, matcher);')])

# 3) traductions (français compris) sous le nouveau nom
patch('CMakeLists.txt', [('SET(mo_file "${L10N_DIR}/${po_dir}/OrcaSlicer.mo")', 'SET(mo_file "${L10N_DIR}/${po_dir}/${SLIC3R_APP_KEY}.mo")')])
patch('scripts/run_gettext.sh', [(re.compile(r'/(OrcaSlicer|AntSlicer)\.mo"'), '/APslicer.mo"')])
patch('scripts/run_gettext.bat', [(re.compile(r'/(OrcaSlicer|AntSlicer)\.mo"'), '/APslicer.mo"')])

# 3b) paquet Linux (AppImage) : les fichiers d'icône et de description gardent leur nom d'origine
#     (OrcaSlicer_192px.png, com.orcaslicer.OrcaSlicer.metainfo.xml) et le fichier produit garde le nom
#     attendu par le workflow (OrcaSlicer_Linux_V…) ; seul le nom affiché dans le menu devient APslicer.
patch('src/dev-utils/platform/unix/build_appimage.sh.in', [
    ('APP_IMAGE="@SLIC3R_APP_KEY@_Linux_V', 'APP_IMAGE="OrcaSlicer_Linux_V'),
    ('resources/images/@SLIC3R_APP_KEY@_192px.png', 'resources/images/OrcaSlicer_192px.png'),
    ('scripts/flatpak/com.orcaslicer.@SLIC3R_APP_KEY@.metainfo.xml', 'scripts/flatpak/com.orcaslicer.OrcaSlicer.metainfo.xml')])
patch('src/dev-utils/platform/unix/build_linux_image.sh.in', [
    ('mv package_appimage/"@SLIC3R_APP_KEY@_Linux_V@SoftFever_VERSION@.AppImage" "@SLIC3R_APP_KEY@_Linux_V@SoftFever_VERSION@.AppImage"',
     'mv package_appimage/"OrcaSlicer_Linux_V@SoftFever_VERSION@.AppImage" "OrcaSlicer_Linux_V@SoftFever_VERSION@.AppImage"')])

# 4) couleur principale : vert d'eau -> orange APslicer
COL = [('#009688', ORANGE_HEX), ('#009687', ORANGE_HEX),
       (re.compile(r'\b0,\s*150,\s*136\b'), ORANGE_RGB)]
for pat in ('src/**/*.cpp', 'src/**/*.hpp', 'src/**/*.h', 'resources/web/**/*.css', 'resources/web/**/*.html',
            'resources/web/**/*.js', 'resources/images/*.svg'):
    for f in glob.glob(os.path.join(ROOT, pat), recursive=True):
        patch(os.path.relpath(f, ROOT), COL, required=False)

# 5) logo
img = Image.open(os.path.join(BR, 'logo_1024.png')).convert('RGBA')
imgdir = os.path.join(ROOT, 'resources/images')
for f in glob.glob(os.path.join(imgdir, 'OrcaSlicer*.png')):
    size = Image.open(f).size
    im = img.resize(size, Image.LANCZOS)
    if 'grayscale' in f: im = im.convert('LA').convert('RGBA')
    im.save(f); changes.append(os.path.relpath(f, ROOT))
for f in glob.glob(os.path.join(imgdir, 'OrcaSlicer*.ico')):
    s = Image.open(f).size[0]
    img.save(f, sizes=[(x, x) for x in (16, 24, 32, 48, 64, 128, 256) if x <= max(s, 48)]); changes.append(os.path.relpath(f, ROOT))
for f in glob.glob(os.path.join(imgdir, 'OrcaSlicer*.icns')):
    img.save(f); changes.append(os.path.relpath(f, ROOT))
logo_svg = open(os.path.join(BR, 'logo.svg'), encoding='utf-8').read()
inner = logo_svg[logo_svg.index('>', logo_svg.index('<svg')) + 1: logo_svg.rindex('</svg>')]
# le logo est l'icône d'AntPlayer (démon imprimeur 3D) ; logo.svg en est la version vectorielle
def wordmark(dark):
    ink = '#F2F2F2' if dark else '#1E1E1E'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160">'
            f'<g transform="translate(8 8) scale(0.14)">{inner}</g>'
            f'<text x="168" y="108" font-family="Segoe UI, Arial, sans-serif" font-size="88" font-weight="700" fill="{ink}">AP<tspan fill="{ORANGE_HEX}">slicer</tspan></text></svg>')
for f in glob.glob(os.path.join(imgdir, '*.svg')):
    b = os.path.basename(f)
    if not (b.startswith('OrcaSlicer') or b.startswith('splash_logo')): continue
    wide = any(w in b for w in ('horizontal', 'about'))
    dark = 'dark' in b
    open(f, 'w', encoding='utf-8').write(wordmark(dark) if wide else logo_svg)
    changes.append(os.path.relpath(f, ROOT))
print(f'APslicer : {len(set(changes))} fichier(s) adapté(s), version {ant_ver}')
