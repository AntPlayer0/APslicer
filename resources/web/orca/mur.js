/* APslicer : vue « Mur » (par défaut à partir de 2 imprimantes) et vue « Surveillance ».
   Mur : un grand mur sombre de casiers éclairés, une imprimante par casier, comme une vraie ferme.
     - la lumière du casier dit l'état : bleu = imprime, vert = fini, blanc = libre, gris = éteinte,
       orange = en pause, rouge = erreur ; la tête bouge seulement pendant l'impression ;
     - les casiers vides ont un « + » pour ajouter une imprimante ; on range une imprimante ailleurs en la
       faisant glisser dans un autre casier ; toujours un casier libre à la fin ;
     - la grille suit la largeur et le zoom (Ctrl + molette) ; au-delà de 50 casiers, des pages ;
     - recherche en haut : propositions pendant la frappe, Entrée = le mur glisse jusqu'à l'imprimante,
       qui clignote, puis sa fiche s'ouvre ;
     - clic sur une imprimante : sa fiche (états, températures, caméra, Ouvrir, fenêtre à part…).
   Surveillance : toutes les caméras à la fois avec l'état par-dessus ; clic = en grand, « ← Retour ».
   Le rangement reste sur cet ordinateur (localStorage « aps_mur »). */

var TM = apsTexte({
  mur: "Mur", surveillance: "Surveillance", perso: "Atelier personnalis\u00e9", chercher: "Chercher une imprimante\u2026",
  zoom: "Zoom", ajouter: "Ajouter", vide: "Casier libre", aucune: "Aucune imprimante ne correspond",
  pasCamera: "Pas de cam\u00e9ra", retour: "\u2190 Retour", fenetre: "Fen\u00eatre \u00e0 part", panneau: "Panneau", sansCam: "Imprimantes sans cam\u00e9ra",
  ajouterCase: "+ Ajouter une imprimante",
  apercu: "\u25b6 Voir dans l'aper\u00e7u avec cette imprimante", controles: "D\u00e9placements", origine: "\u2302 Origine (tous les axes)", pas: "Pas",
  pasPendant: "Les d\u00e9placements sont bloqu\u00e9s pendant une impression.", pasControle: "Les d\u00e9placements de cette imprimante se font depuis sa page (bouton Ouvrir).",
  derniere: "Derni\u00e8re impression", reimprimer: "\u21bb R\u00e9imprimer", confReimprimer: "Relancer l'impression de \u00ab %s \u00bb sur %i ?\nV\u00e9rifiez que le plateau est vide.", aucuneDerniere: "Aucune impression trouv\u00e9e",
  choisir: "Quelle imprimante mettre ici ?", nouvelle: "+ Connecter une nouvelle imprimante", annuler: "Annuler", fermer: "Fermer",
  cameras: "\uD83D\uDCF7 Cam\u00e9ras", reglages: "\u2699 R\u00e9glages", creerPerso: "\u2726 Cr\u00e9er mon atelier personnalis\u00e9", ouvrirPerso: "\u2726 Mon atelier personnalis\u00e9",
  retourAtelier: "\u2190 Retour \u00e0 l'atelier", reglagesTitre: "Apparence de l'atelier", couleursEtat: "Couleur de chaque \u00e9tat",
  etats: { impression: "En impression", fini: "Termin\u00e9", libre: "Libre", pause: "En pause", filament: "Plus de filament", alerte: "Attention", erreur: "Erreur", horsligne: "Hors ligne" },
  delai: "Apr\u00e8s une impression termin\u00e9e, revenir \u00e0 \u00ab Libre \u00bb apr\u00e8s", jamais: "jamais",
  fond: "Fond du mur", fondDefaut: "Par d\u00e9faut", imageTitre: "Image d'une imprimante", imageTexte: "Si votre imprimante n'a pas d'image, ou pour mettre votre propre photo :",
  importer: "Importer une image\u2026", retirerImage: "Remettre l'image d'origine", toutRemettre: "Tout remettre par d\u00e9faut", tropGros: "Image trop lourde pour \u00eatre gard\u00e9e"
}, {
  mur: "Wall", surveillance: "Monitoring", perso: "Custom workshop", chercher: "Find a printer\u2026",
  zoom: "Zoom", ajouter: "Add", vide: "Free slot", aucune: "No printer matches",
  pasCamera: "No camera", retour: "\u2190 Back", fenetre: "Separate window", panneau: "Panel", sansCam: "Printers without a camera",
  ajouterCase: "+ Add a printer",
  apercu: "\u25b6 Preview with this printer", controles: "Moves", origine: "\u2302 Home (all axes)", pas: "Step",
  pasPendant: "Moves are locked while printing.", pasControle: "This printer is moved from its own page (Open button).",
  derniere: "Last print", reimprimer: "\u21bb Print again", confReimprimer: "Print \u00ab %s \u00bb again on %i?\nMake sure the bed is empty.", aucuneDerniere: "No print found",
  choisir: "Which printer goes here?", nouvelle: "+ Connect a new printer", annuler: "Cancel", fermer: "Close",
  cameras: "\uD83D\uDCF7 Cameras", reglages: "\u2699 Settings", creerPerso: "\u2726 Create my custom workshop", ouvrirPerso: "\u2726 My custom workshop",
  retourAtelier: "\u2190 Back to the workshop", reglagesTitre: "Workshop appearance", couleursEtat: "Colour of each state",
  etats: { impression: "Printing", fini: "Finished", libre: "Idle", pause: "Paused", filament: "Out of filament", alerte: "Warning", erreur: "Error", horsligne: "Offline" },
  delai: "After a finished print, back to \u00ab Idle \u00bb after", jamais: "never",
  fond: "Wall background", fondDefaut: "Default", imageTitre: "Picture of a printer", imageTexte: "If your printer has no picture, or to use your own photo:",
  importer: "Import a picture\u2026", retirerImage: "Back to the original picture", toutRemettre: "Reset everything", tropGros: "Picture too heavy to be kept"
});
var LUMIERE_ORIGINE = { impression: "#3d8bff", fini: "#3ccf6e", libre: "#f4f4f4", pause: "#ffd21f", filament: "#c15cff", alerte: "#ff8a1a", erreur: "#ff4d4f", horsligne: "#7d7d7d", inconnu: "#bdbdbd" };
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
  var max = -1; Object.keys(rangement).forEach(function (b) { max = Math.max(max, rangement[b]); });
  return max + 2;                                           // toutes les places + un casier libre à la fin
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

/* ---------- le mur (grille qui s'adapte à la largeur et au zoom) ---------- */
// Les casiers s'enchaînent de gauche à droite et passent à la ligne tout seuls : en dézoomant, la case qui était
// sous une imprimante remonte à côté. Toujours un casier libre « + » à la fin. Au-delà de 50 casiers, des pages.
var murZoom = 0.85, PAR_PAGE = 50, murPage = 0;
try { murZoom = Math.min(1.4, Math.max(0.35, +localStorage.getItem("aps_mur_zoom") || 0.85)); } catch (e) {}
function dessinerMur() {
  var zone = document.getElementById("mur"); if (!zone) return;
  var nb = ranger();                                       // nombre de casiers (imprimantes + au moins un libre)
  if (!zone.querySelector(".murCorps")) construireMur(zone);
  var grille = zone.querySelector(".casiers"), pages = Math.max(1, Math.ceil(nb / PAR_PAGE));
  murPage = Math.min(murPage, pages - 1);
  grille.style.setProperty("--zoom", murZoom); grille.classList.toggle("petit", murZoom < 0.7);
  var debut = murPage * PAR_PAGE, fin = Math.min(nb, debut + PAR_PAGE);
  // casiers de la page
  while (grille.children.length > fin - debut) grille.removeChild(grille.lastChild);
  while (grille.children.length < fin - debut) grille.appendChild(nouveauCasier(0));
  var parCasier = {}; visibles().forEach(function (i) { parCasier[rangement[i.base]] = i; });
  Array.prototype.forEach.call(grille.children, function (el, k) { el.dataset.n = debut + k; remplirCasier(el, parCasier[debut + k]); el.classList.toggle("choisi", !!murChoisie && parCasier[debut + k] === murChoisie); });
  // pages
  var pg = zone.querySelector(".murPages"); pg.innerHTML = "";
  pg.style.display = pages > 1 ? "" : "none";
  for (var p = 0; p < pages; p++) (function (p) {
    var b = document.createElement("button"); b.textContent = (p * PAR_PAGE + 1) + "\u2013" + Math.min(nb, (p + 1) * PAR_PAGE); if (p === murPage) b.className = "actif";
    b.onclick = function () { murPage = p; dessinerMur(); }; pg.appendChild(b);
  })(p);
}
function construireMur(zone) {
  zone.innerHTML = "";
  var haut = document.createElement("div"); haut.className = "murHaut";
  var rech = document.createElement("div"); rech.className = "recherche";
  var inp = document.createElement("input"); inp.type = "search"; inp.placeholder = TM.chercher; inp.id = "murRecherche"; inp.autocomplete = "off";
  var props = document.createElement("div"); props.className = "propositions";
  rech.appendChild(inp); rech.appendChild(props); haut.appendChild(rech);
  var droite = document.createElement("div"); droite.className = "murBoutons";
  [["ajouterCase", function () { choisirPourCasier(premierLibre()); }], ["cameras", function () { choisirMode("surv"); }], ["reglages", reglagesApparence]].forEach(function (b) {
    var x = document.createElement("button"); x.textContent = TM[b[0]]; x.onclick = b[1]; if (b[0] === "ajouterCase") x.className = "accent"; droite.appendChild(x);
  });
  if (retirees.length) { var rm = document.createElement("button"); rm.textContent = T.remettre; rm.onclick = function () { retirees = []; garderRetirees(); zone.innerHTML = ""; dessinerMur(); }; droite.appendChild(rm); }
  haut.appendChild(droite);
  var z = document.createElement("label"); z.className = "zoom"; z.textContent = TM.zoom + " ";
  var r = document.createElement("input"); r.type = "range"; r.min = 35; r.max = 140; r.value = Math.round(murZoom * 100);
  r.oninput = function () { murZoom = r.value / 100; try { localStorage.setItem("aps_mur_zoom", murZoom); } catch (e) {} var g = zone.querySelector(".casiers"); g.style.setProperty("--zoom", murZoom); g.classList.toggle("petit", murZoom < 0.7); };
  z.appendChild(r); haut.appendChild(z);
  zone.appendChild(haut);
  var corps = document.createElement("div"); corps.className = "murCorps";
  var defile = document.createElement("div"); defile.className = "murDefile";
  var grille = document.createElement("div"); grille.className = "casiers"; defile.appendChild(grille);
  var pages = document.createElement("div"); pages.className = "murPages"; defile.appendChild(pages);
  corps.appendChild(defile);
  var fiche = document.createElement("div"); fiche.id = "murFiche"; corps.appendChild(fiche);
  var dedans = document.createElement("div"); dedans.id = "murFicheIn"; fiche.appendChild(dedans);
  murCote = APSPanneau.cote(fiche, "fiche"); murCote.voir(false);
  zone.appendChild(corps);
  // Ctrl + molette : zoom
  defile.addEventListener("wheel", function (e) { if (!e.ctrlKey) return; e.preventDefault(); murZoom = Math.min(1.4, Math.max(0.35, murZoom * (e.deltaY > 0 ? 0.92 : 1.08))); r.value = Math.round(murZoom * 100); r.oninput(); }, { passive: false });
  // recherche : propositions + Entrée = le mur glisse jusqu'à l'imprimante
  var choix = -1, trouvees = [];
  function proposer() {
    var q = inp.value.trim().toLowerCase(); props.innerHTML = ""; choix = -1;
    if (!q) { props.style.display = "none"; return; }
    trouvees = visibles().filter(function (i) { return (i.nom + " " + (i.base || "") + " " + (T[i.etat.code] || "")).toLowerCase().indexOf(q) >= 0; }).slice(0, 8);
    if (!trouvees.length) { var v = document.createElement("div"); v.className = "rien"; v.textContent = TM.aucune; props.appendChild(v); }
    trouvees.forEach(function (i) {
      var d = document.createElement("div"); d.className = "prop";
      var pt = document.createElement("span"); pt.className = "point"; pt.style.background = LUMIERE[APSAlertes.aspect(i)] || LUMIERE.inconnu; d.appendChild(pt);
      var nm = document.createElement("span"); nm.textContent = i.nom; d.appendChild(nm);
      var et = document.createElement("small"); et.textContent = APSAlertes.nomEtat(i); d.appendChild(et);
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
    var n = rangement[i.base]; if (n == null) return;
    if (Math.floor(n / PAR_PAGE) !== murPage) { murPage = Math.floor(n / PAR_PAGE); dessinerMur(); }
    var el = zone.querySelector('.casier[data-n="' + n + '"]'); if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center", inline: "center" });       // le mur glisse jusqu'au casier
    el.classList.remove("trouve"); void el.offsetWidth; el.classList.add("trouve");
    setTimeout(function () { ficheMur(i); }, 700);
  }
}
function premierLibre() { var pris = {}; Object.keys(rangement).forEach(function (b) { pris[rangement[b]] = true; }); var n = 0; while (pris[n]) n++; return n; }
function nouveauCasier() {
  var el = document.createElement("div"); el.className = "casier";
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
  var code = i ? i.etat.code : "vide", c = i ? (LUMIERE[APSAlertes.aspect(i)] || LUMIERE.inconnu) : "#3a3d42";
  el.style.setProperty("--lumiere", c);
  el.dataset.etat = code;
  el.querySelector(".point").style.background = i ? c : "transparent";
  el.querySelector(".nom").textContent = i ? i.nom : "";
  var p = i ? i.etat.prog : null;
  el.querySelector(".etatTxt").textContent = i ? APSAlertes.nomEtat(i) + (p != null && code === "impression" ? " \u00b7 " + Math.round(p * 100) + " %" : "") : "";
  el.querySelector(".barre i").style.width = p != null && (code === "impression" || code === "pause" || code === "fini") ? Math.round(p * 100) + "%" : "0";
  var piece = el.querySelector(".piece");
  if (piece) { var h = p != null && (code === "impression" || code === "pause" || code === "fini") ? Math.max(1, p * 34) : 0; piece.setAttribute("height", h); piece.setAttribute("y", 112 - h); piece.setAttribute("fill", c); }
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
var murChoisie = null, murCote = null;
function ficheMur(i) {
  murChoisie = i;
  var f = document.getElementById("murFiche"); if (!f) return;
  f.style.display = "block"; murCote.voir(true); ficheComplete(i, document.getElementById("murFicheIn"));
  Array.prototype.forEach.call(document.querySelectorAll("#mur .casier"), function (el) { el.classList.toggle("choisi", el.dataset.cle && el.dataset.cle.indexOf(i.base + "|") === 0); });
}
function fermerFicheMur() {
  murChoisie = null; var f = document.getElementById("murFiche"); if (f) { f.style.display = "none"; murCote.voir(false); }
  Array.prototype.forEach.call(document.querySelectorAll("#mur .casier.choisi"), function (el) { el.classList.remove("choisi"); });
}
function majFicheMur() {
  var f = document.getElementById("murFiche");
  if (murChoisie && f && f.style.display === "block" && !f.contains(document.activeElement)) ficheComplete(murChoisie, document.getElementById("murFicheIn"));
}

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
      var g = document.createElement("div"); g.className = "survGrille"; if (avec.length < 5) g.style.gridTemplateColumns = "repeat(" + (avec.length > 1 ? 2 : 1) + ", minmax(0, calc((100vh - 170px) * 16 / 9 / " + (avec.length > 2 ? 2 : 1) + ")))"; /* peu d'imprimantes : grandes images */ zone.appendChild(g);
      avec.forEach(function (i) { g.appendChild(tuileCamera(i, false)); });
      if (sans.length) {
        var t = document.createElement("div"); t.className = "survSans"; t.textContent = TM.sansCam + " : " + sans.map(function (i) { return i.nom; }).join(", "); zone.appendChild(t);
      }
    }
  }
  Array.prototype.forEach.call(zone.querySelectorAll(".tuile"), function (el) {
    var i = visibles().filter(function (x) { return x.base === el.dataset.base; })[0]; if (!i) return;
    var c = LUMIERE[APSAlertes.aspect(i)] || LUMIERE.inconnu, e = i.etat;
    el.style.setProperty("--lumiere", c);
    el.querySelector(".infos").textContent = APSAlertes.nomEtat(i) + (e.prog != null && e.code === "impression" ? " \u00b7 " + Math.round(e.prog * 100) + " %" : "") + " \u00b7 " + T.buse + " " + deg(e.buse, e.buseC) + " \u00b7 " + T.plateau + " " + deg(e.plateau, e.plateauC);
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
  function sens() { APSCam.orienter(img, i); if (i.type === "creality") APSCam.poser(i, el, !!img.src); }
  if (grand) el.appendChild(APSCam.outils(i, sens));
  var url = urlCamera(i), suivante = function () {
    if (!el.isConnected) return;
    if (!el.offsetParent) { setTimeout(suivante, 2000); return; } // page cachée : ni photo ni vidéo
    sens();
    var nv = new Image();
    nv.onload = function () { img.src = nv.src; el.classList.remove("sansImage"); setTimeout(suivante, grand ? 700 : 2000); };
    nv.onerror = function () { if (i.type !== "creality") el.classList.add("sansImage"); setTimeout(suivante, 5000); };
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
    s.textContent = TM.etats[k]; l.style.whiteSpace = "nowrap"; c.type = "color"; c.value = LUMIERE[k];
    c.oninput = function () { apparence.couleurs[k] = c.value; garderApparence(); dessiner(); };
    l.appendChild(c); l.appendChild(s); grille.appendChild(l);
  });
  d.appendChild(grille);
  var ld = document.createElement("label"), sd = document.createElement("select"); ld.className = "ligneFonds"; ld.style.margin = "10px 0"; ld.style.alignItems = "center";
  [5, 15, 30, 60, 0].forEach(function (m) { var op = document.createElement("option"); op.value = m; op.textContent = m ? m + " min" : TM.jamais; sd.appendChild(op); });
  sd.value = String(apparence.delai != null ? apparence.delai : 30); sd.onchange = function () { apparence.delai = +sd.value; garderApparence(); actualiser(); };
  var td = document.createElement("span"); td.textContent = TM.delai; ld.appendChild(td); ld.appendChild(sd); d.appendChild(ld);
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


/* ---------- fiche complète d'une imprimante (panneau à droite du mur) ---------- */
var pasDeplacement = 10, dernieres = {};
// Une vraie icône : le caractère « maison » de la police est coupé en bas
var MAISON = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M1.5 8 8 2l6.5 6M3.5 6.8V14h9V6.8M6.5 14v-4h3v4"/></svg>';
function ficheComplete(i, zone) {
  remplirFiche(i, zone);
  var x = document.createElement("button"); x.className = "fermerFiche"; x.textContent = "\u2715"; x.title = TM.fermer; x.onclick = fermerFicheMur; zone.insertBefore(x, zone.firstChild);
  var ac = zone.querySelector(".actions");
  if (i.profil) {
    var ap = document.createElement("button"); ap.className = "accent large"; ap.textContent = TM.apercu;
    ap.onclick = function () { envoyer({ aps: "plateau", profil: i.profil }); };
    zone.insertBefore(ap, ac);
  }
  // déplacements de base (Klipper / OctoPrint), bloqués pendant une impression
  var bloc = document.createElement("div"); bloc.className = "blocFiche";
  var h = document.createElement("div"); h.className = "sousTitre"; h.textContent = TM.controles; bloc.appendChild(h);
  var occupe = i.etat.code === "impression" || i.etat.code === "pause", pilotable = i.api && (i.api.t === "moonraker" || i.api.t === "octoprint");
  if (!pilotable) { var n = document.createElement("div"); n.className = "note"; n.textContent = TM.pasControle; bloc.appendChild(n); }
  else if (occupe) { var n2 = document.createElement("div"); n2.className = "note"; n2.textContent = TM.pasPendant; bloc.appendChild(n2); }
  else {
    var o = document.createElement("button"); o.innerHTML = MAISON; o.appendChild(document.createTextNode(TM.origine.replace(/^\u2302\s*/, ""))); o.onclick = function () { deplacer(i, "home"); }; bloc.appendChild(o);
    var pasL = document.createElement("div"); pasL.className = "ligneFonds"; var sp = document.createElement("span"); sp.textContent = TM.pas + " :"; sp.className = "note"; pasL.appendChild(sp);
    [0.1, 1, 10, 50].forEach(function (v) { var b = document.createElement("button"); b.textContent = v + " mm"; if (v === pasDeplacement) b.className = "actif"; b.onclick = function () { pasDeplacement = v; ficheComplete(i, zone); }; pasL.appendChild(b); });
    bloc.appendChild(pasL);
    var croix = document.createElement("div"); croix.className = "croixDep";
    [["", null], ["Y+", ["Y", 1]], ["", null], ["Z+", ["Z", 1]],
     ["X\u2212", ["X", -1]], ["XY", "homexy"], ["X+", ["X", 1]], ["Z", "homez"],
     ["", null], ["Y\u2212", ["Y", -1]], ["", null], ["Z\u2212", ["Z", -1]]].forEach(function (c) {
      if (!c[1]) { croix.appendChild(document.createElement("span")); return; }
      var b = document.createElement("button"); if (typeof c[1] === "string") { b.innerHTML = MAISON; b.title = b.ariaLabel = TM.origine.replace(/^\u2302\s*/, "").replace(/\s*\(.*\)$/, "") + " " + c[0]; }
      b.appendChild(document.createTextNode(c[0]));
      b.onclick = function () { if (typeof c[1] === "string") deplacer(i, c[1]); else deplacer(i, "jog", c[1][0], c[1][1] * pasDeplacement); };
      croix.appendChild(b);
    });
    bloc.appendChild(croix);
  }
  zone.insertBefore(bloc, ac);
  // dernière impression + réimprimer
  if (pilotable) {
    var der = document.createElement("div"); der.className = "blocFiche";
    var h2 = document.createElement("div"); h2.className = "sousTitre"; h2.textContent = TM.derniere; der.appendChild(h2);
    var contenu = document.createElement("div"); contenu.className = "derniere"; der.appendChild(contenu);
    zone.insertBefore(der, ac);
    afficherDerniere(i, contenu, occupe);
  }
  var rt = document.createElement("button"); rt.textContent = T.retirer; rt.style.marginTop = "14px"; rt.onclick = function () { retirer(i); }; zone.appendChild(rt); // on la retrouve avec « Afficher les imprimantes retirées »
  APSPanneau.plier(zone);
}
function deplacer(i, quoi, axe, mm) {
  var fait;
  if (i.api.t === "moonraker") {
    var g = quoi === "home" ? "G28" : quoi === "homexy" ? "G28 X Y" : quoi === "homez" ? "G28 Z" : "G91\nG1 " + axe + mm + " F" + (axe === "Z" ? 600 : 6000) + "\nG90";
    fait = requete("POST", i.api.b + "/printer/gcode/script?script=" + encodeURIComponent(g)).then(function (r) { return r.statut === 200; });
  } else {
    var h = i.cle ? { "X-Api-Key": i.cle } : {}, corps;
    if (quoi === "jog") { corps = { command: "jog" }; corps[axe.toLowerCase()] = mm; }
    else corps = { command: "home", axes: quoi === "home" ? ["x", "y", "z"] : quoi === "homexy" ? ["x", "y"] : ["z"] };
    fait = requete("POST", i.api.b + "/api/printer/printhead", corps, h).then(function (r) { return r.statut === 204 || r.statut === 200; });
  }
  fait.then(function (ok) { if (!ok) dire(T.echec); });
}
function afficherDerniere(i, zone, occupe) {
  var d = dernieres[i.base];
  function montrer(d) {
    zone.innerHTML = "";
    if (!d || !d.fichier) { var n = document.createElement("div"); n.className = "note"; n.textContent = TM.aucuneDerniere; zone.appendChild(n); return; }
    if (d.image) { var im = document.createElement("img"); im.src = d.image; im.alt = ""; im.onerror = function () { im.remove(); }; zone.appendChild(im); }
    var t = document.createElement("div"); t.className = "fichierDer"; t.textContent = d.fichier.split("/").pop(); zone.appendChild(t);
    var b = document.createElement("button"); b.textContent = TM.reimprimer; b.disabled = occupe;
    b.onclick = function () {
      if (!confirm(TM.confReimprimer.replace("%s", d.fichier.split("/").pop()).replace("%i", i.nom))) return;
      var f = i.api.t === "moonraker"
        ? requete("POST", i.api.b + "/printer/print/start?filename=" + encodeURIComponent(d.fichier)).then(function (r) { return r.statut === 200; })
        : requete("POST", i.api.b + "/api/files/" + (d.origine || "local") + "/" + d.fichier.split("/").map(encodeURIComponent).join("/"), { command: "select", print: true }, i.cle ? { "X-Api-Key": i.cle } : {}).then(function (r) { return r.statut === 204 || r.statut === 200; });
      f.then(function (ok) { dire(ok ? T.envoye : T.echec); setTimeout(actualiser, 1500); });
    };
    zone.appendChild(b);
  }
  if (d && Date.now() - d.quand < 60000) { montrer(d); return; }
  montrer(d);
  var lire = i.api.t === "moonraker"
    ? requete("GET", i.api.b + "/server/history/list?limit=1&order=desc").then(function (r) {
        var j = json(r), job = j && j.result && j.result.jobs && j.result.jobs[0]; if (!job) return null;
        return requete("GET", i.api.b + "/server/files/metadata?filename=" + encodeURIComponent(job.filename)).then(function (r2) {
          var m = json(r2), th = m && m.result && m.result.thumbnails, img = null;
          if (th && th.length) { var g = th.reduce(function (a, b) { return (b.width || 0) > (a.width || 0) ? b : a; }); var dir = job.filename.indexOf("/") >= 0 ? job.filename.replace(/[^/]*$/, "") : ""; img = i.api.b + "/server/files/gcodes/" + encodeURI(dir + g.relative_path); }
          return { fichier: job.filename, image: img };
        });
      })
    : requete("GET", i.api.b + "/api/job", null, i.cle ? { "X-Api-Key": i.cle } : {}).then(function (r) {
        var j = json(r), f = j && j.job && j.job.file; if (!f || !f.path) return null;
        return { fichier: f.path, origine: f.origin || "local", image: null };
      });
  lire.then(function (res) { dernieres[i.base] = Object.assign(res || {}, { quand: Date.now() }); if (zone.isConnected) montrer(dernieres[i.base]); }, function () {});
}
