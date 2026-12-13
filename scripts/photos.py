# Prépare les photos déposées dans le dossier photos/ pour le site.
# Pour chaque photo (jpg, jpeg, png, webp), crée img/<nom>-600.webp, -1000.webp et -1800.webp,
# sans jamais l'agrandir (une petite photo reste à sa taille réelle, pour rester nette).
# - Remplacer une photo du site : déposer photos/<nom-existant>.jpg (ex. photos/chambre-1.jpg).
# - Ajouter une photo à la galerie : déposer photos/<nom-qui-la-decrit>.jpg (ex. photos/terrasse-au-soleil.jpg).
# Usage : python scripts/photos.py   (Pillow requis)
import os, re, sys, unicodedata
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'photos'), os.path.join(ROOT, 'img')
WIDTHS = (600, 1000, 1800)
EXT = ('.jpg', '.jpeg', '.png', '.webp')

def slug(name):
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

if not os.path.isdir(SRC):
    sys.exit(0)
for f in sorted(os.listdir(SRC)):
    base, ext = os.path.splitext(f)
    if ext.lower() not in EXT:
        continue
    name = slug(base)
    if name in ('plan-villa', 'contact') or not name:
        print(f'! {f} ignorée (nom réservé)'); continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert('RGB')
    w, h = im.size
    if w < 1000:
        print(f'! {f} ne fait que {w} px de large : elle risque d\'être floue sur le site (idéal : 1800 px ou plus).')
    for target in WIDTHS:
        tw = min(target, w)
        out = im if tw == w else im.resize((tw, round(h * tw / w)), Image.LANCZOS)
        out.save(os.path.join(OUT, f'{name}-{target}.webp'), 'WEBP', quality=82, method=6)
    print(f'ok {f} -> img/{name}-600/1000/1800.webp ({w} x {h})')
