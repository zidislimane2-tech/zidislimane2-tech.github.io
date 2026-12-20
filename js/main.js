/* Les Douceurs de Nanterre : animations du site.
   Source lisible ; la version compilée est dans assets/js/ (voir README : npm run build). */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import Lenis from "lenis";

gsap.registerPlugin(ScrollTrigger, SplitText, DrawSVGPlugin);
window.LDN_OK = true;

const html = document.documentElement;
const ANIME = html.classList.contains("anime");
const $ = (s, c = document) => c.querySelector(s);
const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
const ordi = matchMedia("(min-width: 900px)");
const sourisFine = matchMedia("(hover: hover) and (pointer: fine)");
const pad = (n) => String(n).padStart(2, "0");
const borne = (v, a, b) => Math.min(b, Math.max(a, v));

let lenis = null;

/* ------------------------------------------------------------------ */
/* Toujours actif, même sans animation                                 */
/* ------------------------------------------------------------------ */

/* Ouvert / fermé, à l'heure de Paris */
function statut() {
  const source = $("#horaires");
  if (!source) return;
  let H;
  try { H = JSON.parse(source.textContent); } catch { return; }
  const noms = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"];
  const heure = (m) => `${Math.floor(m / 60)}h${m % 60 ? pad(m % 60) : ""}`;
  let fmt = null;
  try {
    fmt = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Paris", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
  } catch { /* navigateur ancien : heure locale */ }
  const maintenant = () => {
    const d = new Date();
    if (!fmt) return { j: (d.getDay() + 6) % 7, m: d.getHours() * 60 + d.getMinutes() };
    const p = Object.fromEntries(fmt.formatToParts(d).map((x) => [x.type, x.value]));
    return { j: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(p.weekday), m: (Number(p.hour) % 24) * 60 + Number(p.minute) };
  };
  const maj = () => {
    const { j, m } = maintenant();
    let ouvert = false, fin = 0, texte = "Fermé";
    for (const [a, b] of H[j] || []) if (m >= a && m < b) { ouvert = true; fin = b; }
    if (ouvert) texte = `Ouvert · jusqu'à ${heure(fin)}`;
    else {
      for (let k = 0; k < 8; k++) {
        const jj = (j + k) % 7;
        const c = (H[jj] || []).find(([a]) => k > 0 || a > m);
        if (c) {
          const quand = k === 0 ? "aujourd'hui" : k === 1 ? "demain" : noms[jj];
          texte = `Fermé · ouvre ${quand} à ${heure(c[0])}`;
          break;
        }
      }
    }
    $$("[data-statut]").forEach((s) => {
      s.textContent = texte;
      s.classList.toggle("ouvert", ouvert);
      s.classList.toggle("ferme", !ouvert);
    });
    $$("tr[data-jour]").forEach((tr) => tr.classList.toggle("aujourdhui", Number(tr.dataset.jour) === j));
  };
  maj();
  setInterval(maj, 30000);
}

/* Compte à rebours de Noël */
function compte() {
  $$(".compte[data-cible]").forEach((c) => {
    const cible = new Date(c.dataset.cible).getTime();
    if (Number.isNaN(cible)) return;
    const u = {};
    $$("[data-u]", c).forEach((s) => (u[s.dataset.u] = s));
    const ecrire = (el, v) => {
      if (!el || el.textContent === v) return;
      el.textContent = v;
      if (ANIME) gsap.fromTo(el, { yPercent: -45, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.45, ease: "power3.out" });
    };
    let minuteur = 0;
    const tic = () => {
      const r = cible - Date.now();
      if (r <= 0) {
        c.classList.add("passe");
        const lib = $(".compte-libelle", c);
        if (lib) lib.textContent = "Joyeuses fêtes !";
        clearInterval(minuteur);
        return;
      }
      const s = Math.floor(r / 1000);
      ecrire(u.j, String(Math.floor(s / 86400)));
      ecrire(u.h, pad(Math.floor((s % 86400) / 3600)));
      ecrire(u.m, pad(Math.floor((s % 3600) / 60)));
      ecrire(u.s, pad(s % 60));
    };
    tic();
    minuteur = setInterval(tic, 1000);
  });
}

/* Menu plein écran (téléphone) */
function menu() {
  const bouton = $(".burger"), m = $("#menu-plein");
  if (!bouton || !m) return;
  const fond = $(".menu-plein-fond", m), liens = $$(".menu-plein li a", m), infos = $(".menu-plein-infos", m);
  const ferme = "circle(0% at calc(100% - 50px) 40px)", grand = "circle(150% at calc(100% - 50px) 40px)";
  let ouvert = false, tl = null;
  const basculer = (etat = !ouvert) => {
    if (etat === ouvert) return;
    ouvert = etat;
    html.classList.toggle("menu-ouvert", ouvert);
    bouton.setAttribute("aria-expanded", String(ouvert));
    bouton.setAttribute("aria-label", ouvert ? "Fermer le menu" : "Ouvrir le menu");
    m.setAttribute("aria-hidden", String(!ouvert));
    if (ouvert) lenis?.stop(); else lenis?.start();
    tl?.kill();
    const d = ANIME ? 1 : 0;
    if (ouvert) {
      tl = gsap.timeline()
        .set(m, { visibility: "visible" })
        .fromTo(fond, { clipPath: ferme }, { clipPath: grand, duration: 0.9 * d, ease: "power3.inOut" })
        .fromTo(liens, { yPercent: 110 }, { yPercent: 0, duration: 0.8 * d, stagger: 0.06 * d, ease: "power4.out" }, d ? "-=0.45" : 0)
        .fromTo(infos, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.6 * d }, d ? "-=0.5" : 0)
        .add(() => liens[0]?.focus({ preventScroll: true }));
    } else {
      tl = gsap.timeline()
        .to(liens, { yPercent: -110, duration: 0.4 * d, stagger: 0.03 * d, ease: "power2.in" })
        .to(infos, { opacity: 0, duration: 0.3 * d }, 0)
        .to(fond, { clipPath: ferme, duration: 0.7 * d, ease: "power3.inOut" }, d ? "-=0.15" : 0)
        .set(m, { visibility: "hidden" })
        .set(liens, { yPercent: 0 });
    }
  };
  bouton.addEventListener("click", () => basculer());
  liens.forEach((a) => a.addEventListener("click", () => basculer(false)));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && ouvert) { basculer(false); bouton.focus(); }
  });
  ordi.addEventListener("change", () => ordi.matches && basculer(false));
}

/* Liens d'ancre : défilement doux (Lenis) */
function ancres() {
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const id = a.getAttribute("href");
    if (id.length < 2) return;
    const cible = document.getElementById(decodeURIComponent(id.slice(1)));
    if (!cible) return;
    e.preventDefault();
    if (lenis) lenis.scrollTo(cible, { duration: 1.6, easing: (t) => 1 - Math.pow(1 - t, 4) });
    else cible.scrollIntoView({ behavior: ANIME ? "smooth" : "auto" });
    history.replaceState(null, "", id);
  });
}

/* ------------------------------------------------------------------ */
/* Écriture à la main des SVG .ecrit                                    */
/* ------------------------------------------------------------------ */
function ecrire(svg, duree = 1.8) {
  const traits = $$("path", svg);
  const tl = gsap.timeline();
  if (!traits.length) return tl;
  const vb = svg.viewBox?.baseVal?.width || 1;
  const largeur = svg.getBoundingClientRect().width || vb;
  const epaisseur = (1.3 * vb) / largeur;
  const pas = (duree * 0.5) / traits.length;
  tl.set(traits, { strokeWidth: epaisseur, fillOpacity: 0 })
    .fromTo(traits, { drawSVG: "0%" }, { drawSVG: "100%", duration: duree * 0.55, stagger: pas, ease: "power1.inOut" })
    .to(traits, { fillOpacity: 1, duration: 0.7, stagger: pas, ease: "power1.out" }, duree * 0.3)
    .to(traits, { strokeWidth: 0, duration: 0.6 }, ">-0.3");
  return tl;
}

/* Titres découpés en lignes qui montent */
function decoupes() {
  $$("[data-decoupe]").forEach((h) => {
    if (h.closest(".hero")) return;
    SplitText.create(h, {
      type: "lines",
      mask: "lines",
      autoSplit: true,
      onSplit(self) {
        gsap.set(h, { visibility: "visible" });
        return gsap.from(self.lines, {
          yPercent: 115, rotate: 2.5, transformOrigin: "0% 0%", duration: 1.2, stagger: 0.1, ease: "expo.out",
          scrollTrigger: { trigger: h, start: "top 86%", once: true },
        });
      },
    });
  });
  ScrollTrigger.batch(".revele", {
    start: "top 90%", once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1.1, stagger: 0.1, ease: "power3.out", overwrite: true }),
  });
  ScrollTrigger.batch(".surtitre-trait", {
    start: "top 92%", once: true,
    onEnter: (els) => gsap.to(els, { scaleX: 1, duration: 1.2, stagger: 0.1, ease: "expo.inOut" }),
  });
}

/* ------------------------------------------------------------------ */
/* Intro et héros                                                      */
/* ------------------------------------------------------------------ */
function intro() {
  const ecran = $(".intro");
  const fini = () => {
    html.classList.add("intro-fini");
    lenis?.start();
  };
  if (!ecran || getComputedStyle(ecran).display === "none") { fini(); return gsap.timeline(); }
  lenis?.stop();
  let dejaVu = false;
  try { dejaVu = sessionStorage.getItem("ldn-intro") === "1"; sessionStorage.setItem("ldn-intro", "1"); } catch { /* navigation privée */ }
  const logo = $(".intro-logo", ecran);
  const traits = logo ? $$("circle, path[stroke]", logo) : [];
  const pleins = logo ? $$("path:not([stroke])", logo) : [];
  const tl = gsap.timeline();
  if (dejaVu) {
    tl.to(ecran, { opacity: 0, duration: 0.5, ease: "power2.out" }).add(fini);
    return tl;
  }
  tl.set(".intro-centre", { opacity: 1 })
    .set(pleins, { opacity: 0 })
    .fromTo(traits, { drawSVG: "0%" }, { drawSVG: "100%", duration: 1.1, stagger: 0.05, ease: "power2.inOut" })
    .to(pleins, { opacity: 1, duration: 0.6, stagger: 0.06 }, 0.45)
    .from($$(".intro-texte span", ecran), { opacity: 0, y: 12, duration: 0.6, stagger: 0.05, ease: "power2.out" }, 0.3)
    .to(".intro-barre span", { scaleX: 1, duration: 1.3, ease: "power2.inOut" }, 0.2)
    .to(".intro-centre", { y: -40, opacity: 0, duration: 0.6, ease: "power2.in" }, "+=0.1")
    .to(".intro-fond", { yPercent: -100, duration: 1.1, ease: "expo.inOut" }, "-=0.25")
    .add(fini, "-=0.3");
  return tl;
}

function heros(intro) {
  const hero = $(".hero");
  if (!hero) return;
  const titre = $(".hero-titre", hero);
  const video = $(".hero-video", hero);
  const entree = gsap.timeline({ paused: true });
  const split = titre && SplitText.create(titre, { type: "words,chars", mask: "words" });
  if (titre) gsap.set(titre, { visibility: "visible" });
  if (video) entree.fromTo(video, { scale: 1.25 }, { scale: 1, duration: 2.6, ease: "expo.out" }, 0);
  if (split) entree.from(split.chars, { yPercent: 115, rotate: 6, duration: 1.3, stagger: 0.028, ease: "expo.out" }, 0.15);
  const sig = $(".hero-signature", hero);
  if (sig) {
    entree.set(sig, { opacity: 1 }, 0.2);
    const svg = $("svg", sig);
    if (svg) entree.add(ecrire(svg, 2.2), 0.3);
  }
  entree
    .fromTo(".hero-sous", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 1, ease: "power3.out" }, 0.8)
    .fromTo(".hero-actions", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 1, ease: "power3.out" }, 0.95)
    .fromTo([".hero-bas", ".hero-badge"], { opacity: 0 }, { opacity: 1, duration: 1.2 }, 1.2)
    .from(".hero-badge", { rotate: -120, scale: 0.6, duration: 1.6, ease: "expo.out" }, 1.1);
  intro.add(entree.play(), intro.duration() > 1 ? intro.duration() - 0.75 : 0);

  /* au défilement, la vidéo devient une carte arrondie */
  const media = $(".hero-media", hero);
  gsap.set(media, { clipPath: "inset(0% 0% 0% 0% round 0px)" });
  gsap.timeline({ scrollTrigger: { trigger: hero, start: "top top", end: "+=75%", scrub: true, pin: true, anticipatePin: 1 } })
    .to(media, { clipPath: ordi.matches ? "inset(5% 4% 5% 4% round 32px)" : "inset(3% 3% 3% 3% round 24px)", ease: "none" }, 0)
    .to(".hero-contenu", { yPercent: -14, opacity: 0, ease: "none" }, 0)
    .to(".hero-bas", { y: 120, ease: "none" }, 0)
    .to(".hero-badge", { y: 180, ease: "none" }, 0);
  if (video) {
    ScrollTrigger.create({
      trigger: hero, start: "top top", end: "bottom top",
      onToggle: (self) => (self.isActive ? video.play().catch(() => {}) : video.pause()),
    });
  }
}

/* ------------------------------------------------------------------ */
/* Manifeste : les mots s'allument                                     */
/* ------------------------------------------------------------------ */
function manifeste() {
  const texte = $(".manifeste-texte");
  if (!texte) return;
  gsap.fromTo($$(".mot", texte), { opacity: 0.13 }, {
    opacity: 1, stagger: 0.1, ease: "none",
    scrollTrigger: { trigger: texte, start: "top 78%", end: "bottom 50%", scrub: true },
  });
  $$(".pastille", texte).forEach((p) => {
    gsap.timeline({ scrollTrigger: { trigger: p, start: "top 88%", end: "top 58%", scrub: true } })
      .from(p, { width: 0, marginLeft: 0, marginRight: 0, ease: "power2.out" })
      .from($("img", p), { scale: 1.8, rotate: -12, ease: "power2.out" }, 0);
  });
  const logo = $(".manifeste-logo");
  if (logo) {
    const traits = $$("circle, path[stroke]", logo);
    const pleins = $$("path:not([stroke])", logo);
    gsap.timeline({ scrollTrigger: { trigger: logo, start: "top 90%", once: true } })
      .fromTo(traits, { drawSVG: "0%" }, { drawSVG: "100%", duration: 1.4, stagger: 0.05, ease: "power2.inOut" })
      .from(pleins, { opacity: 0, duration: 0.6, stagger: 0.05 }, 0.5);
  }
}

/* ------------------------------------------------------------------ */
/* Du grain au pain : chapitres collés                                 */
/* ------------------------------------------------------------------ */
function parcours() {
  const s = $(".parcours");
  if (!s) return;
  s.classList.add("actif");
  const medias = $$(".parcours-media", s);
  const chapitres = $$(".chapitre", s);
  const reperes = $$(".parcours-reperes li", s);
  const videos = medias.map((m) => $("video", m));
  const n = medias.length;
  let actuel = -1, visible = false;
  const lire = () => videos.forEach((v, k) => {
    if (!v) return;
    if (visible && k === actuel) { v.preload = "auto"; v.play().catch(() => {}); }
    else v.pause();
  });
  const activer = (i) => {
    if (i === actuel) return;
    actuel = i;
    reperes.forEach((r, k) => r.classList.toggle("actif", k === i));
    if (videos[i + 1]) videos[i + 1].preload = "auto";
    lire();
  };
  activer(0);
  const tl = gsap.timeline({
    defaults: { ease: "none" },
    scrollTrigger: {
      trigger: s, start: "top top", end: "bottom bottom", scrub: 0.6,
      onUpdate: (self) => activer(borne(Math.floor(self.progress * n), 0, n - 1)),
      onToggle: (self) => { visible = self.isActive; lire(); },
    },
  });
  for (let i = 1; i < n; i++) {
    const t = i - 0.3;
    const avant = chapitres[i - 1], apres = chapitres[i];
    tl.fromTo(medias[i], { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.6, ease: "power2.inOut" }, t)
      .fromTo(videos[i], { scale: 1.35 }, { scale: 1, duration: 0.6, ease: "power2.out" }, t)
      .to(medias[i - 1], { yPercent: -12, duration: 0.6, ease: "power2.inOut" }, t)
      .to(avant, { autoAlpha: 0, y: -50, duration: 0.3, ease: "power2.in" }, t)
      .fromTo(apres, { autoAlpha: 0, y: 0 }, { autoAlpha: 1, duration: 0.05 }, t + 0.3)
      .from($$(".chapitre-num, h3, p", apres), { yPercent: 60, opacity: 0, duration: 0.3, stagger: 0.06, ease: "power3.out" }, t + 0.3);
  }
  tl.to({}, { duration: 1 }, n - 1);
  const jauge = $(".parcours-jauge span", s);
  if (jauge) tl.fromTo(jauge, { scaleX: 0 }, { scaleX: 1, duration: n, transformOrigin: "0 50%" }, 0);
}

/* ------------------------------------------------------------------ */
/* Nos incontournables : manège en 2,5D                                 */
/* ------------------------------------------------------------------ */
function carrousel() {
  const s = $(".carrousel");
  if (!s) return;
  const items = $$(".produit", s);
  const N = items.length;
  if (N < 3) return;
  const scene = $(".carrousel-scene", s);
  const geant = $(".carrousel-geant span", s);
  const num = $(".carrousel-num", s), titre = $(".carrousel-legende h3", s), desc = $(".carrousel-legende p", s);
  const infos = items.map((li) => ({ nom: $("figcaption strong", li)?.textContent || "", texte: $("figcaption span", li)?.textContent || "" }));
  s.classList.add("actif");

  const etat = { base: 0, decalage: 0, cur: 0, vitesse: 0 };
  let visible = false, glisse = null, dernierIndex = -1, R = 400, H = 60, auto = null;
  const mesurer = () => {
    R = ordi.matches ? Math.min(innerWidth * 0.4, 680) : innerWidth * 0.62;
    H = Math.min(innerHeight * 0.09, 80);
  };
  mesurer();
  addEventListener("resize", mesurer);

  const enroule = (d) => ((((d + N / 2) % N) + N) % N) - N / 2;
  const majLegende = (i) => {
    if (i === dernierIndex) return;
    dernierIndex = i;
    const { nom, texte } = infos[i];
    num.innerHTML = `${pad(i + 1)} <i>/ ${pad(N)}</i>`;
    gsap.timeline()
      .to([titre, desc], { opacity: 0, y: -10, duration: 0.18, ease: "power1.in", overwrite: true })
      .add(() => { titre.textContent = nom; desc.textContent = texte; geant.textContent = nom; })
      .to([titre, desc], { opacity: 1, y: 0, duration: 0.45, stagger: 0.05, ease: "power3.out" })
      .fromTo(geant, { yPercent: 22, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.8, ease: "expo.out" }, "<");
  };
  const rendre = () => {
    if (!visible) return;
    const cible = etat.base + etat.decalage;
    const avant = etat.cur;
    etat.cur += (cible - etat.cur) * 0.12;
    if (Math.abs(cible - etat.cur) < 0.0004) etat.cur = cible;
    etat.vitesse += ((etat.cur - avant) - etat.vitesse) * 0.2;
    const pas = (Math.PI * 2) / N;
    items.forEach((li, i) => {
      const d = enroule(i - etat.cur);
      const th = d * pas;
      const z = Math.cos(th);
      const x = Math.sin(th) * R;
      const y = -(1 - z) * H;
      const k = (z + 1) / 2;
      const sc = 0.3 + 0.7 * Math.pow(k, 5);
      const op = borne((z + 0.45) / 0.5, 0, 1);
      const rot = -d * 5 + etat.vitesse * -120;
      li.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) scale(${sc.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`;
      li.style.opacity = op.toFixed(3);
      li.style.zIndex = String(Math.round(k * 100));
      li.style.visibility = op < 0.01 ? "hidden" : "visible";
      li.style.filter = z < 0.97 ? `brightness(${(0.62 + 0.38 * Math.pow(k, 2)).toFixed(3)}) saturate(${(0.7 + 0.3 * k).toFixed(3)})` : "";
    });
    majLegende(((Math.round(etat.cur) % N) + N) % N);
  };
  gsap.ticker.add(rendre);

  ScrollTrigger.create({
    trigger: s, start: "top bottom", end: "bottom top",
    onToggle: (self) => { visible = self.isActive; relancerAuto(); },
  });
  /* sur ordinateur, le défilement de la page fait tourner le manège */
  let suivi = null;
  const majLong = () => {
    const long = ordi.matches;
    s.classList.toggle("long", long);
    suivi?.kill();
    suivi = null;
    etat.base = 0;
    if (long) {
      suivi = ScrollTrigger.create({
        trigger: s, start: "top top", end: "bottom bottom",
        onUpdate: (self) => {
          const brut = self.progress * (N - 1);
          const k = Math.floor(brut), f = brut - k;
          const g = borne((f - 0.22) / 0.56, 0, 1);
          etat.base = k + g * g * (3 - 2 * g);
        },
      });
    }
    relancerAuto();
  };
  majLong();
  ordi.addEventListener("change", () => { majLong(); ScrollTrigger.refresh(); });

  const aller = (delta) => {
    const cible = Math.round(etat.base + etat.decalage + delta) - etat.base;
    gsap.to(etat, { decalage: cible, duration: 0.9, ease: "power3.out", overwrite: true });
  };
  $$(".carrousel-nav [data-dir]", s).forEach((b) => b.addEventListener("click", () => { aller(Number(b.dataset.dir)); relancerAuto(); }));

  /* glisser à la souris ou au doigt */
  const espacement = () => R * ((Math.PI * 2) / N) * 0.9;
  scene.addEventListener("pointerdown", (e) => {
    if (e.button !== 0) return;
    gsap.killTweensOf(etat);
    glisse = { x: e.clientX, depart: etat.decalage, t: performance.now(), vx: 0, dernierX: e.clientX, bouge: false, cible: e.target.closest(".produit") };
  });
  addEventListener("pointermove", (e) => {
    if (!glisse) return;
    const dx = e.clientX - glisse.x;
    if (Math.abs(dx) > 6 && !glisse.bouge) {
      glisse.bouge = true;
      try { scene.setPointerCapture(e.pointerId); } catch { /* rien */ }
    }
    const t = performance.now();
    glisse.vx = (e.clientX - glisse.dernierX) / Math.max(1, t - glisse.t);
    glisse.dernierX = e.clientX; glisse.t = t;
    if (glisse.bouge) etat.decalage = glisse.depart - dx / espacement();
  });
  const lacher = () => {
    if (!glisse) return;
    const g = glisse;
    glisse = null;
    if (!g.bouge) {
      if (g.cible) {
        const i = items.indexOf(g.cible);
        const d = Math.round(enroule(i - etat.cur));
        if (d) aller(d);
      }
      return;
    }
    const elan = (-g.vx * 220) / espacement();
    const cible = Math.round(etat.base + etat.decalage + elan) - etat.base;
    gsap.to(etat, { decalage: cible, duration: 1.1, ease: "power3.out" });
    relancerAuto();
  };
  addEventListener("pointerup", lacher);
  addEventListener("pointercancel", lacher);

  /* défilement automatique sur téléphone */
  function relancerAuto() {
    clearInterval(auto);
    if (ordi.matches || !visible) return;
    auto = setInterval(() => { if (!glisse) aller(1); }, 3600);
  }
  rendre();
}

/* ------------------------------------------------------------------ */
/* Noël : neige, vidéo, bûche 3D, cartes                               */
/* ------------------------------------------------------------------ */
function neige(canvas, section) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  let flocons = [], w = 0, h = 0, dpr = 1, actif = false, vent = 0;
  const taille = () => {
    dpr = Math.min(devicePixelRatio || 1, 1.5);
    w = canvas.clientWidth; h = canvas.clientHeight;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    const nb = Math.min(170, Math.round((w * h) / 9000));
    flocons = Array.from({ length: nb }, () => nouveau(true));
  };
  const nouveau = (partout) => {
    const p = Math.random();
    return { x: Math.random() * w, y: partout ? Math.random() * h : -10, r: 0.6 + p * p * 2.6, v: 0.25 + p * 0.9, phase: Math.random() * 6.28, a: 0.25 + p * 0.6 };
  };
  const boucle = (t) => {
    if (!actif) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    vent += (Math.sin(t / 4000) * 0.4 - vent) * 0.01;
    for (const f of flocons) {
      f.y += f.v;
      f.x += Math.sin(t / 1200 + f.phase) * 0.3 * f.v + vent;
      if (f.y > h + 10) Object.assign(f, nouveau(false));
      if (f.x > w + 10) f.x = -10; else if (f.x < -10) f.x = w + 10;
      ctx.globalAlpha = f.a;
      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r, 0, 6.2832);
      ctx.fillStyle = "#fff6e6";
      ctx.fill();
    }
    requestAnimationFrame(boucle);
  };
  taille();
  new ResizeObserver(taille).observe(canvas);
  ScrollTrigger.create({
    trigger: section, start: "top bottom", end: "bottom top",
    onToggle: (self) => { actif = self.isActive; if (actif) requestAnimationFrame(boucle); },
  });
}

function noel() {
  const s = $(".noel");
  if (!s) return;
  const canvas = $(".neige", s);
  if (canvas) neige(canvas, s);
  const video = $(".noel-fond video", s);
  if (video) {
    ScrollTrigger.create({
      trigger: s, start: "top bottom", end: "bottom top",
      onToggle: (self) => { if (self.isActive) { video.preload = "auto"; video.play().catch(() => {}); } else video.pause(); },
    });
  }
  const ecritNoel = $(".ecrit-noel", s);
  if (ecritNoel) {
    const tl = gsap.timeline({ scrollTrigger: { trigger: ecritNoel, start: "top 80%", once: true } });
    tl.add(ecrire(ecritNoel, 2.4)).from(".noel-chez", { opacity: 0, x: -30, duration: 1, ease: "power3.out" }, 1);
  }
  gsap.from([".noel-intro", ".compte-libelle", ".compte-cases div"], {
    opacity: 0, y: 30, duration: 1, stagger: 0.08, ease: "power3.out",
    scrollTrigger: { trigger: ".noel-intro", start: "top 85%", once: true },
  });

  /* bûche 3D, chargée seulement à l'approche */
  const boite = $(".noel-3d", s);
  const toile = boite && $(".buche-canvas", boite);
  if (toile) {
    const io = new IntersectionObserver((entrees) => {
      if (!entrees.some((e) => e.isIntersecting)) return;
      io.disconnect();
      import("./buche3d.js")
        .then((m) => m.lancer(toile, boite))
        .then(() => boite.classList.add("pret"))
        .catch((err) => console.warn("Bûche 3D indisponible :", err?.message || err));
    }, { rootMargin: "800px 0px" });
    io.observe(boite);
  }

  /* cartes des gâteaux */
  ScrollTrigger.batch(".gateau", {
    start: "top 88%", once: true,
    onEnter: (els) => gsap.from(els, { opacity: 0, y: 80, rotateX: -12, transformPerspective: 900, duration: 1.2, stagger: 0.12, ease: "expo.out" }),
  });
  if (sourisFine.matches) {
    $$("[data-incline]").forEach((c) => {
      const rx = gsap.quickTo(c, "rotationX", { duration: 0.6, ease: "power3.out" });
      const ry = gsap.quickTo(c, "rotationY", { duration: 0.6, ease: "power3.out" });
      gsap.set(c, { transformPerspective: 1000 });
      c.addEventListener("pointermove", (e) => {
        const r = c.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width - 0.5, py = (e.clientY - r.top) / r.height - 0.5;
        ry(px * 10); rx(-py * 8);
        c.style.setProperty("--mx", `${(px + 0.5) * 100}%`);
        c.style.setProperty("--my", `${(py + 0.5) * 100}%`);
      });
      c.addEventListener("pointerleave", () => { rx(0); ry(0); });
    });
  }
}

/* ------------------------------------------------------------------ */
/* Notre histoire                                                      */
/* ------------------------------------------------------------------ */
function maison() {
  $$(".maison-photo, .galettes-photo").forEach((f) => {
    const masque = $(".masque", f), img = $("img", f);
    if (!masque) return;
    gsap.timeline({ scrollTrigger: { trigger: f, start: "top 82%", once: true } })
      .to(masque, { clipPath: "inset(0% 0% 0% 0%)", duration: 1.5, ease: "expo.inOut" })
      .from(img, { scale: 1.35, duration: 1.8, ease: "expo.out" }, 0.2);
    gsap.fromTo(img, { yPercent: -6 }, { yPercent: 6, ease: "none", scrollTrigger: { trigger: f, start: "top bottom", end: "bottom top", scrub: true } });
  });
  const tampon = $(".maison-tampon");
  if (tampon) gsap.fromTo(tampon, { rotate: -40 }, { rotate: 140, ease: "none", scrollTrigger: { trigger: tampon, start: "top bottom", end: "bottom top", scrub: true } });
  const citation = $(".citation .ecrit");
  if (citation) {
    const tl = gsap.timeline({ scrollTrigger: { trigger: citation, start: "top 85%", once: true } });
    tl.add(ecrire(citation, 2.4)).from(".citation cite", { opacity: 0, y: 12, duration: 0.8 }, 1.4);
  }
  $$(".chiffre[data-compte]").forEach((c) => {
    const fin = Number(c.dataset.compte), suffixe = c.dataset.suffixe || "";
    const o = { v: 0 };
    gsap.to(o, {
      v: fin, duration: 2, ease: "power2.out",
      scrollTrigger: { trigger: c, start: "top 90%", once: true },
      onUpdate: () => (c.textContent = Math.round(o.v) + suffixe),
    });
  });
  const couronne = $(".couronne");
  if (couronne) gsap.from(couronne, { y: -120, rotate: -60, opacity: 0, duration: 1.4, ease: "bounce.out", scrollTrigger: { trigger: couronne, start: "top 85%", once: true }, delay: 0.6 });
}

/* ------------------------------------------------------------------ */
/* La vitrine : défilement horizontal                                  */
/* ------------------------------------------------------------------ */
function vitrine() {
  const s = $(".vitrine");
  if (!s) return;
  const fenetre = $(".vitrine-fenetre", s), piste = $(".vitrine-piste", s);
  const cartes = $$(".vitrine-carte", s);
  gsap.matchMedia().add("(min-width: 900px)", () => {
      s.classList.add("actif");
      fenetre.removeAttribute("data-curseur");
      const distance = () => Math.max(0, piste.offsetWidth - fenetre.clientWidth);
      const hauteur = () => { s.style.height = `${distance() + innerHeight}px`; };
      hauteur();
      ScrollTrigger.addEventListener("refreshInit", hauteur);
      const glisse = gsap.to(piste, {
        x: () => -distance(), ease: "none",
        scrollTrigger: { trigger: s, start: "top top", end: "bottom bottom", scrub: 0.8, invalidateOnRefresh: true },
      });
      cartes.forEach((c) => {
        const img = $("img", c);
        gsap.fromTo(img, { xPercent: -5 }, { xPercent: 5, ease: "none", scrollTrigger: { trigger: c, containerAnimation: glisse, start: "left right", end: "right left", scrub: true } });
        gsap.from($(".vitrine-legende", c), { opacity: 0, y: 30, duration: 0.9, ease: "power3.out", scrollTrigger: { trigger: c, containerAnimation: glisse, start: "left 85%", once: true } });
      });
      return () => {
        ScrollTrigger.removeEventListener("refreshInit", hauteur);
        s.classList.remove("actif");
        s.style.height = "";
        fenetre.setAttribute("data-curseur", "glisser");
      };
  });
}

/* ------------------------------------------------------------------ */
/* Bandeau, avis, pied                                                 */
/* ------------------------------------------------------------------ */
function bandeau() {
  const piste = $(".bandeau-piste");
  if (!piste) return;
  piste.classList.add("gsap");
  const boucle = gsap.to(piste, { xPercent: -50, duration: 38, ease: "none", repeat: -1 });
  boucle.totalTime(boucle.duration() * 400);
  const penche = gsap.quickSetter(piste, "skewX", "deg");
  let v = 0, sens = 1, ts = 1, visible = false;
  ScrollTrigger.create({
    trigger: ".bandeau", start: "top bottom", end: "bottom top",
    onToggle: (self) => { visible = self.isActive; boucle.paused(!visible); },
    onUpdate: (self) => { v = self.getVelocity(); },
  });
  gsap.ticker.add(() => {
    if (!visible) return;
    v *= 0.9;
    if (Math.abs(v) > 30) sens = v > 0 ? 1 : -1;
    const cible = sens * (1 + Math.min(Math.abs(v) / 260, 5));
    ts += (cible - ts) * 0.08;
    boucle.timeScale(ts);
    penche(borne(-v / 320, -7, 7));
  });
}

function avisEtPied() {
  const etoiles = $$(".avis-etoiles span");
  if (etoiles.length) {
    gsap.from(etoiles, { scale: 0, rotate: -120, opacity: 0, duration: 0.9, stagger: 0.09, ease: "back.out(3)", scrollTrigger: { trigger: ".avis-etoiles", start: "top 85%", once: true } });
  }
  const ecritPied = $(".pied-ecrit .ecrit");
  if (ecritPied) {
    const tl = gsap.timeline({ scrollTrigger: { trigger: ecritPied, start: "top 88%", once: true } });
    tl.add(ecrire(ecritPied, 2));
  }
  const lettres = $$(".pied-geant span");
  if (lettres.length) {
    gsap.from(lettres, { yPercent: 100, ease: "none", stagger: 0.12, scrollTrigger: { trigger: ".pied-geant", start: "top bottom", end: "bottom bottom", scrub: true } });
  }
}

/* ------------------------------------------------------------------ */
/* En-tête, barre de contact, progression                              */
/* ------------------------------------------------------------------ */
function entete() {
  const tete = $(".entete");
  const barre = $(".barre-mobile");
  const prog = $(".progression span");
  const sections = $$("[data-theme]");
  let dernier = 0;
  const majTheme = () => {
    if (!tete) return;
    const y = 36;
    let theme = "sombre";
    for (const sec of sections) {
      const r = sec.getBoundingClientRect();
      if (r.top <= y && r.bottom > y) theme = sec.dataset.theme;
    }
    tete.classList.toggle("sur-clair", theme === "clair");
  };
  const auDefilement = (y) => {
    if (tete) {
      tete.classList.toggle("defile", y > 40);
      const descend = y > dernier + 2, monte = y < dernier - 2;
      if (descend && y > 500 && !html.classList.contains("menu-ouvert")) tete.classList.add("cachee");
      else if (monte || y < 500) tete.classList.remove("cachee");
    }
    if (barre) barre.classList.toggle("cachee", y < innerHeight * 0.6);
    majTheme();
    dernier = y;
  };
  if (lenis) lenis.on("scroll", ({ scroll }) => auDefilement(scroll));
  else addEventListener("scroll", () => auDefilement(scrollY), { passive: true });
  addEventListener("resize", majTheme);
  auDefilement(scrollY);
  if (prog && ANIME) gsap.to(prog, { scaleX: 1, ease: "none", scrollTrigger: { start: 0, end: "max", scrub: 0.3 } });
}

/* Curseur personnalisé et boutons aimantés (souris uniquement) */
function curseur() {
  const c = $(".curseur");
  if (!c || !sourisFine.matches) return;
  const anneau = $(".curseur-anneau", c), point = $(".curseur-point", c), texte = $(".curseur-texte", c);
  const ax = gsap.quickTo(anneau, "x", { duration: 0.5, ease: "power3.out" });
  const ay = gsap.quickTo(anneau, "y", { duration: 0.5, ease: "power3.out" });
  const px = gsap.quickTo(point, "x", { duration: 0.12, ease: "power2.out" });
  const py = gsap.quickTo(point, "y", { duration: 0.12, ease: "power2.out" });
  const libelles = { glisser: "Glisser", tourner: "Tourner" };
  c.classList.add("cache");
  addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    c.classList.remove("cache");
    ax(e.clientX); ay(e.clientY); px(e.clientX); py(e.clientY);
  }, { passive: true });
  document.addEventListener("pointerover", (e) => {
    const el = e.target.closest("[data-curseur], a, button");
    const type = el ? el.dataset.curseur || "lien" : "";
    const lib = libelles[type];
    c.classList.toggle("texte", Boolean(lib));
    c.classList.toggle("lien", type === "lien");
    if (lib) texte.textContent = lib;
  });
  document.documentElement.addEventListener("pointerleave", () => c.classList.add("cache"));
  $$("[data-aimant]").forEach((b) => {
    const bx = gsap.quickTo(b, "x", { duration: 0.6, ease: "power3.out" });
    const by = gsap.quickTo(b, "y", { duration: 0.6, ease: "power3.out" });
    b.addEventListener("pointermove", (e) => {
      const r = b.getBoundingClientRect();
      bx((e.clientX - (r.left + r.width / 2)) * 0.28);
      by((e.clientY - (r.top + r.height / 2)) * 0.35);
    });
    b.addEventListener("pointerleave", () => {
      gsap.to(b, { x: 0, y: 0, duration: 1, ease: "elastic.out(1, 0.4)", overwrite: true });
    });
  });
}

/* ------------------------------------------------------------------ */
/* Démarrage                                                           */
/* ------------------------------------------------------------------ */
function demarrer() {
  statut();
  compte();
  ancres();

  if (!ANIME) {
    menu();
    entete();
    html.classList.add("intro-fini");
    return;
  }

  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  ScrollTrigger.config({ ignoreMobileResize: true });
  lenis = new Lenis({ lerp: 0.095, smoothWheel: true });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((t) => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);

  menu();
  entete();
  curseur();
  const tlIntro = intro();
  heros(tlIntro);
  decoupes();
  manifeste();
  parcours();
  carrousel();
  noel();
  maison();
  vitrine();
  bandeau();
  avisEtPied();

  /* arrivée sur une ancre (ex. depuis les mentions légales) */
  const hash = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  ScrollTrigger.refresh();
  if (hash) {
    tlIntro.progress(1);
    requestAnimationFrame(() => lenis.scrollTo(hash, { immediate: true, force: true }));
  } else {
    scrollTo(0, 0);
  }
  addEventListener("load", () => ScrollTrigger.refresh());
}

if (document.fonts && document.fonts.status !== "loaded") {
  Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 1500))]).then(demarrer);
} else {
  demarrer();
}
