/* Bûche de Noël en 3D, entièrement générée en code (aucun modèle à télécharger).
   Chargée à la demande par main.js quand la section Noël approche. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, BufferGeometry, BufferAttribute, Float32BufferAttribute,
  MeshPhysicalMaterial, MeshStandardMaterial, MeshBasicMaterial, CanvasTexture, SRGBColorSpace, RepeatWrapping,
  ACESFilmicToneMapping, PMREMGenerator, DirectionalLight, HemisphereLight, SphereGeometry, CylinderGeometry,
  CircleGeometry, PlaneGeometry, Shape, ExtrudeGeometry, InstancedMesh, Object3D, Vector3, MathUtils, DoubleSide,
} from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

/* hasard reproductible : la bûche est toujours la même */
function hasard(graine) {
  let a = graine >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const lisse = (a, b, x) => { const t = MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/* ---------- textures peintes sur canvas ---------- */
function toile(l, h) {
  const c = document.createElement("canvas");
  c.width = l; c.height = h;
  return [c, c.getContext("2d")];
}

/* coupe de la bûche : biscuit roulé et ganache en spirale */
function textureSpirale(rnd) {
  const T = 1024, C = T / 2;
  const [c, g] = toile(T, T);
  g.fillStyle = "#2f190f";
  g.fillRect(0, 0, T, T);
  const rIn = 452;
  g.save();
  g.beginPath(); g.arc(C, C, rIn, 0, Math.PI * 2); g.clip();
  const fond = g.createRadialGradient(C, C, 20, C, C, rIn);
  fond.addColorStop(0, "#e2b06a"); fond.addColorStop(1, "#c98e4c");
  g.fillStyle = fond; g.fillRect(0, 0, T, T);
  for (let k = 0; k < 14000; k++) {
    const x = rnd() * T, y = rnd() * T, r = 0.6 + rnd() * 2.4;
    g.fillStyle = rnd() < 0.5 ? `rgba(120,70,30,${0.08 + rnd() * 0.22})` : `rgba(255,230,180,${0.06 + rnd() * 0.18})`;
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  const tours = 4.1, pas = rIn / (tours + 0.35);
  const spirale = (largeur, couleur) => {
    g.beginPath();
    for (let t = 0; t <= tours * Math.PI * 2; t += 0.02) {
      const r = (pas * t) / (Math.PI * 2) + 10;
      const x = C + r * Math.cos(t) + (rnd() - 0.5) * 1.5, y = C + r * Math.sin(t) + (rnd() - 0.5) * 1.5;
      if (t === 0) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.strokeStyle = couleur; g.lineWidth = largeur; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
  };
  spirale(pas * 0.42, "#3a1d12");
  spirale(pas * 0.3, "#4a271a");
  spirale(pas * 0.06, "rgba(255,220,170,.10)");
  const ombre = g.createRadialGradient(C, C, rIn * 0.6, C, C, rIn);
  ombre.addColorStop(0, "rgba(0,0,0,0)"); ombre.addColorStop(1, "rgba(40,20,8,.35)");
  g.fillStyle = ombre; g.fillRect(0, 0, T, T);
  g.restore();
  g.lineWidth = 6; g.strokeStyle = "rgba(255,210,160,.12)";
  g.beginPath(); g.arc(C, C, rIn + 3, 0, Math.PI * 2); g.stroke();
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace; t.anisotropy = 4;
  return t;
}

/* écorce : chocolat brillant sur les côtés, cacao poudré sur le dessus */
function texturesEcorce(rnd) {
  const L = 1280, H = 1664;
  const [c, g] = toile(L, H);
  const [cr, gr] = toile(L, H);
  g.fillStyle = "#2e170d"; g.fillRect(0, 0, L, H);
  gr.fillStyle = "rgb(70,70,70)"; gr.fillRect(0, 0, L, H);
  for (let k = 0; k < 520; k++) {
    const y0 = rnd() * H, amp = 2 + rnd() * 6, f = 0.004 + rnd() * 0.01, ph = rnd() * 6;
    g.beginPath();
    for (let x = 0; x <= L; x += 16) {
      const y = y0 + Math.sin(x * f + ph) * amp;
      if (x === 0) g.moveTo(x, y); else g.lineTo(x, y);
    }
    g.strokeStyle = rnd() < 0.5 ? `rgba(20,8,4,${0.15 + rnd() * 0.25})` : `rgba(110,62,38,${0.1 + rnd() * 0.2})`;
    g.lineWidth = 1 + rnd() * 3; g.stroke();
  }
  /* cacao : un voile dense en haut (v = 0,5, milieu de la toile), plus clairsemé vers les côtés */
  const voile = (ctx, couleur) => {
    const d = ctx.createLinearGradient(0, H * 0.34, 0, H * 0.66);
    d.addColorStop(0, couleur.replace("A", "0")); d.addColorStop(0.28, couleur.replace("A", "0.85"));
    d.addColorStop(0.5, couleur.replace("A", "0.97")); d.addColorStop(0.72, couleur.replace("A", "0.85"));
    d.addColorStop(1, couleur.replace("A", "0"));
    ctx.fillStyle = d; ctx.fillRect(0, 0, L, H);
  };
  voile(g, "rgba(158,90,56,A)");
  voile(gr, "rgba(242,242,242,A)");
  const gauss = () => (rnd() + rnd() + rnd() + rnd() - 2) / 2;
  for (let k = 0; k < 60000; k++) {
    const x = rnd() * L, y = H / 2 + gauss() * H * 0.13, r = 0.7 + rnd() * 1.8;
    const ton = rnd();
    g.fillStyle = ton < 0.45 ? `rgba(160,92,54,${0.4 + rnd() * 0.5})` : ton < 0.8 ? `rgba(100,52,30,${0.3 + rnd() * 0.5})` : `rgba(196,128,84,${0.3 + rnd() * 0.4})`;
    g.fillRect(x, y, r, r);
    gr.fillStyle = `rgba(255,255,255,${0.3 + rnd() * 0.5})`;
    gr.fillRect(x, y, r, r);
  }
  const carte = new CanvasTexture(c);
  carte.colorSpace = SRGBColorSpace; carte.anisotropy = 8;
  const rugo = new CanvasTexture(cr);
  rugo.anisotropy = 8;
  return [carte, rugo];
}

function textureOmbre() {
  const [c, g] = toile(256, 256);
  const d = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  d.addColorStop(0, "rgba(0,0,0,.55)"); d.addColorStop(0.55, "rgba(0,0,0,.22)"); d.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = d; g.fillRect(0, 0, 256, 256);
  return new CanvasTexture(c);
}

function textureMeringue(rnd) {
  const [c, g] = toile(256, 256);
  g.fillStyle = "#f3ebdd"; g.fillRect(0, 0, 256, 256);
  for (let k = 0; k < 900; k++) {
    g.fillStyle = `rgba(120,70,40,${0.15 + rnd() * 0.4})`;
    g.fillRect(rnd() * 256, rnd() * 256, 1 + rnd() * 2, 1 + rnd() * 2);
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace; t.wrapS = t.wrapT = RepeatWrapping;
  return t;
}

/* ---------- géométries ---------- */

/* tronc le long de l'axe X, couture placée dessous (invisible) */
function tronc({ R, L, nu = 180, nv = 220, aplati = 0.8, rainures = 17, profondeur = 0.026, graine = 1 }) {
  const rnd = hasard(graine);
  const ph1 = rnd() * 6, ph2 = rnd() * 6, ph3 = rnd() * 6;
  const P = [], UV = [], I = [];
  const anneaux = [[], []];
  for (let i = 0; i <= nu; i++) {
    const u = i / nu, x = (u - 0.5) * L;
    const bord = Math.min(u, 1 - u) * L;
    const biseau = 1 - 0.07 * (1 - lisse(0, 0.09 * R * 3, bord));
    const relief = lisse(0, 0.12, bord);
    for (let j = 0; j <= nv; j++) {
      const v = j / nv, th = -Math.PI / 2 + v * Math.PI * 2;
      const w = Math.sin(th * rainures + 2.4 * Math.sin(x * 1.7 + ph1 + th * 1.2) + 1.2 * Math.sin(x * 4.3 + ph2 + th * 0.7));
      const dessusLisse = 1 - 0.8 * lisse(0.55, 0.95, Math.sin(th));
      let r = R * (1 + profondeur * (Math.pow(Math.abs(w), 0.7) - 0.6) * relief * dessusLisse);
      r += R * 0.05 * Math.sin(x * 2.3 + th * 2.1 + ph3) * Math.sin(th * 1.5 + 0.8) * relief;
      r += R * 0.025 * Math.sin(x * 5.2 + ph2) * Math.cos(th * 3.1 + ph1) * relief;
      r *= biseau;
      let y = r * Math.sin(th);
      const z = r * Math.cos(th);
      const plancher = -aplati * R;
      if (y < plancher) y = plancher - (plancher - y) * 0.12;
      P.push(x, y, z);
      UV.push(u, v);
      if (i === 0) anneaux[0].push([x, y, z]);
      if (i === nu) anneaux[1].push([x, y, z]);
    }
  }
  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nv; j++) {
      const a = i * (nv + 1) + j, b = a + nv + 1;
      I.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const geo = new BufferGeometry();
  geo.setAttribute("position", new Float32BufferAttribute(P, 3));
  geo.setAttribute("uv", new Float32BufferAttribute(UV, 2));
  geo.setIndex(I);
  geo.computeVertexNormals();
  return { geo, anneaux, R };
}

/* rondelle qui ferme un bout du tronc, avec la coupe en spirale */
function bout(anneau, R, sens) {
  const n = anneau.length;
  let cy = 0, cz = 0;
  anneau.forEach(([, y, z]) => { cy += y; cz += z; });
  cy /= n; cz /= n;
  const x0 = anneau[0][0];
  const P = [x0, cy, cz], UV = [0.5, 0.5], N = [sens, 0, 0], I = [];
  const k = 0.5 / (R * 1.02);
  anneau.forEach(([, y, z]) => {
    P.push(x0, y, z);
    UV.push(0.5 + (sens > 0 ? -z : z) * k, 0.5 + y * k);
    N.push(sens, 0, 0);
  });
  for (let j = 1; j < n; j++) {
    if (sens > 0) I.push(0, j + 1, j); else I.push(0, j, j + 1);
  }
  const geo = new BufferGeometry();
  geo.setAttribute("position", new Float32BufferAttribute(P, 3));
  geo.setAttribute("uv", new Float32BufferAttribute(UV, 2));
  geo.setAttribute("normal", new Float32BufferAttribute(N, 3));
  geo.setIndex(I);
  return geo;
}

function feuilleHoux() {
  const s = new Shape();
  const n = 120, pts = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const base = 0.3 * Math.pow(Math.sin(Math.PI * t), 0.75);
    const pique = 0.72 + 0.4 * Math.pow(Math.abs(Math.cos(4.5 * Math.PI * t)), 10);
    pts.push([base * pique * (t > 0.02 && t < 0.98 ? 1 : 0.4), t]);
  }
  s.moveTo(0, 0);
  pts.forEach(([x, y]) => s.lineTo(x, y));
  for (let i = pts.length - 1; i >= 0; i--) s.lineTo(-pts[i][0], pts[i][1]);
  const geo = new ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2, curveSegments: 4 });
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    p.setZ(i, p.getZ(i) + Math.abs(x) * 0.45 - Math.sin(y * Math.PI) * 0.05);
  }
  geo.computeVertexNormals();
  return geo;
}

function plateau(l, p, rayon) {
  const s = new Shape();
  const x = -l / 2, y = -p / 2;
  s.moveTo(x + rayon, y);
  s.lineTo(x + l - rayon, y); s.quadraticCurveTo(x + l, y, x + l, y + rayon);
  s.lineTo(x + l, y + p - rayon); s.quadraticCurveTo(x + l, y + p, x + l - rayon, y + p);
  s.lineTo(x + rayon, y + p); s.quadraticCurveTo(x, y + p, x, y + p - rayon);
  s.lineTo(x, y + rayon); s.quadraticCurveTo(x, y, x + rayon, y);
  const geo = new ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.025, bevelSize: 0.03, bevelSegments: 4, curveSegments: 16 });
  geo.rotateX(-Math.PI / 2);
  return geo;
}

/* point posé sur le dessus du tronc (repère local du tronc) */
function surDessus(R, x, th, decal = 0) {
  return new Vector3(x, (R + decal) * Math.sin(th), (R + decal) * Math.cos(th));
}

/* ---------- scène ---------- */
export async function lancer(canvas, boite) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  if (!renderer.getContext()) throw new Error("WebGL absent");
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.setClearColor(0x000000, 0);

  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.65;
  pmrem.dispose();

  const camera = new PerspectiveCamera(30, 1, 0.1, 60);
  const cle = new DirectionalLight(0xffe2bd, 2.4); cle.position.set(3, 5, 4); scene.add(cle);
  const contre = new DirectionalLight(0xffb066, 2.2); contre.position.set(-4, 2.5, -4); scene.add(contre);
  const dessus = new HemisphereLight(0xfff0dc, 0x3a0f16, 0.35); scene.add(dessus);

  const rnd = hasard(2512);
  const monde = new Group();
  const buche = new Group();
  monde.add(buche);
  scene.add(monde);

  /* matériaux */
  const [carteEcorce, rugoEcorce] = texturesEcorce(rnd);
  const ecorce = new MeshPhysicalMaterial({
    color: 0xffffff, map: carteEcorce, roughness: 1, roughnessMap: rugoEcorce, metalness: 0,
    clearcoat: 0.25, clearcoatRoughness: 1, clearcoatRoughnessMap: rugoEcorce,
  });
  const coupe = new MeshPhysicalMaterial({ map: textureSpirale(rnd), roughness: 0.75, clearcoat: 0.1 });
  const or = new MeshStandardMaterial({ color: 0xb8893a, metalness: 1, roughness: 0.34 });
  const orBrillant = new MeshStandardMaterial({ color: 0xf0cf8a, metalness: 1, roughness: 0.16 });
  const houx = new MeshPhysicalMaterial({ color: 0x0d3318, roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.2, side: DoubleSide });
  const baie = new MeshPhysicalMaterial({ color: 0xa50f26, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05 });
  const meringue = new MeshPhysicalMaterial({ map: textureMeringue(rnd), roughness: 0.8, sheen: 0.4, sheenColor: 0xffffff });

  /* tronc principal */
  const R = 0.62, L = 2.9;
  const t = tronc({ R, L, graine: 7 });
  const corps = new Mesh(t.geo, ecorce);
  buche.add(corps);
  buche.add(new Mesh(bout(t.anneaux[0], R, -1), coupe));
  buche.add(new Mesh(bout(t.anneaux[1], R, 1), coupe));

  /* petite branche coupée sur le dessus */
  const rb = 0.27, lb = 0.62;
  const b = tronc({ R: rb, L: lb, nu: 60, nv: 120, aplati: 2, rainures: 16, profondeur: 0.05, graine: 11 });
  const branche = new Group();
  branche.add(new Mesh(b.geo, ecorce));
  branche.add(new Mesh(bout(b.anneaux[1], rb, 1), coupe));
  branche.rotation.set(0.35, 0.2, Math.PI / 2 - 0.42);
  branche.position.set(0.62, R * 0.72, 0.05);
  buche.add(branche);

  /* plateau doré et ombre douce */
  const sol = -R * 0.8 - 0.005;
  const plat = new Mesh(plateau(3.7, 1.9, 0.28), or);
  plat.position.y = sol - 0.075;
  monde.add(plat);
  const ombre = new Mesh(new PlaneGeometry(1, 1), new MeshBasicMaterial({ map: textureOmbre(), transparent: true, depthWrite: false, opacity: 0.9 }));
  ombre.rotation.x = -Math.PI / 2;
  ombre.scale.set(L * 1.25, R * 2.6, 1);
  ombre.position.y = sol + 0.002;
  monde.add(ombre);

  /* houx et baies */
  const gFeuille = feuilleHoux();
  const bouquet = new Group();
  [[-0.2, 0.9], [2.1, 0.85], [4.2, 0.75]].forEach(([a, s]) => {
    const f = new Mesh(gFeuille, houx);
    f.scale.setScalar(s * 0.62);
    f.rotation.set(-Math.PI / 2 + 0.25, 0, a);
    bouquet.add(f);
  });
  const gBaie = new SphereGeometry(0.055, 24, 16);
  [[0, 0.02, 0.03], [0.07, 0.03, -0.03], [-0.05, 0.035, -0.05]].forEach(([x, y, z]) => {
    const m = new Mesh(gBaie, baie);
    m.position.set(x, y + 0.04, z);
    bouquet.add(m);
  });
  bouquet.position.copy(surDessus(R, -0.75, Math.PI / 2 - 0.12, 0.01));
  bouquet.rotation.set(-0.12, 0.3, 0);
  buche.add(bouquet);

  /* perles dorées */
  const perles = new InstancedMesh(new SphereGeometry(0.022, 14, 10), orBrillant, 46);
  const tmp = new Object3D();
  for (let i = 0; i < 46; i++) {
    const x = (rnd() - 0.5) * (L - 0.3);
    const th = Math.PI / 2 + (rnd() - 0.5) * 1.5;
    tmp.position.copy(surDessus(R, x, th, 0.012));
    tmp.scale.setScalar(0.7 + rnd() * 0.7);
    tmp.updateMatrix();
    perles.setMatrixAt(i, tmp.matrix);
  }
  buche.add(perles);

  /* éclats de feuille d'or */
  const eclats = new InstancedMesh(new CircleGeometry(0.05, 5), orBrillant, 14);
  for (let i = 0; i < 14; i++) {
    const x = 0.1 + rnd() * 1.1;
    const th = Math.PI / 2 + (rnd() - 0.5) * 0.9;
    tmp.position.copy(surDessus(R, x, th, 0.01));
    tmp.lookAt(tmp.position.clone().add(new Vector3(0, Math.sin(th), Math.cos(th))));
    tmp.rotateZ(rnd() * 6);
    tmp.scale.set(0.6 + rnd(), 0.5 + rnd() * 0.6, 1);
    tmp.updateMatrix();
    eclats.setMatrixAt(i, tmp.matrix);
  }
  buche.add(eclats);

  /* champignons en meringue sur le plateau */
  const champignon = (x, z, s, rot) => {
    const g = new Group();
    const chapeau = new Mesh(new SphereGeometry(0.17, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), meringue);
    chapeau.scale.y = 0.62; chapeau.position.y = 0.17;
    const dessous = new Mesh(new CircleGeometry(0.17, 32), meringue);
    dessous.rotation.x = Math.PI / 2; dessous.position.y = 0.17;
    const pied = new Mesh(new CylinderGeometry(0.05, 0.068, 0.18, 20), meringue);
    pied.position.y = 0.09;
    g.add(chapeau, dessous, pied);
    g.scale.setScalar(s);
    g.position.set(x, sol, z);
    g.rotation.set(0, rot, 0.08);
    monde.add(g);
  };
  champignon(1.25, 0.72, 1, 0.3);
  champignon(0.88, 0.8, 0.72, 1.2);
  champignon(-1.45, -0.62, 0.8, 2);

  buche.position.y = 0;
  monde.position.y = -0.05;

  /* cadrage */
  const cadrer = () => {
    const l = boite.clientWidth || 600, h = boite.clientHeight || 600;
    renderer.setSize(l, h, false);
    camera.aspect = l / h;
    const recul = l < 480 ? 8.2 : 7.4;
    camera.position.set(0, 3.1, recul);
    camera.lookAt(0, -0.15, 0);
    camera.updateProjectionMatrix();
  };
  cadrer();
  new ResizeObserver(cadrer).observe(boite);

  /* interaction : glisser pour tourner, avec élan */
  const etat = { ry: 0.55, rx: 0, vy: 0, vx: 0, glisse: null, repos: 0 };
  canvas.addEventListener("pointerdown", (e) => {
    etat.glisse = { x: e.clientX, y: e.clientY, id: e.pointerId };
    try { canvas.setPointerCapture(e.pointerId); } catch { /* rien */ }
  });
  canvas.addEventListener("pointermove", (e) => {
    const g = etat.glisse;
    if (!g || g.id !== e.pointerId) return;
    const dx = e.clientX - g.x, dy = e.clientY - g.y;
    g.x = e.clientX; g.y = e.clientY;
    etat.vy = dx * 0.009; etat.vx = dy * 0.004;
    etat.ry += etat.vy;
    etat.rx = MathUtils.clamp(etat.rx + etat.vx, -0.25, 0.4);
    etat.repos = performance.now();
  });
  const lacher = () => { etat.glisse = null; etat.repos = performance.now(); };
  canvas.addEventListener("pointerup", lacher);
  canvas.addEventListener("pointercancel", lacher);

  let visible = false, depart = 0, avant = performance.now(), premier = true;
  let resoudre;
  const premiereImage = new Promise((r) => (resoudre = r));
  const boucle = (maintenant) => {
    if (!visible) return;
    const dt = Math.min(0.05, (maintenant - avant) / 1000);
    avant = maintenant;
    if (!depart) depart = maintenant;
    const age = (maintenant - depart) / 1000;
    if (!etat.glisse) {
      etat.ry += etat.vy; etat.vy *= 0.94;
      const libre = maintenant - etat.repos > 1800;
      if (libre) etat.ry += dt * 0.32;
      etat.rx += (0.12 - etat.rx) * 0.02;
    }
    const entree = 1 - Math.pow(1 - Math.min(age / 1.8, 1), 4);
    monde.rotation.y = etat.ry - (1 - entree) * 1.4;
    monde.rotation.x = etat.rx;
    monde.scale.setScalar(0.82 + 0.18 * entree);
    monde.position.y = -0.05 + Math.sin(age * 1.1) * 0.035;
    renderer.render(scene, camera);
    if (premier) { premier = false; resoudre(); }
    requestAnimationFrame(boucle);
  };
  new IntersectionObserver(([e]) => {
    const etaitVisible = visible;
    visible = e.isIntersecting;
    if (visible && !etaitVisible) { avant = performance.now(); requestAnimationFrame(boucle); }
  }, { rootMargin: "100px" }).observe(boite);

  /* première image rendue tout de suite (même hors écran), dans la pose de départ */
  monde.rotation.set(etat.rx, etat.ry - 1.4, 0);
  monde.scale.setScalar(0.82);
  renderer.render(scene, camera);
  if (!visible) resoudre();
  return premiereImage;
}
