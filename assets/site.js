/* Les Douceurs de Nanterre – animations (sans bibliothèque, sans cookie) */
(function () {
  "use strict";
  var calme = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var grandEcran = window.matchMedia("(min-width: 901px)");
  var raf = window.requestAnimationFrame.bind(window);
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };

  /* Horaires : on met en avant le jour actuel */
  var jour = (new Date().getDay() + 6) % 7;
  document.querySelectorAll('.horaires tr[data-jour="' + jour + '"]').forEach(function (tr) { tr.classList.add("aujourdhui"); });

  /* Compteurs */
  function compter(el) {
    var cible = parseInt(el.getAttribute("data-compte"), 10) || 0;
    var suffixe = el.getAttribute("data-suffixe") || "";
    if (calme) { el.textContent = cible + suffixe; return; }
    var debut = null, duree = 1600;
    function pas(t) {
      if (!debut) debut = t;
      var k = clamp((t - debut) / duree, 0, 1);
      k = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(cible * k) + suffixe;
      if (k < 1) raf(pas);
    }
    raf(pas);
  }

  /* Apparitions au défilement */
  var aObserver = document.querySelectorAll("[data-revele], .ecriture:not(.hero .ecriture)");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add("vu");
        en.target.querySelectorAll("[data-compte]").forEach(compter);
        io.unobserve(en.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    aObserver.forEach(function (el) { io.observe(el); });
  } else {
    aObserver.forEach(function (el) { el.classList.add("vu"); });
  }

  var entete = document.querySelector(".entete");
  var hero = document.querySelector(".hero");
  var flottants = Array.prototype.slice.call(document.querySelectorAll(".flottant"));
  var banniere = document.querySelector(".histoire-banniere img");
  var stage = document.querySelector("[data-boite]");
  var noel = stage ? stage.closest("section") : null;
  var vitrine = document.querySelector("[data-horizontal]");
  var piste = vitrine ? vitrine.querySelector(".vitrine-piste") : null;

  /* Haut de page : les douceurs suivent la souris */
  var souris = { x: 0, y: 0 };
  if (!calme && hero) {
    hero.addEventListener("pointermove", function (ev) {
      var r = hero.getBoundingClientRect();
      souris.x = (ev.clientX - r.left) / r.width - 0.5;
      souris.y = (ev.clientY - r.top) / r.height - 0.5;
      planifier();
    });
    hero.addEventListener("pointerleave", function () { souris.x = souris.y = 0; planifier(); });
  }

  /* Bandeau : accélère et change de sens selon le défilement */
  var bandeauAnim = null;
  var piste2 = document.querySelector(".bandeau-piste");
  if (piste2 && piste2.animate && !calme) {
    bandeauAnim = piste2.animate([{ transform: "translateX(0)" }, { transform: "translateX(-50%)" }], { duration: 42000, iterations: Infinity });
  }
  var vitesse = 1, dernierY = window.scrollY;

  /* Vitrine horizontale (grand écran) */
  var distanceVitrine = 0;
  function preparerVitrine() {
    if (!vitrine || !piste) return;
    var actif = grandEcran.matches && !calme;
    vitrine.classList.toggle("horizontal-actif", actif);
    if (!actif) { vitrine.style.height = ""; piste.style.setProperty("--x", "0px"); distanceVitrine = 0; return; }
    distanceVitrine = Math.max(0, piste.scrollWidth - window.innerWidth);
    vitrine.style.height = (window.innerHeight + distanceVitrine) + "px";
  }

  var attente = false;
  function planifier() { if (!attente) { attente = true; raf(maj); } }

  function maj() {
    attente = false;
    var y = window.scrollY, vh = window.innerHeight;
    if (entete) entete.classList.toggle("defile", y > 8);

    // Haut de page
    if (!calme && hero && y < vh * 1.2) {
      flottants.forEach(function (f) {
        var p = parseFloat(f.getAttribute("data-profondeur")) || 0.5;
        var tx = souris.x * 40 * p, ty = souris.y * 40 * p - y * 0.12 * p;
        f.style.transform = "translate3d(" + tx.toFixed(1) + "px," + ty.toFixed(1) + "px,0)";
      });
    }

    // Bandeau
    if (bandeauAnim) {
      var dy = y - dernierY;
      var cible = clamp(1 + Math.abs(dy) * 0.25, 1, 6) * (dy < 0 ? -1 : 1);
      vitesse += (cible - vitesse) * 0.2;
      bandeauAnim.playbackRate = vitesse;
      if (Math.abs(vitesse - (vitesse < 0 ? -1 : 1)) > 0.02) planifier();
    }
    dernierY = y;

    // Boîte de Noël
    if (stage && noel && !calme) {
      var r = noel.getBoundingClientRect();
      var mobile = !grandEcran.matches;
      var p = clamp((vh * (mobile ? 0.6 : 0.35) - r.top) / (vh * (mobile ? 0.55 : 0.8)), 0, 1);
      stage.style.setProperty("--p", p.toFixed(3));
    }

    // Bannière de l'histoire
    if (banniere && !calme) {
      var rb = banniere.parentElement.getBoundingClientRect();
      if (rb.bottom > 0 && rb.top < vh) {
        var k = (rb.top + rb.height / 2 - vh / 2) / vh;
        banniere.style.transform = "translate3d(0," + (k * -60).toFixed(1) + "px,0) scale(1.15)";
      }
    }

    // Vitrine horizontale
    if (distanceVitrine > 0) {
      var rv = vitrine.getBoundingClientRect();
      var prog = clamp(-rv.top / distanceVitrine, 0, 1);
      piste.style.setProperty("--x", (-prog * distanceVitrine).toFixed(1) + "px");
    }
  }

  window.addEventListener("scroll", planifier, { passive: true });
  window.addEventListener("resize", function () { preparerVitrine(); planifier(); });
  window.addEventListener("load", function () { preparerVitrine(); planifier(); });
  if (grandEcran.addEventListener) grandEcran.addEventListener("change", function () { preparerVitrine(); planifier(); });
  preparerVitrine();
  maj();

  /* Douceurs : légère inclinaison 3D au survol */
  if (!calme && window.matchMedia("(hover: hover)").matches) {
    document.querySelectorAll(".douceur-plat").forEach(function (plat) {
      plat.addEventListener("pointermove", function (ev) {
        var r = plat.getBoundingClientRect();
        var x = (ev.clientX - r.left) / r.width - 0.5, yy = (ev.clientY - r.top) / r.height - 0.5;
        plat.style.setProperty("--ry", (x * 18).toFixed(1) + "deg");
        plat.style.setProperty("--rx", (-yy * 18).toFixed(1) + "deg");
      });
      plat.addEventListener("pointerleave", function () {
        plat.style.setProperty("--ry", "0deg");
        plat.style.setProperty("--rx", "0deg");
      });
    });
  }

  /* Paillettes dorées sur la section Noël */
  var toile = document.querySelector(".paillettes");
  if (toile && noel && !calme && toile.getContext) {
    var ctx = toile.getContext("2d"), points = [], visible = false, dpr = Math.min(window.devicePixelRatio || 1, 2);
    function dimensionner() {
      toile.width = toile.offsetWidth * dpr; toile.height = toile.offsetHeight * dpr;
      var n = Math.round(clamp(toile.offsetWidth / 18, 30, 90));
      points = [];
      for (var i = 0; i < n; i++) {
        points.push({ x: Math.random() * toile.width, y: Math.random() * toile.height, r: (Math.random() * 1.8 + 0.6) * dpr,
          v: (Math.random() * 0.35 + 0.15) * dpr, o: Math.random() * Math.PI * 2, a: Math.random() * 0.5 + 0.3 });
      }
    }
    function dessiner() {
      if (!visible) return;
      ctx.clearRect(0, 0, toile.width, toile.height);
      for (var i = 0; i < points.length; i++) {
        var pt = points[i];
        pt.y += pt.v; pt.o += 0.012; pt.x += Math.sin(pt.o) * 0.3 * dpr;
        if (pt.y > toile.height + 10) { pt.y = -10; pt.x = Math.random() * toile.width; }
        ctx.globalAlpha = pt.a * (0.6 + 0.4 * Math.sin(pt.o * 2));
        ctx.fillStyle = "#e3c992";
        ctx.beginPath(); ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2); ctx.fill();
      }
      raf(dessiner);
    }
    dimensionner();
    window.addEventListener("resize", dimensionner);
    new IntersectionObserver(function (en) {
      var etait = visible; visible = en[0].isIntersecting;
      if (visible && !etait) raf(dessiner);
    }).observe(noel);
  }
})();
