# Les Douceurs de Nanterre — site vitrine (LDN)

Site vitrine de la boulangerie-pâtisserie **Les Douceurs de Nanterre** : histoire de la maison,
bûches de Noël à précommander en ligne, produits phares, vitrine, infos pratiques.

## Modifier le contenu

Tout le texte (nom, téléphone, horaires, bûches, prix, histoire…) est dans `contenu.json`.
Une valeur `null` s'affiche « à compléter » sur le site. Après modification :

```bash
python3 build.py
```

Python 3 seul suffit (aucune dépendance). Le script régénère `index.html` et `mentions-legales.html`.
Les animations déjà compilées sont dans `assets/js/` : inutile de les recompiler pour changer un texte.

- Noël : passer `noel.actif` à `false` après les fêtes retire la section et le bandeau du haut.
- Galettes : `galettes.actif` affiche ou masque l'encart des galettes des rois.
- Bûches de Noël : `noel.signature` et `noel.classiques` (nom, saveur, composition, photo dans `assets/img/buches/`).
  Les bûches Signature sont montrées en vidéo (filmées en vitrine) : `assets/video/buches/<id>.mp4` et `.webm`,
  affiche `assets/img/buches/vitrine-<id>.webp`. Le film d'ouverture (`noel.film`) enchaîne les cinq ;
  ses `chapitres` indiquent à quelle seconde changer le nom affiché dessous. Les vidéos ne se chargent
  qu'une fois à l'écran (`assets/js/commande.js`).
  La section est placée juste après l'accueil.
- Précommande : le client ajoute ses bûches, indique son nom et son créneau de retrait (`noel.creneaux`),
  puis le site prépare un SMS (ou un WhatsApp si `noel.whatsapp_commandes` vaut `true`) vers
  `noel.telephone_commandes`. Rien n'est envoyé ni enregistré par le site lui-même.
  Script : `assets/js/commande.js` (JavaScript simple, sans compilation).

## Mise en ligne

Dépôt public `zidislimane2-tech/zidislimane2-tech.github.io` : GitHub Pages publie automatiquement
la branche `main` (dossier racine).
Adresse : https://zidislimane2-tech.github.io/

### Nom de domaine

1. Acheter le domaine (ex. `lesdouceursdenanterre.fr`) chez un bureau d'enregistrement.
2. Le renseigner dans `contenu.json` (`boulangerie.domaine`), puis `python3 build.py` :
   le fichier `CNAME`, les adresses officielles des pages, `sitemap.xml` et `robots.txt` sont mis à jour.
3. Chez le bureau d'enregistrement, zone DNS du domaine :
   - 4 enregistrements `A` pour le domaine nu : `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` ;
   - 1 enregistrement `CNAME` pour `www` : `zidislimane2-tech.github.io.`
4. GitHub, Settings → Pages : saisir le domaine dans *Custom domain*, puis cocher *Enforce HTTPS*
   quand GitHub le propose.

### Google

- `boulangerie.lien_avis_google` : lien court « Demander des avis » de la fiche Google, utilisé par le bouton « Nous noter sur Google ».
- `boulangerie.google_verification` : code de vérification Google Search Console (balise HTML).
- Plan du site à déclarer dans Search Console : `sitemap.xml`.

## Animations (JavaScript)

Les sources lisibles sont dans `js/` :

- `js/main.js` : intro, défilement fluide, titres qui apparaissent, vidéo d'accueil qui devient une carte,
  chapitres « Du grain au pain », manège des incontournables, neige, cartes inclinables,
  vitrine horizontale, bandeau, curseur, statut ouvert/fermé, compte à rebours de Noël ;
- `js/buche3d.js` : la bûche de Noël en 3D, entièrement dessinée en code, chargée seulement à l'approche
  de la section Noël.

Après une modification de ces fichiers (Node.js nécessaire) :

```bash
npm install
npm run build
python3 build.py
```

Bibliothèques : GSAP (licence gratuite « Standard » de GSAP), Lenis (MIT), three.js (MIT).
Sans JavaScript, ou si l'appareil demande à réduire les animations, le site reste complet, en version fixe.

## Organisation

| Emplacement | Contenu |
| --- | --- |
| `assets/style.css` | Mise en page, couleurs (lait, encre, or, bordeaux), états des animations |
| `assets/js/` | Animations compilées (ne pas modifier à la main : voir `js/`) |
| `assets/video/` | Vidéos d'ambiance (accueil, cinq chapitres, Noël) et leur image d'attente |
| `assets/logo/` | Logo LDN et textes manuscrits animés (SVG) |
| `assets/img/photos/` | Photos de la boutique et des produits (WebP, 2 tailles) |
| `assets/img/detoures/` | Produits détourés sur fond transparent (WebP) |
| `assets/img/stock/` | Photos d'illustration provisoires de la vitrine (WebP, 640 et 1280 px) |
| `assets/fonts/` | Fraunces, Inter, Great Vibes (licence OFL), hébergées avec le site |
| `assets/partage.jpg` | Image d'aperçu quand le lien est partagé (WhatsApp, Facebook…), 1200 × 630 |
| `kit-logo/` | Logos à télécharger : SVG (impression, enseigne) et PNG (Instagram, Google, favicon) |

## Vidéos et photos d'illustration

Les vidéos et les photos de `assets/img/stock/` viennent de Mixkit (licence gratuite, usage commercial
autorisé). Elles sont listées dans `contenu.json` (`credits_medias`) et créditées dans les mentions légales.
Elles sont provisoires : pour les remplacer par vos propres photos, déposez un fichier WebP dans
`assets/img/photos/` et changez le chemin `photo` de la catégorie dans `contenu.json` (`vitrine`).

## Principes

- Aucun cookie, aucun traceur, aucun appel à un service externe.
- Les animations s'arrêtent si l'appareil demande à « réduire les animations ».
- Produits, gâteaux de Noël et boutique : photos prises dans la boutique ; logo créé pour la boulangerie.
- Les photos d'illustration sont signalées comme telles sur le site.
