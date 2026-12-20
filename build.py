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
ANNEE = date.today().year


# ---------- petits outils ----------

def e(s):
    return html.escape(str(s), quote=True)


def todo(texte="à compléter"):
    return f'<span class="todo">{e(texte)}</span>'


def val(v, texte="à compléter"):
    return e(v) if v not in (None, "") else todo(texte)


def tel_international(numero):
    """06 12 34 56 78 -> +33612345678"""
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
    return f"tel:{TEL}" if TEL else "#commander"


def lien_sms(message=""):
    if not TEL:
        return "#commander"
    return f"sms:{TEL}?&body={quote(message)}" if message else f"sms:{TEL}"


def lien_whatsapp(message=""):
    if not WHATSAPP:
        return None
    return f"https://wa.me/{WHATSAPP.lstrip('+')}" + (f"?text={quote(message)}" if message else "")


def prix(p):
    if p is None:
        return todo("prix à venir")
    return f"{p:.2f}".replace(".", ",") + " €"


def adresse_complete():
    morceaux = [B.get("adresse"), f"{B.get('code_postal') or ''} {B.get('ville') or ''}".strip()]
    return ", ".join(m for m in morceaux if m)


ICONES = {
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',
    "sms": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H8l-4 4V6a2 2 0 0 1 2-2zm3 6v2h2v-2zm4 0v2h2v-2zm4 0v2h2v-2z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7a11.3 11.3 0 0 1-4.4-3.9 5 5 0 0 1-1-2.7 2.9 2.9 0 0 1 .9-2.2.9.9 0 0 1 .7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.3.5-.4.4c-.1.1-.3.3-.1.6a8 8 0 0 0 1.5 1.8 7.2 7.2 0 0 0 2.1 1.3c.3.1.4.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3a2.3 2.3 0 0 1-.2 1z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
    "etoile": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.2 6.6.7-5 4.6 1.4 6.6L12 17.3l-5.9 3.3 1.4-6.6-5-4.6 6.6-.7z"/></svg>',
}

BUCHE_SVG = '''<svg class="buche-dessin" viewBox="0 0 160 90" aria-hidden="true">
  <path d="M22 34c0-8 6-14 14-14h86c8 0 14 6 14 14v24c0 8-6 14-14 14H36c-8 0-14-6-14-14z" fill="none" stroke="currentColor" stroke-width="3"/>
  <path d="M40 30c10 6 22 6 32 0s22-6 32 0 18 5 24 2M38 46c12 5 24 5 36 0s24-5 36 0 16 4 22 1M40 60c10 4 22 4 32 0s22-4 32 0 16 3 22 1" fill="none" stroke="currentColor" stroke-width="1.6" opacity=".55"/>
  <circle cx="136" cy="46" r="17" fill="none" stroke="currentColor" stroke-width="3"/>
  <path d="M136 46m-10 0a10 10 0 1 0 10-10a6 6 0 1 0 6 6a3 3 0 1 0-3 3" fill="none" stroke="currentColor" stroke-width="1.6"/>
  <path d="M62 20c-4-9 4-14 10-10-2-7 7-10 10-4 3-6 12-3 10 4 6-4 14 1 10 10" fill="none" stroke="currentColor" stroke-width="2"/>
  <circle cx="74" cy="12" r="2.6" fill="currentColor"/><circle cx="80" cy="9" r="2.6" fill="currentColor"/><circle cx="86" cy="12" r="2.6" fill="currentColor"/>
</svg>'''


# ---------- morceaux de page ----------

def tete(titre, description, page="index"):
    ld = {
        "@context": "https://schema.org",
        "@type": "Bakery",
        "name": B["nom"],
        "description": B.get("presentation"),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": B.get("adresse"),
            "postalCode": B.get("code_postal"),
            "addressLocality": B.get("ville"),
            "addressCountry": "FR",
        },
        "telephone": TEL,
        "openingHours": [f"{h['jours'][:2]} {h['heures']}" for h in B["horaires"] if h.get("heures")] or None,
        "sameAs": [u for u in (B.get("instagram"), B.get("facebook")) if u] or None,
        "hasMap": B.get("lien_google_maps"),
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
<meta name="theme-color" content="#1f3d2f">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/fraunces-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:locale" content="fr_FR">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="page-{page}">
<a class="evitement" href="#contenu">Aller au contenu</a>
'''


def entete():
    annonce = ""
    if N.get("actif"):
        limite = f" jusqu'au {e(N['date_limite'])}" if N.get("date_limite") else ""
        annonce = f'<div class="annonce"><a href="index.html#buches">Commandes de bûches de Noël ouvertes{limite} →</a></div>'
    return f'''{annonce}
<header class="entete">
  <div class="conteneur entete-in">
    <a class="logo" href="index.html">
      <span class="logo-nom">{e(B["nom"])}</span>
      <span class="logo-sous">Boulangerie · Pâtisserie</span>
    </a>
    <nav class="menu" aria-label="Menu principal">
      <a href="index.html#buches">Bûches de Noël</a>
      <a href="index.html#commander">Commander</a>
      <a href="index.html#produits">Nos produits</a>
      <a href="index.html#infos">Infos pratiques</a>
    </nav>
    <a class="btn btn-clair btn-petit" href="{lien_tel()}">{ICONES["tel"]}<span>Appeler</span></a>
  </div>
</header>'''


def boutons_contact(message="", grand=False):
    taille = " btn-grand" if grand else ""
    wa = lien_whatsapp(message)
    html_wa = f'<a class="btn btn-wa{taille}" href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>' if wa else ""
    return f'''<div class="boutons">
  <a class="btn btn-principal{taille}" href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>
  <a class="btn btn-secondaire{taille}" href="{e(lien_sms(message))}">{ICONES["sms"]}<span>Envoyer un SMS</span></a>
  {html_wa}
</div>'''


def hero():
    limite = val(N.get("date_limite"))
    retrait = val(N.get("retrait"))
    return f'''<section class="hero">
  <div class="conteneur hero-in">
    <div class="hero-texte">
      <p class="surtitre">Noël {ANNEE}</p>
      <h1>Les bûches de Noël<br><em>de {e(B["nom"])}</em></h1>
      <p class="hero-intro">{e(N["intro"])}</p>
      <div class="boutons">
        <a class="btn btn-or btn-grand" href="#buches">Voir les bûches</a>
        <a class="btn btn-contour btn-grand" href="{e(lien_tel())}">{ICONES["tel"]}<span>Commander par téléphone</span></a>
      </div>
    </div>
    <aside class="hero-carte" aria-label="Dates de commande">
      {BUCHE_SVG}
      <dl>
        <div><dt>Commandez avant le</dt><dd>{limite}</dd></div>
        <div><dt>Retrait en boutique</dt><dd>{retrait}</dd></div>
      </dl>
    </aside>
  </div>
</section>'''


def carte_buche(b):
    if b.get("photo"):
        photo = f'<img src="{e(b["photo"])}" alt="{e(b["nom"])}" loading="lazy" width="600" height="450">'
    else:
        photo = f'{BUCHE_SVG}<span class="photo-a-venir">Photo à venir</span>'
    tailles = "".join(
        f'<li><span>{t["parts"]} parts</span><span class="prix">{prix(t.get("prix"))}</span></li>'
        for t in b.get("tailles", [])
    )
    message = (f"Bonjour, je souhaite commander la bûche « {b['nom']} ».\n"
               "Nombre de parts : \nJour de retrait : \nNom : ")
    wa = lien_whatsapp(message)
    bouton_wa = f'<a class="btn btn-wa" href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>' if wa else ""
    return f'''<article class="buche">
  <div class="buche-photo">{photo}</div>
  <div class="buche-corps">
    <h3>{e(b["nom"])}</h3>
    <p>{val(b.get("description"), "description à venir")}</p>
    <ul class="tailles">{tailles}</ul>
    <div class="boutons">
      <a class="btn btn-principal" href="{e(lien_sms(message))}">{ICONES["sms"]}<span>Commander par SMS</span></a>
      {bouton_wa}
    </div>
  </div>
</article>'''


def section_buches():
    cartes = "\n".join(carte_buche(b) for b in N["buches"])
    return f'''<section id="buches" class="section section-buches">
  <div class="conteneur">
    <header class="section-tete">
      <p class="surtitre">Fait maison</p>
      <h2>{e(N["titre"])}</h2>
      <p>Choisissez votre bûche et sa taille, puis envoyez-nous un message : on vous confirme la commande.</p>
    </header>
    <div class="grille-buches">
{cartes}
    </div>
  </div>
</section>'''


def section_commander():
    acompte = f'<li><strong>Acompte :</strong> {e(N["acompte"])}</li>' if N.get("acompte") else ""
    numero = e(B["telephone"]) if B.get("telephone") else todo("numéro à venir")
    return f'''<section id="commander" class="section section-commander">
  <div class="conteneur">
    <header class="section-tete">
      <p class="surtitre">Simple et rapide</p>
      <h2>Comment commander ?</h2>
    </header>
    <ol class="etapes">
      <li><span class="etape-num">1</span><h3>Choisissez</h3><p>Le parfum et le nombre de parts de votre bûche.</p></li>
      <li><span class="etape-num">2</span><h3>Contactez-nous</h3><p>Par téléphone, SMS{" ou WhatsApp" if WHATSAPP else ""} au <strong>{numero}</strong>.</p></li>
      <li><span class="etape-num">3</span><h3>Venez la chercher</h3><p>En boutique, le jour choisi, au moment du retrait.</p></li>
    </ol>
    <div class="encadre">
      <ul class="infos-commande">
        <li><strong>Date limite de commande :</strong> {val(N.get("date_limite"))}</li>
        <li><strong>Retrait :</strong> {val(N.get("retrait"))}</li>
        {acompte}
      </ul>
      {boutons_contact("Bonjour, je souhaite commander une bûche de Noël.", grand=True)}
    </div>
  </div>
</section>'''


def section_produits():
    blocs = []
    for cat in C["produits"]:
        articles = "".join(
            f'<li><img src="assets/img/produits/{e(a["image"])}.webp" alt="{e(a["nom"])}" loading="lazy" width="400" height="400"><span>{e(a["nom"])}</span></li>'
            for a in cat["articles"]
        )
        blocs.append(f'''<div class="categorie">
      <div class="categorie-tete"><h3>{e(cat["categorie"])}</h3><p>{e(cat["texte"])}</p></div>
      <ul class="grille-produits">{articles}</ul>
    </div>''')
    return f'''<section id="produits" class="section section-produits">
  <div class="conteneur">
    <header class="section-tete">
      <p class="surtitre">Toute l'année</p>
      <h2>Nos produits</h2>
      <p>Un aperçu de ce que vous trouverez chaque jour en boutique.</p>
    </header>
    {"".join(blocs)}
    <p class="note">Visuels d'illustration, non contractuels.</p>
  </div>
</section>'''


def section_infos():
    lignes = "".join(
        f'<tr><th scope="row">{e(h["jours"])}</th><td>{val(h.get("heures"))}</td></tr>' for h in B["horaires"]
    )
    adresse = e(adresse_complete()) if B.get("adresse") else f'{todo("adresse à compléter")}<br>{e(B.get("code_postal") or "")} {e(B.get("ville") or "")}'
    maps = B.get("lien_google_maps")
    bouton_maps = f'<a class="btn btn-secondaire" href="{e(maps)}" target="_blank" rel="noopener">{ICONES["pin"]}<span>Itinéraire</span></a>' if maps else todo("lien Google Maps à venir")
    avis = B.get("lien_avis_google")
    bouton_avis = f'<a class="btn btn-or" href="{e(avis)}" target="_blank" rel="noopener">{ICONES["etoile"]}<span>Laisser un avis Google</span></a>' if avis else todo("lien d'avis à venir")
    return f'''<section id="infos" class="section section-infos">
  <div class="conteneur grille-infos">
    <div class="bloc-info">
      <h2>Nous trouver</h2>
      <p class="adresse">{ICONES["pin"]}<span>{adresse}</span></p>
      <p class="adresse">{ICONES["tel"]}<span>{val(B.get("telephone"), "numéro à venir")}</span></p>
      {bouton_maps}
    </div>
    <div class="bloc-info">
      <h2>Horaires</h2>
      <table class="horaires"><tbody>{lignes}</tbody></table>
    </div>
    <div class="bloc-info bloc-avis">
      <h2>Votre avis compte</h2>
      <p>Vous avez aimé nos produits ? Un avis sur Google nous aide énormément à nous faire connaître à Nanterre.</p>
      {bouton_avis}
    </div>
  </div>
</section>'''


def pied():
    reseaux = " · ".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener">{nom}</a>'
        for nom, u in (("Instagram", B.get("instagram")), ("Facebook", B.get("facebook"))) if u
    )
    wa = lien_whatsapp()
    barre_wa = f'<a href="{e(wa)}" target="_blank" rel="noopener">{ICONES["wa"]}<span>WhatsApp</span></a>' if wa else ""
    return f'''<footer class="pied">
  <div class="conteneur pied-in">
    <div>
      <p class="logo-nom">{e(B["nom"])}</p>
      <p>{e(B["accroche"])}</p>
    </div>
    <div>
      <p>{e(adresse_complete()) or "Nanterre"}</p>
      <p>{val(B.get("telephone"), "numéro à venir")}</p>
      {f"<p>{reseaux}</p>" if reseaux else ""}
    </div>
    <div>
      <p><a href="mentions-legales.html">Mentions légales</a></p>
      <p>© {ANNEE} {e(B["nom"])}</p>
    </div>
  </div>
</footer>
<nav class="barre-mobile" aria-label="Contact rapide">
  <a href="{e(lien_tel())}">{ICONES["tel"]}<span>Appeler</span></a>
  <a href="{e(lien_sms())}">{ICONES["sms"]}<span>SMS</span></a>
  {barre_wa}
</nav>
</body>
</html>
'''


def page_accueil():
    titre = f"{B['nom']} – Boulangerie à Nanterre | Bûches de Noël {ANNEE}"
    description = f"{B['nom']}, boulangerie-pâtisserie artisanale à Nanterre. Commandez votre bûche de Noël par téléphone, SMS ou WhatsApp."
    corps = [entete(), '<main id="contenu">']
    if N.get("actif"):
        corps += [hero(), section_buches(), section_commander()]
    corps += [section_produits(), section_infos(), "</main>"]
    return tete(titre, description) + "\n".join(corps) + pied()


def page_mentions():
    M = C["mentions_legales"]
    corps = f'''{entete()}
<main id="contenu" class="section">
  <div class="conteneur texte-legal">
    <h1>Mentions légales</h1>
    <h2>Éditeur du site</h2>
    <p>{val(M.get("raison_sociale"), "raison sociale à compléter")} – {val(M.get("forme_juridique"), "forme juridique à compléter")}<br>
    {val(adresse_complete() if B.get("adresse") else None, "adresse à compléter")}<br>
    SIRET : {val(M.get("siret"))}<br>
    Téléphone : {val(B.get("telephone"))}<br>
    E-mail : {val(M.get("email"))}<br>
    Responsable de la publication : {val(M.get("responsable_publication"))}</p>
    <h2>Hébergement</h2>
    <p>GitHub Pages – GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
    <h2>Données personnelles et cookies</h2>
    <p>Ce site ne dépose aucun cookie et ne collecte aucune donnée personnelle. Les commandes passent directement par téléphone, SMS ou WhatsApp ; les informations que vous nous transmettez servent uniquement à préparer votre commande.</p>
    <h2>Visuels</h2>
    <p>Les visuels de produits sont des illustrations non contractuelles.</p>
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
