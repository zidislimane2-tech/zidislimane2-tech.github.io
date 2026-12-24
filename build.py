"""Construit le site (index.html, mentions-legales.html) à partir de contenu.json.

Usage : python3 build.py
Aucune dépendance : Python 3 suffit. Les fichiers générés sont publiés tels quels par GitHub Pages.
Les animations (assets/js/) sont déjà compilées ; pour les modifier, voir js/ et le README.
"""
import html
import json
import os
import re
from datetime import date
from urllib.parse import quote

ICI = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(ICI, "contenu.json"), encoding="utf-8"))
B = C["boulangerie"]
N = C["noel"]
DOMAINE = (B.get("domaine") or "").strip().removeprefix("https://").removeprefix("http://").strip("/")
if DOMAINE:
    URL_SITE = f"https://{DOMAINE}/"
else:
    URL_SITE = (B.get("url_site") or "").rstrip("/") + "/" if B.get("url_site") else ""
PAGES = {"index": "", "legal": "mentions-legales.html"}
ANNEE = date.today().year


def version(*chemins):
    t = 0
    for c in chemins:
        p = os.path.join(ICI, c)
        if os.path.exists(p):
            t = max(t, int(os.path.getmtime(p)))
    return str(t or 1)


V_CSS = version("assets/style.css")
V_JS = version("assets/js/main.js")
V_CMD = version("assets/js/commande.js")


# ---------- petits outils ----------

def e(s):
    """Échappe le texte et ajoute les espaces insécables de la typographie française."""
    t = html.escape(str(s), quote=True)
    for avant, apres in (("« ", "«&nbsp;"), (" »", "&nbsp;»"), (" :", "&nbsp;:"), (" !", "&nbsp;!"),
                         (" ?", "&nbsp;?"), (" ;", "&nbsp;;")):
        t = t.replace(avant, apres)
    return t


def todo(texte="à compléter"):
    return f'<span class="todo">{e(texte)}</span>'


def val(v, texte="à compléter"):
    return e(v) if v not in (None, "") else todo(texte)


def svg_fichier(chemin, classe="", deco=False):
    """Insère un SVG du dossier assets (pour pouvoir l'animer). deco=True : décoratif, ignoré par les lecteurs d'écran."""
    s = open(os.path.join(ICI, chemin), encoding="utf-8").read()
    s = re.sub(r"<\?xml.*?\?>", "", s).strip()
    s = re.sub(r'\s(width|height)="[^"]*"', "", s.split(">", 1)[0], count=2) + ">" + s.split(">", 1)[1]
    if deco:
        s = re.sub(r"<title>.*?</title>", "", s)
        s = re.sub(r'\srole="img"', "", s)
        s = re.sub(r'\saria-label="[^"]*"', "", s)
        s = s.replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
    if classe:
        s = s.replace("<svg ", f'<svg class="{classe}" ', 1) if 'class="' not in s[:200] else \
            re.sub(r'class="([^"]*)"', lambda m: f'class="{m.group(1)} {classe}"', s, count=1)
    return s


def tel_international(numero):
    """01 23 45 67 89 -> +33123456789"""
    if not numero:
        return None
    chiffres = re.sub(r"\D", "", numero)
    if chiffres.startswith("33"):
        return "+" + chiffres
    if chiffres.startswith("0"):
        return "+33" + chiffres[1:]
    return "+" + chiffres


TEL = tel_international(B.get("telephone"))
WHATSAPP = TEL if B.get("whatsapp") else None


def lien_tel():
    return f"tel:{TEL}" if TEL else "#infos"


def lien_sms(message=""):
    if not TEL:
        return "#infos"
    return f"sms:{TEL}?&body={quote(message)}" if message else f"sms:{TEL}"


def lien_whatsapp(message=""):
    if not WHATSAPP:
        return None
    return f"https://wa.me/{WHATSAPP.lstrip('+')}" + (f"?text={quote(message)}" if message else "")


def prix(p):
    if p is None:
        return todo("prix à venir")
    return f"{p:.2f}".replace(".", ",") + " €"


JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
JOURS_SCHEMA = dict(zip(JOURS, ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]))
RE_CRENEAU = re.compile(r"(\d{1,2})h(\d{2})?\s*[–-]\s*(\d{1,2})h(\d{2})?")


def creneaux(heures):
    return [(int(a) * 60 + int(b or 0), int(c) * 60 + int(d or 0)) for a, b, c, d in RE_CRENEAU.findall(heures or "")]


def horaires_schema():
    """« 6h30 – 20h30 » → « Tu 06:30-20:30 » pour Google ; « Fermé » est ignoré."""
    sortie = []
    for h in B["horaires"]:
        jour = JOURS_SCHEMA.get(h["jours"])
        for debut, fin in creneaux(h.get("heures")) if jour else []:
            sortie.append(f"{jour} {debut // 60:02d}:{debut % 60:02d}-{fin // 60:02d}:{fin % 60:02d}")
    return sortie


def horaires_js():
    """Horaires pour le badge « ouvert / fermé » : un tableau par jour (0 = lundi)."""
    tab = [[] for _ in range(7)]
    for h in B["horaires"]:
        if h["jours"] in JOURS:
            tab[JOURS.index(h["jours"])] = creneaux(h.get("heures"))
    return json.dumps(tab)


def adresse_complete():
    morceaux = [B.get("adresse"), f"{B.get('code_postal') or ''} {B.get('ville') or ''}".strip()]
    return ", ".join(m for m in morceaux if m)


ICONES = {
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',
    "sms": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H8l-4 4V6a2 2 0 0 1 2-2zm3 6v2h2v-2zm4 0v2h2v-2zm4 0v2h2v-2z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7a11.3 11.3 0 0 1-4.4-3.9 5 5 0 0 1-1-2.7 2.9 2.9 0 0 1 .9-2.2.9.9 0 0 1 .7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6a8 8 0 0 0 1.5 1.8 7.2 7.2 0 0 0 2.1 1.3c.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3a2.3 2.3 0 0 1-.2 1z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
    "etoile": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.2 6.6.7-5 4.6 1.4 6.6L12 17.3l-5.9 3.3 1.4-6.6-5-4.6 6.6-.7z"/></svg>',
    "fleche": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 5l7 7-7 7-1.4-1.4 4.6-4.6H4v-2h12.2l-4.6-4.6z"/></svg>',
    "gauche": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 5l-7 7 7 7 1.4-1.4L7.8 13H20v-2H7.8l4.6-4.6z"/></svg>',
    "epi": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22V9M12 9c-2.2-1-3-3-3-5 2 .6 3 2.2 3 5zm0 0c2.2-1 3-3 3-5-2 .6-3 2.2-3 5zm0 4c-2.4-.8-3.6-2.6-3.8-4.6 2.2.4 3.4 2 3.8 4.6zm0 0c2.4-.8 3.6-2.6 3.8-4.6-2.2.4-3.4 2-3.8 4.6zm0 4c-2.4-.8-3.6-2.6-3.8-4.6 2.2.4 3.4 2 3.8 4.6zm0 0c2.4-.8 3.6-2.6 3.8-4.6-2.2.4-3.4 2-3.8 4.6z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>',
}


def surtitre(texte):
    return f'<p class="surtitre"><span class="surtitre-trait"></span>{e(texte)}</p>'


# ---------- tête et en-tête ----------

def adresse_canonique(page):
    """Adresse officielle de la page (Google, partages) et vérification Search Console."""
    lignes = ""
    if URL_SITE and page in PAGES:
        url = URL_SITE + PAGES[page]
        lignes += f'<link rel="canonical" href="{e(url)}">\n<meta property="og:url" content="{e(url)}">\n'
    if page == "404":
        lignes += '<meta name="robots" content="noindex">\n'
    if B.get("google_verification") and page == "index":
        lignes += f'<meta name="google-site-verification" content="{e(B["google_verification"])}">\n'
    return lignes


def tete(titre, description, page="index"):
    ld = {
        "@context": "https://schema.org",
        "@type": "Bakery",
        "name": B["nom"],
        "alternateName": B.get("nom_court"),
        "description": B.get("presentation"),
        "slogan": B.get("accroche"),
        "url": URL_SITE or None,
        "image": (URL_SITE + "assets/partage.jpg") if URL_SITE else None,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": B.get("adresse"),
            "postalCode": B.get("code_postal"),
            "addressLocality": B.get("ville"),
            "addressCountry": "FR",
        },
        "telephone": TEL,
        "openingHours": horaires_schema() or None,
        "sameAs": [u for u in (B.get("instagram"), B.get("facebook"), B.get("tiktok")) if u] or None,
        "hasMap": B.get("lien_google_maps"),
        "servesCuisine": "Boulangerie, pâtisserie",
    }
    ld["address"] = {k: v for k, v in ld["address"].items() if v}
    ld = {k: v for k, v in ld.items() if v}
    precharge = ('<link rel="preload" href="assets/video/accueil-farine.webp" as="image">' if page == "index" else "")
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
{f'<base href="{e(URL_SITE)}">' + chr(10) if page == "404" and URL_SITE else ""}<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titre)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#14100d">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/fraunces-latin-full-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{precharge}
<link rel="stylesheet" href="assets/style.css?v={V_CSS}">
{adresse_canonique(page)}<meta property="og:type" content="website">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{URL_SITE}assets/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="fr_FR">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script>(function(d){{d.classList.add("js");if(!matchMedia("(prefers-reduced-motion: reduce)").matches){{d.classList.add("anime");setTimeout(function(){{if(!window.LDN_OK)d.classList.remove("anime")}},4000)}}}})(document.documentElement)</script>
</head>
<body class="page-{page}">
<a class="evitement" href="#contenu">Aller au contenu</a>
'''


def calques():
    """Écran d'ouverture, grain photo, curseur et barre de progression."""
    return f'''<div class="intro" aria-hidden="true">
  <div class="intro-fond"></div>
  <div class="intro-centre">
    {svg_fichier("assets/logo/monogramme-ldn.svg", "intro-logo", deco=True)}
    <p class="intro-texte"><span>Boulangerie</span><span>·</span><span>Pâtisserie</span><span>·</span><span>Nanterre</span></p>
    <div class="intro-barre"><span></span></div>
  </div>
</div>
<div class="grain" aria-hidden="true"></div>
<div class="curseur" aria-hidden="true"><span class="curseur-anneau"><span class="curseur-texte"></span></span><span class="curseur-point"></span></div>
<div class="progression" aria-hidden="true"><span></span></div>'''


def liens_menu():
    liens = [("#noel", "Bûches de Noël")] if N.get("actif") else []
    liens += [("#savoir-faire", "Savoir-faire"), ("#incontournables", "Nos douceurs"),
              ("#histoire", "Notre histoire"), ("#vitrine", "La vitrine"), ("#infos", "Infos")]
    return liens


def entete(page="index"):
    pref = "" if page == "index" else "index.html"
    nav = "".join(f'<a href="{pref}{h}" data-curseur="lien">{e(t)}</a>' for h, t in liens_menu())
    grands = "".join(
        f'<li><a href="{pref}{h}"><span class="menu-num">{i + 1:02d}</span><span class="menu-mot">{e(t)}</span></a></li>'
        for i, (h, t) in enumerate(liens_menu()))
    cta_lien = f"{pref}#noel" if N.get("actif") else lien_tel()
    cta_txt = "Précommander" if N.get("actif") else "Appeler"
    return f'''<header class="entete">
  <div class="entete-in">
    <a class="marque" href="{pref or "#accueil"}" aria-label="{e(B["nom"])}, accueil" data-curseur="lien">
      {svg_fichier("assets/logo/monogramme-ldn.svg", "marque-logo", deco=True)}
      <span class="marque-texte"><span class="marque-nom">{e(B["nom"])}</span><span class="marque-sous">Boulangerie · Pâtisserie</span></span>
    </a>
    <nav class="menu" aria-label="Menu principal">{nav}</nav>
    <a class="btn btn-entete" href="{e(cta_lien)}" data-aimant><span>{cta_txt}</span></a>
    <button class="burger" type="button" aria-expanded="false" aria-controls="menu-plein" aria-label="Ouvrir le menu"><span></span><span></span></button>
  </div>
</header>
<div class="menu-plein" id="menu-plein" aria-hidden="true">
  <div class="menu-plein-fond"></div>
  <nav class="menu-plein-in" aria-label="Menu">
    <ul>{grands}</ul>
    <div class="menu-plein-infos">
      <p>{e(adresse_complete())}</p>
      <p class="statut" data-statut>Horaires&nbsp;: voir la section Infos</p>
    </div>
  </nav>
</div>'''


# ---------- sections ----------

def hero():
    cta = ('<a class="btn btn-or btn-grand" href="#noel" data-aimant><span>Précommander ma bûche</span></a>' if N.get("actif")
           else '<a class="btn btn-or btn-grand" href="#incontournables" data-aimant><span>Nos douceurs</span></a>')
    anneau = "Boulangerie · Pâtisserie · Nanterre · Depuis plus de 10 ans · "
    return f'''<section class="hero" id="accueil" data-theme="sombre">
  <div class="hero-media">
    <video class="hero-video" autoplay muted loop playsinline preload="auto" poster="assets/video/accueil-farine.webp" aria-hidden="true">
      <source src="assets/video/accueil-farine.mp4" type="video/mp4">
    </video>
    <div class="hero-voile"></div>
  </div>
  <div class="hero-contenu">
    <div class="hero-signature">{svg_fichier("assets/logo/ecrit-signature.svg", "ecrit-or", deco=True)}</div>
    <h1 class="hero-titre" data-decoupe><span class="ligne">Du bon grain</span> <span class="ligne"><em>au bon pain.</em></span></h1>
    <p class="hero-sous">{e(B["presentation"])}</p>
    <div class="hero-actions">
      {cta}
      <a class="btn btn-verre btn-grand" href="#savoir-faire" data-aimant><span>Notre savoir-faire</span></a>
    </div>
  </div>
  <div class="hero-badge" aria-hidden="true">
    <svg viewBox="0 0 200 200"><defs><path id="cercle-badge" d="M100,100 m-78,0 a78,78 0 1,1 156,0 a78,78 0 1,1 -156,0"/></defs>
      <text><textPath href="#cercle-badge">{e(anneau * 2)}</textPath></text></svg>
    <span class="hero-badge-centre">LDN</span>
  </div>
  <div class="hero-bas">
    <a class="defiler" href="#noel" data-curseur="lien"><span class="defiler-ligne"></span><span>Défiler</span></a>
    <p class="statut statut-clair" data-statut></p>
  </div>
</section>'''


def section_manifeste():
    M = C.get("manifeste") or {}
    pastilles = {
        "croissant": ("assets/img/detoures/croissant.webp", "un croissant doré"),
        "ble": ("assets/video/chapitre-ble.webp", "des épis de blé"),
        "fraisier": ("assets/img/detoures/fraisier.webp", "un fraisier"),
    }
    morceaux = []
    for bout in re.split(r"(\[[a-z]+\])", M.get("texte", "")):
        m = re.fullmatch(r"\[([a-z]+)\]", bout)
        if m and m.group(1) in pastilles:
            src, alt = pastilles[m.group(1)]
            morceaux.append(f'<span class="pastille pastille-{m.group(1)}"><img src="{src}" alt="" loading="lazy"></span>')
        else:
            morceaux.append(" ".join(f'<span class="mot">{e(w)}</span>' for w in bout.split()))
    return f'''<section class="manifeste" id="manifeste" data-theme="clair">
  <div class="conteneur">
    {surtitre("La maison")}
    <p class="manifeste-texte">{" ".join(morceaux)}</p>
    <div class="manifeste-signe">{svg_fichier("assets/logo/monogramme-ldn.svg", "manifeste-logo", deco=True)}</div>
  </div>
</section>'''


def section_parcours():
    P = C.get("parcours") or {}
    ch = P.get("chapitres", [])
    medias = "".join(
        f'''<figure class="parcours-media" data-i="{i}">
        <video muted loop playsinline preload="none" poster="assets/video/{c["video"]}.webp" aria-hidden="true"><source src="assets/video/{c["video"]}.mp4" type="video/mp4"></video>
      </figure>''' for i, c in enumerate(ch))
    chapitres = "".join(
        f'''<article class="chapitre" data-i="{i}">
          <span class="chapitre-num">{i + 1:02d}</span>
          <h3>{e(c["titre"])}</h3>
          <p>{e(c["texte"])}</p>
        </article>''' for i, c in enumerate(ch))
    reperes = "".join(f'<li><span>{i + 1:02d}</span><b>{e(c["titre"])}</b></li>' for i, c in enumerate(ch))
    return f'''<section class="parcours" id="savoir-faire" data-theme="sombre" style="--n:{len(ch)}">
  <div class="parcours-colle">
    <div class="parcours-medias">{medias}</div>
    <div class="parcours-voile"></div>
    <div class="parcours-texte">
      {surtitre("Notre savoir-faire")}
      <h2 class="parcours-titre" data-decoupe>{e(P.get("titre", "Du grain au pain"))}</h2>
      <div class="parcours-chapitres">{chapitres}</div>
    </div>
    <ol class="parcours-reperes" aria-hidden="true">{reperes}</ol>
    <div class="parcours-jauge" aria-hidden="true"><span></span></div>
  </div>
</section>'''


def section_incontournables():
    items = C["incontournables"]
    produits = "".join(
        f'''<li class="produit" data-i="{i}">
        <figure>
          <div class="produit-ombre"></div>
          <img src="assets/img/detoures/{e(p["image"])}.webp" alt="{e(p["nom"])}" loading="lazy" draggable="false">
          <figcaption><strong>{e(p["nom"])}</strong> <span>{e(p["texte"])}</span></figcaption>
        </figure>
      </li>''' for i, p in enumerate(items))
    return f'''<section class="carrousel" id="incontournables" data-theme="clair">
  <div class="carrousel-colle">
    <header class="carrousel-tete conteneur">
      {surtitre("Chaque jour au comptoir")}
      <h2 data-decoupe>Nos incontournables</h2>
    </header>
    <div class="carrousel-geant" aria-hidden="true"><span>{e(items[0]["nom"])}</span></div>
    <div class="carrousel-scene" data-curseur="glisser">
      <div class="carrousel-socle" aria-hidden="true"></div>
      <ul class="carrousel-piste">{produits}</ul>
    </div>
    <div class="carrousel-pied conteneur">
      <div class="carrousel-legende" aria-live="polite">
        <span class="carrousel-num">01 <i>/ {len(items):02d}</i></span>
        <h3>{e(items[0]["nom"])}</h3>
        <p>{e(items[0]["texte"])}</p>
      </div>
      <div class="carrousel-nav">
        <button type="button" class="rond" data-dir="-1" aria-label="Produit précédent" data-aimant>{ICONES["gauche"]}</button>
        <button type="button" class="rond" data-dir="1" aria-label="Produit suivant" data-aimant>{ICONES["fleche"]}</button>
      </div>
    </div>
    <p class="carrousel-note conteneur">Photos de nos produits, prises en boutique.</p>
  </div>
</section>'''


def srcset_buche(photo, defaut=700):
    return (f'src="assets/img/buches/{e(photo)}-{defaut}.webp" '
            f'srcset="assets/img/buches/{e(photo)}-700.webp 700w, assets/img/buches/{e(photo)}-1200.webp 1200w"')


def video_buche(nom, legende, classe="v-boucle"):
    """Vidéo filmée en vitrine : chargée et lancée seulement quand elle est à l'écran (commande.js)."""
    base = f"assets/video/buches/{e(nom)}"
    return (f'<video class="{classe}" muted loop playsinline preload="none" poster="assets/img/buches/vitrine-{e(nom)}.webp" '
            f'width="720" height="900" data-video aria-label="{e(legende)}">'
            f'<source data-src="{base}.mp4" type="video/mp4"><source data-src="{base}.webm" type="video/webm"></video>')


def carte_buche(b, gamme, i):
    tag = f'<span class="buche-tag">{e(b["tag"])}</span>' if b.get("tag") else ""
    if b.get("video"):
        legende = "Bûche " + b["nom"] + " filmée dans notre vitrine"
        media = (f'<div class="buche-photo buche-film">{video_buche(b["video"], legende)}'
                 f'<span class="buche-filmee"><i></i>Filmée en vitrine</span>{tag}</div>')
    else:
        tailles = ' sizes="(min-width: 1000px) 30vw, (min-width: 700px) 46vw, 92vw"'
        media = (f'<div class="buche-photo"><img {srcset_buche(b["photo"])}{tailles} alt="Bûche {e(b["nom"])} : {e(b["saveur"])} '
                 f'(visuel 3D d\'illustration)" loading="lazy" width="1200" height="800">{tag}</div>')
    return f'''<article class="buche{" buche-vedette" if b.get("vedette") else ""}" data-incline data-buche="{e(b["id"])}" data-nom="{e(b["nom"])}" data-gamme="{e(gamme)}" style="--i:{i}">
  {media}
  <div class="buche-corps">
    <p class="buche-gamme">{e(gamme)}</p>
    <h4 class="buche-nom">{e(b["nom"])}</h4>
    <p class="buche-saveur">{e(b["saveur"])}</p>
    <p class="buche-compo">{e(b["compo"])}</p>
    <div class="buche-action">
      <button type="button" class="btn btn-or btn-petit buche-ajouter" data-ajouter><span>Ajouter à ma précommande</span></button>
      <div class="qte" hidden>
        <button type="button" class="qte-btn" data-moins aria-label="Retirer une bûche {e(b["nom"])}">&minus;</button>
        <output class="qte-n" aria-live="polite">0</output>
        <button type="button" class="qte-btn" data-plus aria-label="Ajouter une bûche {e(b["nom"])}">+</button>
        <span class="qte-ok">dans ma précommande</span>
      </div>
    </div>
  </div>
</article>'''


ICONES_TEXTURES = {
    "Croustillant": '<path d="M4 18 L10 6 L13 13 L16 8 L20 18 Z"/><path d="M9 18 L11 13"/>',
    "Praliné généreux": '<ellipse cx="12" cy="13.5" rx="6.5" ry="6"/><path d="M12 7.5 C12 5 13.5 3.8 15.5 3.5"/><path d="M7 11 C9 12.5 15 12.5 17 11"/>',
    "Crémeux fondant": '<path d="M12 3.5 C9 8 6.5 11 6.5 14.2 A5.5 5.5 0 0 0 17.5 14.2 C17.5 11 15 8 12 3.5 Z"/>',
    "Mousse aérienne": '<circle cx="8" cy="14" r="3.6"/><circle cx="15" cy="10" r="4.4"/><circle cx="16.5" cy="17.5" r="2.2"/><circle cx="7.5" cy="6.8" r="1.6"/>',
    "Biscuit moelleux": '<rect x="3.5" y="6" width="17" height="4" rx="1.5"/><rect x="3.5" y="12" width="17" height="4" rx="1.5"/><path d="M5 19 H19"/>',
}


TEL_CMD = tel_international(N.get("telephone_commandes")) or TEL
WA_CMD = TEL_CMD if (N.get("whatsapp_commandes") if N.get("telephone_commandes") else B.get("whatsapp")) else None


def panneau_commande():
    creneaux = "".join(f'<option>{e(c)}</option>' for c in N.get("creneaux", []))
    retrait = e(N.get("retrait") or "")
    limite = (f'<p class="pc-limite">Précommandes jusqu\'au <strong>{e(N["date_limite"])}</strong>.</p>'
              if N.get("date_limite") else "")
    if TEL_CMD:
        bouton_wa = (f'<a class="btn btn-wa" href="https://wa.me/{e(WA_CMD.lstrip("+"))}" data-envoi="wa" target="_blank" rel="noopener" data-aimant>'
                     f'{ICONES["wa"]}<span>Envoyer sur WhatsApp</span></a>') if WA_CMD else ""
        envoi = f'''<div class="boutons pc-envoi">
        <a class="btn btn-or" href="sms:{e(TEL_CMD)}" data-envoi="sms" data-aimant>{ICONES["sms"]}<span>Envoyer par SMS</span></a>
        {bouton_wa}
        <a class="btn btn-contour" href="tel:{e(TEL_CMD)}" data-aimant>{ICONES["tel"]}<span>Appeler le {e(N.get("telephone_commandes") or B.get("telephone") or "")}</span></a>
      </div>
      <p class="pc-note">Votre téléphone ouvre un SMS déjà rempli : il ne reste qu'à l'envoyer. Nous vous confirmons la précommande en retour.</p>'''
    else:
        envoi = '''<div class="boutons pc-envoi">
        <button type="button" class="btn btn-or" data-copier><span>Copier ma précommande</span></button>
      </div>
      <p class="pc-note">L'envoi en ligne ouvre très bientôt. En attendant, présentez ce récapitulatif au comptoir : nous notons votre précommande tout de suite.</p>'''
    return f'''<div class="conteneur noel-commande" id="commande">
    <div class="pc-etapes">
      {surtitre("Précommande")}
      <h3>Réservez votre bûche en 3 étapes</h3>
      <ol class="etapes">
        <li><span class="num">1</span>Ajoutez vos bûches avec le bouton «&nbsp;Ajouter&nbsp;».</li>
        <li><span class="num">2</span>Indiquez votre nom et votre créneau de retrait.</li>
        <li><span class="num">3</span>Envoyez la précommande, puis retirez votre bûche en boutique {retrait}.</li>
      </ol>
      <dl class="noel-dates">
        <div><dt>Retrait en boutique</dt><dd>{val(N.get("retrait"))}</dd></div>
        <div><dt>Adresse</dt><dd class="petit">{e(adresse_complete())}</dd></div>
      </dl>
    </div>
    <form class="commande pc" data-commande data-tel="{e(TEL_CMD or "")}" data-wa="{e((WA_CMD or "").lstrip("+"))}" data-retrait="{retrait}" novalidate>
      <h3>Ma précommande</h3>
      <ul class="pc-liste" aria-live="polite"></ul>
      <p class="pc-vide">Aucune bûche pour l'instant : ajoutez-en une avec le bouton «&nbsp;Ajouter à ma précommande&nbsp;».</p>
      <div class="pc-champs">
        <label>Votre nom<input name="nom" autocomplete="name" required placeholder="Prénom et nom"></label>
        <label>Votre téléphone<input name="tel" type="tel" autocomplete="tel" inputmode="tel" placeholder="06 12 34 56 78"></label>
        <label class="pc-large">Retrait {retrait}<select name="creneau">{creneaux}</select></label>
        <label class="pc-large">Un message&nbsp;? <span>(facultatif)</span><textarea name="remarque" rows="2" placeholder="Une inscription, une question…"></textarea></label>
      </div>
      {limite}
      <p class="pc-erreur" role="alert" hidden></p>
      {envoi}
      <details class="pc-apercu"><summary>Voir le message</summary><pre></pre></details>
    </form>
  </div>'''


def section_noel():
    if not N.get("actif"):
        return ""
    S, K = N["signature"], N["classiques"]
    sig = "\n".join(carte_buche(b, "Signature", i) for i, b in enumerate(S["buches"]))
    cla = "\n".join(carte_buche(b, "Classique", i) for i, b in enumerate(K["buches"]))
    textures = "".join(
        f'<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{ICONES_TEXTURES.get(x, "")}</svg>{e(x)}</li>'
        for x in S.get("textures", []))
    vedette = next((b for b in S["buches"] if b.get("vedette")), S["buches"][0])
    F = N.get("film") or {}
    par_id = {b["id"]: b for b in S["buches"]}
    chapitres = json.dumps([{"t": t, "nom": par_id[i]["nom"], "saveur": par_id[i]["saveur"]}
                            for t, i in F.get("chapitres", []) if i in par_id], ensure_ascii=False)
    cible = N.get("retrait_iso") or f"{ANNEE}-12-25T00:00:00"
    return f'''<section id="noel" class="noel" data-theme="sombre">
  <div class="noel-fond" aria-hidden="true">
    <video muted loop playsinline preload="none" poster="assets/video/noel-or.webp"><source src="assets/video/noel-or.mp4" type="video/mp4"></video>
  </div>
  <canvas class="neige" aria-hidden="true"></canvas>
  <div class="conteneur noel-haut">
    <div class="noel-titre-bloc">
      {surtitre("Précommandes ouvertes")}
      <h2 class="noel-titre"><span class="visuellement-cache">{e(N["titre"])}</span>{svg_fichier("assets/logo/ecrit-noel.svg", "ecrit-or ecrit-noel", deco=True)}<span class="noel-chez" aria-hidden="true">nos bûches</span></h2>
      <p class="noel-intro">{e(N["intro"])}</p>
      <p class="noel-ruban"><span>Disponibles le 24 décembre</span><i aria-hidden="true">✦</i><span>Précommandez dès maintenant</span></p>
      <div class="compte" data-cible="{e(cible)}">
        <p class="compte-libelle">Retrait des bûches dans</p>
        <div class="compte-cases">
          <div><span data-u="j">--</span><small>jours</small></div>
          <div><span data-u="h">--</span><small>heures</small></div>
          <div><span data-u="m">--</span><small>min</small></div>
          <div><span data-u="s">--</span><small>s</small></div>
        </div>
      </div>
      <div class="boutons boutons-clairs noel-liens">
        <a class="btn btn-or" href="#buches-signature" data-aimant><span>Bûches Signature</span></a>
        <a class="btn btn-verre" href="#buches-classiques" data-aimant><span>Les Classiques</span></a>
      </div>
    </div>
    <figure class="noel-vedette noel-film" data-chapitres="{e(chapitres)}">
      <div class="film-cadre">{video_buche(F.get("video", "film"), "Nos bûches Signature filmées dans notre vitrine", "v-film")}
        <span class="buche-filmee"><i></i>Filmées dans notre vitrine</span></div>
      <figcaption><span class="film-sur">Collection Signature</span><span class="film-nom" data-film-nom>{e(vedette["nom"])}</span><span class="film-saveur" data-film-saveur>{e(vedette["saveur"])}</span></figcaption>
    </figure>
  </div>

  <div class="conteneur gamme" id="buches-signature">
    <header class="gamme-tete">
      <p class="gamme-sur">Collection Noël {ANNEE}</p>
      <h3 class="gamme-titre">Bûches <span class="script-or">Signature</span></h3>
      <p class="gamme-texte">{e(S["texte"])}</p>
      <ul class="textures">{textures}</ul>
    </header>
    <div class="grille-buches grille-signature">
{sig}
    </div>
  </div>

  <div class="conteneur gamme" id="buches-classiques">
    <header class="gamme-tete">
      <p class="gamme-sur">Nos bûches de Noël</p>
      <h3 class="gamme-titre">Les <span class="script-or">Classiques</span></h3>
      <p class="gamme-texte">{e(K["texte"])}</p>
    </header>
    <div class="grille-buches grille-classiques">
{cla}
    </div>
  </div>

  {panneau_commande()}
  <p class="conteneur noel-mention">{e(N.get("mention_visuels") or "")}</p>
  <a class="pc-flottant" href="#commande" hidden><span>Ma précommande</span><b>0</b></a>
</section>'''


def section_histoire():
    H = C["histoire"]
    paragraphes = "".join(f'<p class="revele">{e(p)}</p>' for p in H["paragraphes"])
    chiffres = []
    for c in H["chiffres"]:
        if "valeur" in c:
            fort = (f'<span class="chiffre" data-compte="{c["valeur"]}" data-suffixe="{e(c.get("suffixe", ""))}">'
                    f'{c["valeur"]}{e(c.get("suffixe", ""))}</span>')
        else:
            fort = f'<span class="chiffre">{e(c["texte"])}</span>'
        chiffres.append(f'<li class="revele">{fort}<span class="chiffre-libelle">{e(c["libelle"])}</span></li>')
    return f'''<section id="histoire" class="maison" data-theme="clair">
  <div class="conteneur maison-in">
    <div class="maison-texte">
      {surtitre("Notre histoire")}
      <h2 data-decoupe>{e(H["titre"])}</h2>
      {paragraphes}
      <blockquote class="citation">
        {svg_fichier("assets/logo/ecrit-citation.svg", "ecrit-encre")}
        <cite>— écrit sur les murs de la boutique</cite>
      </blockquote>
    </div>
    <div class="maison-photos">
      <figure class="maison-photo m1"><div class="masque"><img src="assets/img/photos/boutique-mur-dore-900.webp" alt="Le mur de briques blanches et l'inscription dorée Les Douceurs de Nanterre" loading="lazy" width="900" height="507"></div><figcaption>Le mur doré de la boutique</figcaption></figure>
      <figure class="maison-photo m2"><div class="masque"><img src="assets/img/photos/boutique-comptoir-900.webp" alt="Le grand comptoir vitré de la boutique" loading="lazy" width="900" height="507"></div><figcaption>Le comptoir, à Nanterre</figcaption></figure>
      <div class="maison-tampon" aria-hidden="true">{svg_fichier("assets/logo/monogramme-ldn.svg", deco=True)}</div>
    </div>
  </div>
  <ul class="conteneur chiffres">{"".join(chiffres)}</ul>
</section>'''


def srcset_vitrine(photo):
    """srcset pour les photos d'illustration qui existent en 640 et 1280 px de large."""
    petite = os.path.join(ICI, "assets", "img", f"{photo}-640.webp")
    if not os.path.exists(petite):
        return ""
    return (f' srcset="assets/img/{e(photo)}-640.webp 640w, assets/img/{e(photo)}.webp 1280w"'
            ' sizes="(min-width: 900px) 36vw, 78vw"')


def section_vitrine():
    cartes = "".join(
        f'''<li class="vitrine-carte">
        <div class="vitrine-image"><img src="assets/img/{e(v["photo"])}.webp"{srcset_vitrine(v["photo"])} alt="{e(v["titre"])}" loading="lazy"></div>
        <div class="vitrine-legende"><span class="vitrine-num">{i + 1:02d}</span><h3>{e(v["titre"])}</h3><p>{e(v["texte"])}</p></div>
      </li>'''
        for i, v in enumerate(C["vitrine"])
    )
    return f'''<section id="vitrine" class="vitrine" data-theme="clair">
  <div class="vitrine-colle">
    <div class="conteneur vitrine-tete">
      <div>
        {surtitre("Du fournil au comptoir")}
        <h2 data-decoupe>La vitrine</h2>
      </div>
      <p>Viennoiseries, pâtisseries fines, entremets, brioches et pains : un avant-goût de tout ce qui vous attend.</p>
    </div>
    <div class="vitrine-fenetre" data-curseur="glisser">
      <ul class="vitrine-piste">{cartes}
      </ul>
    </div>
    <p class="vitrine-note conteneur">Photos d'illustration, en attendant nos propres photos.</p>
  </div>
</section>'''


def section_galettes():
    G = C.get("galettes") or {}
    if not G.get("actif"):
        return ""
    date_txt = e(G["date"]) if G.get("date") else todo("date à venir")
    return f'''<section class="galettes" data-theme="clair">
  <div class="conteneur galettes-in">
    <figure class="galettes-photo"><div class="masque"><img src="{e(G["photo"])}" alt="Galettes des rois dorées en vitrine" loading="lazy"></div>
      <svg class="couronne" viewBox="0 0 120 80" aria-hidden="true"><path d="M8 70 L14 22 L38 46 L60 10 L82 46 L106 22 L112 70 Z"/><circle cx="14" cy="18" r="5"/><circle cx="60" cy="6" r="5"/><circle cx="106" cy="18" r="5"/></svg>
    </figure>
    <div class="galettes-texte">
      {surtitre("En janvier")}
      <h2 data-decoupe>{e(G["titre"])}</h2>
      <p class="revele">{e(G["texte"])}</p>
      <p class="galettes-date revele">{date_txt}</p>
    </div>
  </div>
</section>'''


def bandeau():
    noms = ["Croissant", "Fraisier", "Paris-Brest", "Éclair", "Pain aux raisins", "Tartelette",
            "Religieuse", "Baguette", "Galette des rois", "Cookie", "Chausson aux pommes", "Bûche de Noël"]
    contenu = "".join(f'<span>{e(n)}</span><i aria-hidden="true">{ICONES["epi"]}</i>' for n in noms)
    return f'''<div class="bandeau" aria-hidden="true"><div class="bandeau-piste"><div>{contenu}</div><div>{contenu}</div></div></div>'''


def section_avis():
    avis = B.get("lien_avis_google") or B.get("lien_google_maps")
    libelle = "Laisser un avis Google" if B.get("lien_avis_google") else "Nous noter sur Google"
    bouton = (f'<a class="btn btn-or btn-grand" href="{e(avis)}" target="_blank" rel="noopener" data-aimant>{ICONES["etoile"]}<span>{libelle}</span></a>'
              if avis else todo("lien d'avis Google à venir"))
    etoiles = "".join(f'<span style="--i:{i}">{ICONES["etoile"]}</span>' for i in range(5))
    return f'''<section class="avis" id="avis" data-theme="sombre">
  <div class="conteneur avis-in">
    <div class="avis-etoiles" aria-hidden="true">{etoiles}</div>
    <h2 data-decoupe>Vous avez aimé&nbsp;?</h2>
    <p class="revele">Un avis sur Google prend une minute et nous aide énormément à nous faire connaître à Nanterre. Merci&nbsp;!</p>
    <div class="revele">{bouton}</div>
  </div>
</section>'''


def section_infos():
    lignes = "".join(
        f'<tr data-jour="{JOURS.index(h["jours"]) if h["jours"] in JOURS else -1}"><th scope="row">{e(h["jours"])}</th><td>{val(h.get("heures"))}</td></tr>'
        for h in B["horaires"]
    )
    adresse = (e(adresse_complete()) if B.get("adresse")
               else f'{todo("adresse à compléter")}<br>{e(B.get("code_postal") or "")} {e(B.get("ville") or "")}')
    maps = B.get("lien_google_maps")
    bouton_maps = (f'<a class="btn btn-encre" href="{e(maps)}" target="_blank" rel="noopener" data-aimant>{ICONES["pin"]}<span>Itinéraire</span></a>'
                   if maps else todo("lien Google Maps à venir"))
    F = C.get("formules") or {}
    formules = "".join(
        f'<li><div><strong>{e(f["nom"])}</strong><span>{e(f["detail"])}</span></div><span class="prix">{prix(f.get("prix"))}</span></li>'
        for f in F.get("liste", [])
    )
    bloc_formules = (f'''<div class="bloc-info bloc-formules revele">
      <h3>{e(F.get("titre", "Formules"))}</h3>
      <ul class="formules">{formules}</ul>
    </div>''' if formules else "")
    return f'''<section id="infos" class="infos" data-theme="clair">
  <div class="conteneur">
    <header class="infos-tete">
      {surtitre("Venez nous voir")}
      <h2 data-decoupe>Infos pratiques</h2>
      <p class="statut statut-grand" data-statut></p>
    </header>
    <div class="grille-infos">
      <div class="bloc-info bloc-adresse revele">
        <h3>Nous trouver</h3>
        <p class="ligne-info">{ICONES["pin"]}<span>{adresse}</span></p>
        <p class="ligne-info">{ICONES["tel"]}<span>{val(B.get("telephone"), "numéro à venir")}</span></p>
        <div class="boutons">{bouton_maps}<a class="btn btn-contour-encre" href="{e(lien_tel())}" data-aimant>{ICONES["tel"]}<span>Appeler</span></a></div>
        <figure class="infos-photo"><img src="assets/img/photos/boutique-allee-900.webp" alt="L'allée de la boutique, le long du comptoir" loading="lazy" width="900" height="507"></figure>
      </div>
      <div class="bloc-info revele">
        <h3>Horaires</h3>
        <table class="horaires"><tbody>{lignes}</tbody></table>
        <p class="note">Horaires à confirmer auprès de la boutique les jours fériés.</p>
      </div>
      {bloc_formules}
    </div>
  </div>
</section>'''


def pied(page="index"):
    reseaux = "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener">{nom}</a>'
        for nom, u in (("Instagram", B.get("instagram")), ("Facebook", B.get("facebook")), ("TikTok", B.get("tiktok"))) if u
    )
    wa = lien_whatsapp()
    barre_wa = f'<a href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>' if wa else ""
    maps = B.get("lien_google_maps")
    barre_maps = f'<a href="{e(maps)}" target="_blank" rel="noopener">{ICONES["pin"]}<span>Itinéraire</span></a>' if maps else ""
    pref = "" if page == "index" else "index.html"
    # pendant Noël, sans numéro de boutique : la barre mène à la précommande et au numéro des commandes
    barre_noel = ""
    if N.get("actif") and not TEL and TEL_CMD:
        barre_noel = (f'<a href="{pref}#commande">{ICONES["sms"]}<span>Précommander</span></a>\n'
                      f'  <a href="tel:{e(TEL_CMD)}">{ICONES["tel"]}<span>Appeler</span></a>')
    return f'''<footer class="pied" data-theme="sombre">
  <div class="conteneur pied-in">
    <div class="pied-ecrit">{svg_fichier("assets/logo/ecrit-bon-appetit.svg", "ecrit-or")}</div>
    <div class="pied-colonnes">
      <div>
        <p class="pied-titre">{e(B["nom"])}</p>
        <p>{e(B["accroche"])}</p>
      </div>
      <div>
        <p>{e(adresse_complete()) or "Nanterre"}</p>
        <p>{val(B.get("telephone"), "numéro à venir")}</p>
        {f'<p class="pied-reseaux">{reseaux}</p>' if reseaux else ""}
      </div>
      <div>
        <p><a href="{pref}#infos">Horaires</a></p>
        <p><a href="mentions-legales.html">Mentions légales</a></p>
        <p>© {ANNEE} {e(B["nom"])}</p>
      </div>
    </div>
  </div>
  <div class="pied-geant" aria-hidden="true"><span>L</span><span>D</span><span>N</span></div>
</footer>
<svg class="defs-svg" aria-hidden="true" focusable="false"><defs><linearGradient id="degrade-or" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e7c4"/><stop offset=".45" stop-color="#d9b676"/><stop offset=".72" stop-color="#b8925a"/><stop offset="1" stop-color="#f1dcae"/></linearGradient></defs></svg>
<nav class="barre-mobile" aria-label="Contact rapide">
  {barre_noel or f'<a href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>' + chr(10) + f'  <a href="{e(lien_sms())}">{ICONES["sms"]}<span>SMS</span></a>'}
  {barre_wa or barre_maps}
</nav>
<script type="application/json" id="horaires">{horaires_js()}</script>
<script type="module" src="assets/js/main.js?v={V_JS}"></script>
{f'<script src="assets/js/commande.js?v={V_CMD}" defer></script>' if page == "index" and N.get("actif") else ""}
</body>
</html>
'''


def page_accueil():
    titre = f"{B['nom']} – Boulangerie-pâtisserie à Nanterre"
    if N.get("actif"):
        titre += f" | Bûches de Noël {ANNEE}"
    description = (f"{B['nom']} (LDN), boulangerie-pâtisserie à Nanterre depuis plus de 10 ans : pains, viennoiseries, "
                   "pâtisseries fines. Bûches de Noël Signature et Classiques à précommander en ligne, à retirer le 24 décembre.")
    corps = [calques(), entete(), '<main id="contenu">', hero(), section_noel(), section_manifeste(), section_parcours(),
             section_incontournables(), section_histoire(), section_vitrine(), section_galettes(),
             bandeau(), section_avis(), section_infos(), "</main>"]
    return tete(titre, description) + "\n".join(c for c in corps if c) + pied()


def page_mentions():
    M = C["mentions_legales"]
    credits = C.get("credits_medias") or {}
    liste = "".join(f'<li>{e(t)} (Mixkit, vidéo n°{n})</li>' for n, t in credits.get("mixkit", []))
    corps = f'''{entete("legal")}
<main id="contenu" class="legal" data-theme="clair">
  <div class="conteneur texte-legal">
    <h1>Mentions légales</h1>
    <h2>Éditeur du site</h2>
    <p>{val(M.get("raison_sociale"), "raison sociale à compléter")} – {val(M.get("forme_juridique"), "forme juridique à compléter")} au capital de {val(M.get("capital"), "montant à compléter")} €<br>
    {val(adresse_complete() if B.get("adresse") else None, "adresse à compléter")}<br>
    SIREN : {val(M.get("siren"))}{" – " + e(M["rcs"]) if M.get("rcs") else ""}<br>
    Téléphone : {val(B.get("telephone"))}<br>
    E-mail : {val(M.get("email"))}<br>
    Responsable de la publication : {val(M.get("responsable_publication"))}</p>
    <h2>Hébergement</h2>
    <p>GitHub Pages – GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
    <h2>Données personnelles et cookies</h2>
    <p>Ce site ne dépose aucun cookie et ne collecte aucune donnée personnelle. Le formulaire de précommande n'envoie rien par lui-même : il prépare un message que vous envoyez depuis votre téléphone (SMS ou WhatsApp) ou que vous présentez au comptoir. Les informations que vous nous transmettez servent uniquement à préparer votre commande.</p>
    <h2>Photos, vidéos et logo</h2>
    <p>Les photos des produits de la section « Nos incontournables », des éclairs, des galettes et de la boutique ont été prises dans la boutique.
    Les bûches Signature sont présentées par des vidéos tournées dans notre boutique ;
    les bûches classiques, par des visuels 3D d'illustration réalisés d'après nos moules.
    Les autres photos et vidéos sont des illustrations libres de droit (licence gratuite Mixkit) :</p>
    <ul>{liste}</ul>
    <p>Polices de caractères Fraunces, Inter et Great Vibes sous licence SIL Open Font License. Animations : GSAP (licence gratuite GreenSock), Lenis et Three.js (licence MIT).</p>
  </div>
</main>'''
    return tete(f"Mentions légales – {B['nom']}", f"Mentions légales du site de {B['nom']}, boulangerie à Nanterre.", "legal") + corps + pied("legal")


def page_404():
    corps = f'''{entete("legal")}
<main id="contenu" class="legal introuvable" data-theme="clair">
  <div class="conteneur texte-legal">
    <p class="surtitre"><span class="surtitre-trait"></span>Erreur 404</p>
    <h1>Cette page s'est envolée…</h1>
    <p>Comme le dernier croissant du matin, la page que vous cherchez n'est plus là.</p>
    <p><a class="btn btn-encre" href="index.html"><span>Retour à l'accueil</span></a></p>
  </div>
</main>'''
    return tete(f"Page introuvable – {B['nom']}", f"Page introuvable sur le site de {B['nom']}.", "404") + corps + pied("legal")


def fichiers_annexes():
    """robots.txt, sitemap.xml et CNAME (nom de domaine pour GitHub Pages)."""
    fichiers = {}
    robots = "User-agent: *\nAllow: /\n"
    if URL_SITE:
        robots += f"\nSitemap: {URL_SITE}sitemap.xml\n"
        jour = date.today().isoformat()
        urls = "".join(f"  <url><loc>{URL_SITE}{chemin}</loc><lastmod>{jour}</lastmod></url>\n" for chemin in PAGES.values())
        fichiers["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                                   '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    fichiers["robots.txt"] = robots
    fichiers[".nojekyll"] = ""  # GitHub Pages sert les fichiers tels quels, sans passer par Jekyll
    cname = os.path.join(ICI, "CNAME")
    if DOMAINE:
        fichiers["CNAME"] = DOMAINE + "\n"
    elif os.path.exists(cname):
        os.remove(cname)
    return fichiers


def main():
    pages = {"index.html": page_accueil(), "mentions-legales.html": page_mentions(), "404.html": page_404()}
    pages.update(fichiers_annexes())
    for nom, contenu in pages.items():
        with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
    restants = page_accueil().count('class="todo"')
    print(f"Site généré : {', '.join(pages)} ({restants} éléments encore à compléter sur l'accueil)")


if __name__ == "__main__":
    main()
