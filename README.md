# site-boulangerie

Site vitrine de la boulangerie (Nanterre) : bûches de Noël à commander, produits, infos pratiques.

- **Contenu** : tout le texte (nom, téléphone, horaires, bûches, prix…) est dans `contenu.json`.
  Une valeur `null` apparaît « à compléter » sur le site.
- **Générer le site** : `python3 build.py` (Python 3, aucune dépendance) → `index.html` et `mentions-legales.html`.
- **Mise en ligne** : GitHub Pages, branche `main`, dossier racine. Le dépôt doit être public.
- **Images** : `assets/img/` (produits en WebP 400 px). Polices Fraunces et Inter hébergées dans `assets/fonts/` (licence OFL), aucun appel à Google Fonts.
- **Vie privée** : aucun cookie, aucun traceur ; les commandes passent par téléphone, SMS ou WhatsApp.
