"""Construit le site (index.html, mentions-legales.html) à partir de contenu.json.

Usage : python3 build.py
Aucune dépendance : Python 3 suffit. Les fichiers générés sont publiés tels quels par GitHub Pages.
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
URL_SITE = (B.get("url_site") or "").rstrip("/") + "/" if B.get("url_site") else ""
ANNEE = date.today().year
VERSION = str(int(os.path.getmtime(os.path.join(ICI, "assets", "style.css")))) if os.path.exists(
    os.path.join(ICI, "assets", "style.css")) else "1"


# ---------- petits outils ----------

def e(s):
    """Échappe le texte et ajoute les espaces insécables de la typographie française."""
    t = html.escape(str(s), quote=True)
    for avant, apres in (("« ", "«&nbsp;"), (" »", "&nbsp;»"), (" :", "&nbsp;:"), (" !", "&nbsp;!"), (" ?", "&nbsp;?"), (" ;", "&nbsp;;")):
        t = t.replace(avant, apres)
    return t


def todo(texte="à compléter"):
    return f'<span class="todo">{e(texte)}</span>'


def val(v, texte="à compléter"):
    return e(v) if v not in (None, "") else todo(texte)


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


JOURS_SCHEMA = {"Lundi": "Mo", "Mardi": "Tu", "Mercredi": "We", "Jeudi": "Th",
                "Vendredi": "Fr", "Samedi": "Sa", "Dimanche": "Su"}


def horaires_schema():
    """« 6h30 – 20h30 » → « Tu 06:30-20:30 » pour Google ; « Fermé » est ignoré."""
    sortie = []
    for h in B["horaires"]:
        creneaux = re.findall(r"(\d{1,2})h(\d{2})?\s*[–-]\s*(\d{1,2})h(\d{2})?", h.get("heures") or "")
        jour = JOURS_SCHEMA.get(h["jours"])
        for a, b, c, d in creneaux if jour else []:
            sortie.append(f"{jour} {int(a):02d}:{b or '00'}-{int(c):02d}:{d or '00'}")
    return sortie


def adresse_complete():
    morceaux = [B.get("adresse"), f"{B.get('code_postal') or ''} {B.get('ville') or ''}".strip()]
    return ", ".join(m for m in morceaux if m)


ICONES = {
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',
    "sms": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H8l-4 4V6a2 2 0 0 1 2-2zm3 6v2h2v-2zm4 0v2h2v-2zm4 0v2h2v-2z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7a11.3 11.3 0 0 1-4.4-3.9 5 5 0 0 1-1-2.7 2.9 2.9 0 0 1 .9-2.2.9.9 0 0 1 .7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6a8 8 0 0 0 1.5 1.8 7.2 7.2 0 0 0 2.1 1.3c.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3a2.3 2.3 0 0 1-.2 1z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
    "etoile": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.2 6.6.7-5 4.6 1.4 6.6L12 17.3l-5.9 3.3 1.4-6.6-5-4.6 6.6-.7z"/></svg>',
    "horloge": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 10.4 3.5 2.1-.8 1.3L11 13V6h2z"/></svg>',
    "fleche": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 5l7 7-7 7-1.4-1.4 4.6-4.6H4v-2h12.2l-4.6-4.6z"/></svg>',
}

ETOILE = '<i class="etoile" aria-hidden="true"></i>'


def message_commande(nom):
    return (f"Bonjour, je souhaite commander : {nom}.\n"
            "Nombre de parts : \nJour de retrait : \nNom : ")


def boutons_contact(message="", classe=""):
    wa = lien_whatsapp(message)
    html_wa = (f'<a class="btn btn-wa" href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>'
               if wa else "")
    return f'''<div class="boutons {classe}">
  <a class="btn btn-bordeaux" href="{e(lien_sms(message))}">{ICONES["sms"]}<span>Commander par SMS</span></a>
  {html_wa}
  <a class="btn btn-contour" href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>
</div>'''


# ---------- morceaux de page ----------

def tete(titre, description, page="index"):
    ld = {
        "@context": "https://schema.org",
        "@type": "Bakery",
        "name": B["nom"],
        "alternateName": B.get("nom_court"),
        "description": B.get("presentation"),
        "slogan": B.get("accroche"),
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
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#fbf8f3">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/fraunces-latin-full-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/great-vibes-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css?v={VERSION}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{URL_SITE}assets/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:locale" content="fr_FR">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script>document.documentElement.classList.add("js")</script>
</head>
<body class="page-{page}">
<a class="evitement" href="#contenu">Aller au contenu</a>
'''


def entete():
    annonce = ""
    if N.get("actif"):
        limite = f" avant le {e(N['date_limite'])}" if N.get("date_limite") else ""
        annonce = (f'<div class="annonce"><a href="index.html#noel">{ETOILE}<span>Bûches de Noël : '
                   f'commandez{limite}</span><span class="annonce-fleche">{ICONES["fleche"]}</span></a></div>')
    return f'''{annonce}
<header class="entete">
  <div class="conteneur entete-in">
    <a class="marque" href="index.html" aria-label="{e(B["nom"])}, accueil">
      <img src="assets/logo/monogramme-ldn.svg" alt="" width="48" height="48">
      <span class="marque-texte"><span class="marque-nom">{e(B["nom"])}</span><span class="marque-sous">Boulangerie · Pâtisserie</span></span>
    </a>
    <nav class="menu" aria-label="Menu principal">
      {'<a href="index.html#noel">Noël</a>' if N.get("actif") else ""}
      <a href="index.html#histoire">Notre histoire</a>
      <a href="index.html#incontournables">Nos douceurs</a>
      <a href="index.html#vitrine">La vitrine</a>
      <a href="index.html#infos">Infos</a>
    </nav>
    <a class="btn btn-bordeaux btn-petit" href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>
  </div>
</header>'''


def hero():
    flottants = [
        ("croissant", "f1", 0.9), ("fraisier", "f2", 0.6), ("pain-aux-raisins", "f3", 1.1),
        ("religieuse-cafe", "f4", 0.5), ("tartelette-fraise", "f5", 0.75),
    ]
    imgs = "\n      ".join(
        f'<div class="flottant {c}" data-profondeur="{p}"><img src="assets/img/detoures/{n}.webp" alt="" width="380" height="380"></div>'
        for n, c, p in flottants
    )
    cta = ('<a class="btn btn-bordeaux btn-grand" href="#noel">Commander ma bûche</a>' if N.get("actif")
           else '<a class="btn btn-bordeaux btn-grand" href="#incontournables">Nos douceurs</a>')
    return f'''<section class="hero" id="accueil">
  <div class="briques" aria-hidden="true"></div>
  <div class="conteneur hero-in">
    <div class="hero-texte">
      <p class="script ecriture">Les Douceurs de Nanterre…</p>
      <h1 class="hero-titre"><span class="ligne"><span>Du bon grain</span></span> <span class="ligne"><span>au bon pain.</span></span></h1>
      <p class="hero-intro apparait" style="--d:.9s">{e(B["presentation"])}</p>
      <div class="boutons apparait" style="--d:1.05s">
        {cta}
        <a class="btn btn-contour btn-grand" href="#histoire">Notre histoire</a>
      </div>
    </div>
    <div class="hero-scene" aria-hidden="true">
      <div class="plat"></div>
      <img class="anneau" src="assets/logo/anneau.svg" alt="" width="600" height="600">
      <img class="centre" src="assets/logo/centre.svg" alt="" width="600" height="600">
      {imgs}
    </div>
  </div>
  <a class="defiler" href="#{'noel' if N.get('actif') else 'histoire'}"><span>Défiler</span></a>
</section>'''


def bandeau():
    noms = ["Croissant", "Fraisier", "Paris-Brest", "Éclair pistache", "Pain aux raisins", "Tartelette fraise",
            "Religieuse café", "Baguette", "Galette des rois", "Cookie", "Chausson aux pommes", "Bûche de Noël"]
    contenu = "".join(f"<span>{e(n)}</span>{ETOILE}" for n in noms)
    return f'''<div class="bandeau" aria-hidden="true"><div class="bandeau-piste"><div>{contenu}</div><div>{contenu}</div></div></div>'''


def carte_gateau(g):
    tailles = "".join(
        f'<li><span>{t["parts"]} parts</span><span class="prix">{prix(t.get("prix"))}</span></li>'
        for t in g.get("tailles", [])
    )
    photo = (f'<img src="{e(g["photo"])}" alt="{e(g["nom"])}" loading="lazy" width="760" height="630">'
             if g.get("photo") else '<span class="photo-a-venir">Photo à venir</span>')
    message = message_commande(g["nom"])
    wa = lien_whatsapp(message)
    bouton_wa = (f'<a class="btn btn-wa btn-petit" href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>'
                 if wa else "")
    return f'''<article class="gateau" data-revele>
  <div class="gateau-photo">{photo}</div>
  <div class="gateau-corps">
    <h3>{e(g["nom"])}</h3>
    <p>{val(g.get("description"), "description à venir")}</p>
    <ul class="tailles">{tailles}</ul>
    <div class="boutons">
      <a class="btn btn-or btn-petit" href="{e(lien_sms(message))}">{ICONES["sms"]}<span>Commander</span></a>
      {bouton_wa}
    </div>
  </div>
</article>'''


def section_noel():
    if not N.get("actif"):
        return ""
    cartes = "\n".join(carte_gateau(g) for g in N["gateaux"])
    acompte = f'<div><dt>Acompte</dt><dd>{e(N["acompte"])}</dd></div>' if N.get("acompte") else ""
    numero = e(B["telephone"]) if B.get("telephone") else todo("numéro à venir")
    gateau_boite = N["gateaux"][0].get("photo") or ""
    return f'''<section id="noel" class="noel">
  <canvas class="paillettes" aria-hidden="true"></canvas>
  <div class="conteneur noel-in">
    <div class="noel-scene" aria-hidden="true">
      <div class="boite-stage" data-boite>
        <div class="boite-sol"></div>
        <div class="boite">
          <div class="face fond"></div>
          <div class="face arriere"></div>
          <div class="face gauche"></div>
          <div class="face droite"></div>
          <div class="face avant"><span class="boite-script">Les Douceurs de Nanterre</span></div>
          <div class="couvercle">
            <div class="couvercle-dessus"><img src="assets/logo/monogramme-ldn.svg" alt="" width="90" height="90"></div>
            <div class="couvercle-dessous"></div>
          </div>
        </div>
        <img class="boite-gateau" src="{e(gateau_boite)}" alt="" width="760" height="630">
      </div>
    </div>
    <div class="noel-texte">
      <p class="script" data-revele>Joyeuses fêtes</p>
      <h2 data-revele>{e(N["titre"])}</h2>
      <p class="noel-intro" data-revele>{e(N["intro"])}</p>
      <dl class="noel-dates" data-revele>
        <div><dt>Commandez avant le</dt><dd>{val(N.get("date_limite"))}</dd></div>
        <div><dt>Retrait en boutique</dt><dd>{val(N.get("retrait"))}</dd></div>
        {acompte}
      </dl>
      <div class="gateaux">
{cartes}
      </div>
      <div class="commande" data-revele>
        <h3>Comment commander ?</h3>
        <ol class="etapes">
          <li><span class="num">1</span>Choisissez votre gâteau et le nombre de parts.</li>
          <li><span class="num">2</span>Envoyez-nous un SMS{", un WhatsApp" if WHATSAPP else ""} ou appelez le <strong>{numero}</strong>.</li>
          <li><span class="num">3</span>Venez le chercher en boutique le jour choisi.</li>
        </ol>
        {boutons_contact("Bonjour, je souhaite commander pour Noël : ", "boutons-clairs")}
      </div>
    </div>
  </div>
</section>'''


def section_histoire():
    H = C["histoire"]
    paragraphes = "".join(f"<p data-revele>{e(p)}</p>" for p in H["paragraphes"])
    chiffres = "".join(
        f'<li data-revele><span class="chiffre" data-compte="{c["valeur"]}" data-suffixe="{e(c.get("suffixe", ""))}">'
        f'{c["valeur"]}{e(c.get("suffixe", ""))}</span><span class="chiffre-libelle">{e(c["libelle"])}</span></li>'
        for c in H["chiffres"]
    )
    return f'''<section id="histoire" class="histoire">
  <div class="histoire-banniere">
    <picture>
      <source media="(max-width: 700px)" srcset="assets/img/photos/boutique-pains-900.webp">
      <img class="parallaxe" src="assets/img/photos/boutique-pains.webp" alt="L'intérieur de la boutique Les Douceurs de Nanterre : comptoir, pains et inscription « Du bon grain au bon pain »" loading="lazy" width="1800" height="1013">
    </picture>
    <div class="histoire-banniere-texte conteneur">
      <p class="script" data-revele>Notre histoire</p>
      <h2 data-revele>{e(H["titre"])}</h2>
    </div>
  </div>
  <div class="conteneur histoire-in">
    <div class="histoire-texte">
      {paragraphes}
      <blockquote class="citation" data-revele><p class="script ecriture">« Du bon grain au bon pain »</p><cite>— écrit sur les murs de la boutique</cite></blockquote>
    </div>
    <div class="histoire-photos">
      <figure class="cadre cadre-1" data-revele><img src="assets/img/photos/boutique-mur-dore-900.webp" alt="Le mur de briques blanches et l'inscription dorée Les Douceurs de Nanterre" loading="lazy" width="900" height="507"></figure>
      <figure class="cadre cadre-2" data-revele><img src="assets/img/photos/boutique-comptoir-900.webp" alt="Le grand comptoir vitré de la boutique" loading="lazy" width="900" height="507"></figure>
    </div>
  </div>
  <ul class="conteneur chiffres">{chiffres}</ul>
</section>'''


def section_incontournables():
    cartes = "".join(
        f'''<li class="douceur" data-revele style="--i:{i % 5}">
      <div class="douceur-plat"><img src="assets/img/detoures/{e(p["image"])}.webp" alt="{e(p["nom"])}" loading="lazy" width="600" height="600"></div>
      <h3>{e(p["nom"])}</h3><p>{e(p["texte"])}</p>
    </li>'''
        for i, p in enumerate(C["incontournables"])
    )
    return f'''<section id="incontournables" class="section incontournables">
  <div class="briques briques-legeres" aria-hidden="true"></div>
  <div class="conteneur">
    <header class="section-tete">
      <p class="script" data-revele>Chaque jour en vitrine</p>
      <h2 data-revele>Nos incontournables</h2>
      <p data-revele>Photographiés dans notre boutique, tels que vous les trouverez au comptoir.</p>
    </header>
    <ul class="grille-douceurs">{cartes}</ul>
  </div>
</section>'''


def section_vitrine():
    cartes = "".join(
        f'''<li class="vitrine-carte">
        <img src="assets/img/photos/{e(v["photo"])}.webp" srcset="assets/img/photos/{e(v["photo"])}-480.webp 480w, assets/img/photos/{e(v["photo"])}.webp 900w" sizes="(max-width: 700px) 78vw, 380px" alt="{e(v["titre"])}" loading="lazy" width="900" height="1125">
        <div class="vitrine-legende"><span class="vitrine-num">{i + 1:02d}</span><h3>{e(v["titre"])}</h3><p>{e(v["texte"])}</p></div>
      </li>'''
        for i, v in enumerate(C["vitrine"])
    )
    return f'''<section id="vitrine" class="vitrine" data-horizontal>
  <div class="vitrine-colle">
    <div class="conteneur vitrine-tete">
      <div>
        <p class="script">Du fournil au comptoir</p>
        <h2>La vitrine</h2>
      </div>
      <p>Viennoiseries, pâtisseries fines, gâteaux entiers, brioches et gourmandises : un aperçu de tout ce qui vous attend.</p>
    </div>
    <div class="vitrine-fenetre">
      <ul class="vitrine-piste">{cartes}
      </ul>
    </div>
  </div>
</section>'''


def section_galettes():
    G = C.get("galettes") or {}
    if not G.get("actif"):
        return ""
    date_txt = f'<p class="galettes-date">{e(G["date"])}</p>' if G.get("date") else f'<p class="galettes-date">{todo("date à venir")}</p>'
    return f'''<section class="galettes">
  <div class="conteneur galettes-in">
    <figure class="galettes-photo" data-revele><img src="{e(G["photo"])}" alt="Galettes des rois dorées en vitrine" loading="lazy" width="900" height="1125"></figure>
    <div class="galettes-texte">
      <p class="script" data-revele>Bientôt</p>
      <h2 data-revele>{e(G["titre"])}</h2>
      <p data-revele>{e(G["texte"])}</p>
      <div data-revele>{date_txt}</div>
    </div>
  </div>
</section>'''


def section_avis():
    avis = B.get("lien_avis_google") or B.get("lien_google_maps")
    libelle = "Laisser un avis Google" if B.get("lien_avis_google") else "Nous noter sur Google"
    bouton = (f'<a class="btn btn-bordeaux btn-grand" href="{e(avis)}" target="_blank" rel="noopener">{ICONES["etoile"]}<span>{libelle}</span></a>'
              if avis else todo("lien d'avis Google à venir"))
    etoiles = "".join(f'<span style="--i:{i}">{ICONES["etoile"]}</span>' for i in range(5))
    return f'''<section class="avis" id="avis">
  <div class="conteneur avis-in" data-revele>
    <div class="avis-etoiles" aria-hidden="true">{etoiles}</div>
    <h2>Vous avez aimé ?</h2>
    <p>Un avis sur Google prend une minute et nous aide énormément à nous faire connaître à Nanterre. Merci&nbsp;!</p>
    {bouton}
  </div>
</section>'''


def section_infos():
    jours_fr = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    lignes = "".join(
        f'<tr data-jour="{jours_fr.index(h["jours"]) if h["jours"] in jours_fr else -1}"><th scope="row">{e(h["jours"])}</th><td>{val(h.get("heures"))}</td></tr>'
        for h in B["horaires"]
    )
    adresse = (e(adresse_complete()) if B.get("adresse")
               else f'{todo("adresse à compléter")}<br>{e(B.get("code_postal") or "")} {e(B.get("ville") or "")}')
    maps = B.get("lien_google_maps")
    bouton_maps = (f'<a class="btn btn-contour" href="{e(maps)}" target="_blank" rel="noopener">{ICONES["pin"]}<span>Itinéraire</span></a>'
                   if maps else todo("lien Google Maps à venir"))
    F = C.get("formules") or {}
    formules = "".join(
        f'<li><div><strong>{e(f["nom"])}</strong><span>{e(f["detail"])}</span></div><span class="prix">{prix(f.get("prix"))}</span></li>'
        for f in F.get("liste", [])
    )
    bloc_formules = (f'''<div class="bloc-info bloc-formules" data-revele>
      <h3>{e(F.get("titre", "Formules"))}</h3>
      <ul class="formules">{formules}</ul>
    </div>''' if formules else "")
    return f'''<section id="infos" class="section infos">
  <div class="conteneur">
    <header class="section-tete">
      <p class="script" data-revele>Venez nous voir</p>
      <h2 data-revele>Infos pratiques</h2>
    </header>
    <div class="grille-infos">
      <div class="bloc-info" data-revele>
        <h3>Nous trouver</h3>
        <p class="ligne-info">{ICONES["pin"]}<span>{adresse}</span></p>
        <p class="ligne-info">{ICONES["tel"]}<span>{val(B.get("telephone"), "numéro à venir")}</span></p>
        <div class="boutons">{bouton_maps}<a class="btn btn-bordeaux" href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a></div>
      </div>
      <div class="bloc-info" data-revele>
        <h3>Horaires</h3>
        <table class="horaires"><tbody>{lignes}</tbody></table>
      </div>
      {bloc_formules}
    </div>
    <figure class="infos-photo" data-revele><img src="assets/img/photos/boutique-allee-900.webp" srcset="assets/img/photos/boutique-allee-900.webp 900w, assets/img/photos/boutique-allee.webp 1800w" sizes="(max-width: 900px) 100vw, 1100px" alt="L'allée de la boutique, le long du comptoir" loading="lazy" width="1800" height="1013"></figure>
  </div>
</section>'''


def pied():
    reseaux = "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener">{nom}</a>'
        for nom, u in (("Instagram", B.get("instagram")), ("Facebook", B.get("facebook")), ("TikTok", B.get("tiktok"))) if u
    )
    wa = lien_whatsapp()
    barre_wa = f'<a href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>' if wa else ""
    return f'''<footer class="pied">
  <div class="conteneur pied-in">
    <p class="pied-script script">Bon appétit&nbsp;!</p>
    <img class="pied-logo" src="assets/logo/logo-ldn-blanc.svg" alt="Logo Les Douceurs de Nanterre" width="200" height="200" loading="lazy">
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
        <p><a href="mentions-legales.html">Mentions légales</a></p>
        <p>© {ANNEE} {e(B["nom"])}</p>
      </div>
    </div>
  </div>
</footer>
<nav class="barre-mobile" aria-label="Contact rapide">
  <a href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>
  <a href="{e(lien_sms())}">{ICONES["sms"]}<span>SMS</span></a>
  {barre_wa}
</nav>
<script src="assets/site.js?v={VERSION}" defer></script>
</body>
</html>
'''


def page_accueil():
    titre = f"{B['nom']} – Boulangerie-pâtisserie à Nanterre"
    if N.get("actif"):
        titre += f" | Bûches de Noël {ANNEE}"
    description = (f"{B['nom']} (LDN), boulangerie-pâtisserie à Nanterre depuis plus de 10 ans : pains, viennoiseries, "
                   "pâtisseries fines. Commandez votre bûche de Noël par téléphone, SMS ou WhatsApp.")
    corps = [entete(), '<main id="contenu">', hero(), bandeau(), section_noel(), section_histoire(),
             section_incontournables(), section_vitrine(), section_galettes(), section_avis(), section_infos(), "</main>"]
    return tete(titre, description) + "\n".join(c for c in corps if c) + pied()


def page_mentions():
    M = C["mentions_legales"]
    corps = f'''{entete()}
<main id="contenu" class="section">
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
    <p>Ce site ne dépose aucun cookie et ne collecte aucune donnée personnelle. Les commandes passent directement par téléphone, SMS ou WhatsApp ; les informations que vous nous transmettez servent uniquement à préparer votre commande.</p>
    <h2>Photos et logo</h2>
    <p>Les photos ont été prises dans la boutique. Les présentations peuvent varier selon les jours et les saisons.
    Polices de caractères Fraunces, Inter et Great Vibes sous licence SIL Open Font License.</p>
  </div>
</main>'''
    return tete(f"Mentions légales – {B['nom']}", f"Mentions légales du site de {B['nom']}, boulangerie à Nanterre.", "legal") + corps + pied()


def main():
    for nom, contenu in (("index.html", page_accueil()), ("mentions-legales.html", page_mentions())):
        with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
            f.write(contenu)
    restants = page_accueil().count('class="todo"')
    print(f"Site généré : index.html, mentions-legales.html ({restants} éléments encore à compléter sur l'accueil)")


if __name__ == "__main__":
    main()
