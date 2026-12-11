#!/usr/bin/env python3
"""APslicer : cherche sur Wikimedia Commons une photo libre de droit pour chaque imprimante
qui n'a pas encore de photo d'origine.

Règles (pour n'avoir aucun problème de droits) :
- seulement les licences libres : domaine public, CC0, CC BY, CC BY-SA ;
- le titre de la photo doit contenir la marque ET chaque mot du modèle (sinon on ne prend rien) ;
- l'auteur, la licence et le lien de chaque photo sont notés dans apslicer/photos/credits.json
  et dans apslicer/photos/CREDITS.md (obligatoire pour les licences CC BY et CC BY-SA).

usage : photos_wikimedia.py <dossier des profils> [nombre maximum de recherches]
Lancé par GitHub (.github/workflows/apslicer_photos.yml) : depuis ici le réseau est bloqué.
"""
import glob, io, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

from PIL import Image

PROFILS = sys.argv[1] if len(sys.argv) > 1 else 'resources/profiles'
MAX = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 5000
ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(ICI, 'photos')
API = 'https://commons.wikimedia.org/w/api.php'
UA = 'APslicer-photos/1.0 (https://github.com/AntPlayer0/APslicer)'
LIBRES = re.compile(r'^(public domain|pd\b|cc0|cc by(-sa)? [0-9.]+|cc by(-sa)?$)', re.I)


def mots(texte):
    t = unicodedata.normalize('NFKD', texte).encode('ascii', 'ignore').decode().lower()
    return [m for m in re.split(r'[^a-z0-9+]+', t) if m]


def cle(nom):
    return re.sub(r'[^a-z0-9]+', '_', ' '.join(mots(nom))).strip('_')


def api(params):
    url = API + '?' + urllib.parse.urlencode({**params, 'format': 'json', 'formatversion': 2})
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def texte_brut(html):
    return re.sub(r'<[^>]+>', '', html or '').strip()


def cherche(marque, modele):
    """La meilleure photo libre dont le titre nomme bien la marque et le modèle, ou None."""
    voulus = set(mots(marque)) | set(mots(modele))
    r = api({'action': 'query', 'generator': 'search', 'gsrsearch': f'{marque} {modele} 3D printer',
             'gsrnamespace': 6, 'gsrlimit': 15, 'prop': 'imageinfo',
             'iiprop': 'url|extmetadata|size|mime', 'iiurlwidth': 600})
    meilleur = None
    for p in (r.get('query') or {}).get('pages', []):
        info = (p.get('imageinfo') or [{}])[0]
        if info.get('mime') not in ('image/jpeg', 'image/png', 'image/webp'):
            continue
        titre = set(mots(p.get('title', '')))
        if not voulus <= titre:
            continue
        meta = info.get('extmetadata') or {}
        licence = texte_brut((meta.get('LicenseShortName') or {}).get('value'))
        if not LIBRES.match(licence):
            continue
        score = (info.get('width', 0) >= 400) * 10 - len(titre - voulus)
        if meilleur is None or score > meilleur[0]:
            meilleur = (score, {
                'titre': p['title'], 'image': info.get('thumburl') or info.get('url'),
                'page': info.get('descriptionurl'), 'licence': licence,
                'auteur': texte_brut((meta.get('Artist') or {}).get('value')) or 'Auteur inconnu',
                'lien_licence': (meta.get('LicenseUrl') or {}).get('value', '')})
    return meilleur[1] if meilleur else None


def cherche_openverse(marque, modele):
    """Même règle, sur Openverse (photos sous licence libre de Flickr et d'autres sites)."""
    voulus = set(mots(marque)) | set(mots(modele))
    url = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(
        {'q': f'{marque} {modele} 3D printer', 'license': 'cc0,pdm,by,by-sa', 'page_size': 20, 'mature': 'false'})
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r).get('results', [])
    meilleur = None
    for p in res:
        titre = set(mots(p.get('title') or ''))
        if not voulus <= titre:
            continue
        score = ((p.get('width') or 0) >= 400) * 10 - len(titre - voulus)
        if meilleur is None or score > meilleur[0]:
            lic = (p.get('license') or '').upper().replace('PDM', 'Public domain')
            meilleur = (score, {
                'titre': p.get('title'), 'image': p.get('url'), 'page': p.get('foreign_landing_url'),
                'licence': ('CC ' + lic if lic.startswith('BY') else lic) + (' ' + p['license_version'] if p.get('license_version') else ''),
                'auteur': p.get('creator') or 'Auteur inconnu', 'lien_licence': p.get('license_url', ''),
                'source': 'Openverse'})
    return meilleur[1] if meilleur else None


def legende(chemin, texte):
    """Écrit la source en tout petit, en gris, en bas de l'image (ex. « Image : PrusaSlicer »)."""
    from PIL import ImageDraw, ImageFont
    img = Image.open(chemin).convert('RGB')
    d = ImageDraw.Draw(img)
    police = ImageFont.load_default(size=9)
    texte = texte if len(texte) <= 48 else texte[:47] + '…'
    l = d.textlength(texte, font=police)
    d.rectangle((img.width - l - 6, img.height - 13, img.width, img.height), fill=(255, 255, 255))
    d.text((img.width - l - 3, img.height - 12), texte, fill=(140, 140, 140), font=police)
    img.save(chemin, optimize=True)


def texte_source(c):
    if c.get('source') in (None, 'Wikimedia Commons', 'Openverse'):
        return f"Photo : {c.get('auteur', '')[:24]}, {c.get('licence', '')}"
    return f"Image : {c['source']}"


def vignette(url, sortie):
    """Image carrée 240×240 sur fond blanc, comme les photos des slicers."""
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        img = Image.open(io.BytesIO(r.read())).convert('RGB')
    img.thumbnail((240, 240))
    fond = Image.new('RGB', (240, 240), (255, 255, 255))
    fond.paste(img, ((240 - img.width) // 2, (240 - img.height) // 2))
    fond.save(sortie, optimize=True)


# photos refusées après vérification à l'œil (pièce imprimée, animal, gros plan, personnes…)
_fr = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos', 'refusees.json')
REFUSEES = set(json.load(open(_fr, encoding='utf-8'))) if os.path.exists(_fr) else set()


def main():
    os.makedirs(DOSSIER, exist_ok=True)
    fcred = os.path.join(DOSSIER, 'credits.json')
    credits = json.load(open(fcred, encoding='utf-8')) if os.path.exists(fcred) else {}
    fvus = os.path.join(DOSSIER, 'deja_cherche.json')
    vus = json.load(open(fvus, encoding='utf-8')) if os.path.exists(fvus) else {}
    vd = os.path.join(PROFILS, 'APslicer')
    todo = []
    for f in sorted(glob.glob(os.path.join(vd, 'machine', '*.json'))):
        m = json.load(open(f, encoding='utf-8'))
        if m.get('type') != 'machine_model' or m['name'].endswith(' Klipper'):
            continue
        if os.path.exists(os.path.join(vd, m['name'] + '_cover.png')):
            continue
        k = cle(m['name'])
        if k in REFUSEES:
            continue  # photo vérifiée à la main : ne montre pas l'imprimante
        if k in credits or vus.get(k + ':ov', 0) > time.time() - 30 * 86400:
            continue  # déjà trouvée, ou cherchée il y a moins d'un mois
        marque = m.get('family') or m['name'].split()[0]
        modele = m['name'][len(marque):].strip() if m['name'].lower().startswith(marque.lower()) else m['name']
        todo.append((k, marque, modele, m['name']))
    trouve = 0
    for k, marque, modele, nom in todo[:MAX]:
        try:
            res = cherche(marque, modele)
            if not res:
                res = cherche_openverse(marque, modele)
            if res:
                vignette(res['image'], os.path.join(DOSSIER, k + '.png'))
                legende(os.path.join(DOSSIER, k + '.png'), texte_source(res))
                # aussi tout de suite dans les profils (la prochaine mise à jour la recopiera de photos/)
                import shutil
                shutil.copy(os.path.join(DOSSIER, k + '.png'), os.path.join(vd, nom + '_cover.png'))
                credits[k] = {**res, 'imprimante': nom}
                trouve += 1
                print(f'+ {nom} : {res["titre"]} ({res["licence"]})')
        except Exception as e:
            print(f'! {nom} : {e}')
            if '429' in str(e):
                print('Limite de recherches atteinte : la suite au prochain passage')
                break
            continue  # pas notée comme cherchée : on réessaiera
        vus[k + ':ov'] = int(time.time())
        time.sleep(3)
    json.dump(credits, open(fcred, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    json.dump(vus, open(fvus, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    with open(os.path.join(DOSSIER, 'CREDITS.md'), 'w', encoding='utf-8') as out:
        out.write('# Crédits des images d\'imprimantes\n\n'
                  'Photos sous licence libre (Wikimedia Commons, Openverse) et images reprises des profils de slicers libres. Merci à leurs auteurs.\n\n'
                  '| Imprimante | Auteur | Licence | Source |\n|---|---|---|---|\n')
        for k, c in sorted(credits.items(), key=lambda x: x[1]['imprimante'].lower()):
            out.write(f"| {c['imprimante']} | {c['auteur'].replace('|', '/')} | {c['licence']} | [{c.get('source', 'Wikimedia Commons')} : {c['titre']}]({c['page']}) |\n")
    print(f'{len(todo)} imprimantes sans photo, {min(len(todo), MAX)} cherchées, {trouve} photos libres trouvées, {len(credits)} au total')


if __name__ == '__main__':
    main()
