# Les Douceurs de Nanterre — site vitrine (LDN)

Site vitrine de la boulangerie-pâtisserie **Les Douceurs de Nanterre** : histoire de la maison,
bûches et gâteaux de Noël à commander, produits phares, vitrine, infos pratiques.

## Modifier le contenu

Tout le texte (nom, téléphone, horaires, bûches, prix, histoire…) est dans `contenu.json`.
Une valeur `null` s'affiche « à compléter » sur le site. Après modification :

```bash
python3 build.py
```

Python 3 seul suffit (aucune dépendance). Le script régénère `index.html` et `mentions-legales.html`.

- Noël : passer `noel.actif` à `false` après les fêtes retire la section et le bandeau du haut.
- Galettes : `galettes.actif` affiche ou masque l'encart des galettes des rois.
- Commandes : les boutons SMS, WhatsApp et Appeler utilisent `boulangerie.telephone`
  et `boulangerie.whatsapp`, avec un message prérempli (gâteau, nombre de parts, jour de retrait).

## Mise en ligne

GitHub Pages, branche `main`, dossier racine (`/`). Le dépôt doit être public.
Adresse : https://zidislimane2-tech.github.io/site-boulangerie/
(à changer dans `boulangerie.url_site` si un nom de domaine est ajouté).

## Organisation

| Emplacement | Contenu |
| --- | --- |
| `assets/style.css` | Mise en page, couleurs (lait, encre, or, bordeaux), animations |
| `assets/site.js` | Animations au défilement : boîte à gâteau 3D, parallaxe, compteurs, vitrine horizontale, paillettes |
| `assets/logo/` | Logo LDN utilisé sur le site (SVG) |
| `assets/img/photos/` | Photos de la boutique et des produits (WebP, 2 tailles) |
| `assets/img/detoures/` | Produits détourés sur fond transparent (WebP) |
| `assets/fonts/` | Fraunces, Inter, Great Vibes (licence OFL), hébergées avec le site |
| `assets/partage.jpg` | Image d'aperçu quand le lien est partagé (WhatsApp, Facebook…), 1200 × 630 |
| `kit-logo/` | Logos à télécharger : SVG (impression, enseigne) et PNG (Instagram, Google, favicon) |

## Principes

- Aucun cookie, aucun traceur, aucun appel à un service externe.
- Les animations s'arrêtent si l'appareil demande à « réduire les animations ».
- Photos prises dans la boutique ; logo créé pour la boulangerie.
