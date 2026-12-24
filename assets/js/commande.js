/* Précommande des bûches de Noël : choix des bûches, quantités, créneau, puis message prêt à envoyer
   (SMS, WhatsApp) ou à présenter au comptoir. Rien n'est envoyé ni enregistré par le site lui-même. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var form = document.querySelector("[data-commande]");
  if (!form) return;
  doc.classList.add("ldn-cmd");

  var cartes = Array.prototype.slice.call(document.querySelectorAll(".buche[data-buche]"));
  var liste = form.querySelector(".pc-liste");
  var vide = form.querySelector(".pc-vide");
  var erreur = form.querySelector(".pc-erreur");
  var apercu = form.querySelector(".pc-apercu pre");
  var flottant = document.querySelector(".pc-flottant");
  var tel = form.dataset.tel || "";
  var wa = form.dataset.wa || "";
  var retrait = form.dataset.retrait || "";
  var panier = {}; // id -> quantité
  var infos = {};  // id -> { nom, gamme }

  cartes.forEach(function (c) {
    infos[c.dataset.buche] = { nom: c.dataset.nom, gamme: c.dataset.gamme };
    c.querySelector("[data-ajouter]").addEventListener("click", function () { changer(c.dataset.buche, 1); });
    c.querySelector("[data-plus]").addEventListener("click", function () { changer(c.dataset.buche, 1); });
    c.querySelector("[data-moins]").addEventListener("click", function () { changer(c.dataset.buche, -1); });
  });

  function changer(id, delta) {
    var n = Math.max(0, Math.min(20, (panier[id] || 0) + delta));
    if (n) panier[id] = n; else delete panier[id];
    afficher();
  }

  function total() {
    return Object.keys(panier).reduce(function (s, id) { return s + panier[id]; }, 0);
  }

  function valeur(nom) {
    var el = form.elements[nom];
    return el ? el.value.trim() : "";
  }

  function message() {
    var lignes = ["Bonjour, je souhaite précommander mes bûches de Noël :"];
    cartes.forEach(function (c) {
      var id = c.dataset.buche;
      if (panier[id]) lignes.push("• " + panier[id] + " × " + infos[id].nom + " (" + infos[id].gamme + ")");
    });
    lignes.push("Retrait " + retrait + " : " + valeur("creneau"));
    lignes.push("Nom : " + (valeur("nom") || "…"));
    if (valeur("tel")) lignes.push("Téléphone : " + valeur("tel"));
    if (valeur("remarque")) lignes.push("Message : " + valeur("remarque"));
    lignes.push("Merci !");
    return lignes.join("\n");
  }

  function afficher() {
    // cartes
    cartes.forEach(function (c) {
      var n = panier[c.dataset.buche] || 0;
      c.classList.toggle("choisie", n > 0);
      c.querySelector("[data-ajouter]").hidden = n > 0;
      c.querySelector(".qte").hidden = n === 0;
      c.querySelector(".qte-n").textContent = n;
    });
    // récapitulatif
    liste.innerHTML = "";
    cartes.forEach(function (c) {
      var id = c.dataset.buche, n = panier[id];
      if (!n) return;
      var li = document.createElement("li");
      li.innerHTML = '<span class="pc-nom"></span><span class="pc-gamme"></span>' +
        '<span class="pc-qte"><button type="button" class="qte-btn" aria-label="Retirer une bûche">&minus;</button>' +
        '<b></b><button type="button" class="qte-btn" aria-label="Ajouter une bûche">+</button></span>';
      li.querySelector(".pc-nom").textContent = infos[id].nom;
      li.querySelector(".pc-gamme").textContent = infos[id].gamme;
      li.querySelector("b").textContent = n;
      var b = li.querySelectorAll("button");
      b[0].addEventListener("click", function () { changer(id, -1); });
      b[1].addEventListener("click", function () { changer(id, 1); });
      liste.appendChild(li);
    });
    var t = total();
    vide.hidden = t > 0;
    if (flottant) {
      flottant.querySelector("b").textContent = t;
      flottant.classList.toggle("visible", t > 0 && !formVisible);
      flottant.hidden = t === 0;
    }
    if (t > 0 && erreur.dataset.cause === "vide") cacherErreur();
    majLiens();
  }

  function majLiens() {
    var m = message();
    if (apercu) apercu.textContent = m;
    form.querySelectorAll("[data-envoi]").forEach(function (a) {
      if (a.dataset.envoi === "sms" && tel) a.href = "sms:" + tel + "?&body=" + encodeURIComponent(m);
      if (a.dataset.envoi === "wa" && wa) a.href = "https://wa.me/" + wa + "?text=" + encodeURIComponent(m);
    });
  }

  function montrerErreur(texte, cause, champ) {
    erreur.textContent = texte;
    erreur.dataset.cause = cause;
    erreur.hidden = false;
    if (champ) champ.focus();
    else document.getElementById("buches-signature").scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function cacherErreur() { erreur.hidden = true; erreur.dataset.cause = ""; }

  function valide() {
    if (!total()) { montrerErreur("Ajoutez au moins une bûche à votre précommande.", "vide"); return false; }
    if (!valeur("nom")) { montrerErreur("Indiquez votre nom pour que nous puissions préparer votre précommande.", "nom", form.elements.nom); return false; }
    cacherErreur();
    return true;
  }

  form.addEventListener("input", function () { majLiens(); if (erreur.dataset.cause === "nom" && valeur("nom")) cacherErreur(); });
  form.addEventListener("change", majLiens);
  form.addEventListener("submit", function (ev) { ev.preventDefault(); });
  form.querySelectorAll("[data-envoi]").forEach(function (a) {
    a.addEventListener("click", function (ev) { majLiens(); if (!valide()) ev.preventDefault(); });
  });

  var copier = form.querySelector("[data-copier]");
  if (copier) {
    copier.addEventListener("click", function () {
      if (!valide()) return;
      var m = message(), lib = copier.querySelector("span");
      var fini = function () {
        lib.textContent = "Précommande copiée ✓";
        form.querySelector(".pc-apercu").open = true;
        setTimeout(function () { lib.textContent = "Copier ma précommande"; }, 2600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(m).then(fini, fini);
      else fini();
    });
  }

  // bouton flottant : visible tant que le formulaire n'est pas à l'écran
  var formVisible = false;
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (e) {
      formVisible = e[0].isIntersecting;
      if (flottant) flottant.classList.toggle("visible", total() > 0 && !formVisible);
    }, { threshold: 0.15 }).observe(form);

    // apparition des cartes
    var io = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("vu"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    cartes.forEach(function (c) { io.observe(c); });
  } else {
    cartes.forEach(function (c) { c.classList.add("vu"); });
  }

  afficher();
})();

/* Vidéos des bûches filmées en vitrine : chargées et lancées seulement à l'écran,
   mises en pause hors écran. Rien n'est lancé si l'utilisateur limite les animations
   ou les données (l'affiche reste visible). */
(function () {
  var videos = [].slice.call(document.querySelectorAll("video[data-video]"));
  if (!videos.length) return;
  var reduit = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var eco = navigator.connection && navigator.connection.saveData;
  if (reduit || eco || !("IntersectionObserver" in window)) return;

  function charger(v) {
    if (v.dataset.charge) return;
    v.dataset.charge = "1";
    [].forEach.call(v.querySelectorAll("source[data-src]"), function (s) { s.src = s.dataset.src; });
    v.muted = true;
    v.load();
  }
  function lire(v) {
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  }
  videos.forEach(function (v) {
    v.addEventListener("playing", function () { v.parentNode.classList.add("en-lecture"); });
  });
  var io = new IntersectionObserver(function (entrees) {
    entrees.forEach(function (en) {
      var v = en.target;
      if (en.isIntersecting) { charger(v); lire(v); }
      else if (!v.paused) v.pause();
    });
  }, { rootMargin: "120px 0px", threshold: 0.15 });
  videos.forEach(function (v) { io.observe(v); });

  // Film d'ouverture : le nom sous la vidéo suit la bûche à l'écran
  var fig = document.querySelector("[data-chapitres]");
  if (!fig) return;
  var film = fig.querySelector("video"), nom = fig.querySelector("[data-film-nom]"), sav = fig.querySelector("[data-film-saveur]");
  var chap = [];
  try { chap = JSON.parse(fig.getAttribute("data-chapitres")); } catch (err) { return; }
  var actuel = -1;
  film.addEventListener("timeupdate", function () {
    var t = film.currentTime, i = 0;
    for (var k = 0; k < chap.length; k++) if (t >= chap[k].t) i = k;
    if (i === actuel) return;
    var c = chap[i], premier = actuel === -1;
    actuel = i;
    if (premier) return;
    fig.classList.add("change");
    setTimeout(function () {
      nom.textContent = c.nom; sav.textContent = c.saveur;
      fig.classList.remove("change");
    }, 280);
  });
})();
