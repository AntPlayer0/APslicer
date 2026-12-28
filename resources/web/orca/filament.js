/* APslicer : bloc « Filament » de l'onglet Appareil.
   - Bobines lues par l'imprimante (boîtier multicouleur CFS des Creality, puce RFID) : pourcentage donné
     par l'imprimante, tel quel (message « boxsInfo » du port 9999).
   - « Mes bobines » : les autres bobines, rangées une fois (matière, couleur, poids). On choisit celle qui est sur
     l'imprimante ; APslicer retire le filament utilisé par chaque impression (longueur envoyée par l'imprimante :
     Creality « usedMaterialLength », Klipper « filament_used », en mm), convertie en grammes. Une bobine enlevée
     garde ce qu'il lui reste, et on la retrouve plus tard, sur n'importe quelle imprimante.
   - « Sortir / faire entrer le filament » : chauffe la buse puis fait tourner l'extrudeur.
   Tout est gardé sur cet ordinateur. */
(function () {
  var T = apsTexte({
    titre: "Filament", bobine: "Bobine montée", tete: "Tête", choisir: "Aucune bobine choisie", nouvelle: "+ Nouvelle bobine", modifier: "Modifier",
    sur: "sur", vide: "vide", externe: "Bobine externe", boite: "Boîtier", inconnu: "?",
    aide: "Estimation : APslicer retire le filament de chaque impression.", liste: "La liste garde aussi vos autres bobines : choisissez celle qui est sur l'imprimante.",
    matiere: "Matière", couleur: "Couleur", nom: "Nom (facultatif)", nomEx: "ex. : noir mat, Noël 2026",
    poidsNeuf: "Poids de filament quand elle est neuve", reste: "Il en reste",
    aidePoids: "C'est écrit sur la boîte ou sur la bobine. Une bobine classique fait 1 kg, c'est-à-dire 1000 g.",
    aideReste: "Bobine neuve : laissez le même poids. Bobine entamée : mettez ce qu'il reste, sans compter le poids de la bobine vide.",
    peser: "Je ne sais pas combien il reste : je la pèse", balance: "Poids affiché par la balance (bobine + filament)",
    marque: "Marque de la bobine", autre: "Autre marque", modele: "Quelle bobine", aVide: "Poids de la bobine vide", carton: "carton", plastique: "plastique",
    aideVide: "Le poids à vide vient d'une base libre (SpoolmanDB). Il peut changer de quelques grammes d'une bobine à l'autre.",
    aideAutre: "Cette marque n'est pas dans la base. Pesez une bobine vide de la même marque, ou cherchez son poids sur le site de la marque.",
    calcul: "Il reste", impossible: "La balance affiche moins que la bobine vide : vérifiez les deux poids.", trop: "Attention, c'est plus que le poids d'une bobine neuve.",
    enregistrer: "Enregistrer", annuler: "Annuler", supprimer: "Supprimer cette bobine", surSupprimer: "Supprimer ? Cliquez encore une fois",
    sortir: "Sortir le filament", entrer: "Faire entrer le filament", temp: "Température de la buse", longueur: "Longueur",
    aideSortir: "La buse chauffe, puis l'extrudeur recule le filament. Tirez doucement quand il est libre.",
    aideEntrer: "Poussez le filament jusqu'à ce qu'il bloque. La buse chauffe, puis l'extrudeur l'avale. Attention, du plastique chaud va couler de la buse.",
    aideTemp: "Prenez la température du filament qui est DÉJÀ dans la buse.",
    direct: "extrudeur sur la tête", bowden: "extrudeur loin de la tête (long tuyau)",
    demarrer: "Démarrer", stop: "Arrêter", fermer: "Fermer", chauffe: "La buse chauffe", bouge: "Le filament avance", recule: "Le filament recule",
    fini: "C'est fini. La buse refroidit.", echec: "L'imprimante n'a pas répondu. Rien d'autre n'est envoyé.", tropLong: "La buse n'a pas atteint la température. Chauffage coupé.",
    occupe: "Impossible pendant une impression.", arrete: "Arrêté. La buse refroidit."
  }, {
    titre: "Filament", bobine: "Loaded spool", tete: "Head", choisir: "No spool chosen", nouvelle: "+ New spool", modifier: "Edit",
    sur: "of", vide: "empty", externe: "External spool", boite: "Box", inconnu: "?",
    aide: "Estimate: APslicer subtracts the filament of each print.", liste: "The list also keeps your other spools: choose the one that is on the printer.",
    matiere: "Material", couleur: "Colour", nom: "Name (optional)", nomEx: "e.g. matte black",
    poidsNeuf: "Filament weight when new", reste: "Left on the spool",
    aidePoids: "It is written on the box or on the spool. A usual spool is 1 kg, which is 1000 g.",
    aideReste: "New spool: keep the same weight. Started spool: enter what is left, without the weight of the empty spool.",
    peser: "I don't know how much is left: I weigh it", balance: "Weight on the scale (spool + filament)",
    marque: "Spool brand", autre: "Other brand", modele: "Which spool", aVide: "Weight of the empty spool", carton: "cardboard", plastique: "plastic",
    aideVide: "The empty weight comes from a free database (SpoolmanDB). It can differ by a few grams between spools.",
    aideAutre: "This brand is not in the database. Weigh an empty spool of the same brand, or look for its weight on the brand's website.",
    calcul: "Left on the spool", impossible: "The scale shows less than the empty spool: check both weights.", trop: "Careful, this is more than a new spool.",
    enregistrer: "Save", annuler: "Cancel", supprimer: "Delete this spool", surSupprimer: "Delete? Click once more",
    sortir: "Unload filament", entrer: "Load filament", temp: "Nozzle temperature", longueur: "Length",
    aideSortir: "The nozzle heats up, then the extruder pulls the filament back. Pull gently once it is free.",
    aideEntrer: "Push the filament in until it stops. The nozzle heats up, then the extruder takes it. Careful, hot plastic will flow out of the nozzle.",
    aideTemp: "Use the temperature of the filament that is ALREADY in the nozzle.",
    direct: "extruder on the print head", bowden: "extruder far from the head (long tube)",
    demarrer: "Start", stop: "Stop", fermer: "Close", chauffe: "Nozzle heating", bouge: "Filament going in", recule: "Filament coming out",
    fini: "Done. The nozzle is cooling down.", echec: "The printer did not answer. Nothing else is sent.", tropLong: "The nozzle did not reach the temperature. Heating is off.",
    occupe: "Not possible during a print.", arrete: "Stopped. The nozzle is cooling down."
  });

  // [température de buse, densité g/cm³] : profils « Generic » d'OrcaSlicer (resources/profiles/OrcaFilamentLibrary)
  var MATIERES = { PLA: [220, 1.24], PETG: [255, 1.27], ABS: [260, 1.04], ASA: [260, 1.04], TPU: [240, 1.24], PA: [280, 1.04], PC: [280, 1.04], PP: [235, 0.93], HIPS: [240, 1.06], PVA: [220, 1.24] };
  var UNITES = { g: 1, kg: 1000, lb: 453.59237, oz: 28.349523125 };
  var LONGUEURS = [["50", 50], ["100", 100], ["400", 400], ["700", 700]];
  var MORCEAU = 25; // mm par ordre : Klipper refuse les longues extrusions, et « Arrêter » agit vite
  function gParMm(b) { return Math.PI * 0.875 * 0.875 * ((MATIERES[b.matiere] || MATIERES.PLA)[1]) / 1000; } // filament de 1,75 mm

  /* ---------- rangement ---------- */
  function lire(cle, sinon) { try { var v = JSON.parse(localStorage.getItem(cle)); return v == null ? sinon : v; } catch (e) { return sinon; } }
  function garder(cle, v) { try { localStorage.setItem(cle, JSON.stringify(v)); } catch (e) {} }
  function bobines() { var l = lire("aps_bobines", []); return Array.isArray(l) ? l : []; }
  function trouver(id) { return bobines().filter(function (b) { return b.id === id; })[0] || null; }
  function ranger(b) { var l = bobines(), k = l.findIndex(function (x) { return x.id === b.id; }); if (k < 0) l.push(b); else l[k] = b; garder("aps_bobines", l); }
  function montee(cle) { return lire("aps_montee_" + cle, null); } // { id, fichier, mm }
  function monter(cle, id, etat) { garder("aps_montee_" + cle, { id: id, fichier: etat.fichier || "", mm: +etat.utilise_mm || 0 }); }
  function nouvelId() { return "b" + Date.now().toString(36) + Math.floor(Math.random() * 1296).toString(36); }

  // Avant la 3.4.6 : un seul poids par imprimante, sans matière. On en fait une bobine PLA.
  function reprendreAncien(cle) {
    var a = lire("aps_bob_" + cle, null);
    if (!a || !(a.total > 0) || montee(cle)) return;
    var b = { id: nouvelId(), matiere: "PLA", couleur: "#9aa0a6", nom: "", total: +a.total, reste: +a.reste || 0 };
    ranger(b); garder("aps_montee_" + cle, { id: b.id, fichier: a.fichier || "", mm: +a.mm || 0 });
    try { localStorage.removeItem("aps_bob_" + cle); } catch (e) {}
  }

  // Couleur d'une puce Creality : un caractère de remplissage puis RRGGBB (« #0ffffff ») : on garde les 6 derniers
  function couleur(c) {
    if (typeof c !== "string") return "#888888";
    var h = c.replace(/^#/, "").trim();
    if (/^[0-9a-f]{7,8}$/i.test(h)) h = h.slice(-6);
    return /^[0-9a-f]{6}$/i.test(h) ? "#" + h : "#888888";
  }

  // L'imprimante envoie la longueur utilisée par l'impression en cours : on retire la différence depuis la
  // dernière lecture (une nouvelle impression repart de zéro).
  // Plusieurs têtes : chacune a sa bobine (clé « adresse#1 » pour la 2e…). OctoPrint donne la longueur de chaque tête ;
  // Klipper donne la longueur totale et la tête en marche : ce qui vient d'être utilisé va à cette tête-là.
  function cleTete(cle, k) { return k ? cle + "#" + k : cle; }
  function suivre(cle, etat) {
    if (Array.isArray(etat.utilise_tetes)) {
      etat.utilise_tetes.forEach(function (mm, k) { suivreUne(cleTete(cle, k), { utilise_mm: mm, fichier: etat.fichier }); });
      return;
    }
    if (!(etat.tetes > 1)) return suivreUne(cle, etat);
    if (etat.utilise_mm == null || isNaN(etat.utilise_mm)) return;
    var s = lire("aps_suivi_" + cle, null), mm = +etat.utilise_mm, fichier = etat.fichier || "";
    if (s) {
      var delta = mm - (s.fichier !== fichier || mm < s.mm ? 0 : s.mm), m = montee(cleTete(cle, etat.active || 0)), b = m && trouver(m.id);
      if (b && delta > 0) { b.reste = Math.max(0, b.reste - delta * gParMm(b)); ranger(b); }
    }
    if (!s || s.mm !== mm || s.fichier !== fichier) garder("aps_suivi_" + cle, { fichier: fichier, mm: mm });
  }
  function suivreUne(cle, etat) {
    reprendreAncien(cle);
    var m = montee(cle), b = m && trouver(m.id);
    if (!b || etat.utilise_mm == null || isNaN(etat.utilise_mm)) return;
    var mm = +etat.utilise_mm, fichier = etat.fichier || "";
    if (m.fichier !== fichier || mm < (m.mm || 0)) { m.fichier = fichier; m.mm = 0; }
    var delta = mm - (m.mm || 0);
    if (delta > 0) {
      b.reste = Math.max(0, b.reste - delta * gParMm(b)); ranger(b);
      m.mm = mm; garder("aps_montee_" + cle, m);
    }
  }

  /* ---------- petits outils d'affichage ---------- */
  function el(type, cls, texte) { var e = document.createElement(type); if (cls) e.className = cls; if (texte != null) e.textContent = texte; return e; }
  function bouton(texte, fait, cls) { var b = el("button", cls, texte); b.type = "button"; b.onclick = function (ev) { ev.stopPropagation(); fait(b); }; return b; }
  function nombre(v) { var n = parseFloat(String(v).replace(/\s/g, "").replace(",", ".")); return isFinite(n) ? n : NaN; }
  function ecrire(n, chiffres) { return n.toLocaleString(APS_REGION, { maximumFractionDigits: chiffres, useGrouping: false }); }
  function poids(g) { return ecrire(g, 0) + " g (" + ecrire(g / 1000, 3) + " kg)"; }
  function nomBobine(b) { return b.matiere + (b.nom ? " " + b.nom : "") + " · " + ecrire(b.reste, 0) + " g"; }
  // APslicer retient la bobine montée, pour la montrer dans la fenêtre « Imprimer »
  var dits = {};
  function dire(cle, texte) {
    if (dits[cle] === texte) return;
    dits[cle] = texte;
    try { window.wx.postMessage(JSON.stringify({ aps: "bobine", hote: cle, texte: texte })); } catch (e) {}
  }
  function barre(pct, coul) {
    var p = el("div", "aps-fil-barre"), r = el("div"); r.style.width = Math.max(0, Math.min(100, pct)) + "%";
    r.style.background = pct <= 10 ? "#c0392b" : (coul || "#2f8f46"); p.appendChild(r);
    return p;
  }
  // Contour foncé autour d'une couleur claire, clair autour d'une foncée : la pastille se voit sur tous les fonds
  function contour(c) {
    var l = [1, 3, 5].map(function (i) { var v = parseInt(c.substr(i, 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2] > 0.233 ? "#3c3c3c" : "#e6e6e6"; // milieu entre les deux contours
  }
  function pastille(c) { var p = el("span", "aps-fil-pastille"); p.style.background = c; p.style.borderColor = contour(c); return p; }

  function style() {
    if (document.getElementById("aps-fil-style")) return;
    var s = document.createElement("style"); s.id = "aps-fil-style";
    s.textContent =
      ".aps-fil { margin-top: 10px; font-size: 13px; color: #ddd; }" +
      ".aps-fil-t { font-weight: 600; margin-bottom: 4px; }" +
      ".aps-fil-ligne { display: flex; align-items: center; gap: 8px; margin: 4px 0; flex-wrap: wrap; }" +
      ".aps-fil-cases { display: flex; gap: 6px; flex-wrap: wrap; }" +
      ".aps-fil-case { display: flex; align-items: center; gap: 6px; background: #2f2f2f; border-radius: 6px; padding: 4px 8px; min-width: 0; }" +
      ".aps-fil-pastille { width: 14px; height: 14px; border-radius: 50%; border: 2px solid #999; box-shadow: 0 0 0 1px #8a8a8a; flex: 0 0 auto; }" +
      ".aps-fil-barre { height: 6px; width: 120px; max-width: 100%; background: #555; border-radius: 3px; overflow: hidden; }" +
      ".aps-fil-barre div { height: 100%; }" +
      ".aps-fil button, .aps-fen button { background: #3a3a3a; color: #fff; border: 0; border-radius: 6px; padding: 5px 11px; cursor: pointer; font-size: 13px; font-family: inherit; }" +
      ".aps-fil button:disabled, .aps-fen button:disabled { opacity: .5; cursor: default; }" +
      ".aps-fil select, .aps-fen select, .aps-fen input { background: #1e1e1e; color: #fff; border: 1px solid #666; border-radius: 6px; padding: 5px 8px; font-size: 13px; font-family: inherit; max-width: 100%; box-sizing: border-box; }" +
      ".aps-fil-aide { font-size: 12px; color: #bbb; }" +
      ".aps-voile { position: fixed; inset: 0; background: rgba(0,0,0,.6); display: flex; align-items: center; justify-content: center; z-index: 1000; padding: 12px; box-sizing: border-box; }" +
      ".aps-fen { background: #2a2a2a; color: #eee; border: 1px solid #555; border-radius: 10px; padding: 16px 18px; width: 440px; max-width: 100%; max-height: 100%; overflow: auto; box-sizing: border-box; font-size: 14px; }" +
      ".aps-fen h3 { margin: 0 0 10px; font-size: 16px; }" +
      ".aps-fen label { display: block; margin: 12px 0 4px; font-weight: 600; }" +
      ".aps-fen .aps-fil-aide { margin-top: 4px; line-height: 1.4; }" +
      ".aps-fen .egal { font-weight: 600; }" +
      ".aps-fen .bas { display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap; }" +
      ".aps-fen button.fort { background: var(--aps, #c2410c); color: var(--aps-sur, #fff); }" +
      ".aps-fen input[type=color] { width: 44px; height: 30px; padding: 2px; }" +
      ".aps-rond { width: 26px; height: 26px; border-radius: 50% !important; border: 2px solid #777; box-shadow: 0 0 0 1px #8a8a8a; padding: 0 !important; }" +
      ".aps-rond.pris { box-shadow: 0 0 0 3px var(--aps-clair, #c2410c); }";
    document.head.appendChild(s);
  }

  // Fenêtre dans la page (pas de fenêtre du navigateur) ; renvoie le cadre et la fonction qui ferme
  function fenetre(titre, avantFermer) {
    style();
    var v = el("div", "aps-voile"), f = el("div", "aps-fen"); f.appendChild(el("h3", "", titre)); v.appendChild(f);
    function fermer() { if (avantFermer && avantFermer() === false) return; v.remove(); }
    v.onclick = function (ev) { ev.stopPropagation(); };
    f.onkeydown = function (ev) { ev.stopPropagation(); if (ev.key === "Escape") fermer(); };
    document.body.appendChild(v);
    return { f: f, fermer: fermer };
  }

  // Champ de poids : nombre + unité, avec la conversion écrite à côté (« = 1000 g = 1 kg »)
  var champs = [];
  function champPoids(g, change) {
    var z = el("div"), l = el("div", "aps-fil-ligne"), n = el("input"), u = el("select"), eg = el("span", "egal");
    n.type = "text"; n.inputMode = "decimal"; n.style.width = "90px";
    Object.keys(UNITES).forEach(function (k) { var o = el("option", "", k); o.value = k; u.appendChild(o); });
    var unite = lire("aps_unite", "g"); if (!UNITES[unite]) unite = "g"; u.value = unite;
    function mettre(v) { n.value = ecrire(v / UNITES[u.value], u.value === "g" ? 0 : 3); maj(); }
    function valeur() { return nombre(n.value) * UNITES[u.value]; }
    function maj() { var v = valeur(); eg.textContent = v > 0 ? "= " + ecrire(v, 0) + " g = " + ecrire(v / 1000, 3) + " kg" : ""; if (change) change(v); }
    var garde = g;
    n.oninput = function () { maj(); garde = valeur(); };
    // l'unité change, pas le poids ; et dans toute la fenêtre à la fois, pour ne pas mélanger g et kg
    function changerUnite(k) { u.value = k; if (garde > 0) mettre(garde); else maj(); }
    u.onchange = function () { garder("aps_unite", u.value); champs.forEach(function (c) { c(u.value); }); };
    champs.push(changerUnite);
    l.appendChild(n); l.appendChild(u); l.appendChild(eg); z.appendChild(l); mettre(g);
    return { z: z, valeur: valeur, mettre: function (v) { garde = v; mettre(v); }, champ: n };
  }

  /* ---------- peser une bobine entamée : balance - bobine vide = filament ---------- */
  function pesee(total, reste, touche) {
    var z = el("div"), dedans = el("div"), base = window.APS_BOBINES_VIDES || {}, liste = [];
    dedans.style.display = "none";
    z.appendChild(bouton(T.peser, function () { dedans.style.display = dedans.style.display ? "" : "none"; })); z.firstChild.style.marginTop = "10px";
    z.appendChild(dedans);
    dedans.appendChild(el("label", "", T.balance)); var bal = champPoids(0, calculer); bal.champ.value = ""; dedans.appendChild(bal.z);
    dedans.appendChild(el("label", "", T.marque)); var ma = el("select");
    [""].concat(Object.keys(base)).forEach(function (k) { var o = el("option", "", k || T.autre); o.value = k; ma.appendChild(o); }); dedans.appendChild(ma);
    var lm = el("label", "", T.modele), mo = el("select"); dedans.appendChild(lm); dedans.appendChild(mo);
    dedans.appendChild(el("label", "", T.aVide)); var vi = champPoids(0, calculer); vi.champ.value = ""; dedans.appendChild(vi.z);
    var aide = el("div", "aps-fil-aide"), res = el("p", "egal", ""); dedans.appendChild(aide); dedans.appendChild(res);
    function changerMarque() {
      liste = base[ma.value] || []; mo.innerHTML = "";
      liste.forEach(function (b, k) { var o = el("option", "", poids(b[0]) + (b[2] === "cardboard" ? ", " + T.carton : b[2] === "plastic" ? ", " + T.plastique : "") + " · " + ecrire(b[1], 0) + " g"); o.value = k; mo.appendChild(o); });
      var t = total.valeur(), pareil = liste.findIndex(function (b) { return Math.abs(b[0] - t) < 1; }); // même taille que la bobine neuve
      if (liste.length) mo.value = pareil < 0 ? 0 : pareil;
      lm.style.display = mo.style.display = liste.length ? "" : "none"; aide.textContent = liste.length ? T.aideVide : T.aideAutre; changerModele();
    }
    function changerModele() { var b = liste[+mo.value]; if (b) vi.mettre(b[1]); else { vi.champ.value = ""; calculer(); } }
    function calculer() {
      if (!res) return;
      var a = bal.valeur(), v = vi.valeur(); res.textContent = "";
      if (!(a > 0) || !(v > 0)) return;
      if (a <= v) { res.textContent = T.impossible; return; }
      touche(); reste.mettre(a - v);
      res.textContent = T.calcul + " : " + ecrire(a, 0) + " g − " + ecrire(v, 0) + " g = " + poids(a - v) + (a - v > total.valeur() * 1.05 ? ". " + T.trop : "");
    }
    ma.onchange = changerMarque; mo.onchange = changerModele; changerMarque();
    return z;
  }

  /* ---------- créer ou modifier une bobine ---------- */
  function editer(b, fini) {
    var neuve = !b; champs = [];
    b = b || { id: nouvelId(), matiere: "PLA", couleur: "#1d1d1d", nom: "", total: 1000, reste: 1000 };
    var w = fenetre(neuve ? T.nouvelle.replace("+ ", "") : T.modifier), f = w.f, coul = couleur(b.couleur), suit = neuve;
    f.appendChild(el("label", "", T.matiere));
    var m = el("select"); Object.keys(MATIERES).forEach(function (k) { var o = el("option", "", k); o.value = k; m.appendChild(o); }); m.value = b.matiere; f.appendChild(m);
    f.appendChild(el("label", "", T.couleur));
    var lc = el("div", "aps-fil-ligne"), pal = el("input"); pal.type = "color"; pal.value = coul;
    var ronds = ["#1d1d1d", "#ffffff", "#8a8f98", "#d62828", "#f77f00", "#fcd116", "#2a9d3a", "#1f6feb", "#7b2cbf", "#f28ab2", "#7a4a23"].map(function (c) {
      var r = bouton("", function () { coul = c; pal.value = c; marquer(); }, "aps-rond"); r.style.background = c; r.style.borderColor = contour(c); r.dataset.c = c; lc.appendChild(r); return r;
    });
    function marquer() { ronds.forEach(function (r) { r.classList.toggle("pris", r.dataset.c === coul); }); }
    pal.oninput = function () { coul = pal.value; marquer(); }; lc.appendChild(pal); f.appendChild(lc); marquer();
    f.appendChild(el("label", "", T.nom));
    var nom = el("input"); nom.type = "text"; nom.maxLength = 40; nom.placeholder = T.nomEx; nom.value = b.nom || ""; nom.style.width = "100%"; f.appendChild(nom);
    f.appendChild(el("label", "", T.poidsNeuf));
    var rapides = el("div", "aps-fil-ligne"), reste = null;
    var total = champPoids(b.total, function (v) { if (suit && reste && v > 0) reste.mettre(v); controler(); });
    [250, 500, 750, 1000, 2000, 3000, 5000, 10000].forEach(function (g) {
      rapides.appendChild(bouton(g < 1000 ? g + " g" : g / 1000 + " kg", function () { total.mettre(g); }));
    });
    f.appendChild(rapides); f.appendChild(total.z); f.appendChild(el("div", "aps-fil-aide", T.aidePoids));
    f.appendChild(el("label", "", T.reste));
    reste = champPoids(b.reste, function () { controler(); });
    reste.champ.addEventListener("input", function () { suit = false; });
    f.appendChild(reste.z); f.appendChild(el("div", "aps-fil-aide", T.aideReste));
    f.appendChild(pesee(total, reste, function () { suit = false; }));
    var bas = el("div", "bas"), ok = bouton(T.enregistrer, function () {
      var t = total.valeur(), r = reste.valeur(); if (!(t > 0) || !(r >= 0)) return;
      ranger({ id: b.id, matiere: m.value, couleur: coul, nom: nom.value.trim(), total: Math.max(t, r), reste: r });
      w.fermer(); fini(b.id);
    }, "fort");
    function controler() { if (ok && reste) ok.disabled = !(total.valeur() > 0) || !(reste.valeur() >= 0); }
    bas.appendChild(ok); bas.appendChild(bouton(T.annuler, w.fermer));
    if (!neuve) { var sur = false; bas.appendChild(bouton(T.supprimer, function (x) {
      if (!sur) { sur = true; x.textContent = T.surSupprimer; return; }
      garder("aps_bobines", bobines().filter(function (y) { return y.id !== b.id; })); w.fermer(); fini(null);
    })); }
    f.appendChild(bas); controler();
  }

  /* ---------- sortir / faire entrer le filament ----------
     cmd : { gcode: function (texte) -> Promise<bool>, buse: function () -> °C ou null, occupe: function () -> bool,
             klipper: bool (mode d'extrusion remis comme avant, avec SAVE/RESTORE_GCODE_STATE) } */
  function bouger(sortir, cmd, bob) {
    var enCours = false, stop = false;
    var w = fenetre(sortir ? T.sortir : T.entrer, function () { if (enCours) { stop = true; return false; } }), f = w.f;
    f.appendChild(el("div", "aps-fil-aide", sortir ? T.aideSortir : T.aideEntrer));
    f.appendChild(el("label", "", T.temp));
    var lt = el("div", "aps-fil-ligne"), temp = el("input"); temp.type = "number"; temp.min = 180; temp.max = 300; temp.style.width = "80px";
    temp.value = (MATIERES[bob && bob.matiere] || MATIERES.PLA)[0]; lt.appendChild(temp); lt.appendChild(el("span", "", "°C"));
    ["PLA", "PETG", "ABS", "TPU"].forEach(function (k) { lt.appendChild(bouton(k, function () { temp.value = MATIERES[k][0]; })); });
    f.appendChild(lt); f.appendChild(el("div", "aps-fil-aide", T.aideTemp));
    f.appendChild(el("label", "", T.longueur));
    var lg = el("select"); LONGUEURS.forEach(function (x) { var o = el("option", "", x[0] + " mm (" + (x[1] <= 100 ? T.direct : T.bowden) + ")"); o.value = x[1]; lg.appendChild(o); });
    lg.value = 100; f.appendChild(lg);
    var dit = el("p", "egal", ""); f.appendChild(dit);
    var bas = el("div", "bas"), go = bouton(T.demarrer, function () { if (enCours) { stop = true; go.disabled = true; } else demarrer(); }, "fort"), fe = bouton(T.fermer, w.fermer);
    bas.appendChild(go); bas.appendChild(fe); f.appendChild(bas);
    function attendre(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
    async function demarrer() {
      var t = Math.round(nombre(temp.value));
      if (!(t >= 180 && t <= 300)) { temp.focus(); return; }
      if (cmd.occupe()) { dit.textContent = T.occupe; return; }
      enCours = true; stop = false; go.textContent = T.stop; fe.disabled = temp.disabled = lg.disabled = true;
      var fin = T.fini;
      try {
        if (!await cmd.gcode("M104 S" + t)) throw T.echec;
        var debut = Date.now();
        while (!stop) {
          var b = cmd.buse(); dit.textContent = T.chauffe + " : " + (b == null ? "…" : Math.round(b)) + " / " + t + " °C";
          if (b != null && b >= t - 3) break;
          if (Date.now() - debut > 300000) throw T.tropLong;
          await attendre(500);
        }
        // Pour sortir : 10 mm en avant d'abord, sinon le bout reste collé et s'arrache
        var pas = sortir ? [10] : [], reste = +lg.value; while (reste > 0) { pas.push((sortir ? -1 : 1) * Math.min(MORCEAU, reste)); reste -= MORCEAU; }
        for (var k = 0; k < pas.length && !stop; k++) {
          if (cmd.occupe()) throw T.occupe;
          dit.textContent = (sortir ? T.recule : T.bouge) + " : " + (k + 1) + " / " + pas.length;
          var mm = pas[k], vite = mm > 0 ? 180 : 600; // mm/min
          var g = "M83\nG1 E" + mm + " F" + vite;
          if (!await cmd.gcode(cmd.klipper ? "SAVE_GCODE_STATE NAME=APSLICER\n" + g + "\nRESTORE_GCODE_STATE NAME=APSLICER" : g + "\nM82")) throw T.echec;
          await attendre(Math.abs(mm) / vite * 60000 + 200);
        }
        if (stop) fin = T.arrete;
      } catch (e) { fin = typeof e === "string" ? e : T.echec; }
      if (!cmd.occupe()) cmd.gcode("M104 S0"); // toujours couper le chauffage, même après une erreur
      enCours = false; dit.textContent = fin; go.textContent = T.demarrer; go.disabled = fe.disabled = temp.disabled = lg.disabled = false;
    }
  }

  // Une ligne « Bobine montée » (une par tête) ; rend la bobine choisie
  function ligneBobine(z, cle, k, nb, etat, redessiner) {
    var m = montee(cle), b = m && trouver(m.id), l2 = el("div", "aps-fil-ligne");
    var ici = { fichier: etat.fichier, utilise_mm: Array.isArray(etat.utilise_tetes) ? etat.utilise_tetes[k] : etat.utilise_mm };
    function apres(id) { if (id) monter(cle, id, ici); if (redessiner) redessiner(); }
    l2.appendChild(el("span", "", nb > 1 ? T.tete + " " + (k + 1) + " :" : T.bobine + " :"));
    if (b) l2.appendChild(pastille(couleur(b.couleur)));
    var ch = el("select"), o0 = el("option", "", T.choisir); o0.value = ""; ch.appendChild(o0);
    bobines().forEach(function (x) { var o = el("option", "", nomBobine(x)); o.value = x.id; ch.appendChild(o); });
    // Une bobine est déjà montée : « + Nouvelle bobine » est au bout de la liste. Un bouton à côté faisait croire qu'on en ajoutait une 2e sur l'imprimante
    if (b) { var on = el("option", "", T.nouvelle); on.value = "+"; ch.appendChild(on); }
    ch.value = b ? b.id : ""; ch.onclick = function (ev) { ev.stopPropagation(); };
    ch.onfocus = function () { window.APSFilament.ouvert = true; setTimeout(function () { window.APSFilament.ouvert = false; }, 20000); }; ch.onblur = function () { window.APSFilament.ouvert = false; };
    ch.onchange = function () { window.APSFilament.ouvert = false; if (ch.value === "+") { ch.value = b.id; editer(null, apres); return; } monter(cle, ch.value || null, ici); if (redessiner) redessiner(); };
    l2.appendChild(ch);
    if (b) {
      var pct2 = b.total > 0 ? Math.floor(b.reste * 1000 / b.total) / 10 : 0; // une petite pièce doit se voir : 99,6 %
      l2.appendChild(barre(pct2));
      l2.appendChild(el("span", "", ecrire(pct2, 1) + " % · " + poids(b.reste) + " " + T.sur + " " + poids(b.total) + (b.reste <= 0 ? " · " + T.vide : "")));
      l2.appendChild(bouton(T.modifier, function () { editer(b, function () { if (redessiner) redessiner(); }); }));
    }
    else l2.appendChild(bouton(T.nouvelle, function () { editer(null, apres); }));
    z.appendChild(l2);
    return b;
  }

  /* ---------- le bloc « Filament » d'une imprimante ----------
     etat : { cfs: [...boîtiers], utilise_mm, fichier, tetes (nombre), active (0, 1…), utilise_tetes (mm par tête), cmd: commandes de l'imprimante ou rien } */
  function bloc(cle, etat, redessiner) {
    style();
    etat = etat || {};
    suivre(cle, etat);
    var z = el("div", "aps-fil"); z.appendChild(el("div", "aps-fil-t", T.titre));

    // Bobines lues par l'imprimante (CFS)
    (Array.isArray(etat.cfs) ? etat.cfs : []).forEach(function (bx) {
      var mats = Array.isArray(bx.materials) ? bx.materials : [];
      if (!mats.length) return;
      var l = el("div", "aps-fil-ligne"); l.appendChild(el("span", "", +bx.type === 1 ? T.externe : T.boite + " " + bx.id));
      var cases = el("div", "aps-fil-cases");
      mats.forEach(function (m) {
        var c = el("div", "aps-fil-case"); c.appendChild(pastille(couleur(m.color))); c.appendChild(el("span", "", m.type || m.name || "–"));
        var pct = m.percent != null && !isNaN(+m.percent) && +m.percent >= 0 ? Math.round(+m.percent) : null;
        if (pct != null) { c.appendChild(barre(pct, couleur(m.color))); c.appendChild(el("span", "", pct + " %")); }
        else c.appendChild(el("span", "", T.inconnu));
        cases.appendChild(c);
      });
      l.appendChild(cases); z.appendChild(l);
    });

    // Bobine suivie par APslicer
    var nb = Math.max(1, etat.tetes || 1), active = null, noms = [];
    for (var k = 0; k < nb; k++) {
      var b = ligneBobine(z, cleTete(cle, k), k, nb, etat, redessiner);
      if (b) noms.push((nb > 1 ? (k + 1) + " : " : "") + nomBobine(b));
      if (k === (etat.active || 0)) active = b;
    }
    dire(cle, noms.join(" + "));
    if (noms.length) z.appendChild(el("div", "aps-fil-aide", T.liste + " " + T.aide));

    if (etat.cmd) {
      var l3 = el("div", "aps-fil-ligne"), occ = etat.cmd.occupe();
      [[T.sortir, true], [T.entrer, false]].forEach(function (x) {
        var bt = bouton(x[0], function () { bouger(x[1], etat.cmd, active); }); bt.disabled = occ; if (occ) bt.title = T.occupe; l3.appendChild(bt);
      });
      if (occ) l3.appendChild(el("span", "aps-fil-aide", T.occupe));
      z.appendChild(l3);
    }
    return z;
  }

  window.APSFilament = { bloc: bloc, suivre: suivre, ouvert: false };
})();
