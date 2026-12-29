/* APslicer : l'Atelier 3D de l'onglet Appareil (à partir de 2 imprimantes).
   Une pièce (bureau, garage ou hangar) dont la taille suit le nombre d'imprimantes, avec des meubles et les
   imprimantes posées dessus. Tout se fait directement en 3D :
     - mode normal : on tourne autour, on clique une imprimante pour sa fiche (état, caméra, Ouvrir, Pause…) ;
     - mode « Aménager » : on ajoute des meubles, on attrape un objet et on le fait glisser ; il s'aimante sur
       un quadrillage et se pose sur le sol, un bureau, une table ou l'étage d'une étagère (pas de chevauchement :
       l'objet devient rouge et revient à sa place). Boutons pour tourner et pour avancer au millimètre près.
   Les imprimantes sont dessinées ici (aucun modèle téléchargé) avec 4 silhouettes : ouverte, fermée, avec
   boîte de bobines (AMS, CFS…) et plusieurs têtes. La tête bouge seulement pendant l'impression.
   L'aménagement reste sur cet ordinateur (localStorage « aps_atelier »).
   Utilise de la page : liste, visibles(), retirees, garderRetirees(), remplirFiche(), connecter(), dire(), dessiner(). */

var COUL = { libre: "#ffffff", impression: "#3d8bff", fini: "#3ccf6e", pause: "#ffd21f", filament: "#c15cff", alerte: "#ff8a1a", horsligne: "#8a8a8a", erreur: "#ff4d4f", inconnu: "#cfcfcf" };
var choisie = null;

var TA = apsTexte({
  amenager: "\u270e Am\u00e9nager", fini: "\u2713 Terminer", piece: "La pi\u00e8ce", typePiece: { bureau: "Bureau", garage: "Garage", hangar: "Hangar" },
  nb: "Imprimantes pr\u00e9vues", longueur: "Longueur (cm)", largeur: "Largeur (cm)", ranger: "Tout ranger automatiquement",
  ajouter: "Ajouter", meubles: { bureau: "Bureau", table: "Table", etabli: "\u00c9tabli", etagere: "\u00c9tag\u00e8re", armoire: "Armoire", chaise: "Chaise", plante: "Plante", pc: "\u00c9cran + clavier", tour: "Tour de PC", poster: "Poster", tabouret: "Tabouret", bobines: "Bo\u00eete de bobines", lampe: "Lampe" },
  visite: "\u{1F441} Visite", visiteFin: "\u2715 Quitter la visite", aideVisite: "Z/W ou \u2191 : avancer \u00b7 S ou \u2193 : reculer \u00b7 Q/A, D : de c\u00f4t\u00e9 \u00b7 glisser la souris : regarder \u00b7 clic sur une imprimante : sa fiche \u00b7 \u00c9chap : quitter",
  agrandir: "Agrandir la pi\u00e8ce",
  menuDeplacer: "D\u00e9placer", menuRedim: "Redimensionner (poign\u00e9es)", menuBasculer: "Basculer", menuRotLibre: "Rotation", menuAjoutImp: "Ajouter une imprimante ici",
  choisirImp: "Quelle imprimante ?", nomImp: "Nom affich\u00e9", poser: "Poser ici", nouvelle: "Une nouvelle imprimante (la connecter)", annuler: "Annuler",
  selection: "Objet choisi", aucune: "Cliquez un objet pour le choisir, puis faites-le glisser.", tourner: "Tourner", deplacer: "D\u00e9placer",
  pas: "Pas", dimL: "Largeur (cm)", dimP: "Profondeur (cm)", dimH: "Hauteur (cm)", etages: "\u00c9tages", dupliquer: "Dupliquer", supprimer: "Supprimer",
  imprimante: "Imprimante", place: "Pas de place ici", aide: "Clic gauche + glisser : tourner \u00b7 molette : zoom \u00b7 clic droit + glisser : d\u00e9placer la vue \u00b7 clic sur une imprimante : sa fiche",
  aideEdit: "Clic sur un objet : le choisir \u00b7 glisser l'objet : le d\u00e9placer (il s'aimante) \u00b7 Suppr : supprimer \u00b7 fl\u00e8ches du clavier : d\u00e9placer finement \u00b7 R : tourner",
  bienvenue: "Votre atelier", bienvenueTexte: "Choisissez le type de pi\u00e8ce et le nombre d'imprimantes : APslicer pr\u00e9pare une pi\u00e8ce \u00e0 la bonne taille. Vous pourrez tout d\u00e9placer ensuite.",
  creer: "Cr\u00e9er mon atelier", confRanger: "Ranger automatiquement ? Les meubles ajout\u00e9s \u00e0 la main seront remplac\u00e9s.", ajout: "+ Connecter une imprimante",
  retirer: "Retirer de l'atelier", fermer: "Fermer", remettre: "Afficher les imprimantes retir\u00e9es"
}, {
  amenager: "\u270e Arrange", fini: "\u2713 Done", piece: "The room", typePiece: { bureau: "Office", garage: "Garage", hangar: "Warehouse" },
  nb: "Planned printers", longueur: "Length (cm)", largeur: "Width (cm)", ranger: "Arrange everything automatically",
  ajouter: "Add", meubles: { bureau: "Desk", table: "Table", etabli: "Workbench", etagere: "Shelf", armoire: "Cabinet", chaise: "Chair", plante: "Plant", pc: "Screen + keyboard", tour: "PC tower", poster: "Poster", tabouret: "Stool", bobines: "Spool box", lampe: "Lamp" },
  visite: "\u{1F441} Walk", visiteFin: "\u2715 Stop walking", aideVisite: "W or \u2191: forward \u00b7 S or \u2193: back \u00b7 A, D: sideways \u00b7 drag the mouse: look \u00b7 click a printer: its card \u00b7 Esc: stop",
  agrandir: "Enlarge the room",
  menuDeplacer: "Move", menuRedim: "Resize (handles)", menuBasculer: "Tilt", menuRotLibre: "Rotation", menuAjoutImp: "Add a printer here",
  choisirImp: "Which printer?", nomImp: "Displayed name", poser: "Place here", nouvelle: "A new printer (connect it)", annuler: "Cancel",
  selection: "Selected item", aucune: "Click an item to select it, then drag it.", tourner: "Rotate", deplacer: "Move",
  pas: "Step", dimL: "Width (cm)", dimP: "Depth (cm)", dimH: "Height (cm)", etages: "Levels", dupliquer: "Duplicate", supprimer: "Delete",
  imprimante: "Printer", place: "No room here", aide: "Left drag: rotate \u00b7 wheel: zoom \u00b7 right drag: pan \u00b7 click a printer: its card",
  aideEdit: "Click an item: select it \u00b7 drag it: move it (it snaps) \u00b7 Del: delete \u00b7 arrow keys: fine move \u00b7 R: rotate",
  bienvenue: "Your workshop", bienvenueTexte: "Pick the kind of room and how many printers: APslicer prepares a room of the right size. You can move everything afterwards.",
  creer: "Create my workshop", confRanger: "Arrange automatically? Furniture you added will be replaced.", ajout: "+ Connect a printer",
  retirer: "Remove from the workshop", fermer: "Close", remettre: "Show removed printers"
});

/* ---------- l'aménagement (en cm, x = largeur de la pièce, y = profondeur, z = hauteur) ---------- */
var MEUBLES = {
  bureau:  { l: 140, p: 70, h: 75 },  table: { l: 120, p: 80, h: 75 }, etabli: { l: 180, p: 70, h: 90 },
  etagere: { l: 120, p: 60, h: 185, etages: 3 }, armoire: { l: 100, p: 50, h: 100 }, chaise: { l: 50, p: 50, h: 90 },
  imprimante: { l: 50, p: 50, h: 50 }, plante: { l: 55, p: 55, h: 140 }, pc: { l: 62, p: 45, h: 48 }, tour: { l: 22, p: 46, h: 48 },
  poster: { l: 60, p: 2, h: 85 }, tabouret: { l: 40, p: 40, h: 65 }, bobines: { l: 45, p: 30, h: 25 }, lampe: { l: 20, p: 20, h: 45 }
};
var SUR_SOL_SEULEMENT = { bureau: 1, table: 1, etabli: 1, etagere: 1, armoire: 1, chaise: 1, plante: 1, tabouret: 1 };
var SUR_MEUBLE = { pc: 1, lampe: 1 };   // posés de préférence sur un bureau ou une table
var PIECES = { bureau: { l: 420, p: 360 }, garage: { l: 550, p: 450 }, hangar: { l: 900, p: 700 } };
var amenagement = null;
try { var a0 = JSON.parse(localStorage.getItem("aps_atelier") || "null"); if (a0 && a0.piece && Array.isArray(a0.objets)) amenagement = a0; } catch (e) {}
function garderAmenagement() { try { localStorage.setItem("aps_atelier", JSON.stringify(amenagement)); } catch (e) {} }
function nouvelId() { return "o" + Date.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36); }
function trouver(id) { for (var k = 0; k < amenagement.objets.length; k++) if (amenagement.objets[k].id === id) return amenagement.objets[k]; return null; }

// Emprise au sol d'un objet tourné : rectangle aligné qui l'enveloppe (exact pour les quarts de tour).
function emprise(o) {
  var r = o.rot * Math.PI / 180, c = Math.abs(Math.cos(r)), s = Math.abs(Math.sin(r));
  return { x0: o.x - (o.l * c + o.p * s) / 2, x1: o.x + (o.l * c + o.p * s) / 2, y0: o.y - (o.l * s + o.p * c) / 2, y1: o.y + (o.l * s + o.p * c) / 2 };
}
function chevauche(a, b) { return a.x0 < b.x1 - 0.5 && b.x0 < a.x1 - 0.5 && a.y0 < b.y1 - 0.5 && b.y0 < a.y1 - 0.5; }
// Les surfaces où l'on peut poser : le sol, le dessus des bureaux/tables/établis/armoires, chaque étage des étagères.
function hauteurEtage(m, k) { var n = Math.max(1, m.etages || 1); return 4 + k * ((m.h - 4) / n); }
function surfaces() {
  var L = [{ id: "sol", z: 0, x0: 0, x1: amenagement.piece.l, y0: 0, y1: amenagement.piece.p }];
  amenagement.objets.forEach(function (m) {
    if ({ chaise: 1, imprimante: 1, plante: 1, pc: 1, tour: 1, poster: 1, tabouret: 1, lampe: 1 }[m.type]) return;
    var e = emprise(m), base = m.z || 0;
    if (m.type === "etagere") for (var k = 0; k < (m.etages || 1); k++) L.push({ id: m.id + ":" + k, meuble: m, niveau: k, z: base + hauteurEtage(m, k) + 3, x0: e.x0 + 4, x1: e.x1 - 4, y0: e.y0 + 3, y1: e.y1 - 3 });
    else L.push({ id: m.id + ":0", meuble: m, niveau: 0, z: base + m.h, x0: e.x0, x1: e.x1, y0: e.y0, y1: e.y1 });
  });
  return L;
}
function surfaceDe(o) { var id = o.sur || "sol"; var l = surfaces(); for (var k = 0; k < l.length; k++) if (l[k].id === id) return l[k]; return l[0]; }
// Libre ? (même surface, pas de chevauchement ; un meuble ne peut pas recouvrir ce qui est posé ailleurs au sol)
function libre(o, ignorer) {
  var e = emprise(o), sur = o.sur || "sol", affiche = o.type === "poster";
  return amenagement.objets.every(function (x) {
    if (x === o || x.id === ignorer || (x.type === "poster") !== affiche) return true;
    if (!affiche && (x.sur || "sol") !== sur) return true;
    if (affiche) return Math.abs(x.x - o.x) >= (x.l + o.l) / 2 || Math.abs(x.z - o.z) >= (x.h + o.h) / 2;
    if (x.sur && x.sur.split(":")[0] === o.id) return true;
    return !chevauche(e, emprise(x));
  });
}
function dansSurface(o, s) { var e = emprise(o); return e.x0 >= s.x0 - 0.5 && e.x1 <= s.x1 + 0.5 && e.y0 >= s.y0 - 0.5 && e.y1 <= s.y1 + 0.5; }
function borner(o, s) {
  var e = emprise(o), w = e.x1 - e.x0, d = e.y1 - e.y0;
  o.x = Math.min(s.x1 - w / 2, Math.max(s.x0 + w / 2, o.x)); o.y = Math.min(s.y1 - d / 2, Math.max(s.y0 + d / 2, o.y));
}
// Cherche une place libre sur une surface (balayage de gauche à droite, de l'arrière vers l'avant).
function placerSur(o, s, pas) {
  pas = pas || 5; o.sur = s.id === "sol" ? null : s.id; o.z = s.z;
  var e = emprise(o), w = e.x1 - e.x0, d = e.y1 - e.y0;
  for (var y = s.y0 + d / 2; y <= s.y1 - d / 2 + 0.01; y += pas)
    for (var x = s.x0 + w / 2; x <= s.x1 - w / 2 + 0.01; x += pas) { o.x = x; o.y = y; if (libre(o)) return true; }
  return false;
}

// Un atelier prêt à l'emploi, à la taille du nombre d'imprimantes : étagères le long des murs (rangées dans un
// hangar), un bureau et sa chaise devant, sans chevauchement.
function genererAmenagement(type, nb) {
  nb = Math.max(1, nb | 0);
  var et = MEUBLES.etagere, parEtagere = 2 * et.etages, nbEt = Math.ceil(nb / parEtagere);
  var piece = { type: type, l: PIECES[type].l, p: PIECES[type].p };
  var parRangee = type === "hangar" ? Math.max(2, Math.ceil(Math.sqrt(nbEt * 1.5))) : nbEt;
  var rangees = Math.ceil(nbEt / parRangee);
  piece.l = Math.max(piece.l, 40 + Math.min(nbEt, parRangee) * (et.l + 10) + (type === "hangar" ? 0 : 200));
  piece.p = Math.max(piece.p, 40 + rangees * et.p + (rangees - 1) * 120 + 220);
  amenagement = { piece: piece, objets: [] };
  var k = 0;
  for (var r = 0; r < rangees; r++) for (var c = 0; c < parRangee && k < nbEt; c++, k++) {
    var m = { id: nouvelId(), type: "etagere", l: et.l, p: et.p, h: et.h, etages: et.etages, rot: 0, z: 0, sur: null,
              x: 30 + c * (et.l + 10) + et.l / 2, y: 20 + et.p / 2 + r * (et.p + 120) };
    amenagement.objets.push(m);
  }
  var b = { id: nouvelId(), type: "bureau", l: 140, p: 70, h: 75, rot: 0, z: 0, sur: null };
  if (placerSurCoin(b)) {
    amenagement.objets.push(b);
    var ch = { id: nouvelId(), type: "chaise", l: 50, p: 50, h: 90, rot: 0, z: 0, sur: null, x: b.x, y: b.y + b.p / 2 + 35 };
    if (ch.y + 25 <= piece.p && libre(ch)) amenagement.objets.push(ch);
  }
  rangerImprimantes(true);
  garderAmenagement();
}
function placerSurCoin(b) { // le bureau dans le coin avant droit
  var P = amenagement.piece; b.x = P.l - 20 - b.l / 2; b.y = P.p - 90 - b.p / 2;
  if (libre(b)) return true;
  return placerSur(b, surfaces()[0], 10);
}
// Pose sur les étagères les imprimantes qui ne sont pas encore dans l'atelier (le reste du temps, on n'y touche pas).
function rangerImprimantes(toutes) {
  var deja = {};
  amenagement.objets.forEach(function (o) { if (o.type === "imprimante") deja[o.base] = o; });
  visibles().forEach(function (i) {
    if (deja[i.base] && !toutes) return;
    var o = deja[i.base] || { id: nouvelId(), type: "imprimante", base: i.base, l: 50, p: 50, h: 50, rot: 0, z: 0, sur: null, x: 0, y: 0 };
    if (!deja[i.base]) amenagement.objets.push(o);
    var ok = surfaces().filter(function (s) { return s.meuble && s.meuble.type === "etagere"; }).some(function (s) { return placerSur(o, s, 5); })
          || surfaces().filter(function (s) { return s.meuble && s.meuble.type !== "etagere"; }).some(function (s) { return placerSur(o, s, 5); })
          || placerSur(o, surfaces()[0], 10);
    if (!ok) { o.x = 25; o.y = 25; o.sur = null; o.z = 0; }
    deja[i.base] = o;
  });
}

/* ---------- la scène ---------- */
var scene, camera, rendu, lampe, racine, vues = {}, angle = { t: 0.5, p: 1.05, d: 16 }, cible, horloge = 0, anime = false;
var edition = false, selection = null, quadrillage = null, contourSurface = null, pasFin = 1;
var K = 2.6 / 100; // unités 3D par cm (une imprimante de 50 cm fait 1,3 unité)

var texCache = {};
function texture(nom, rep) {
  var cle = nom + "|" + rep; if (texCache[cle]) return texCache[cle];
  var c = document.createElement("canvas"); c.width = c.height = 512; var g = c.getContext("2d");
  function bruit(n, a, b) { for (var k = 0; k < n; k++) { g.fillStyle = "rgba(" + a + "," + (Math.random() * b).toFixed(3) + ")"; g.fillRect(Math.random() * 512, Math.random() * 512, 1 + Math.random() * 2, 1 + Math.random() * 2); } }
  if (nom === "parquet") {
    for (var r = 0; r < 8; r++) { var dec = (r % 2) * 160; for (var k = -1; k < 3; k++) {
      var t = 128 + Math.floor(Math.random() * 34); g.fillStyle = "rgb(" + t + "," + Math.floor(t * 0.74) + "," + Math.floor(t * 0.52) + ")";
      g.fillRect(k * 320 + dec, r * 64, 318, 62);
      for (var l = 0; l < 6; l++) { g.strokeStyle = "rgba(60,35,15,0.16)"; g.beginPath(); var y = r * 64 + 6 + Math.random() * 50; g.moveTo(k * 320 + dec, y); g.bezierCurveTo(k * 320 + dec + 100, y + 4, k * 320 + dec + 200, y - 4, k * 320 + dec + 318, y + 2); g.stroke(); }
    } }
    bruit(3000, "40,25,10", 0.12);
  } else if (nom === "bois") {
    g.fillStyle = "#7a5b3e"; g.fillRect(0, 0, 512, 512);
    for (var l = 0; l < 70; l++) { g.strokeStyle = "rgba(40,25,12," + (0.06 + Math.random() * 0.12) + ")"; g.lineWidth = 1 + Math.random() * 2; g.beginPath(); var y = Math.random() * 512; g.moveTo(0, y); g.bezierCurveTo(170, y + 8, 340, y - 8, 512, y + 3); g.stroke(); }
  } else if (nom === "mur") {
    g.fillStyle = "#cfcac1"; g.fillRect(0, 0, 512, 512); bruit(6000, "90,85,80", 0.1);
  } else if (nom === "pei") { // plateau texturé doré
    g.fillStyle = "#b08a3e"; g.fillRect(0, 0, 512, 512); bruit(20000, "70,50,10", 0.35); bruit(9000, "250,220,150", 0.25);
  } else { // béton
    g.fillStyle = "#6a6a68"; g.fillRect(0, 0, 512, 512); bruit(9000, "30,30,30", 0.22); bruit(4000, "200,200,200", 0.07);
  }
  var tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(rep, rep); tx.encoding = THREE.sRGBEncoding; tx.anisotropy = 4;
  // une vraie image (img/atelier/textures.js, faite pour APslicer) remplace le dessin si elle existe ;
  // elle est rangée dans la page (data:) car une page locale ne peut pas lire d'images à côté d'elle pour la 3D
  var vraie = window.APS_TEXTURES && window.APS_TEXTURES[nom];
  if (vraie) { var im = new Image(); im.onload = function () { tx.image = im; tx.needsUpdate = true; if (rendu) rendre(); }; im.src = vraie; }
  texCache[cle] = tx; return tx;
}

// Boîte aux arêtes arrondies (aspect moins « jouet » que des cubes nets).
var geoCache = {};
function boiteRonde(w, h, d, r) {
  var cle = [w, h, d, r].map(function (v) { return v.toFixed(3); }).join("|"); if (geoCache[cle]) return geoCache[cle];
  r = Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001);
  if (r <= 0.002) return (geoCache[cle] = new THREE.BoxGeometry(w, h, d));
  var s = new THREE.Shape(), x = -w / 2 + r, y = -h / 2 + r, ww = w - 2 * r, hh = h - 2 * r;
  s.moveTo(x, y - r); s.lineTo(x + ww, y - r); s.quadraticCurveTo(x + ww + r, y - r, x + ww + r, y); s.lineTo(x + ww + r, y + hh);
  s.quadraticCurveTo(x + ww + r, y + hh + r, x + ww, y + hh + r); s.lineTo(x, y + hh + r); s.quadraticCurveTo(x - r, y + hh + r, x - r, y + hh);
  s.lineTo(x - r, y); s.quadraticCurveTo(x - r, y - r, x, y - r);
  var g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: 0, bevelSegments: 3, curveSegments: 4 });
  g.translate(0, 0, -(d - 2 * r) / 2);
  return (geoCache[cle] = g);
}
function mat(c, rough, metal, extra) { var m = new THREE.MeshStandardMaterial({ color: c, roughness: rough == null ? 0.6 : rough, metalness: metal || 0, envMapIntensity: (metal || 0) > 0.4 ? 0.9 : 0.45 }); if (extra) for (var k in extra) m[k] = extra[k]; return m; }
function piece3D(g, geo, m, x, y, z) { var b = new THREE.Mesh(geo, m); b.position.set(x, y, z); b.castShadow = true; b.receiveShadow = true; g.add(b); return b; }

/* ---------- imprimantes : 4 silhouettes ---------- */
function silhouette(nom) {
  var n = (nom || "").toLowerCase();
  if (/\b(ams|cfs|mmu\d?|combo|ace pro|multi.?colou?r)\b/.test(n)) return "couleurs";
  if (/\b(xl|idex|toolchanger|tool changer|stealthchanger|tapchanger|h2d|cr-x|crx|dual|tenlog|sv04|j1|snapmaker u1)\b/.test(n)) return "tetes";
  if (/\b(k1|k1c|k1 max|k1se|k2|x1|x1c|x1e|p1s|p2s|h2s|qidi|x-plus|x-max|q1|plus4|voron 2|trident|v2\.4|core one|centauri|adventurer|ad5m pro|raise3d|ultimaker s)\b/.test(n)) return "fermee";
  return "ouverte";
}
var M = null;
function materiaux() {
  if (M) return M;
  M = { coque: mat(0x2b2e33, 0.55, 0.15), coque2: mat(0x1f2124, 0.6, 0.1), alu: mat(0xc4c8cd, 0.3, 0.85), rail: mat(0x8d939a, 0.25, 0.9),
        noir: mat(0x141516, 0.5, 0.2), vitre: mat(0xaac4d6, 0.05, 0.1, { transparent: true, opacity: 0.16, depthWrite: false }),
        pei: new THREE.MeshStandardMaterial({ map: texture("pei", 1), roughness: 0.55, metalness: 0.4 }), orange: mat(0xE8590C, 0.45, 0.1),
        ecran: new THREE.MeshStandardMaterial({ color: 0x0b0f14, emissive: 0x2c6aa8, emissiveIntensity: 0.55, roughness: 0.3 }),
        lumiere: new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff2d6, emissiveIntensity: 0.9 }) };
  return M;
}
function bobine(g, couleur, x, y, z, axeX) {
  var c = new THREE.Group();
  var fil = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.1, 32), mat(couleur, 0.5)); fil.castShadow = true;
  var f1 = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.21, 0.012, 32), mat(0x202020, 0.6)); f1.position.y = 0.056;
  var f2 = f1.clone(); f2.position.y = -0.056;
  var axe = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.13, 16), mat(0x101010, 0.6));
  c.add(fil); c.add(f1); c.add(f2); c.add(axe);
  if (axeX) c.rotation.z = Math.PI / 2; else c.rotation.x = Math.PI / 2;
  c.position.set(x, y, z); g.add(c); return c;
}
function tete3D(g, m, couleurAccent) {
  var t = new THREE.Group();
  piece3D(t, boiteRonde(0.2, 0.22, 0.17, 0.03), m.noir, 0, 0, 0);
  piece3D(t, boiteRonde(0.21, 0.05, 0.03, 0.01), couleurAccent || m.orange, 0, 0.06, 0.09);
  var ventilo = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.01, 24), mat(0x2a2a2a, 0.4));
  ventilo.rotation.x = Math.PI / 2; ventilo.position.set(0, -0.02, 0.09); t.add(ventilo);
  var buse = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.05, 12), mat(0xd9a441, 0.3, 0.9)); buse.rotation.x = Math.PI; buse.position.y = -0.135; t.add(buse);
  g.add(t); return t;
}
function imprimante3D(nom) {
  var forme = silhouette(nom), m = materiaux(), g = new THREE.Group(), tetes = [], portique, hautPiece, hautTotal;
  if (forme === "ouverte") {
    // socle, plateau qui avance/recule, deux montants en profilé, portique, écran, bobine sur le dessus
    piece3D(g, boiteRonde(1.2, 0.16, 0.95, 0.04), m.coque, 0, 0.08, 0);
    piece3D(g, new THREE.BoxGeometry(0.06, 0.02, 0.9), m.rail, -0.2, 0.17, 0); piece3D(g, new THREE.BoxGeometry(0.06, 0.02, 0.9), m.rail, 0.2, 0.17, 0);
    piece3D(g, boiteRonde(0.92, 0.035, 0.86, 0.012), m.pei, 0, 0.2, 0.03);
    [-0.56, 0.56].forEach(function (x) { piece3D(g, new THREE.BoxGeometry(0.08, 1.3, 0.08), m.alu, x, 0.8, -0.12); piece3D(g, new THREE.BoxGeometry(0.012, 1.3, 0.082), m.noir, x, 0.8, -0.12); });
    piece3D(g, new THREE.BoxGeometry(1.2, 0.08, 0.08), m.alu, 0, 1.44, -0.12);
    portique = piece3D(g, new THREE.BoxGeometry(1.12, 0.07, 0.07), m.alu, 0, 0.62, -0.12);
    var t = tete3D(g, m); t.position.set(0, 0.58, -0.02); tetes.push(t);
    var ecran = piece3D(g, boiteRonde(0.32, 0.2, 0.05, 0.015), m.coque2, 0.4, 0.27, 0.5); ecran.rotation.x = -0.35;
    piece3D(g, new THREE.PlaneGeometry(0.26, 0.15), m.ecran, 0.4, 0.27, 0.53).rotation.x = -0.35;
    piece3D(g, new THREE.BoxGeometry(0.2, 0.04, 0.04), m.noir, 0.68, 1.1, -0.12);   // porte-bobine sur le côté
    bobine(g, 0x3ccf6e, 0.8, 1.1, -0.12, true);
    hautPiece = 0.22; hautTotal = 1.5;
  } else {
    // caisson : coque arrondie, porte et toit vitrés, éclairage intérieur, plateau qui descend, portique en haut
    var H = 1.4, W = 1.24, D = 1.14;
    piece3D(g, boiteRonde(W, 0.2, D, 0.05), m.coque, 0, 0.1, 0);
    piece3D(g, boiteRonde(W, 0.12, D, 0.05), m.coque, 0, H - 0.06, 0);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { piece3D(g, boiteRonde(0.08, H - 0.2, 0.08, 0.03), m.coque, c[0] * (W / 2 - 0.04), H / 2, c[1] * (D / 2 - 0.04)); });
    piece3D(g, new THREE.BoxGeometry(W - 0.1, H - 0.3, 0.03), m.coque2, 0, H / 2, -D / 2 + 0.03);
    [-1, 1].forEach(function (c) { piece3D(g, new THREE.BoxGeometry(0.02, H - 0.3, D - 0.12), forme === "tetes" ? m.coque2 : m.vitre, c * (W / 2 - 0.03), H / 2, 0); });
    var porte = piece3D(g, new THREE.BoxGeometry(W - 0.12, H - 0.32, 0.02), m.vitre, 0, H / 2 + 0.01, D / 2 - 0.02); porte.castShadow = false;
    piece3D(g, new THREE.BoxGeometry(0.03, 0.3, 0.03), m.alu, W / 2 - 0.14, H / 2, D / 2);  // poignée
    piece3D(g, new THREE.BoxGeometry(W - 0.2, 0.015, 0.03), m.lumiere, 0, H - 0.14, 0.3);  // bande LED intérieure
    piece3D(g, boiteRonde(0.3, 0.14, 0.02, 0.01), m.ecran, -W / 2 + 0.24, 0.1, D / 2 + 0.005);
    piece3D(g, boiteRonde(0.9, 0.035, 0.84, 0.012), m.pei, 0, 0.42, 0);
    piece3D(g, new THREE.BoxGeometry(0.03, 0.9, 0.03), m.rail, -0.42, 0.75, -0.45); piece3D(g, new THREE.BoxGeometry(0.03, 0.9, 0.03), m.rail, 0.42, 0.75, -0.45);
    portique = piece3D(g, new THREE.BoxGeometry(W - 0.16, 0.05, 0.05), m.rail, 0, H - 0.27, 0);
    piece3D(g, new THREE.BoxGeometry(0.05, 0.05, D - 0.16), m.rail, -W / 2 + 0.1, H - 0.27, 0); piece3D(g, new THREE.BoxGeometry(0.05, 0.05, D - 0.16), m.rail, W / 2 - 0.1, H - 0.27, 0);
    if (forme === "tetes") {
      var t1 = tete3D(g, m); t1.position.set(-0.15, H - 0.4, 0.02); tetes.push(t1);
      [-0.42, -0.14, 0.14, 0.42].forEach(function (x, k) { var t2 = tete3D(g, m, mat([0x3d8bff, 0x3ccf6e, 0xf0f0f0, 0xe0b400][k], 0.45)); t2.position.set(x, H - 0.42, -D / 2 + 0.16); t2.scale.setScalar(0.8); });
    } else { var t3 = tete3D(g, m); t3.position.set(0, H - 0.4, 0.02); tetes.push(t3); }
    hautTotal = H;
    if (forme === "couleurs") { // boîte de bobines sur le toit, couvercle fumé
      piece3D(g, boiteRonde(W - 0.04, 0.34, 0.8, 0.05), m.coque, 0, H + 0.17, 0);
      piece3D(g, boiteRonde(W - 0.1, 0.06, 0.74, 0.03), mat(0x30363d, 0.1, 0.2, { transparent: true, opacity: 0.55 }), 0, H + 0.37, 0);
      [0xE8590C, 0x3d8bff, 0x3ccf6e, 0xf2f2f2].forEach(function (c, k) { bobine(g, c, -0.42 + k * 0.28, H + 0.25, 0.04, false); });
      hautTotal = H + 0.4;
    } else if (forme !== "tetes") bobine(g, 0x3ccf6e, 0, H / 2 + 0.1, -D / 2 - 0.13, false); // bobine à l'arrière
    hautPiece = 0.44;
  }
  var piece = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 1, 28), mat(0x3d8bff, 0.5));
  piece.position.set(0, hautPiece, 0.05); piece.scale.y = 0.001; piece.castShadow = true; g.add(piece);
  var led = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 1.2 }));
  led.position.set(forme === "ouverte" ? -0.5 : -0.52, forme === "ouverte" ? 0.12 : 0.24, forme === "ouverte" ? 0.48 : 0.58); g.add(led);
  var cible3 = new THREE.Mesh(new THREE.BoxGeometry(1.3, hautTotal, 1.2), new THREE.MeshBasicMaterial({ visible: false })); cible3.position.y = hautTotal / 2; g.add(cible3);
  return { groupe: g, tete: tetes[0], portique: portique, piece: piece, led: led, forme: forme, base0: hautPiece, cible: cible3, hauteur: hautTotal };
}

/* ---------- meubles ---------- */
function meuble3D(o) {
  var g = new THREE.Group(), L = o.l * K, P = o.p * K, H = o.h * K;
  var bois = new THREE.MeshStandardMaterial({ color: 0xffffff, map: texture("bois", 1), roughness: 0.65 });
  var metal = mat(0x2d3036, 0.45, 0.7), pieds = mat(0x1c1d20, 0.5, 0.6);
  function pieds4(h, ep) { [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { piece3D(g, new THREE.BoxGeometry(ep, h, ep), pieds, c[0] * (L / 2 - ep), h / 2, c[1] * (P / 2 - ep)); }); }
  if (o.type === "bureau" || o.type === "table" || o.type === "etabli") {
    piece3D(g, boiteRonde(L, 0.08, P, 0.02), o.type === "etabli" ? mat(0x5c4a36, 0.8) : bois, 0, H - 0.04, 0);
    pieds4(H - 0.08, 0.07);
    if (o.type === "bureau") piece3D(g, new THREE.BoxGeometry(L - 0.3, 0.4, 0.03), pieds, 0, H - 0.3, -P / 2 + 0.1);   // voile de fond
    if (o.type === "etabli") piece3D(g, new THREE.BoxGeometry(L - 0.2, 0.04, P - 0.2), mat(0x3a2e22, 0.8), 0, 0.35, 0); // étagère basse
  } else if (o.type === "etagere") {
    var n = Math.max(1, o.etages || 1);
    for (var k = 0; k <= n; k++) piece3D(g, new THREE.BoxGeometry(L, 0.05, P), metal, 0, Math.min(H, hauteurEtage(o, k) * K), 0);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { piece3D(g, new THREE.BoxGeometry(0.07, H, 0.07), metal, c[0] * (L / 2 - 0.035), H / 2, c[1] * (P / 2 - 0.035)); });
  } else if (o.type === "armoire") {
    piece3D(g, boiteRonde(L, H, P, 0.02), mat(0x3b3f46, 0.5, 0.3), 0, H / 2, 0);
    piece3D(g, new THREE.BoxGeometry(0.005, H - 0.1, 0.01), pieds, 0, H / 2, P / 2 + 0.005);
    [-0.06, 0.06].forEach(function (x) { piece3D(g, new THREE.BoxGeometry(0.02, 0.2, 0.03), mat(0xbfc3c8, 0.3, 0.8), x, H / 2, P / 2 + 0.02); });
  } else if (o.type === "chaise") {
    var assise = Math.max(0.3, H * 0.5);                          // assise à mi-hauteur : suit la taille de la chaise
    piece3D(g, boiteRonde(L * 0.9, 0.08, P * 0.9, 0.03), mat(0x141518, 0.95), 0, assise, 0);
    piece3D(g, boiteRonde(L * 0.85, H - assise - 0.05, 0.07, 0.03), mat(0x141518, 0.95), 0, assise + (H - assise) / 2, P * 0.42);  // dossier côté opposé au bureau
    piece3D(g, new THREE.CylinderGeometry(0.04, 0.04, assise - 0.1, 12), pieds, 0, (assise - 0.1) / 2 + 0.08, 0);
    for (var b = 0; b < 5; b++) { var bras = piece3D(g, new THREE.BoxGeometry(0.04, 0.03, P * 0.45), pieds, 0, 0.06, 0); bras.rotation.y = b * Math.PI * 2 / 5; bras.translateZ(P * 0.2); }
  } else if (o.type === "plante") {
    // grande plante d'intérieur : pot en terre cuite, tiges, feuilles longues retombantes
    var R = Math.min(L, P);
    piece3D(g, new THREE.CylinderGeometry(R * 0.36, R * 0.27, H * 0.26, 28), mat(0xb5653a, 0.8), 0, H * 0.13, 0);
    piece3D(g, new THREE.TorusGeometry(R * 0.36, 0.025, 8, 28), mat(0xa85a33, 0.8), 0, H * 0.26, 0).rotation.x = Math.PI / 2;
    piece3D(g, new THREE.CylinderGeometry(R * 0.34, R * 0.34, 0.02, 24), mat(0x3b2a1c, 1), 0, H * 0.255, 0);
    var verts = [mat(0x24561f, 0.85), mat(0x1b4418, 0.85), mat(0x2f6a28, 0.85)];
    for (var t = 0; t < 9; t++) {
      var ang = t * 0.7 + 0.3, haut = H * (0.55 + 0.4 * ((t * 5) % 9) / 9), pied = new THREE.Vector3(0, H * 0.26, 0);
      var bout = new THREE.Vector3(Math.cos(ang * 2.1) * R * 0.25, haut, Math.sin(ang * 2.1) * R * 0.25);
      var tige = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.018, pied.distanceTo(bout), 6), mat(0x4d6b2e, 0.8));
      tige.position.copy(pied.clone().add(bout).multiplyScalar(0.5)); tige.lookAt(bout); tige.rotateX(Math.PI / 2); g.add(tige);
      for (var f = 0; f < 3; f++) {
        var feuille = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 6), verts[(t + f) % 3]); feuille.castShadow = true;
        feuille.scale.set(0.09, 0.012, 0.32); var dir = ang * 2.1 + (f - 1) * 0.8;
        feuille.position.set(bout.x + Math.cos(dir) * 0.2, bout.y - 0.04 - f * 0.03, bout.z + Math.sin(dir) * 0.2);
        feuille.rotation.set(0.35, -dir + Math.PI / 2, 0.25); g.add(feuille);
      }
    }
  } else if (o.type === "pc") {
    // écran fin sur pied, clavier avec ses touches, souris et tapis ; l'écran montre APslicer (animé, avec le curseur)
    var eL = Math.min(L * 0.95, 0.62 * 2.6 * 0.95), eH = eL * 0.58, socleY = 0.02;
    var noirMat = mat(0x0f1012, 0.35, 0.4), gris = mat(0x2a2c30, 0.45, 0.6);
    piece3D(g, boiteRonde(0.34, 0.015, 0.22, 0.01), gris, 0, socleY, -P * 0.28);
    var pied = piece3D(g, boiteRonde(0.06, H * 0.42, 0.03, 0.01), gris, 0, H * 0.27, -P * 0.33); pied.rotation.x = -0.12;
    piece3D(g, boiteRonde(eL, eH, 0.035, 0.012), noirMat, 0, H - eH / 2, -P * 0.3);
    var dalle = new THREE.Mesh(new THREE.PlaneGeometry(eL - 0.025, eH - 0.025), new THREE.MeshBasicMaterial({ map: ecranApslicer() }));
    dalle.position.set(0, H - eH / 2, -P * 0.3 + 0.0185); g.add(dalle);
    piece3D(g, boiteRonde(L * 0.95, 0.006, P * 0.55, 0.004), mat(0x23252b, 0.9), 0, 0.003, P * 0.18);    // tapis de bureau
    var kL = Math.min(L * 0.62, 1.1), kP = 0.32;
    piece3D(g, boiteRonde(kL, 0.035, kP, 0.012), mat(0x1b1c1f, 0.5, 0.3), -L * 0.1, 0.022, P * 0.15);   // clavier
    var touche = new THREE.BoxGeometry(kL / 16 * 0.8, 0.02, kP / 6 * 0.75), mT = mat(0x2c2e33, 0.55), mT2 = mat(0x3a3d44, 0.55);
    var nbT = 15 * 5, inst = new THREE.InstancedMesh(touche, mT, nbT), m4 = new THREE.Matrix4(), k = 0;
    for (var rT = 0; rT < 5; rT++) for (var cT = 0; cT < 15; cT++) {
      m4.makeTranslation(-L * 0.1 - kL / 2 + kL / 16 * (cT + 1), 0.045, P * 0.15 - kP / 2 + kP / 6 * (rT + 1)); inst.setMatrixAt(k++, m4);
    }
    inst.castShadow = true; g.add(inst);
    piece3D(g, new THREE.BoxGeometry(kL * 0.38, 0.02, kP / 6 * 0.75), mT2, -L * 0.1, 0.045, P * 0.15 + kP / 2 - kP / 12);   // barre d'espace
    var souris = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), mat(0x18191b, 0.35, 0.3)); souris.scale.set(0.06, 0.035, 0.1); souris.position.set(L * 0.35, 0.03, P * 0.17); souris.castShadow = true; g.add(souris);
    var rgb = new THREE.Mesh(new THREE.BoxGeometry(0.005, 0.004, 0.06), new THREE.MeshBasicMaterial({ color: 0x3d8bff })); rgb.position.set(L * 0.35, 0.06, P * 0.15); g.add(rgb);
    sourisAnim.push({ m: souris, x0: souris.position.x, z0: souris.position.z, r: rgb });
  } else if (o.type === "tour") {
    // tour de PC vitrée : carte mère, carte graphique, 3 ventilateurs RVB qui tournent
    var tour = new THREE.Group(); g.add(tour);
    var boitier = mat(0x0d0e10, 0.4, 0.5);
    piece3D(tour, boiteRonde(L, H, P, 0.015), boitier, 0, H / 2, 0);
    var vitreT = new THREE.Mesh(new THREE.BoxGeometry(0.01, H * 0.9, P * 0.88), new THREE.MeshPhysicalMaterial({ color: 0x9aa9b6, roughness: 0.03, metalness: 0, transparent: true, opacity: 0.22, depthWrite: false }));
    vitreT.position.set(L / 2 + 0.004, H / 2, 0); tour.add(vitreT);
    var creux = new THREE.Mesh(new THREE.BoxGeometry(0.01, H * 0.88, P * 0.86), mat(0x050506, 0.9)); creux.position.set(L / 2 - 0.006, H / 2, 0); tour.add(creux);
    piece3D(tour, new THREE.BoxGeometry(0.01, H * 0.55, P * 0.5), mat(0x1c2a1f, 0.6, 0.3), L / 2 - 0.02, H * 0.62, -P * 0.12);   // carte mère
    piece3D(tour, new THREE.BoxGeometry(0.06, 0.09, P * 0.55), mat(0x202226, 0.4, 0.6), L / 2 - 0.06, H * 0.42, -P * 0.08);     // carte graphique
    piece3D(tour, new THREE.BoxGeometry(0.002, 0.012, P * 0.52), new THREE.MeshBasicMaterial({ color: 0xE8590C }), L / 2 - 0.028, H * 0.37, -P * 0.08);
    [0, 1, 2].forEach(function (n) {
      var v = new THREE.Group(); v.position.set(L / 2 - 0.02, H * (0.25 + n * 0.25), P / 2 - 0.12); v.rotation.z = Math.PI / 2;
      var anneau = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.012, 8, 32), new THREE.MeshBasicMaterial({ color: [0xE8590C, 0x3d8bff, 0xb04dff][n] })); anneau.rotation.x = Math.PI / 2; v.add(anneau);
      var helice = new THREE.Group();
      for (var pa = 0; pa < 7; pa++) { var pale = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.004, 0.03), mat(0x1a1a1c, 0.5)); pale.position.x = 0.045; var bras = new THREE.Group(); bras.rotation.y = pa * Math.PI * 2 / 7; pale.rotation.x = 0.4; bras.add(pale); helice.add(bras); }
      helice.add(new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.01, 16), mat(0x2a2a2c, 0.5)));
      v.add(helice); tour.add(v); ventilos.push(helice);
    });
    piece3D(tour, new THREE.CylinderGeometry(0.012, 0.012, 0.005, 16), new THREE.MeshBasicMaterial({ color: 0xffffff }), 0, H - 0.01, P / 2 - 0.05);  // bouton
  } else if (o.type === "poster") {
    var cadreP = piece3D(g, new THREE.BoxGeometry(L, H, 0.02), mat(0x111111, 0.5), 0, H / 2, 0);
    var affiche = new THREE.Mesh(new THREE.PlaneGeometry(L - 0.04, H - 0.04), new THREE.MeshStandardMaterial({ map: textureAffiche(o.modele || 0), roughness: 0.6 }));
    affiche.position.set(0, H / 2, 0.011); g.add(affiche);
  } else if (o.type === "tabouret") {
    var siege = piece3D(g, new THREE.CylinderGeometry(L * 0.45, L * 0.45, 0.07, 28), new THREE.MeshStandardMaterial({ color: 0xffffff, map: texture("bois", 1), roughness: 0.6 }), 0, H - 0.035, 0);
    for (var pt = 0; pt < 4; pt++) {
      var jambe = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, H, 8), pieds); var an = pt * Math.PI / 2 + Math.PI / 4;
      jambe.position.set(Math.cos(an) * L * 0.25, H / 2, Math.sin(an) * L * 0.25); jambe.rotation.set(Math.sin(an) * -0.12, 0, Math.cos(an) * 0.12); jambe.castShadow = true; g.add(jambe);
    }
    piece3D(g, new THREE.TorusGeometry(L * 0.32, 0.012, 8, 28), pieds, 0, H * 0.35, 0).rotation.x = Math.PI / 2;
  } else if (o.type === "bobines") {
    piece3D(g, boiteRonde(L, H, P, 0.01), new THREE.MeshPhysicalMaterial({ color: 0xdfe6ec, roughness: 0.1, transparent: true, opacity: 0.35, depthWrite: false }), 0, H / 2, 0);
    [0xE8590C, 0x3ccf6e, 0x1d1d1d].forEach(function (c, n) { bobine(g, c, -L / 3 + n * L / 3, H / 2, 0, false).scale.setScalar(Math.min(1, L / 1.4)); });
  } else if (o.type === "lampe") {
    piece3D(g, new THREE.CylinderGeometry(0.12, 0.14, 0.03, 24), pieds, 0, 0.015, 0);
    var bras1 = piece3D(g, new THREE.CylinderGeometry(0.015, 0.015, H * 0.7, 8), pieds, 0.05, H * 0.35, 0); bras1.rotation.z = -0.25;
    var tete = piece3D(g, new THREE.ConeGeometry(0.11, 0.16, 20, 1, true), mat(0xE8590C, 0.5), 0.18, H * 0.82, 0); tete.rotation.z = 2.2;
    var ampoule = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff1c9 })); ampoule.position.set(0.2, H * 0.78, 0); g.add(ampoule);
    var lumiere = new THREE.PointLight(0xffd9a0, 0.5, 3); lumiere.position.set(0.22, H * 0.72, 0); g.add(lumiere);
  }
  var c = new THREE.Mesh(new THREE.BoxGeometry(L, H, P), new THREE.MeshBasicMaterial({ visible: false })); c.position.y = H / 2; g.add(c);
  return { groupe: g, cible: c };
}

/* Affiches du mur (dessinées ici, aucune image protégée) */
var ventilos = [], sourisAnim = [];
function textureAffiche(n) {
  var c = document.createElement("canvas"); c.width = 360; c.height = 512; var g = c.getContext("2d"), k = n % 4;
  var fonds = [["#1b1f2a", "#E8590C"], ["#0f2a33", "#3ccf6e"], ["#2a1630", "#3d8bff"], ["#2b2b2b", "#f2c14e"]][k];
  var dg = g.createLinearGradient(0, 0, 0, 512); dg.addColorStop(0, fonds[0]); dg.addColorStop(1, "#08090b"); g.fillStyle = dg; g.fillRect(0, 0, 360, 512);
  g.strokeStyle = fonds[1]; g.lineWidth = 3; g.globalAlpha = 0.9;
  if (k === 0) { for (var i = 0; i < 26; i++) { g.beginPath(); g.ellipse(180, 300 - i * 7, 90 - i * 2.5, 18, 0, 0, Math.PI * 2); g.stroke(); } }
  else if (k === 1) { for (var y = 120; y < 420; y += 14) { g.beginPath(); for (var x = 40; x < 320; x += 8) g.lineTo(x, y + Math.sin(x / 30 + y / 40) * 10); g.stroke(); } }
  else if (k === 2) { g.beginPath(); g.moveTo(180, 110); g.lineTo(300, 380); g.lineTo(60, 380); g.closePath(); g.stroke(); for (var j = 1; j < 14; j++) { g.beginPath(); g.moveTo(180 - j * 8.6, 110 + j * 19.3); g.lineTo(180 + j * 8.6, 110 + j * 19.3); g.stroke(); } }
  else { for (var r = 20; r < 170; r += 12) { g.beginPath(); g.arc(180, 260, r, 0, Math.PI * 2); g.stroke(); } }
  g.globalAlpha = 1; g.fillStyle = "#fff"; g.font = "bold 46px Segoe UI, sans-serif"; g.textAlign = "center";
  var mots = [["LAYER", "BY LAYER"], ["PRINT", "MORE"], ["0.2 mm", "LAYERS"], ["KEEP", "PRINTING"]][k];
  g.fillText(mots[0], 180, 62); g.font = "bold 34px Segoe UI, sans-serif"; g.fillText(mots[1], 180, 100);
  g.font = "600 20px Segoe UI, sans-serif"; g.fillStyle = fonds[1]; g.fillText("APslicer", 180, 470);
  var t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t;
}

/* Écran de l'ordinateur : une petite interface d'APslicer qui tourne (plateau, pièce qui se construit, barre). */
var ecrans = [];
function ecranApslicer() {
  var c = document.createElement("canvas"); c.width = 512; c.height = 300;
  var t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; ecrans.push({ c: c, t: t });
  dessinerEcran(c, 0); return t;
}
function dessinerEcran(c, temps) {
  var g = c.getContext("2d"), W = c.width, H = c.height;
  g.fillStyle = "#1e1f22"; g.fillRect(0, 0, W, H);
  g.fillStyle = "#2b2d31"; g.fillRect(0, 0, W, 24); g.fillStyle = "#E8590C"; g.font = "bold 14px Segoe UI, sans-serif"; g.fillText("APslicer", 10, 17);
  g.fillStyle = "#8a8f98"; g.font = "12px Segoe UI, sans-serif"; ["Préparer", "Aperçu", "Appareil"].forEach(function (x, k) { g.fillText(x, 110 + k * 75, 17); });
  g.fillStyle = "#26282c"; g.fillRect(W - 140, 24, 140, H - 24);
  for (var k = 0; k < 9; k++) { g.fillStyle = "#3a3d43"; g.fillRect(W - 130, 40 + k * 26, 90, 8); g.fillStyle = "#4c5058"; g.fillRect(W - 35, 38 + k * 26, 25, 12); }
  // plateau en perspective
  var cx = (W - 140) / 2, cy = 190;
  g.fillStyle = "#2f3237"; g.beginPath(); g.moveTo(cx - 150, cy + 60); g.lineTo(cx + 150, cy + 60); g.lineTo(cx + 100, cy - 40); g.lineTo(cx - 100, cy - 40); g.closePath(); g.fill();
  g.strokeStyle = "#3c4047"; for (var l = -4; l <= 4; l++) { g.beginPath(); g.moveTo(cx + l * 33, cy + 60); g.lineTo(cx + l * 22, cy - 40); g.stroke(); }
  // pièce qui monte couche par couche
  var p = (temps * 0.08) % 1, h = 80 * p;
  for (var y = 0; y < h; y += 3) { g.fillStyle = y % 6 ? "#2e78d6" : "#3d8bff"; g.fillRect(cx - 35, cy + 10 - y, 70, 3); }
  g.fillStyle = "#E8590C"; g.fillRect(cx - 45 + Math.sin(temps * 6) * 40, cy + 3 - h - 10, 16, 10);
  g.fillStyle = "#3a3d43"; g.fillRect(20, H - 22, W - 190, 8); g.fillStyle = "#3ccf6e"; g.fillRect(20, H - 22, (W - 190) * p, 8);
  // le curseur de la souris se promène (réglages, plateau, boutons)
  var cxs = 200 + Math.sin(temps * 0.7) * 150 + Math.sin(temps * 1.9) * 40, cys = 150 + Math.cos(temps * 0.5) * 90;
  g.fillStyle = "#fff"; g.strokeStyle = "#000"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(cxs, cys); g.lineTo(cxs, cys + 18); g.lineTo(cxs + 5, cys + 13); g.lineTo(cxs + 9, cys + 21); g.lineTo(cxs + 12, cys + 19); g.lineTo(cxs + 8, cys + 12); g.lineTo(cxs + 14, cys + 12); g.closePath(); g.fill(); g.stroke();
}

/* ---------- étiquettes compactes ---------- */
function etiquette(txt, couleur) {
  var c = document.createElement("canvas"), g = c.getContext("2d"), H = 64, largeurMax = 400;
  g.font = "600 34px Segoe UI, sans-serif";
  var t = txt; while (t.length > 3 && g.measureText(t).width > largeurMax - 64) t = t.slice(0, -1);
  if (t !== txt) t = t.replace(/\s+$/, "") + "\u2026";
  var W = Math.ceil(g.measureText(t).width) + 72; c.width = W; c.height = H;
  g = c.getContext("2d"); g.font = "600 34px Segoe UI, sans-serif";
  g.fillStyle = "rgba(18,18,20,0.8)"; g.beginPath(); if (g.roundRect) g.roundRect(0, 0, W, H, 16); else g.rect(0, 0, W, H); g.fill();
  g.fillStyle = couleur; g.beginPath(); g.arc(32, H / 2, 11, 0, Math.PI * 2); g.fill();
  g.fillStyle = couleur === COUL.libre ? "#f2f2f2" : couleur; g.textBaseline = "middle"; g.fillText(t, 52, H / 2 + 1);
  var tex = new THREE.CanvasTexture(c); tex.minFilter = THREE.LinearFilter; tex.encoding = THREE.sRGBEncoding;
  var s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false }));
  var h = 0.19; s.scale.set(h * W / H, h, 1); s.renderOrder = 5; s.userData = { couleur: couleur }; return s;
}
function spritePlus() {
  var c = document.createElement("canvas"); c.width = c.height = 128; var g = c.getContext("2d");
  g.fillStyle = "#fff"; g.font = "bold 110px Segoe UI, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("+", 64, 70);
  var s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false })); s.scale.set(0.5, 0.5, 1); return s;
}

/* ---------- construction ---------- */
function preparerScene() {
  // couleurs justes : les codes couleur sont des couleurs d'écran (sRGB), pas des valeurs linéaires (sinon tout est délavé)
  if (THREE.ColorManagement && "legacyMode" in THREE.ColorManagement) THREE.ColorManagement.legacyMode = false;
  rendu = new THREE.WebGLRenderer({ antialias: true }); atelier.appendChild(rendu.domElement);
  rendu.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  rendu.shadowMap.enabled = true; rendu.shadowMap.type = THREE.PCFSoftShadowMap;
  rendu.outputEncoding = THREE.sRGBEncoding; rendu.toneMapping = THREE.ACESFilmicToneMapping; rendu.toneMappingExposure = 1.25;
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x17181a);
  camera = new THREE.PerspectiveCamera(42, 1, 0.1, 500); cible = new THREE.Vector3(0, 1, 0);
  scene.add(new THREE.HemisphereLight(0xe4ecff, 0x2a2420, 0.7));
  scene.add(new THREE.AmbientLight(0xffffff, 0.12));
  lampe = new THREE.DirectionalLight(0xfff1dc, 1.15); lampe.castShadow = true; lampe.shadow.mapSize.set(2048, 2048); lampe.shadow.bias = -0.0004;
  scene.add(lampe); scene.add(lampe.target);
  racine = new THREE.Group(); scene.add(racine);
  // Reflets : une petite pièce lumineuse sert d'environnement (métal, vitres et plastiques plus réalistes)
  try {
    var envScene = new THREE.Scene(), envMat = new THREE.MeshBasicMaterial({ color: 0x303236, side: THREE.BackSide });
    envScene.add(new THREE.Mesh(new THREE.BoxGeometry(20, 10, 20), envMat));
    [[0, 4.9, 0, 8, 0.1, 8, 0xffffff], [-9.9, 3, 0, 0.1, 3, 10, 0xfff1dc], [9.9, 3, 3, 0.1, 2, 6, 0xdfe8ff], [0, 3, -9.9, 10, 3, 0.1, 0x9aa4b0]].forEach(function (l) {
      var m = new THREE.Mesh(new THREE.BoxGeometry(l[3], l[4], l[5]), new THREE.MeshBasicMaterial({ color: l[6] })); m.position.set(l[0], l[1], l[2]); envScene.add(m);
    });
    var pm = new THREE.PMREMGenerator(rendu); scene.environment = pm.fromScene(envScene, 0.04).texture; pm.dispose();
  } catch (e) {}
  souris(); clavier(); panneauEdition();
  new ResizeObserver(taille).observe(atelier);
}
function vider(g) { while (g.children.length) g.remove(g.children[0]); }
function construireAtelier() {
  if (typeof THREE === "undefined") return;
  if (!rendu) preparerScene();
  document.getElementById("bAmenager").style.display = amenagement && !visite ? "" : "none";
  document.getElementById("bVisite").style.display = amenagement ? "" : "none";
  if (!amenagement) { if (!bienvenue()) return; }
  rangerImprimantes(false);
  // imprimantes qui ne sont plus dans la liste : on les retire de l'aménagement
  var bases = {}; liste.forEach(function (i) { bases[i.base] = true; });
  amenagement.objets = amenagement.objets.filter(function (o) { return o.type !== "imprimante" || bases[o.base]; });
  vider(racine); vues = {}; ecrans = []; plusEtages = []; ventilos = []; sourisAnim = [];
  var P = amenagement.piece, Lx = P.l * K, Py = P.p * K;
  // sol, murs (deux murs pleins au fond, deux murets devant pour voir dedans)
  var sol = new THREE.Mesh(new THREE.BoxGeometry(Lx, 0.04, Py), new THREE.MeshStandardMaterial({ color: 0xffffff, map: texture(P.type === "bureau" ? "parquet" : "beton", Math.max(1, Math.round(P.l / 150))), roughness: 0.85 }));
  sol.position.set(Lx / 2, -0.02, Py / 2); sol.receiveShadow = true; racine.add(sol);
  // Pièce fermée : 4 murs pleins avec plinthes ; le mur entre la caméra et la pièce devient transparent (on voit dedans)
  var hm = (P.type === "hangar" ? 400 : 260) * K; murs = [];
  [[Lx / 2, -0.06, Lx + 0.24, 0.12, 0, 1], [Lx / 2, Py + 0.06, Lx + 0.24, 0.12, 0, -1], [-0.06, Py / 2, 0.12, Py, 1, 0], [Lx + 0.06, Py / 2, 0.12, Py, -1, 0]].forEach(function (m) {
    var mm = new THREE.MeshStandardMaterial({ color: 0xffffff, map: texture("mur", 2), roughness: 0.95, transparent: true, envMapIntensity: 0.4 });
    var w = new THREE.Mesh(new THREE.BoxGeometry(m[2], hm, m[3]), mm); w.position.set(m[0], hm / 2, m[1]); w.receiveShadow = true; racine.add(w);
    var plinthe = new THREE.Mesh(new THREE.BoxGeometry(m[2] === 0.12 ? 0.04 : m[2] - 0.24, 0.22, m[3] === 0.12 ? 0.04 : m[3]), new THREE.MeshStandardMaterial({ color: 0x2b2420, roughness: 0.7, transparent: true }));
    plinthe.position.set(m[0] + m[4] * 0.08, 0.11, m[1] + m[5] * 0.08); racine.add(plinthe);
    murs.push({ mur: w, plinthe: plinthe, normale: new THREE.Vector3(m[4], 0, m[5]), centre: new THREE.Vector3(m[0], hm / 2, m[1]) });
  });
  // quadrillage (visible en mode Aménager)
  quadrillage = new THREE.Group();
  var pts = [], pas = 10;
  for (var x = 0; x <= P.l + 0.1; x += pas) pts.push(x * K, 0.005, 0, x * K, 0.005, Py);
  for (var y = 0; y <= P.p + 0.1; y += pas) pts.push(0, 0.005, y * K, Lx, 0.005, y * K);
  var gq = new THREE.BufferGeometry(); gq.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  var lignes = new THREE.LineSegments(gq, new THREE.LineDashedMaterial({ color: 0xffffff, dashSize: 0.03, gapSize: 0.04, transparent: true, opacity: 0.18 }));
  lignes.computeLineDistances(); quadrillage.add(lignes); quadrillage.visible = edition; racine.add(quadrillage);
  contourSurface = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: 0xE8590C, dashSize: 0.06, gapSize: 0.05 }));
  contourSurface.visible = false; racine.add(contourSurface);
  // objets : meubles puis imprimantes (une imprimante posée suit son meuble)
  var ordre = function (o) { return o.type === "imprimante" ? 2 : o.sur ? 1 : 0; };
  amenagement.objets.slice().sort(function (a, b) { return ordre(a) - ordre(b); }).forEach(function (o) {
    if (o.type === "imprimante") {
      var i = liste.filter(function (x) { return x.base === o.base; })[0];
      if (!i || retirees.indexOf(i.base) >= 0) return;
      var im = imprimante3D(i.nom);
      var nom = etiquette(o.nom || i.nom, COUL[APSAlertes.aspect(i)] || COUL.inconnu); nom.position.set(0, -0.05, 0.66); im.groupe.add(nom);
      var c0 = COUL[APSAlertes.aspect(i)] || COUL.inconnu; im.led.material.color.set(c0); im.led.material.emissive.set(c0);
      im.nom = nom; im.i = i; im.phase = Math.random() * 6; im.data = o;
      racine.add(im.groupe); vues[o.id] = im;
    } else { var mb = meuble3D(o); mb.data = o; racine.add(mb.groupe); vues[o.id] = mb; }
    placer3D(o);
  });
  // lumière cadrée sur la pièce
  lampe.position.set(Lx * 0.7, Math.max(Lx, Py) * 1.2 + 6, Py * 1.1 + 4); lampe.target.position.set(Lx / 2, 0, Py / 2);
  var cam = lampe.shadow.camera, r = Math.max(Lx, Py) * 0.8 + 2; cam.left = -r; cam.right = r; cam.top = r; cam.bottom = -r; cam.far = r * 6 + 40; cam.updateProjectionMatrix();
  if (!construireAtelier.cadre) { construireAtelier.cadre = true; cible.set(Lx / 2, 0.8, Py / 2); angle.d = Math.max(9, Math.max(Lx, Py) * 1.25); }
  creerPlusEtages();
  if (selection && trouver(selection.id)) { selection = trouver(selection.id); teinter(selection, 0x5a2a0a); } else selection = null;
  majAtelier(); taille(); outilsEdition();
}
// Position 3D d'un objet d'après l'aménagement
function placer3D(o) {
  var v = vues[o.id]; if (!v) return;
  v.groupe.position.set(o.x * K, (o.z || 0) * K, o.y * K);
  v.groupe.rotation.order = "YXZ";
  v.groupe.rotation.set((o.rx || 0) * Math.PI / 180, -o.rot * Math.PI / 180, (o.rz || 0) * Math.PI / 180);
  if (o.rx || o.rz) { var b = new THREE.Box3().setFromObject(v.groupe); v.groupe.position.y += (o.z || 0) * K - b.min.y; } // basculé : posé sur son côté
  if (o.type === "imprimante") { var s = Math.max(0.4, Math.min(2.5, Math.max(o.l, o.p) / 50)); v.groupe.scale.setScalar(s); }
}

/* ---------- première fois : type de pièce et nombre d'imprimantes ---------- */
function bienvenue() {
  if (document.getElementById("apsBienvenue")) return false;
  var n = visibles().length, d = document.createElement("div"); d.id = "apsBienvenue"; d.className = "fenetreAtelier";
  var h = document.createElement("h3"); h.textContent = TA.bienvenue; d.appendChild(h);
  var p = document.createElement("p"); p.textContent = TA.bienvenueTexte; d.appendChild(p);
  var type = n <= 4 ? "bureau" : n <= 12 ? "garage" : "hangar";
  var choix = document.createElement("div"); choix.className = "choixPiece";
  ["bureau", "garage", "hangar"].forEach(function (t) {
    var b = document.createElement("button"); b.textContent = TA.typePiece[t]; if (t === type) b.className = "actif";
    b.onclick = function () { type = t; Array.prototype.forEach.call(choix.children, function (x) { x.className = ""; }); b.className = "actif"; };
    choix.appendChild(b);
  });
  d.appendChild(choix);
  var l = document.createElement("label"), s = document.createElement("span"), inp = document.createElement("input");
  s.textContent = TA.nb; inp.type = "number"; inp.min = Math.max(1, n); inp.max = 500; inp.value = Math.max(2, n); l.appendChild(s); l.appendChild(inp); d.appendChild(l);
  var ok = document.createElement("button"); ok.className = "actif"; ok.textContent = TA.creer;
  ok.onclick = function () { genererAmenagement(type, Math.max(n, +inp.value || n)); d.remove(); construireAtelier.cadre = false; construireAtelier(); };
  d.appendChild(ok); atelier.appendChild(d);
  return false;
}

/* ---------- caméra et rendu ---------- */
var murs = [];
function effacerMurs() {   // un mur qui cache l'intérieur (la caméra est derrière lui) devient presque transparent
  murs.forEach(function (m) {
    var cache = camera.position.clone().sub(m.centre).dot(m.normale) < 0 && !visite;
    var o = cache ? 0.08 : 1; m.mur.material.opacity = o; m.mur.material.depthWrite = !cache; m.mur.castShadow = !cache;
    m.plinthe.material.opacity = cache ? 0.15 : 1;
  });
}
function placerCamera() {
  if (visite) { rendre(); return; }
  camera.position.set(cible.x + angle.d * Math.sin(angle.t) * Math.sin(angle.p), cible.y + angle.d * Math.cos(angle.p), cible.z + angle.d * Math.cos(angle.t) * Math.sin(angle.p));
  camera.lookAt(cible); rendre();
}
function rendre() { if (rendu && camera) { effacerMurs(); rendu.render(scene, camera); } }
function taille() { if (!rendu) return; var w = atelier.clientWidth, h = atelier.clientHeight; if (!w || !h) return; rendu.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); placerCamera(); }
function rayon(e) {
  var r = rendu.domElement.getBoundingClientRect(), v = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  var ray = new THREE.Raycaster(); ray.setFromCamera(v, camera); return ray;
}
function objetSous(e, seulementImprimantes) {
  var cibles = [], par = [];
  Object.keys(vues).forEach(function (k) { var v = vues[k]; if (seulementImprimantes && v.data.type !== "imprimante" && v.data.type !== "plus") return; cibles.push(v.cible); par.push(v); });
  var t = rayon(e).intersectObjects(cibles)[0]; if (!t) return null;
  return par[cibles.indexOf(t.object)];
}

/* ---------- souris : vue, sélection, glisser-déposer ---------- */
var glisse = null;
function souris() {
  var el = rendu.domElement, bas = null, bouge = false;
  el.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  el.addEventListener("mousedown", function (e) {
    fermerMenus();
    if (glisse && glisse.suivi) { finirGlisse(); bas = null; return; }   // « Déplacer » du menu : le clic pose l'objet
    bas = { x: e.clientX, y: e.clientY, b: e.button }; bouge = false;
    if (edition && e.button === 0) {
      var p = poigneeSous(e); if (p) { commencerRedim(p, e); return; }
      var v = objetSous(e);
      if (v && v.data.type !== "plus") { selectionner(v.data); commencerGlisse(v.data, e); }
    }
  });
  window.addEventListener("mouseup", function (e) {
    if (redim) { finirRedim(); bas = null; return; }
    if (glisse && !glisse.suivi) { finirGlisse(); bas = null; return; }
    if (bas && !bouge && bas.b === 0) cliquer(e);
    if (bas && !bouge && bas.b === 2 && e.target === el) { var v = objetSous(e); if (v && v.data.type !== "plus") menuObjet(v.data, e); }
    bas = null;
  });
  window.addEventListener("mousemove", function (e) {
    if (redim) { bougerRedim(e); return; }
    if (glisse) { bougerGlisse(e); return; }
    if (!bas) return; var dx = e.clientX - bas.x, dy = e.clientY - bas.y; if (Math.abs(dx) + Math.abs(dy) > 3) bouge = true;
    if (visite) { visite.lacet -= dx * 0.004; visite.tangage = Math.min(1.2, Math.max(-1.2, visite.tangage - dy * 0.004)); bas.x = e.clientX; bas.y = e.clientY; return; }
    if (bas.b === 0) { angle.t -= dx * 0.006; angle.p = Math.min(1.45, Math.max(0.2, angle.p - dy * 0.006)); }
    else { var dr = new THREE.Vector3(Math.cos(angle.t), 0, -Math.sin(angle.t)), av = new THREE.Vector3(Math.sin(angle.t), 0, Math.cos(angle.t));
           var f = angle.d * 0.0016; cible.addScaledVector(dr, -dx * f); cible.addScaledVector(av, -dy * f); }
    bas.x = e.clientX; bas.y = e.clientY; placerCamera();
  });
  el.addEventListener("wheel", function (e) { e.preventDefault(); if (visite) { var pas = (e.deltaY > 0 ? -1 : 1) * 30 * K; visite.x += Math.sin(visite.lacet) * pas; visite.z += Math.cos(visite.lacet) * pas; return; } angle.d = Math.min(200, Math.max(2.5, angle.d * (e.deltaY > 0 ? 1.1 : 0.9))); placerCamera(); }, { passive: false });
}
function cliquer(e) {
  var pl = plusSous(e);
  if (pl && pl.agrandir) { if (pl.agrandir === "droite") amenagement.piece.l += 100; else amenagement.piece.p += 100; garderAmenagement(); construireAtelier(); return; }
  if (pl) { fenetreAjoutImprimante(pl.surface); return; }
  if (edition) { if (!objetSous(e)) { selectionner(null); montrerPoignees(false); } return; }
  var v = objetSous(e, true); if (!v) return;
  if (v.data.type === "plus") { connecter(); return; }
  choisie = v.i; ficheAtelier();
}
function commencerGlisse(o, e) {
  glisse = { o: o, avant: { x: o.x, y: o.y, z: o.z, sur: o.sur }, enfants: amenagement.objets.filter(function (x) { return x.sur && x.sur.split(":")[0] === o.id; }).map(function (x) { return { o: x, dx: x.x - o.x, dy: x.y - o.y, dz: x.z - o.z }; }), ok: true };
  rendu.domElement.style.cursor = "grabbing"; montrerPoignees(false);
}
function bougerGlisse(e) {
  var o = glisse.o, ray = rayon(e).ray, meilleure = null, point = new THREE.Vector3();
  if (o.type === "poster") {
    var murFond = new THREE.Plane(new THREE.Vector3(0, 0, 1), -0.02);
    if (!ray.intersectPlane(murFond, point)) return;
    o.x = Math.round(Math.min(amenagement.piece.l - o.l / 2, Math.max(o.l / 2, point.x / K)) / 5) * 5;
    o.z = Math.round(Math.min(240 - o.h, Math.max(20, point.y / K - o.h / 2)) / 5) * 5; o.y = 1;
    glisse.ok = libre(o); placer3D(o); teinter(o, glisse.ok ? null : 0xd93a2b); rendre(); return;
  }
  surfaces().forEach(function (s) {
    if (s.meuble === o || (s.meuble && s.meuble.sur && s.meuble.sur.split(":")[0] === o.id)) return;
    if (s.id !== "sol" && SUR_SOL_SEULEMENT[o.type]) return;
    var plan = new THREE.Plane(new THREE.Vector3(0, 1, 0), -s.z * K);
    if (!ray.intersectPlane(plan, point)) return;
    var x = point.x / K, y = point.z / K;
    var marge = s.id === "sol" ? 1e9 : 0;
    if (x < s.x0 - marge || x > s.x1 + marge || y < s.y0 - marge || y > s.y1 + marge) return;
    var dist = ray.origin.distanceTo(point);
    if (!meilleure || dist < meilleure.dist) meilleure = { s: s, x: x, y: y, dist: dist };
  });
  if (!meilleure) return;
  var s = meilleure.s, pas = 5;
  o.x = Math.round(meilleure.x / pas) * pas; o.y = Math.round(meilleure.y / pas) * pas;
  o.sur = s.id === "sol" ? null : s.id; o.z = s.z; borner(o, s);
  glisse.ok = dansSurface(o, s) && libre(o);
  glisse.enfants.forEach(function (c) { c.o.x = o.x + c.dx; c.o.y = o.y + c.dy; c.o.z = o.z + c.dz; placer3D(c.o); });
  placer3D(o); teinter(o, glisse.ok ? null : 0xd93a2b); montrerSurface(s); rendre();
}
function finirGlisse() {
  var o = glisse.o;
  if (!glisse.ok) {
    o.x = glisse.avant.x; o.y = glisse.avant.y; o.z = glisse.avant.z; o.sur = glisse.avant.sur;
    glisse.enfants.forEach(function (c) { c.o.x = o.x + c.dx; c.o.y = o.y + c.dy; c.o.z = o.z + c.dz; placer3D(c.o); });
    dire(TA.place);
  }
  teinter(o, null); placer3D(o); contourSurface.visible = false; glisse = null; rendu.domElement.style.cursor = "";
  garderAmenagement(); creerPlusEtagesApres(); montrerPoignees(edition && selection === o); outilsEdition(); rendre();
}
function creerPlusEtagesApres() { plusEtages.forEach(function (p) { racine.remove(p.sprite); racine.remove(p.rond); }); creerPlusEtages(); }
function teinter(o, couleur) {
  var v = vues[o.id]; if (!v) return;
  v.groupe.traverse(function (m) {
    if (!m.isMesh || !m.material || !m.material.emissive || m === v.cible) return;
    if (m.userData.em0 === undefined) { m.userData.em0 = m.material.emissive.getHex(); m.userData.ei0 = m.material.emissiveIntensity; m.material = m.material.clone(); }
    if (couleur) { m.material.emissive.setHex(couleur); m.material.emissiveIntensity = 0.5; } else { m.material.emissive.setHex(m.userData.em0); m.material.emissiveIntensity = m.userData.ei0; }
  });
}
function montrerSurface(s) {
  var z = s.z * K + 0.01, p = [s.x0, s.y0, s.x1, s.y0, s.x1, s.y0, s.x1, s.y1, s.x1, s.y1, s.x0, s.y1, s.x0, s.y1, s.x0, s.y0];
  var pts = []; for (var k = 0; k < p.length; k += 2) pts.push(p[k] * K, z, p[k + 1] * K);
  contourSurface.geometry.dispose(); contourSurface.geometry = new THREE.BufferGeometry(); contourSurface.geometry.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  contourSurface.computeLineDistances(); contourSurface.visible = s.id !== "sol";
}
function selectionner(o) {
  if (selection && vues[selection.id] && selection !== o) teinter(selection, null);
  selection = o; if (o) teinter(o, 0x5a2a0a);
  montrerPoignees(!!o && edition);
  outilsEdition(); rendre();
}

/* ---------- mode Aménager : panneau d'outils ---------- */
function panneauEdition() {
  var bt = document.createElement("button"); bt.id = "bAmenager"; bt.textContent = TA.amenager;
  bt.onclick = function () { basculerEdition(!edition); };
  atelier.appendChild(bt);
  var br = document.createElement("button"); br.id = "bRetourMur"; br.textContent = (typeof TM === "object" ? TM.retourAtelier : "\u2190"); br.onclick = function () { if (visite) basculerVisite(false); if (edition) basculerEdition(false); choisirMode("mur"); }; atelier.appendChild(br);
  var bv = document.createElement("button"); bv.id = "bVisite"; bv.textContent = TA.visite; bv.onclick = function () { basculerVisite(!visite); }; atelier.appendChild(bv);
  var p = document.createElement("div"); p.id = "outilsAtelier"; atelier.appendChild(p);
}
function basculerEdition(oui) {
  edition = oui; if (!oui) selectionner(null);
  if (amenagement && racine) creerPlusEtagesApres();
  if (quadrillage) quadrillage.visible = oui;
  document.getElementById("bAmenager").textContent = oui ? TA.fini : TA.amenager;
  document.getElementById("bAmenager").className = oui ? "actif" : "";
  document.getElementById("aide3d").textContent = oui ? TA.aideEdit : TA.aide;
  if (oui) { choisie = null; ficheAtelier(); }
  outilsEdition(); rendre();
}
function outilsEdition() {
  var z = document.getElementById("outilsAtelier"); if (!z) return;
  z.style.display = edition ? "block" : "none"; if (!edition || !amenagement) return;
  z.innerHTML = "";
  function h(t) { var e = document.createElement("h4"); e.textContent = t; z.appendChild(e); }
  function ligne() { var d = document.createElement("div"); d.className = "ligne"; z.appendChild(d); return d; }
  function bouton(t, f, parent, cls, titre) { var b = document.createElement("button"); b.textContent = t; if (cls) b.className = cls; if (titre) b.title = titre; b.onclick = f; (parent || z).appendChild(b); return b; }
  function champ(txt, val, min, max, change, pas) {
    var l = document.createElement("label"), s = document.createElement("span"), i = document.createElement("input");
    s.textContent = txt; i.type = "number"; i.min = min; i.max = max; i.step = pas || 1; i.value = val;
    i.onchange = function () { var v = Number(i.value); if (isNaN(v)) return; change(Math.min(max, Math.max(min, v))); garderAmenagement(); construireAtelier(); };
    l.appendChild(s); l.appendChild(i); z.appendChild(l);
  }
  var P = amenagement.piece;
  h(TA.piece);
  var lp = ligne();
  ["bureau", "garage", "hangar"].forEach(function (t) { bouton(TA.typePiece[t], function () { P.type = t; P.l = Math.max(P.l, PIECES[t].l); P.p = Math.max(P.p, PIECES[t].p); garderAmenagement(); construireAtelier(); }, lp, P.type === t ? "actif" : ""); });
  champ(TA.longueur, P.l, 150, 5000, function (v) { P.l = Math.max(v, plusGrand("x")); }, 10);
  champ(TA.largeur, P.p, 150, 5000, function (v) { P.p = Math.max(v, plusGrand("y")); }, 10);
  var lg = ligne();
  bouton("\u21e5 +1 m", function () { P.l += 100; garderAmenagement(); construireAtelier(); }, lg, "", TA.agrandir);
  bouton("\u21e9 +1 m", function () { P.p += 100; garderAmenagement(); construireAtelier(); }, lg, "", TA.agrandir);
  bouton(TA.ranger, function () { if (confirm(TA.confRanger)) { genererAmenagement(P.type, Math.max(visibles().length, 2)); construireAtelier.cadre = false; selection = null; construireAtelier(); } });
  h(TA.ajouter);
  var la = ligne();
  ["bureau", "table", "etabli", "etagere", "armoire", "chaise", "tabouret", "plante", "pc", "tour", "lampe", "bobines", "poster"].forEach(function (t) {
    bouton("+ " + TA.meubles[t], function () {
      var m = MEUBLES[t], o = { id: nouvelId(), type: t, l: m.l, p: m.p, h: m.h, rot: 0, z: 0, sur: null, x: 0, y: 0 };
      if (m.etages) o.etages = m.etages;
      // un ordinateur ou une plante va d'abord sur un bureau ou une table, le reste au sol
      if (t === "poster") { o.modele = amenagement.objets.filter(function (x) { return x.type === "poster"; }).length; o.y = 2; o.z = 120; o.sur = null; for (var px = 60; px < amenagement.piece.l - 40; px += 70) { o.x = px; if (libre(o)) break; } amenagement.objets.push(o); garderAmenagement(); construireAtelier(); selectionner(o); return; }
      var dessus = (SUR_MEUBLE[t] || t === "tour" || t === "bobines") ? surfaces().filter(function (x) { return x.meuble && x.meuble.type !== "etagere" && x.meuble.type !== "armoire"; }) : [];
      if (!dessus.some(function (x) { return placerSur(o, x, 5); }) && !placerSur(o, surfaces()[0], 10)) { dire(TA.place); return; }
      amenagement.objets.push(o); garderAmenagement(); construireAtelier(); selectionner(o);
    }, la);
  });
  h(TA.selection);
  var o = selection;
  if (!o) { var n = document.createElement("div"); n.className = "note"; n.textContent = TA.aucune; z.appendChild(n); return; }
  var nomO = document.createElement("div"); nomO.className = "note"; nomO.style.color = "#eee";
  if (o.type === "imprimante") { var i = liste.filter(function (x) { return x.base === o.base; })[0]; nomO.textContent = TA.imprimante + " : " + (i ? i.nom : "?"); }
  else nomO.textContent = TA.meubles[o.type];
  z.appendChild(nomO);
  var lt = ligne();
  bouton("\u27f2 90\u00b0", function () { tourner(o, -90); }, lt, "", TA.tourner);
  bouton("\u27f2 15\u00b0", function () { tourner(o, -15); }, lt, "", TA.tourner);
  bouton("15\u00b0 \u27f3", function () { tourner(o, 15); }, lt, "", TA.tourner);
  bouton("90\u00b0 \u27f3", function () { tourner(o, 90); }, lt, "", TA.tourner);
  var lpas = document.createElement("label"), sp = document.createElement("span"), sel = document.createElement("select");
  sp.textContent = TA.pas; [["0.1", "1 mm"], ["1", "1 cm"], ["10", "10 cm"]].forEach(function (x) { var op = document.createElement("option"); op.value = x[0]; op.textContent = x[1]; sel.appendChild(op); });
  sel.value = String(pasFin); sel.onchange = function () { pasFin = Number(sel.value); }; lpas.appendChild(sp); lpas.appendChild(sel); z.appendChild(lpas);
  var croix = document.createElement("div"); croix.className = "croix";
  [["", ""], ["\u2191", [0, -1]], ["", ""], ["\u2190", [-1, 0]], ["", ""], ["\u2192", [1, 0]], ["", ""], ["\u2193", [0, 1]], ["", ""]].forEach(function (c) {
    if (!c[0]) { croix.appendChild(document.createElement("span")); return; }
    bouton(c[0], function () { pousser(o, c[1][0] * pasFin, c[1][1] * pasFin); }, croix, "", TA.deplacer);
  });
  z.appendChild(croix);
  if (o.type !== "imprimante") {
    champ(TA.dimL, o.l, 20, 1000, function (v) { o.l = v; garderTaille(o); });
    champ(TA.dimP, o.p, 20, 500, function (v) { o.p = v; garderTaille(o); });
    champ(TA.dimH, o.h, 20, 400, function (v) { o.h = v; });
    if (o.type === "etagere") champ(TA.etages, o.etages || 1, 1, 8, function (v) { o.etages = v; o.h = Math.max(o.h, v * 55 + 20); }, 1);
  }
  var ld = ligne();
  if (o.type !== "imprimante") bouton(TA.dupliquer, function () {
    var c = JSON.parse(JSON.stringify(o)); c.id = nouvelId();
    if (!placerSur(c, surfaceDe(o), 10)) { dire(TA.place); return; }
    amenagement.objets.push(c); garderAmenagement(); construireAtelier(); selectionner(c);
  }, ld);
  bouton(o.type === "imprimante" ? TA.retirer : TA.supprimer, function () { supprimer(o); }, ld, "danger");
}
function plusGrand(axe) { var m = 150; amenagement.objets.forEach(function (o) { var e = emprise(o); m = Math.max(m, axe === "x" ? e.x1 : e.y1); }); return Math.ceil(m); }
function garderTaille(o) { var s = surfaceDe(o); borner(o, s); if (!libre(o)) placerSur(o, s, 5); }
function tourner(o, deg) {
  var avant = o.rot; o.rot = ((o.rot + deg) % 360 + 360) % 360;
  var s = surfaceDe(o); borner(o, s);
  if (!dansSurface(o, s) || !libre(o)) { o.rot = avant; dire(TA.place); return; }
  suivreEnfants(o); placer3D(o); garderAmenagement(); rendre();
}
function pousser(o, dx, dy) {
  var ax = o.x, ay = o.y; o.x = Math.round((o.x + dx) * 10) / 10; o.y = Math.round((o.y + dy) * 10) / 10;
  var s = surfaceDe(o);
  if (!dansSurface(o, s) || !libre(o)) { o.x = ax; o.y = ay; dire(TA.place); return; }
  suivreEnfants(o, o.x - ax, o.y - ay); placer3D(o); garderAmenagement(); rendre();
}
function suivreEnfants(o, dx, dy) {
  amenagement.objets.forEach(function (x) {
    if (!x.sur || x.sur.split(":")[0] !== o.id) return;
    if (dx != null) { x.x += dx; x.y += dy; } else { var s = surfaceDe(x); borner(x, s); }
    placer3D(x);
  });
  if (dx == null) { garderAmenagement(); construireAtelier(); }
}
function supprimer(o) {
  if (o.type === "imprimante") { retirees.push(o.base); garderRetirees(); }
  else amenagement.objets.forEach(function (x) { if (x.sur && x.sur.split(":")[0] === o.id) { x.sur = null; x.z = 0; placerSur(x, surfaces()[0], 10); } });
  amenagement.objets = amenagement.objets.filter(function (x) { return x !== o; });
  selection = null; garderAmenagement(); dessiner.cle = null; construireAtelier();
}
function clavier() {
  window.addEventListener("keydown", function (e) {
    if (!edition || !selection || atelier.style.display === "none") return;
    var t = e.target && e.target.tagName; if (t === "INPUT" || t === "SELECT" || t === "TEXTAREA") return;
    var k = e.key, f = e.shiftKey ? 10 : 1;
    if (k === "ArrowLeft") pousser(selection, -pasFin * f, 0); else if (k === "ArrowRight") pousser(selection, pasFin * f, 0);
    else if (k === "ArrowUp") pousser(selection, 0, -pasFin * f); else if (k === "ArrowDown") pousser(selection, 0, pasFin * f);
    else if (k === "r" || k === "R") tourner(selection, e.shiftKey ? -90 : 90);
    else if (k === "Delete") supprimer(selection);
    else return;
    e.preventDefault();
  });
}

/* ---------- fiche, mise à jour de l'état, animation ---------- */
function ficheAtelier() {
  var f = document.getElementById("fiche"); if (!choisie || edition) { f.style.display = "none"; return; }
  f.style.display = "block"; remplirFiche(choisie, f);
  var ac = f.querySelector(".actions");
  var b = choisie.base;
  var r = document.createElement("button"); r.textContent = TA.retirer; r.onclick = function () { retirees.push(b); garderRetirees(); choisie = null; dessiner.cle = null; dessiner(); }; ac.appendChild(r);
  var x = document.createElement("button"); x.textContent = TA.fermer; x.onclick = function () { choisie = null; ficheAtelier(); }; ac.appendChild(x);
}
function majAtelier() {
  if (!rendu) return;
  Object.keys(vues).forEach(function (k) {
    var o = vues[k]; if (!o.nom) return;
    var c = COUL[APSAlertes.aspect(o.i)] || COUL.inconnu;
    if (o.nom.userData.couleur !== c) {
      var nv = etiquette((o.data && o.data.nom) || o.i.nom, c); nv.position.copy(o.nom.position); o.groupe.remove(o.nom); o.groupe.add(nv); o.nom = nv;
      o.led.material.color.set(c); o.led.material.emissive.set(c);
    }
    var p = o.i.etat.prog, code = o.i.etat.code;
    o.piece.scale.y = (code === "impression" || code === "pause" || code === "fini") && p != null ? Math.max(0.001, p * 0.35) : 0.001;
    o.piece.position.y = o.base0 + o.piece.scale.y / 2; o.piece.visible = o.piece.scale.y > 0.01;
    o.piece.material.color.setHex(code === "fini" ? 0x3ccf6e : 0x3d8bff);
    if (code !== "impression") { o.tete.position.x = o.forme === "tetes" ? -0.15 : 0; o.tete.position.z = 0.02; }  // à l'arrêt, la tête ne bouge pas
  });
  if (!glisse) ficheAtelier();
  placerCamera();
  if (!anime) { anime = true; requestAnimationFrame(animer); }
}
function animer() {
  if (atelier.style.display === "none") { anime = false; return; }
  horloge += 0.016;
  var bouge = false;
  Object.keys(vues).forEach(function (k) {
    var o = vues[k]; if (!o.tete || o.i.etat.code !== "impression") return;
    var dx = o.forme === "tetes" ? -0.15 : 0, amp = o.forme === "ouverte" ? 0.36 : 0.32;
    o.tete.position.x = dx + Math.sin(horloge * 3 + o.phase) * amp;     // gauche-droite
    o.tete.position.z = 0.02 + Math.cos(horloge * 1.7 + o.phase) * 0.16;
    if (o.forme === "ouverte") { var hz = 0.62 + o.piece.scale.y; o.portique.position.y = hz; o.tete.position.y = hz - 0.04; }
    bouge = true;
  });
  ventilos.forEach(function (v) { v.rotation.y += 0.35; });
  sourisAnim.forEach(function (sa) { sa.m.position.x = sa.x0 + Math.sin(horloge * 0.7) * 0.05 + Math.sin(horloge * 1.9) * 0.015; sa.m.position.z = sa.z0 + Math.cos(horloge * 0.5) * 0.035; sa.r.material.color.setHSL((horloge * 0.1) % 1, 0.8, 0.55); });
  if (ventilos.length || sourisAnim.length) bouge = true;
  if (ecrans.length && Math.floor(horloge * 20) !== Math.floor((horloge - 0.016) * 20)) { ecrans.forEach(function (e) { dessinerEcran(e.c, horloge); e.t.needsUpdate = true; }); }
  if (ecrans.length) bouge = true;
  placerCamera();
  if (bouge) requestAnimationFrame(animer); else anime = false;
}

/* ---------- « + » flottants au-dessus des étages libres : ajouter une imprimante à cet endroit ---------- */
var plusEtages = [];
function creerPlusEtages() {
  plusEtages = [];
  if (edition && amenagement) {
    var P = amenagement.piece;
    [["droite", P.l * K + 0.4, 1.2, P.p * K / 2], ["devant", P.l * K / 2, 0.6, P.p * K + 0.4]].forEach(function (c) {
      var sp = spritePlus(); sp.scale.set(0.38, 0.38, 1); sp.position.set(c[1], c[2], c[3]); sp.renderOrder = 7;
      var rond = new THREE.Sprite(new THREE.SpriteMaterial({ map: rondTexture(), depthTest: false, transparent: true })); rond.scale.set(0.5, 0.5, 1); rond.position.copy(sp.position); rond.renderOrder = 6;
      racine.add(rond); racine.add(sp); plusEtages.push({ sprite: sp, rond: rond, agrandir: c[0] });
    });
  }
  surfaces().forEach(function (s) {
    if (!s.meuble) return;
    var essai = { id: "__essai", type: "imprimante", l: 50, p: 50, h: 50, rot: s.meuble.rot || 0, x: 0, y: 0 };
    if (!placerSur(essai, s, 10)) return;                      // pas de place : pas de « + »
    var sp = spritePlus(); sp.material = sp.material.clone(); sp.material.opacity = 0.85; sp.material.transparent = true;
    sp.scale.set(0.34, 0.34, 1);                              // un sprite fait toujours face à la caméra
    sp.position.set(essai.x * K, (s.z + 30) * K, essai.y * K); sp.userData = { surface: s.id };
    var rond = new THREE.Sprite(new THREE.SpriteMaterial({ map: rondTexture(), depthTest: false, transparent: true, opacity: 0.9 }));
    rond.scale.set(0.42, 0.42, 1); rond.position.copy(sp.position); rond.renderOrder = 6; sp.renderOrder = 7;
    racine.add(rond); racine.add(sp); plusEtages.push({ sprite: sp, rond: rond, surface: s.id });
  });
}
var rondTex = null;
function rondTexture() {
  if (rondTex) return rondTex;
  var c = document.createElement("canvas"); c.width = c.height = 128; var g = c.getContext("2d");
  g.fillStyle = "rgba(232,89,12,0.95)"; g.beginPath(); g.arc(64, 64, 58, 0, Math.PI * 2); g.fill();
  return (rondTex = new THREE.CanvasTexture(c));
}
function plusSous(e) {
  if (!plusEtages.length) return null;
  var t = rayon(e).intersectObjects(plusEtages.map(function (p) { return p.rond; }))[0];
  if (!t) return null;
  return plusEtages.filter(function (p) { return p.rond === t.object; })[0];
}
// Petite fenêtre : quelle imprimante poser ici, et sous quel nom
function fenetreAjoutImprimante(surfaceId) {
  fermerMenus();
  var d = document.createElement("div"); d.className = "fenetreAtelier"; d.id = "apsAjoutImp";
  var h = document.createElement("h3"); h.textContent = TA.menuAjoutImp; d.appendChild(h);
  var l1 = document.createElement("label"), s1 = document.createElement("span"), sel = document.createElement("select");
  s1.textContent = TA.choisirImp; sel.style.width = "200px";
  var placees = {}; amenagement.objets.forEach(function (o) { if (o.type === "imprimante") placees[o.base] = o; });
  visibles().forEach(function (i) { var op = document.createElement("option"); op.value = i.base; op.textContent = i.nom + (placees[i.base] && placees[i.base].sur === surfaceId ? " \u2713" : ""); sel.appendChild(op); });
  var opn = document.createElement("option"); opn.value = "__nouvelle"; opn.textContent = TA.nouvelle; sel.appendChild(opn);
  l1.appendChild(s1); l1.appendChild(sel); d.appendChild(l1);
  var l2 = document.createElement("label"), s2 = document.createElement("span"), nom = document.createElement("input");
  s2.textContent = TA.nomImp; nom.type = "text"; nom.maxLength = 40; nom.style.width = "200px"; l2.appendChild(s2); l2.appendChild(nom); d.appendChild(l2);
  function majNom() { var o = placees[sel.value]; var i = liste.filter(function (x) { return x.base === sel.value; })[0]; nom.value = (o && o.nom) || (i ? i.nom : ""); nom.disabled = sel.value === "__nouvelle"; }
  sel.onchange = majNom; majNom();
  var ok = document.createElement("button"); ok.className = "actif"; ok.textContent = TA.poser;
  ok.onclick = function () {
    if (sel.value === "__nouvelle") { d.remove(); connecter(); return; }
    var s = surfaces().filter(function (x) { return x.id === surfaceId; })[0]; if (!s) { d.remove(); return; }
    var o = placees[sel.value];
    if (!o) { o = { id: nouvelId(), type: "imprimante", base: sel.value, l: 50, p: 50, h: 50, rot: 0, z: 0, sur: null, x: 0, y: 0 }; amenagement.objets.push(o); }
    var avant = JSON.stringify(o); o.rot = s.meuble ? (s.meuble.rot || 0) : 0;
    if (!placerSur(o, s, 5)) { Object.assign(o, JSON.parse(avant)); dire(TA.place); return; }
    var i = liste.filter(function (x) { return x.base === sel.value; })[0];
    o.nom = nom.value.trim() && (!i || nom.value.trim() !== i.nom) ? nom.value.trim() : undefined;
    var k = retirees.indexOf(o.base); if (k >= 0) { retirees.splice(k, 1); garderRetirees(); }
    d.remove(); garderAmenagement(); construireAtelier();
  };
  var non = document.createElement("button"); non.textContent = TA.annuler; non.style.marginTop = "6px"; non.onclick = function () { d.remove(); };
  d.appendChild(ok); d.appendChild(non); atelier.appendChild(d);
}

/* ---------- clic droit : menu de l'objet ---------- */
function fermerMenus() { var m = document.getElementById("apsMenu"); if (m) m.remove(); }
function menuObjet(o, e) {
  fermerMenus();
  if (!edition) basculerEdition(true);
  selectionner(o);
  var m = document.createElement("div"); m.id = "apsMenu";
  function item(t, f) { var b = document.createElement("button"); b.textContent = t; b.onclick = function () { fermerMenus(); f(); }; m.appendChild(b); return b; }
  function rangee(boutons) { var r = document.createElement("div"); r.className = "rangee"; boutons.forEach(function (x) { var b = document.createElement("button"); b.textContent = x[0]; b.title = x[2] || ""; b.onclick = function (ev) { ev.stopPropagation(); x[1](); }; r.appendChild(b); }); m.appendChild(r); }
  var titre = document.createElement("div"); titre.className = "titre";
  if (o.type === "imprimante") { var i = liste.filter(function (x) { return x.base === o.base; })[0]; titre.textContent = o.nom || (i ? i.nom : TA.imprimante); }
  else titre.textContent = TA.meubles[o.type] || o.type;
  m.appendChild(titre);
  item("\u2725 " + TA.menuDeplacer, function () { suivreSouris(o); });
  var lr = document.createElement("div"); lr.className = "note"; lr.textContent = TA.menuRotLibre; m.appendChild(lr);
  rangee([["\u27f2 90\u00b0", function () { tourner(o, -90); }], ["\u27f2 15\u00b0", function () { tourner(o, -15); }], ["15\u00b0 \u27f3", function () { tourner(o, 15); }], ["90\u00b0 \u27f3", function () { tourner(o, 90); }]]);
  var curseur = document.createElement("input"); curseur.type = "range"; curseur.min = 0; curseur.max = 359; curseur.value = Math.round(o.rot);
  curseur.oninput = function () { var av = o.rot; o.rot = +curseur.value; var s = surfaceDe(o); borner(o, s); if (!dansSurface(o, s) || !libre(o)) { o.rot = av; return; } placer3D(o); suivreEnfants(o, 0, 0); rendre(); };
  curseur.onchange = function () { garderAmenagement(); };
  m.appendChild(curseur);
  var lb = document.createElement("div"); lb.className = "note"; lb.textContent = TA.menuBasculer; m.appendChild(lb);
  rangee([["\u21bb X", function () { o.rx = ((o.rx || 0) + 90) % 360; placer3D(o); garderAmenagement(); rendre(); }, "X"], ["\u21bb Z", function () { o.rz = ((o.rz || 0) + 90) % 360; placer3D(o); garderAmenagement(); rendre(); }, "Z"], ["0", function () { o.rx = 0; o.rz = 0; placer3D(o); garderAmenagement(); rendre(); }]]);
  if (o.type !== "imprimante") item("\u2922 " + TA.menuRedim, function () { selectionner(o); montrerPoignees(true); });
  if (surfaces().some(function (s) { return s.meuble === o; })) item("+ " + TA.menuAjoutImp, function () {
    var s = surfaces().filter(function (x) { return x.meuble === o; }).reverse().filter(function (x) { var t = { id: "__e", type: "imprimante", l: 50, p: 50, h: 50, rot: o.rot, x: 0, y: 0 }; return placerSur(t, x, 10); })[0];
    if (s) fenetreAjoutImprimante(s.id); else dire(TA.place);
  });
  if (o.type !== "imprimante") item("\u29c9 " + TA.dupliquer, function () {
    var c = JSON.parse(JSON.stringify(o)); c.id = nouvelId();
    if (!placerSur(c, surfaceDe(o), 10)) { dire(TA.place); return; }
    amenagement.objets.push(c); garderAmenagement(); construireAtelier(); selectionner(c);
  });
  var sup = item("\u2715 " + (o.type === "imprimante" ? TA.retirer : TA.supprimer), function () { supprimer(o); }); sup.className = "danger";
  var r = atelier.getBoundingClientRect();
  m.style.left = Math.min(e.clientX - r.left, r.width - 230) + "px"; m.style.top = Math.min(e.clientY - r.top, r.height - 360) + "px";
  atelier.appendChild(m);
}
// « Déplacer » depuis le menu : l'objet suit la souris jusqu'au prochain clic
function suivreSouris(o) {
  commencerGlisse(o, null); glisse.suivi = true;
}

/* ---------- poignées de redimensionnement ---------- */
var poignees = [], cadre = null, redim = null;
function montrerPoignees(oui) {
  poignees.forEach(function (p) { racine.remove(p); }); poignees = [];
  if (cadre) { racine.remove(cadre); cadre = null; }
  var o = selection; if (!oui || !o || !vues[o.id] || o.type === "imprimante") { rendre(); return; }
  cadre = new THREE.BoxHelper(vues[o.id].groupe, 0xE8590C); racine.add(cadre);
  var b = new THREE.Box3().setFromObject(vues[o.id].groupe), c = b.getCenter(new THREE.Vector3());
  var r = o.rot * Math.PI / 180, ax = new THREE.Vector3(Math.cos(r), 0, Math.sin(r)), az = new THREE.Vector3(-Math.sin(r), 0, Math.cos(r));
  var base = new THREE.Vector3(o.x * K, (o.z || 0) * K, o.y * K);
  [["l", base.clone().addScaledVector(ax, o.l * K / 2).setY(c.y), ax], ["p", base.clone().addScaledVector(az, o.p * K / 2).setY(c.y), az], ["h", new THREE.Vector3(base.x, b.max.y, base.z), new THREE.Vector3(0, 1, 0)]].forEach(function (d) {
    var m = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), new THREE.MeshBasicMaterial({ color: 0xE8590C, depthTest: false }));
    m.renderOrder = 8; m.position.copy(d[1]); m.userData = { dim: d[0], axe: d[2] }; racine.add(m); poignees.push(m);
  });
  rendre();
}
function poigneeSous(e) { if (!poignees.length) return null; var t = rayon(e).intersectObjects(poignees)[0]; return t ? t.object : null; }
function commencerRedim(p, e) {
  var o = selection, v = new THREE.Vector3();
  // combien de pixels à l'écran pour 1 cm le long de l'axe de la poignée
  var a = p.position.clone().project(camera), b2 = p.position.clone().addScaledVector(p.userData.axe, K * 10).project(camera);
  var r = rendu.domElement.getBoundingClientRect(), dx = (b2.x - a.x) * r.width / 2, dy = -(b2.y - a.y) * r.height / 2, n = Math.hypot(dx, dy) / 10 || 1;
  redim = { o: o, dim: p.userData.dim, x: e.clientX, y: e.clientY, ux: dx / (n * 10), uy: dy / (n * 10), parCm: n, avant: JSON.stringify(o), v0: o[p.userData.dim] };
}
function bougerRedim(e) {
  var o = redim.o, d = ((e.clientX - redim.x) * redim.ux + (e.clientY - redim.y) * redim.uy) / redim.parCm;
  var mini = { l: 20, p: 20, h: 20 }[redim.dim], maxi = { l: 1000, p: 500, h: 400 }[redim.dim];
  // agrandir d'un côté : la moitié du changement décale le centre (le bord opposé ne bouge pas)
  var nv = Math.max(mini, Math.min(maxi, Math.round(redim.v0 + d))), delta = nv - o[redim.dim];
  if (!delta) return;
  o[redim.dim] = nv;
  if (redim.dim !== "h") { var r = o.rot * Math.PI / 180, ax = redim.dim === "l" ? [Math.cos(r), Math.sin(r)] : [-Math.sin(r), Math.cos(r)]; o.x += ax[0] * delta / 2; o.y += ax[1] * delta / 2; }
  if (o.type === "etagere" && redim.dim === "h") o.etages = Math.max(1, Math.min(o.etages || 1, Math.floor((o.h - 4) / 52)));
  redim.ok = dansSurface(o, surfaceDe(o)) && libre(o);
  reconstruireUn(o); teinter(o, redim.ok ? 0x5a2a0a : 0xd93a2b);
}
function finirRedim() {
  var o = redim.o;
  if (!redim.ok && redim.ok !== undefined) { Object.assign(o, JSON.parse(redim.avant)); dire(TA.place); }
  else if ((o.type === "bureau" || o.type === "table" || o.type === "etabli") && redim.dim === "h") adapterChaises(o);
  redim = null; garderAmenagement(); construireAtelier(); selectionner(o); montrerPoignees(true);
}
// Une table plus basse ou plus haute : les chaises proches suivent (assise environ 30 cm sous le plateau)
function adapterChaises(t) {
  amenagement.objets.forEach(function (c) {
    if (c.type !== "chaise" || c.sur) return;
    if (Math.hypot(c.x - t.x, c.y - t.y) > Math.max(t.l, t.p) / 2 + 80) return;
    c.h = Math.max(50, Math.min(140, Math.round((t.h - 30) * 2)));
  });
}
function reconstruireUn(o) {
  var v = vues[o.id]; if (!v) return;
  racine.remove(v.groupe); var nv = meuble3D(o); nv.data = o; racine.add(nv.groupe); vues[o.id] = nv; placer3D(o);
  amenagement.objets.forEach(function (x) { if (x.sur && x.sur.split(":")[0] === o.id) { x.z = surfaceDe(x).z; placer3D(x); } });
  if (cadre) { racine.remove(cadre); cadre = new THREE.BoxHelper(nv.groupe, 0xE8590C); racine.add(cadre); }
  rendre();
}


/* ---------- Visite : se promener dans l'atelier à hauteur d'yeux ---------- */
var visite = null, touches = {};
function basculerVisite(oui) {
  if (oui && !amenagement) return;
  if (oui) {
    if (edition) basculerEdition(false);
    var P = amenagement.piece;
    visite = { x: P.l * K / 2, z: P.p * K * 0.85, lacet: Math.PI, tangage: -0.08, t: performance.now() };
  } else visite = null;
  document.getElementById("bVisite").textContent = oui ? TA.visiteFin : TA.visite;
  document.getElementById("bVisite").className = oui ? "actif" : "";
  document.getElementById("bAmenager").style.display = oui ? "none" : "";
  document.getElementById("aide3d").textContent = oui ? TA.aideVisite : TA.aide;
  if (oui) requestAnimationFrame(marcher); else placerCamera();
}
function marcher(t) {
  if (!visite || atelier.style.display === "none") return;
  var dt = Math.min(0.05, (t - visite.t) / 1000); visite.t = t;
  var v = 1.4 * 100 * K * dt, av = 0, cote = 0;
  if (touches.z || touches.w || touches.arrowup) av += 1;
  if (touches.s || touches.arrowdown) av -= 1;
  if (touches.q || touches.a || touches.arrowleft) cote -= 1;
  if (touches.d || touches.arrowright) cote += 1;
  var dx = Math.sin(visite.lacet), dz = Math.cos(visite.lacet);
  visite.x += (dx * av - dz * cote) * v; visite.z += (dz * av + dx * cote) * v;
  var P = amenagement.piece; visite.x = Math.min(P.l * K - 0.3, Math.max(0.3, visite.x)); visite.z = Math.min(P.p * K + 3, Math.max(0.3, visite.z));
  var oeil = 165 * K;
  camera.position.set(visite.x, oeil, visite.z);
  camera.lookAt(visite.x + Math.sin(visite.lacet) * Math.cos(visite.tangage), oeil + Math.sin(visite.tangage), visite.z + Math.cos(visite.lacet) * Math.cos(visite.tangage));
  rendre();
  requestAnimationFrame(marcher);
}
window.addEventListener("keydown", function (e) {
  if (!visite) return; var t = e.target && e.target.tagName; if (t === "INPUT" || t === "SELECT") return;
  if (e.key === "Escape") { basculerVisite(false); return; }
  touches[e.key.toLowerCase()] = true; if (e.key.indexOf("Arrow") === 0) e.preventDefault();
});
window.addEventListener("keyup", function (e) { touches[e.key.toLowerCase()] = false; });
