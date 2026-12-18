/* APslicer : vue « Mur » (par défaut à partir de 2 imprimantes) et vue « Surveillance ».
   Mur : un grand mur sombre de casiers éclairés, une imprimante par casier, comme une vraie ferme.
     - la lumière du casier dit l'état : bleu = imprime, vert = fini, blanc = libre, gris = éteinte,
       orange = en pause, rouge = erreur ; la tête bouge seulement pendant l'impression ;
     - les casiers vides ont un « + » pour ajouter une imprimante ; on range une imprimante ailleurs en la
       faisant glisser dans un autre casier ;
     - plusieurs panneaux côte à côte (défilement gauche/droite), zoom pour tout voir d'un coup ;
     - recherche en haut : propositions pendant la frappe, Entrée = le mur glisse jusqu'à l'imprimante,
       qui clignote, puis sa fiche s'ouvre ;
     - clic sur une imprimante : sa fiche (états, températures, caméra, Ouvrir, fenêtre à part…).
   Surveillance : toutes les caméras à la fois avec l'état par-dessus ; clic = en grand, « ← Retour ».
   Le rangement reste sur cet ordinateur (localStorage « aps_mur »). */

var TM = (navigator.language || "").toLowerCase().indexOf("fr") === 0 ? {
  mur: "Mur", surveillance: "Surveillance", perso: "Atelier personnalis\u00e9", chercher: "Chercher une imprimante\u2026",
  zoom: "Zoom", ajouter: "Ajouter", vide: "Casier libre", aucune: "Aucune imprimante ne correspond",
  pasCamera: "Pas de cam\u00e9ra", retour: "\u2190 Retour", fenetre: "Fen\u00eatre \u00e0 part", panneau: "Panneau", sansCam: "Imprimantes sans cam\u00e9ra",
  choisir: "Quelle imprimante mettre ici ?", nouvelle: "+ Connecter une nouvelle imprimante", annuler: "Annuler", fermer: "Fermer",
  cameras: "\uD83D\uDCF7 Cam\u00e9ras", reglages: "\u2699 R\u00e9glages", creerPerso: "\u2726 Cr\u00e9er mon atelier personnalis\u00e9", ouvrirPerso: "\u2726 Mon atelier personnalis\u00e9",
  retourAtelier: "\u2190 Retour \u00e0 l'atelier", reglagesTitre: "Apparence de l'atelier", couleursEtat: "Couleur de chaque \u00e9tat",
  etats: { impression: "En impression", fini: "Termin\u00e9", libre: "Libre", pause: "En pause", horsligne: "Hors ligne", erreur: "Erreur" },
  fond: "Fond du mur", fondDefaut: "Par d\u00e9faut", imageTitre: "Image d'une imprimante", imageTexte: "Si ton imprimante n'a pas d'image, ou pour mettre ta propre photo :",
  importer: "Importer une image\u2026", retirerImage: "Remettre l'image d'origine", toutRemettre: "Tout remettre par d\u00e9faut", tropGros: "Image trop lourde pour \u00eatre gard\u00e9e"
} : {
  mur: "Wall", surveillance: "Monitoring", perso: "Custom workshop", chercher: "Find a printer\u2026",
  zoom: "Zoom", ajouter: "Add", vide: "Free slot", aucune: "No printer matches",
  pasCamera: "No camera", retour: "\u2190 Back", fenetre: "Separate window", panneau: "Panel", sansCam: "Printers without a camera",
  choisir: "Which printer goes here?", nouvelle: "+ Connect a new printer", annuler: "Cancel", fermer: "Close",
  cameras: "\uD83D\uDCF7 Cameras", reglages: "\u2699 Settings", creerPerso: "\u2726 Create my custom workshop", ouvrirPerso: "\u2726 My custom workshop",
  retourAtelier: "\u2190 Back to the workshop", reglagesTitre: "Workshop appearance", couleursEtat: "Colour of each state",
  etats: { impression: "Printing", fini: "Finished", libre: "Idle", pause: "Paused", horsligne: "Offline", erreur: "Error" },
  fond: "Wall background", fondDefaut: "Default", imageTitre: "Picture of a printer", imageTexte: "If your printer has no picture, or to use your own photo:",
  importer: "Import a picture\u2026", retirerImage: "Back to the original picture", toutRemettre: "Reset everything", tropGros: "Picture too heavy to be kept"
};
var LUMIERE_ORIGINE = { impression: "#3d8bff", fini: "#3ccf6e", libre: "#f4f4f4", horsligne: "#7d7d7d", pause: "#ff9f1a", erreur: "#ff4d4f", inconnu: "#bdbdbd" };
var LUMIERE = Object.assign({}, LUMIERE_ORIGINE);
// Réglages d'apparence (couleur de chaque état, fond du mur, images importées) : sur cet ordinateur seulement
var apparence = { couleurs: {}, fond: "", images: {} };
try { var ap0 = JSON.parse(localStorage.getItem("aps_apparence") || "null"); if (ap0) apparence = Object.assign(apparence, ap0); } catch (e) {}
function appliquerApparence() {
  Object.keys(LUMIERE_ORIGINE).forEach(function (k) { LUMIERE[k] = apparence.couleurs[k] || LUMIERE_ORIGINE[k]; if (typeof COUL === "object" && k !== "inconnu") COUL[k] = LUMIERE[k]; });
  var m = document.getElementById("mur"); if (m) m.style.background = apparence.fond || "";
}
function garderApparence() { try { localStorage.setItem("aps_apparence", JSON.stringify(apparence)); } catch (e) { dire(TM.tropGros); } appliquerApparence(); }
appliquerApparence();
var COLS = 4, LIGNES = 3, PAR_PANNEAU = COLS * LIGNES;

/* ---------- rangement : quelle imprimante dans quel casier ---------- */
var rangement = {};
try { rangement = JSON.parse(localStorage.getItem("aps_mur") || "{}") || {}; } catch (e) { rangement = {}; }
function garderRangement() { try { localStorage.setItem("aps_mur", JSON.stringify(rangement)); } catch (e) {} }
function casierDe(i) { return rangement[i.base]; }
function ranger() {
  var pris = {};
  visibles().forEach(function (i) { var c = rangement[i.base]; if (c != null && !pris[c]) pris[c] = i.base; else delete rangement[i.base]; });
  visibles().forEach(function (i) { if (rangement[i.base] == null) { var c = 0; while (pris[c]) c++; rangement[i.base] = c; pris[c] = i.base; } });
  garderRangement();
  var max = 0; Object.keys(rangement).forEach(function (b) { max = Math.max(max, rangement[b]); });
  return Math.max(1, Math.ceil((max + 2) / PAR_PANNEAU));   // toujours au moins un casier libre
}

/* ---------- dessin d'une imprimante vue de face (4 silhouettes) ---------- */
function silhouetteMur(nom) { return typeof silhouette === "function" ? silhouette(nom) : "ouverte"; }
function svgImprimante(nom) {
  var f = silhouetteMur(nom), s = '<svg viewBox="0 0 200 160" class="dessin">';
  s += '<defs><linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3d43"/><stop offset="1" stop-color="#1c1e21"/></linearGradient>'
     + '<linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c9d7e3" stop-opacity=".22"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="#9fb7c9" stop-opacity=".18"/></linearGradient>'
     + '<linearGradient id="g3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d7b46a"/><stop offset="1" stop-color="#8f6d2c"/></linearGradient></defs>';
  if (f === "ouverte") {
    s += '<rect x="30" y="132" width="140" height="18" rx="4" fill="url(#g1)"/>';
    s += '<rect x="36" y="22" width="9" height="112" fill="#b9bec4"/><rect x="155" y="22" width="9" height="112" fill="#b9bec4"/><rect x="36" y="18" width="128" height="9" rx="2" fill="#b9bec4"/>';
    s += '<rect x="48" y="122" width="104" height="7" rx="1.5" fill="url(#g3)"/>';
    s += '<g class="portique"><rect x="40" y="74" width="120" height="6" fill="#c9ced4"/><g class="tete"><rect x="88" y="62" width="24" height="26" rx="4" fill="#141516"/><rect x="88" y="62" width="24" height="6" rx="2" fill="#E8590C"/><circle cx="100" cy="78" r="5" fill="#2b2b2b"/><path d="M97 88 h6 l-3 5z" fill="#d9a441"/></g></g>';
    s += '<rect x="132" y="134" width="30" height="13" rx="2" fill="#0b0f14" stroke="#333"/><rect x="135" y="137" width="24" height="7" fill="#2c6aa8" opacity=".8"/>';
    s += '<circle cx="100" cy="10" r="0" fill="none"/>';
  } else {
    var dy = f === "couleurs" ? 26 : 0;
    if (f === "couleurs") {
      s += '<rect x="28" y="4" width="144" height="26" rx="5" fill="url(#g1)"/><rect x="34" y="8" width="132" height="16" rx="3" fill="#30363d" opacity=".75"/>';
      ["#E8590C", "#3d8bff", "#3ccf6e", "#f2f2f2"].forEach(function (c, k) { s += '<circle cx="' + (52 + k * 32) + '" cy="16" r="7" fill="' + c + '"/><circle cx="' + (52 + k * 32) + '" cy="16" r="2.5" fill="#111"/>'; });
    }
    s += '<rect x="24" y="' + (8 + dy) + '" width="152" height="' + (142 - dy) + '" rx="9" fill="url(#g1)"/>';
    s += '<rect x="34" y="' + (18 + dy) + '" width="132" height="' + (106 - dy) + '" rx="4" fill="#0e1012"/>';
    s += '<rect x="36" y="' + (20 + dy) + '" width="128" height="3" fill="#fff3d6" opacity=".7"/>';
    s += '<rect x="48" y="112" width="104" height="6" rx="1.5" fill="url(#g3)"/>';
    s += '<rect x="38" y="' + (36 + dy) + '" width="124" height="4" fill="#8d939a"/>';
    if (f === "tetes") {
      s += '<g opacity=".9">'; [0, 1, 2, 3].forEach(function (k) { s += '<rect x="' + (44 + k * 30) + '" y="' + (24 + dy) + '" width="16" height="11" rx="2" fill="' + ["#3d8bff", "#3ccf6e", "#eee", "#e0b400"][k] + '"/>'; }); s += '</g>';
    }
    s += '<g class="tete"><rect x="88" y="' + (40 + dy) + '" width="24" height="22" rx="4" fill="#141516"/><rect x="88" y="' + (40 + dy) + '" width="24" height="5" rx="2" fill="#E8590C"/><circle cx="100" cy="' + (55 + dy) + '" r="4.5" fill="#2b2b2b"/></g>';
    s += '<rect x="34" y="' + (18 + dy) + '" width="132" height="' + (106 - dy) + '" rx="4" fill="url(#g2)"/>';
    s += '<rect x="150" y="' + (52 + dy) + '" width="4" height="34" rx="2" fill="#aab0b7"/>';
    s += '<rect x="40" y="130" width="34" height="13" rx="2" fill="#0b0f14" stroke="#333"/><rect x="43" y="133" width="28" height="7" fill="#2c6aa8" opacity=".8"/>';
  }
  s += '<rect class="piece" x="86" width="28" rx="2" fill="#3d8bff"/>';
  return s + "</svg>";
}

// Le visuel du casier : l'image importée par l'utilisateur, sinon celle de l'assistant de choix d'imprimante,
// sinon un dessin. La tête animée et la pièce qui monte se posent par-dessus.
function visuelImprimante(i) {
  var src = apparence.images[i.base] || i.image;
  if (!src) return svgImprimante(i.nom);
  return '<div class="photo"><img src="' + String(src).replace(/"/g, "&quot;") + '" alt="" onerror="this.parentNode.outerHTML=svgImprimante(\'' + i.nom.replace(/[\\'"]/g, "") + '\')"><div class="reflet"></div><div class="activite"><i></i></div></div>';
}

/* ---------- le mur ---------- */
var murZoom = 0.85;
try { murZoom = Math.min(1.4, Math.max(0.35, +localStorage.getItem("aps_mur_zoom") || 0.85)); } catch (e) {}
function dessinerMur() {
  var zone = document.getElementById("mur"); if (!zone) return;
  var nb = ranger();
  if (!zone.firstChild) construireMur(zone);
  var murs = zone.querySelector(".panneaux");
  murs.style.setProperty("--zoom", murZoom);
  while (murs.children.length < nb) {
    var p = document.createElement("div"); p.className = "panneau"; var k = murs.children.length;
    var t = document.createElement("div"); t.className = "nomPanneau"; t.textContent = TM.panneau + " " + (k + 1); p.appendChild(t);
    var g = document.createElement("div"); g.className = "casiers"; p.appendChild(g);
    for (var c = 0; c < PAR_PANNEAU; c++) g.appendChild(nouveauCasier(k * PAR_PANNEAU + c));
    murs.appendChild(p);
  }
  while (murs.children.length > nb) murs.removeChild(murs.lastChild);
  var parCasier = {}; visibles().forEach(function (i) { parCasier[rangement[i.base]] = i; });
  Array.prototype.forEach.call(murs.querySelectorAll(".casier"), function (el) { remplirCasier(el, parCasier[+el.dataset.n]); });
}
function construireMur(zone) {
  var haut = document.createElement("div"); haut.className = "murHaut";
  var rech = document.createElement("div"); rech.className = "recherche";
  var inp = document.createElement("input"); inp.type = "search"; inp.placeholder = TM.chercher; inp.id = "murRecherche"; inp.autocomplete = "off";
  var props = document.createElement("div"); props.className = "propositions";
  rech.appendChild(inp); rech.appendChild(props); haut.appendChild(rech);
  var droite = document.createElement("div"); droite.className = "murBoutons";
  [["cameras", function () { choisirMode("surv"); }], ["reglages", reglagesApparence], [amenagement ? "ouvrirPerso" : "creerPerso", function () { choisirMode("atelier"); }]].forEach(function (b) {
    var x = document.createElement("button"); x.textContent = TM[b[0]]; x.onclick = b[1]; if (b[0].indexOf("Perso") > 0) x.className = "accent"; droite.appendChild(x);
  });
  haut.appendChild(droite);
  var z = document.createElement("label"); z.className = "zoom"; z.textContent = TM.zoom + " ";
  var r = document.createElement("input"); r.type = "range"; r.min = 35; r.max = 140; r.value = Math.round(murZoom * 100);
  r.oninput = function () { murZoom = r.value / 100; try { localStorage.setItem("aps_mur_zoom", murZoom); } catch (e) {} zone.querySelector(".panneaux").style.setProperty("--zoom", murZoom); };
  z.appendChild(r); haut.appendChild(z);
  zone.appendChild(haut);
  var murs = document.createElement("div"); murs.className = "panneaux"; zone.appendChild(murs);
  // recherche : propositions + Entrée = glisser jusqu'à l'imprimante
  var choix = -1, trouvees = [];
  function proposer() {
    var q = inp.value.trim().toLowerCase(); props.innerHTML = ""; choix = -1;
    if (!q) { props.style.display = "none"; return; }
    trouvees = visibles().filter(function (i) { return (i.nom + " " + (i.base || "") + " " + (T[i.etat.code] || "")).toLowerCase().indexOf(q) >= 0; }).slice(0, 8);
    if (!trouvees.length) { var v = document.createElement("div"); v.className = "rien"; v.textContent = TM.aucune; props.appendChild(v); }
    trouvees.forEach(function (i, k) {
      var d = document.createElement("div"); d.className = "prop";
      var pt = document.createElement("span"); pt.className = "point"; pt.style.background = LUMIERE[i.etat.code] || LUMIERE.inconnu; d.appendChild(pt);
      var nm = document.createElement("span"); nm.textContent = i.nom; d.appendChild(nm);
      var et = document.createElement("small"); et.textContent = T[i.etat.code] || ""; d.appendChild(et);
      d.onmousedown = function (e) { e.preventDefault(); aller(i); };
      props.appendChild(d);
    });
    props.style.display = "block";
  }
  inp.oninput = proposer;
  inp.onkeydown = function (e) {
    var items = props.querySelectorAll(".prop");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault(); if (!items.length) return;
      choix = (choix + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length;
      Array.prototype.forEach.call(items, function (x, k) { x.classList.toggle("choisi", k === choix); });
    } else if (e.key === "Enter") { var i = trouvees[choix >= 0 ? choix : 0]; if (i) aller(i); }
    else if (e.key === "Escape") { inp.value = ""; proposer(); }
  };
  inp.onblur = function () { setTimeout(function () { props.style.display = "none"; }, 150); };
  function aller(i) {
    props.style.display = "none"; inp.blur();
    var el = zone.querySelector('.casier[data-n="' + rangement[i.base] + '"]'); if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center", inline: "center" });       // le mur glisse jusqu'au casier
    el.classList.remove("trouve"); void el.offsetWidth; el.classList.add("trouve");
    setTimeout(function () { ficheMur(i); }, 900);
  }
}
function nouveauCasier(n) {
  var el = document.createElement("div"); el.className = "casier"; el.dataset.n = n;
  el.innerHTML = '<div class="lampe"></div><div class="contenu"></div><div class="plaque"><span class="point"></span><span class="nom"></span></div><div class="etatTxt"></div><div class="barre"><i></i></div>';
  el.ondragover = function (e) { e.preventDefault(); el.classList.add("survol"); };
  el.ondragleave = function () { el.classList.remove("survol"); };
  el.ondrop = function (e) {
    e.preventDefault(); el.classList.remove("survol");
    var base = e.dataTransfer.getData("text/aps-base"); if (!base) return;
    var dest = +el.dataset.n, depuis = rangement[base];
    Object.keys(rangement).forEach(function (b) { if (rangement[b] === dest) rangement[b] = depuis; });   // échange
    rangement[base] = dest; garderRangement(); dessinerMur();
  };
  return el;
}
function remplirCasier(el, i) {
  var cont = el.querySelector(".contenu"), cle = i ? i.base + "|" + i.nom : "";
  el.classList.toggle("libre", !i);
  if (el.dataset.cle !== cle) {
    el.dataset.cle = cle;
    cont.innerHTML = i ? visuelImprimante(i) : '<div class="plus">+</div><div class="videTexte">' + TM.vide + "</div>";
    el.draggable = !!i;
    el.ondragstart = i ? function (e) { e.dataTransfer.setData("text/aps-base", i.base); } : null;
    el.onclick = i ? function () { ficheMur(i); } : function () { choisirPourCasier(+el.dataset.n); };
    el.title = i ? i.nom : TM.ajouter;
  }
  var code = i ? i.etat.code : "vide", c = i ? (LUMIERE[code] || LUMIERE.inconnu) : "#3a3d42";
  el.style.setProperty("--lumiere", c);
  el.dataset.etat = code;
  el.querySelector(".point").style.background = i ? c : "transparent";
  el.querySelector(".nom").textContent = i ? i.nom : "";
  var p = i ? i.etat.prog : null;
  el.querySelector(".etatTxt").textContent = i ? (T[code] || "") + (p != null && code === "impression" ? " \u00b7 " + Math.round(p * 100) + " %" : "") : "";
  el.querySelector(".barre i").style.width = p != null && (code === "impression" || code === "pause" || code === "fini") ? Math.round(p * 100) + "%" : "0";
  var piece = el.querySelector(".piece");
  if (piece) { var h = p != null && (code === "impression" || code === "pause" || code === "fini") ? Math.max(1, p * 34) : 0; piece.setAttribute("height", h); piece.setAttribute("y", 112 - h); piece.setAttribute("fill", code === "fini" ? "#3ccf6e" : "#3d8bff"); }
}
// Casier vide : choisir une imprimante déjà connectée (elle déménage ici) ou en connecter une nouvelle
function choisirPourCasier(n) {
  var d = document.createElement("div"); d.className = "fenetreAtelier"; d.id = "murChoix";
  var h = document.createElement("h3"); h.textContent = TM.choisir; d.appendChild(h);
  var l = document.createElement("div"); l.className = "listeChoix";
  visibles().forEach(function (i) {
    var b = document.createElement("button"); b.textContent = i.nom;
    b.onclick = function () { rangement[i.base] = n; garderRangement(); d.remove(); dessinerMur(); };
    l.appendChild(b);
  });
  d.appendChild(l);
  var nv = document.createElement("button"); nv.className = "actif"; nv.textContent = TM.nouvelle; nv.onclick = function () { d.remove(); connecter(); }; d.appendChild(nv);
  var an = document.createElement("button"); an.textContent = TM.annuler; an.style.marginTop = "6px"; an.onclick = function () { d.remove(); }; d.appendChild(an);
  document.getElementById("mur").appendChild(d);
}
// Fiche d'une imprimante par-dessus le mur
var murChoisie = null;
function ficheMur(i) {
  murChoisie = i;
  var f = document.getElementById("murFiche");
  if (!f) { f = document.createElement("div"); f.id = "murFiche"; document.getElementById("mur").appendChild(f); }
  f.style.display = "block"; remplirFiche(i, f);
  var ac = f.querySelector(".actions");
  var x = document.createElement("button"); x.textContent = TM.fermer; x.onclick = function () { murChoisie = null; f.style.display = "none"; }; ac.appendChild(x);
}
function majFicheMur() { var f = document.getElementById("murFiche"); if (murChoisie && f && f.style.display === "block") ficheMur(murChoisie); }

/* ---------- surveillance : toutes les caméras ---------- */
var survGrand = null;
function urlCamera(i) {
  return i.apercu || (i.type === "creality" && i.base ? i.base.replace(/:\d+$/, "") + ":8080/?action=snapshot" : "");
}
function dessinerSurveillance() {
  var zone = document.getElementById("surv"); if (!zone) return;
  var avec = visibles().filter(function (i) { return urlCamera(i); }), sans = visibles().filter(function (i) { return !urlCamera(i); });
  if (survGrand && avec.indexOf(survGrand) < 0) survGrand = null;
  var cle = (survGrand ? survGrand.base : "") + "|" + avec.map(function (i) { return i.base; }).join(",") + "|" + sans.length;
  if (zone.dataset.cle !== cle) {
    zone.dataset.cle = cle; zone.innerHTML = "";
    if (survGrand) {
      var hb = document.createElement("div"); hb.className = "survHaut";
      var r = document.createElement("button"); r.textContent = TM.retour; r.onclick = function () { survGrand = null; dessinerSurveillance(); }; hb.appendChild(r);
      var w = document.createElement("button"); w.textContent = TM.fenetre; w.onclick = function () { envoyer({ aps: "fenetre", url: survGrand.url, titre: survGrand.nom }); }; hb.appendChild(w);
      zone.appendChild(hb);
      zone.appendChild(tuileCamera(survGrand, true));
    } else {
      var hb2 = document.createElement("div"); hb2.className = "survHaut";
      var ra = document.createElement("button"); ra.textContent = TM.retourAtelier; ra.onclick = function () { choisirMode("mur"); }; hb2.appendChild(ra); zone.appendChild(hb2);
      var g = document.createElement("div"); g.className = "survGrille"; zone.appendChild(g);
      avec.forEach(function (i) { g.appendChild(tuileCamera(i, false)); });
      if (sans.length) {
        var t = document.createElement("div"); t.className = "survSans"; t.textContent = TM.sansCam + " : " + sans.map(function (i) { return i.nom; }).join(", "); zone.appendChild(t);
      }
    }
  }
  Array.prototype.forEach.call(zone.querySelectorAll(".tuile"), function (el) {
    var i = visibles().filter(function (x) { return x.base === el.dataset.base; })[0]; if (!i) return;
    var c = LUMIERE[i.etat.code] || LUMIERE.inconnu, e = i.etat;
    el.style.setProperty("--lumiere", c);
    el.querySelector(".infos").textContent = (T[e.code] || "") + (e.prog != null && e.code === "impression" ? " \u00b7 " + Math.round(e.prog * 100) + " %" : "") + " \u00b7 " + T.buse + " " + deg(e.buse, e.buseC) + " \u00b7 " + T.plateau + " " + deg(e.lit, e.litC);
  });
}
function tuileCamera(i, grand) {
  var el = document.createElement("div"); el.className = "tuile" + (grand ? " grande" : ""); el.dataset.base = i.base;
  var img = document.createElement("img"); img.alt = ""; el.appendChild(img);
  var bas = document.createElement("div"); bas.className = "bas";
  var n = document.createElement("b"); n.textContent = i.nom; bas.appendChild(n);
  var inf = document.createElement("span"); inf.className = "infos"; bas.appendChild(inf);
  el.appendChild(bas);
  if (!grand) el.onclick = function () { survGrand = i; dessinerSurveillance(); };
  var url = urlCamera(i), suivante = function () {
    if (!el.isConnected) return;
    var nv = new Image();
    nv.onload = function () { img.src = nv.src; el.classList.remove("sansImage"); setTimeout(suivante, grand ? 700 : 2000); };
    nv.onerror = function () { el.classList.add("sansImage"); setTimeout(suivante, 5000); };
    nv.src = url + (url.indexOf("?") < 0 ? "?" : "&") + "t=" + Date.now();
  };
  setTimeout(suivante, 10);
  return el;
}


/* ---------- réglages d'apparence ---------- */
function reglagesApparence() {
  var ancien = document.getElementById("murReglages"); if (ancien) { ancien.remove(); return; }
  var d = document.createElement("div"); d.className = "fenetreAtelier"; d.id = "murReglages"; d.style.width = "420px";
  var h = document.createElement("h3"); h.textContent = TM.reglagesTitre; d.appendChild(h);
  var st = document.createElement("div"); st.className = "sousTitre"; st.textContent = TM.couleursEtat; d.appendChild(st);
  var grille = document.createElement("div"); grille.className = "grilleCouleurs";
  Object.keys(TM.etats).forEach(function (k) {
    var l = document.createElement("label"), s = document.createElement("span"), c = document.createElement("input");
    s.textContent = TM.etats[k]; c.type = "color"; c.value = LUMIERE[k];
    c.oninput = function () { apparence.couleurs[k] = c.value; garderApparence(); dessiner(); };
    l.appendChild(c); l.appendChild(s); grille.appendChild(l);
  });
  d.appendChild(grille);
  var st2 = document.createElement("div"); st2.className = "sousTitre"; st2.textContent = TM.fond; d.appendChild(st2);
  var fonds = document.createElement("div"); fonds.className = "ligneFonds";
  [["", TM.fondDefaut], ["radial-gradient(ellipse at 50% 0%, #2a2f3a 0%, #121418 70%)", "Graphite"], ["radial-gradient(ellipse at 50% 0%, #10304a 0%, #05080d 70%)", "Nuit"], ["linear-gradient(#3a3631, #1b1917)", "Atelier"], ["linear-gradient(#e9ecef, #c9ced4)", "Clair"]].forEach(function (f) {
    var b = document.createElement("button"); b.textContent = f[1]; b.style.background = f[0] || ""; if (f[1] === "Clair") b.style.color = "#222";
    if (apparence.fond === f[0]) b.className = "actif";
    b.onclick = function () { apparence.fond = f[0]; garderApparence(); d.remove(); reglagesApparence(); };
    fonds.appendChild(b);
  });
  var perso = document.createElement("input"); perso.type = "color"; perso.title = "#";
  perso.oninput = function () { apparence.fond = perso.value; garderApparence(); };
  fonds.appendChild(perso); d.appendChild(fonds);
  var st3 = document.createElement("div"); st3.className = "sousTitre"; st3.textContent = TM.imageTitre; d.appendChild(st3);
  var tx = document.createElement("p"); tx.textContent = TM.imageTexte; d.appendChild(tx);
  var sel = document.createElement("select"); sel.style.width = "100%";
  visibles().forEach(function (i) { var o = document.createElement("option"); o.value = i.base; o.textContent = i.nom; sel.appendChild(o); });
  d.appendChild(sel);
  var lb = document.createElement("div"); lb.className = "ligneFonds";
  var fichier = document.createElement("input"); fichier.type = "file"; fichier.accept = "image/*"; fichier.style.display = "none";
  fichier.onchange = function () {
    var f = fichier.files && fichier.files[0]; if (!f) return;
    var lecteur = new FileReader();
    lecteur.onload = function () {
      var im = new Image();
      im.onload = function () {   // réduite à 480 px pour rester légère
        var e = Math.min(1, 480 / Math.max(im.width, im.height)), c = document.createElement("canvas");
        c.width = Math.round(im.width * e); c.height = Math.round(im.height * e); c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
        apparence.images[sel.value] = c.toDataURL("image/png"); garderApparence();
        Array.prototype.forEach.call(document.querySelectorAll(".casier"), function (x) { x.dataset.cle = ""; }); dessiner();
      };
      im.src = lecteur.result;
    };
    lecteur.readAsDataURL(f);
  };
  var bi = document.createElement("button"); bi.textContent = TM.importer; bi.onclick = function () { fichier.click(); }; lb.appendChild(bi);
  var br = document.createElement("button"); br.textContent = TM.retirerImage; br.onclick = function () { delete apparence.images[sel.value]; garderApparence(); Array.prototype.forEach.call(document.querySelectorAll(".casier"), function (x) { x.dataset.cle = ""; }); dessiner(); }; lb.appendChild(br);
  d.appendChild(lb); d.appendChild(fichier);
  var bas = document.createElement("div"); bas.className = "ligneFonds"; bas.style.marginTop = "14px";
  var tout = document.createElement("button"); tout.textContent = TM.toutRemettre; tout.onclick = function () { apparence = { couleurs: {}, fond: "", images: {} }; garderApparence(); d.remove(); Array.prototype.forEach.call(document.querySelectorAll(".casier"), function (x) { x.dataset.cle = ""; }); dessiner(); }; bas.appendChild(tout);
  var fe = document.createElement("button"); fe.className = "actif"; fe.textContent = TM.fermer; fe.onclick = function () { d.remove(); }; bas.appendChild(fe);
  d.appendChild(bas);
  document.getElementById("mur").appendChild(d);
}
