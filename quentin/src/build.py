# Génère toutes les pages du site (FR + EN) à partir de src/fr/*.html et src/en/*.html.
# Chaque page commence par un bloc <!--meta ... --> (titre, description, adresse, version dans l'autre langue),
# puis son contenu ; la mise en page commune (en-tête, menu, pied de page) est dans src/<langue>/_layout.html.
# Usage : python src/build.py   (Pillow requis)
import re, json, os, glob, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://villadesluquettes.com'

# Ordre des photos dans la galerie plein écran (et sur la page Photos)
ORDER = ['piscine','salon','cuisine','bougainvilliers','chambre-5','salon-exterieur','coucher-soleil-campagne',
         'terrasse-40m2','piscine-securisee','villa-jardin-piscine','terrasse-20m2','chalet-jardin','vue-fenetre-oliviers',
         'salon-2','chambre-1','chambre-1-soir','chambre-2','chambre-3','chambre-5-2','chambre-6','chambre-7',
         'salle-d-eau-rdc','salle-d-eau-etage']

# Légendes des photos qui n'apparaissent dans aucune page (seulement dans la galerie)
EXTRA = {
  'fr': {'chambre-1-soir': "Chambre 1 le soir, lumière tamisée", 'salle-d-eau-rdc': "Salle d'eau du rez-de-chaussée avec douche",
         'piscine': "Piscine de la villa avec transats rouges, au milieu du jardin d'oliviers",
         'bougainvilliers': "Bougainvilliers en fleurs sur la façade de la villa", 'chambre-5': "Chambre 5 à l'étage, 26 m² avec trois fenêtres en bow-window",
         'salon': "Salon de 41 m² avec cheminée et grands canapés"},
  'en': {'chambre-1-soir': "Bedroom 1 in the evening, soft lighting", 'salle-d-eau-rdc': "Ground-floor shower room",
         'piscine': "The villa's pool with red sun loungers in the olive garden",
         'bougainvilliers': "Bougainvillea in bloom on the villa's facade", 'chambre-5': "Bedroom 5 upstairs, 26 m² with three bay windows",
         'salon': "41 m² living room with fireplace and large sofas"},
}

# Coordonnées : uniquement en image (jamais en texte, pour éviter les robots qui aspirent les numéros)
CONTACT_IMG = {'fr': 'tel-fr', 'en': 'tel-en'}
T = {
  'fr': {'who': 'Guillaume et Valérie', 'tel': 'Téléphone de Guillaume et Valérie', 'mail': 'Adresse e-mail de Guillaume et Valérie',
         'note': 'Coordonnées en image pour éviter les robots : composez le numéro sur votre téléphone.'},
  'en': {'who': 'Guillaume & Valérie', 'tel': "Guillaume and Valérie's phone number", 'mail': "Guillaume and Valérie's email address",
         'note': 'Contact details shown as an image to keep spam robots away: please dial or type them in.'},
}
ICO_TEL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>'
ICO_MAIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18v12H3z M3 7l9 6 9-6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>'

def contact(lang, tone):
    def im(name, alt):
        w, h = Image.open(os.path.join(ROOT, 'img', 'contact', f'{name}-{tone}.png')).size
        return f'<img src="/img/contact/{name}-{tone}.png" width="{round(w/3)}" height="{round(h/3)}" alt="{alt}" loading="lazy" decoding="async">'
    t = T[lang]
    return (f'<div class="contact contact-{tone}"><p class="contact-who">{t["who"]}</p>'
            f'<p class="contact-line">{ICO_TEL}{im(CONTACT_IMG[lang], t["tel"])}</p>'
            f'<p class="contact-line">{ICO_MAIL}{im("mail", t["mail"])}</p>'
            f'<p class="contact-note">{t["note"]}</p></div>')

def sizes_of(name):
    out = []
    for w in (600, 1000, 1800):
        p = os.path.join(ROOT, 'img', f'{name}-{w}.webp')
        if os.path.exists(p):
            out.append((w, Image.open(p).size))
    return out

def img_tag(name, alt, sizes, attrs=''):
    s = sizes_of(name)
    if not s: raise SystemExit('image manquante: ' + name)
    srcset = ', '.join(f'/img/{name}-{w}.webp {dim[0]}w' for w, dim in s)
    mid = [x for x in s if x[0] == 1000][0]
    lazy = '' if 'loading=' in attrs else ' loading="lazy" decoding="async"'
    return (f'<img src="/img/{name}-1000.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{mid[1][0]}" height="{mid[1][1]}" alt="{alt}"{lazy} {attrs}>').replace(' >', '>')

def parse(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'<!--meta\n(.*?)\n-->\n', raw, re.S)
    if not m: raise SystemExit('bloc meta manquant: ' + path)
    meta = dict(l.split(': ', 1) for l in m.group(1).splitlines() if l.strip())
    return meta, raw[m.end():]

def nbsp_fr(s):
    # typographie française : espace insécable avant ? ! : ; (dans le texte uniquement, pas dans les balises)
    return re.sub(r'>([^<]+)<', lambda m: '>' + re.sub(r' ([?!:;»])', r'&nbsp;\1', m.group(1)).replace('« ', '«&nbsp;') + '<', s)

def url(path): return SITE + (path if path != '/' else '/')

def build_lang(lang):
    layout = open(os.path.join(ROOT, 'src', lang, '_layout.html'), encoding='utf-8').read()
    pages = sorted(p for p in glob.glob(os.path.join(ROOT, 'src', lang, '*.html')) if not os.path.basename(p).startswith('_'))
    parsed = [(p, *parse(p)) for p in pages]
    # légendes : première occurrence de chaque photo dans les pages
    alts = dict(EXTRA[lang])
    for _, _, body in parsed:
        for m in re.finditer(r'\{\{img:([^|}]+)\|([^|}]+)', body):
            alts.setdefault(m.group(1), m.group(2))
    # Photos ajoutées dans le dossier photos/ (hors liste ORDER) : ajoutées à la fin de la galerie,
    # avec une légende tirée du nom du fichier (terrasse-au-soleil.jpg -> « Terrasse au soleil »)
    order = list(ORDER)
    for f in sorted(os.listdir(os.path.join(ROOT, 'img'))):
        m = re.match(r'(.+)-1000\.webp$', f)
        if m and m.group(1) not in order and m.group(1) != 'plan-villa':
            order.append(m.group(1))
            alts.setdefault(m.group(1), m.group(1).replace('-', ' ').capitalize())
    gallery = []
    for n in order:
        big = 1800 if os.path.exists(os.path.join(ROOT, 'img', f'{n}-1800.webp')) else 1000
        gallery.append({'id': n, 'src': f'/img/{n}-{big}.webp', 'alt': alts[n]})
    photos = ''.join(f'<button class="ph" data-lb="{i}">{img_tag(n, alts[n], "(min-width: 900px) 33vw, 50vw")}</button>' for i, n in enumerate(order))
    partials = {}
    for p in glob.glob(os.path.join(ROOT, 'src', lang, '_*.html')):
        k = os.path.basename(p)[1:-5]
        if k != 'layout': partials[k] = open(p, encoding='utf-8').read().strip()
    villa = open(os.path.join(ROOT, 'src', lang, '_villa.json'), encoding='utf-8').read().strip()
    out_paths = []
    for src, meta, body in parsed:
        for k, v in partials.items(): body = body.replace('{{' + k + '}}', v)
        body = body.replace('{{photos}}', photos).replace('{{count}}', str(len(order)))
        body = re.sub(r'\{\{img:([^}]+)\}\}', lambda m: img_tag(*m.group(1).split('|')[:3], *(m.group(1).split('|')[3:4] or [''])), body)
        fr_path, en_path = (meta['path'], meta['alt']) if lang == 'fr' else (meta['alt'], meta['path'])
        jsonld = ''
        if meta.get('jsonld') == 'villa':
            jsonld = f'<script type="application/ld+json">\n{villa}\n</script>'
        if meta.get('jsonld') == 'faq':
            qa = re.findall(r'<details><summary>(.*?)</summary>(.*?)</details>', body, re.S)
            strip = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\xa0', ' ').strip()
            faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\s+', ' ', strip(a))}} for q, a in qa]}
            jsonld = '<script type="application/ld+json">\n' + json.dumps(faq, ensure_ascii=False, indent=1) + '\n</script>'
        page = (layout.replace('{{body}}', body).replace('{{title}}', meta['title'])
                .replace('{{description}}', html.escape(meta['description'], quote=True))
                .replace('{{canonical}}', url(meta['path'])).replace('{{url_fr}}', url(fr_path)).replace('{{url_en}}', url(en_path))
                .replace('{{alt_path}}', meta['alt']).replace('{{jsonld}}', jsonld).replace('{{preload}}', meta.get('preload', ''))
                .replace('{{gallery}}', json.dumps(gallery, ensure_ascii=False))
                .replace('{{contact:light}}', contact(lang, 'light')).replace('{{contact:dark}}', contact(lang, 'dark')))
        # lien du menu de la page courante
        page = page.replace(f'href="{meta["path"]}" data-nav', f'href="{meta["path"]}" aria-current="page" data-nav').replace(' data-nav', '')
        if lang == 'fr':
            a, b = page.index('<body>'), page.index('<script>window.GALLERY')
            page = page[:a] + nbsp_fr(page[a:b]) + page[b:]
        if '{{' in page: raise SystemExit('balise non remplacée dans ' + src + ': ' + page[page.index('{{'):page.index('{{') + 40])
        if re.search(r'tel:|mailto:|[\w.+-]+@[\w-]+\.[a-z]{2,}|(?:\+33|\b0)[1-9](?:(?:\s|&nbsp;|\.)?\d{2}){4}', page): raise SystemExit('coordonnées en texte dans ' + src)
        dst = meta['file']
        os.makedirs(os.path.dirname(os.path.join(ROOT, dst)) or ROOT, exist_ok=True)
        open(os.path.join(ROOT, dst), 'w', encoding='utf-8').write(page)
        out_paths.append((fr_path, en_path, meta.get('priority', '0.8')))
        print('ok', dst)
    return out_paths

def sitemap(pairs):
    rows = []
    for fr, en, prio in pairs:
        alt = (f'    <xhtml:link rel="alternate" hreflang="fr" href="{url(fr)}"/>\n'
               f'    <xhtml:link rel="alternate" hreflang="en" href="{url(en)}"/>\n'
               f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(fr)}"/>\n')
        for loc in (fr, en):
            rows.append(f'  <url>\n    <loc>{url(loc)}</loc>\n{alt}    <changefreq>weekly</changefreq>\n    <priority>{prio}</priority>\n  </url>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + '\n'.join(rows) + '\n</urlset>\n')
    print('ok sitemap.xml', len(rows), 'adresses')

fr = build_lang('fr')
build_lang('en')
sitemap(fr)
