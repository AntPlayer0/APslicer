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
  choisir: "Quelle imprimante mettre ici ?", nouvelle: "+ Connecter une nouvelle imprimante", annuler: "Annuler", fermer: "Fermer"
} : {
  mur: "Wall", surveillance: "Monitoring", perso: "Custom workshop", chercher: "Find a printer\u2026",
  zoom: "Zoom", ajouter: "Add", vide: "Free slot", aucune: "No printer matches",
  pasCamera: "No camera", retour: "\u2190 Back", fenetre: "Separate window", panneau: "Panel", sansCam: "Printers without a camera",
  choisir: "Which printer goes here?", nouvelle: "+ Connect a new printer", annuler: "Cancel", fermer: "Close"
};
var LUMIERE = { impression: "#3d8bff", fini: "#3ccf6e", libre: "#f4f4f4", horsligne: "#7d7d7d", pause: "#ff9f1a", erreur: "#ff4d4f", inconnu: "#bdbdbd" };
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
    cont.innerHTML = i ? svgImprimante(i.nom) : '<div class="plus">+</div><div class="videTexte">' + TM.vide + "</div>";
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
