/* APslicer : état et alertes de chaque imprimante (« Mes imprimantes »).
   - Couleurs : impression bleu, terminée vert, libre blanc, pause jaune, plus de filament violet, orange = un souci mais l'impression
     continue, rouge = arrêtée sur une erreur. L'état lui-même (pause, impression…) ne change pas : les boutons et la vidéo s'en servent.
   - Une impression terminée redevient « Libre » (blanc) au bout d'un temps réglable.
   - Creality (port 9999) : « err.key » = numéro du wiki Creality (error-code-summary) ; « materialStatus » 1 = plus de filament ;
     « aiSw », « aiDetection », « aiPausePrint », « aiFirstFloor », « materialDetect » = interrupteurs gardés dans l'imprimante.
   - Klipper : message d'arrêt (webhooks), capteurs de filament déclarés dans l'imprimante. OctoPrint : le texte de son état. */
var APSAlertes = (function () {
  var T = apsTexte({
    alerte: "Attention", filament: "Plus de filament", remettre: "Mettez une nouvelle bobine, puis reprenez l'impression.",
    spaghetti: "La cam\u00e9ra a vu une impression rat\u00e9e (filament emm\u00eal\u00e9). L'impression est en pause.",
    couche1: "Probl\u00e8me sur la premi\u00e8re couche. L'impression est en pause.", objet: "Il y a un objet sur le plateau. L'impression est en pause.",
    qualite: "La cam\u00e9ra voit un probl\u00e8me de qualit\u00e9.", lidar: "Le scanner laser (LiDAR) a un probl\u00e8me.",
    memoire: "La m\u00e9moire de l'imprimante est presque pleine : supprimez d'anciens fichiers.", ventilo: "Un ventilateur a un probl\u00e8me.",
    tbuse: "La temp\u00e9rature de la buse est anormale.", tplateau: "La temp\u00e9rature du plateau est anormale.", niveau: "Le capteur de mise \u00e0 niveau a un probl\u00e8me.",
    cable: "Une partie de l'imprimante ne r\u00e9pond plus : v\u00e9rifiez ses c\u00e2bles.", ecran: "Regardez l'\u00e9cran de l'imprimante pour en savoir plus.", code: "Code",
    surv: "Surveillance", ia: "La cam\u00e9ra surveille l'impression (rat\u00e9, objet sur le plateau)", iaPause: "Mettre en pause si un probl\u00e8me est vu", ia1: "V\u00e9rifier la premi\u00e8re couche",
    capteur: "Capteur de fin de filament", echec: "L'imprimante n'a pas r\u00e9pondu"
  }, {
    alerte: "Warning", filament: "Out of filament", remettre: "Load a new spool, then resume the print.",
    spaghetti: "The camera saw a failed print (tangled filament). The print is paused.",
    couche1: "First layer problem. The print is paused.", objet: "There is an object on the plate. The print is paused.",
    qualite: "The camera sees a print quality problem.", lidar: "The laser scanner (LiDAR) has a problem.",
    memoire: "The printer's memory is almost full: delete old files.", ventilo: "A fan has a problem.",
    tbuse: "The nozzle temperature is abnormal.", tplateau: "The bed temperature is abnormal.", niveau: "The bed levelling sensor has a problem.",
    cable: "A part of the printer no longer answers: check its cables.", ecran: "See the printer's screen for details.", code: "Code",
    surv: "Monitoring", ia: "The camera watches the print (failed print, object on the plate)", iaPause: "Pause if a problem is seen", ia1: "Check the first layer",
    capteur: "Filament runout sensor", echec: "The printer did not answer"
  });
  var CODES = {}; // numéros du wiki Creality ; un numéro absent est montré tel quel
  [["spaghetti", [101]], ["couche1", [103]], ["objet", [104]], ["qualite", [500]], ["lidar", [108, 503, 505, 506, 507]], ["memoire", [508]], ["ventilo", [109, 501, 502]],
   ["tbuse", [2509, 2564]], ["tplateau", [2510, 2565]], ["niveau", [2503, 2520, 2521, 2522, 2523, 2524, 2527]],
   ["cable", [110, 111, 112, 2001, 2002, 2343, 2344, 2345, 2506, 2560, 2561, 2562, 2563, 3002]]].forEach(function (g) { g[1].forEach(function (c) { CODES[c] = g[0]; }); });
  var INFOS = [500, 503, 504, 505, 506, 507, 508]; // simples avertissements selon Creality

  var st = document.createElement("style");
  st.textContent = ".aps-alerte { margin: 8px 0; padding: 8px 10px; border-radius: 6px; background: rgba(0,0,0,.35); border-left: 5px solid var(--c); color: #fff; font-size: 13px; line-height: 1.4; white-space: pre-line; overflow-wrap: anywhere; }" +
    ".aps-alerte b { display: block; } .aps-alerte small { color: #bbb; }" +
    ".aps-inter { display: flex; align-items: center; gap: 8px; margin: 6px 0; font-size: 13px; cursor: pointer; } .aps-inter input { width: 16px; height: 16px; flex: 0 0 auto; accent-color: var(--aps-clair, #E8590C); }";
  document.head.appendChild(st);

  /* ---------- terminée -> libre ---------- */
  function delai() { var d = typeof apparence === "object" && apparence.delai != null ? +apparence.delai : 30; return d > 0 ? d * 60000 : 0; }
  function code(i, e) {
    var c = "aps_fin_" + hote(i);
    try {
      if (e.code === "impression") localStorage.removeItem(c);
      if (e.code !== "fini") return e.code;
      var f = String(e.fichier || "") + "|" + Math.round(e.duree || 0), r = JSON.parse(localStorage.getItem(c) || "null");
      if (!r || r.f !== f) { r = { f: f, t: Date.now() }; localStorage.setItem(c, JSON.stringify(r)); }
      if (delai() && Date.now() - r.t > delai()) return "libre";
    } catch (x) {}
    return e.code;
  }

  /* ---------- alerte ---------- */
  function lire(i) {
    var e = i.etat, encours = e.code === "impression", job = encours || e.code === "pause";
    if (e.code === "horsligne" || e.code === "inconnu") return null;
    if (job && e.sansFilament) return { n: "filament", titre: T.filament, texte: T.remettre };
    var k = e.err && +e.err.key;
    if (k) return { n: encours || !job && INFOS.indexOf(k) >= 0 ? "alerte" : "erreur", texte: CODES[k] ? T[CODES[k]] : T.ecran, code: k };
    if (e.code === "erreur") return { n: "erreur", texte: e.message || T.ecran };
    return null;
  }
  function aspect(i) { var a = lire(i); return a ? a.n : i.etat.code; }
  function nomEtat(i) { var a = lire(i), base = window.T && window.T[i.etat.code] || ""; return !a ? base : a.titre || (a.n === "alerte" ? T.alerte : window.T.erreur); }
  function bandeau(i) {
    var a = lire(i); if (!a) return null;
    var d = document.createElement("div"); d.className = "aps-alerte"; d.setAttribute("role", "alert"); d.style.setProperty("--c", LUMIERE[a.n]);
    var b = document.createElement("b"); b.textContent = nomEtat(i); d.appendChild(b);
    d.appendChild(document.createTextNode(a.texte));
    if (a.code) { var s = document.createElement("small"); s.textContent = "\n" + T.code + " " + a.code; d.appendChild(s); }
    return d;
  }

  /* ---------- ce que l'imprimante raconte ---------- */
  function creality(e, d) {
    if (d.err) e.err = d.err;
    if (d.materialStatus != null) e.sansFilament = +d.materialStatus === 1;
    ["aiSw", "aiDetection", "aiPausePrint", "aiFirstFloor", "materialDetect"].forEach(function (k) { if (d[k] != null) { e.reg = e.reg || {}; e.reg[k] = +d[k]; } });
  }
  function objets(i) { return (i.capteurs || []).map(function (c) { return "&" + encodeURIComponent(c); }).join(""); }
  function klipper(i, e, s) {
    var w = s.webhooks || {}, ps = s.print_stats || {};
    if (w.state === "shutdown" || w.state === "error") { e.code = "erreur"; e.message = w.state_message; }
    else if (e.code === "erreur") e.message = ps.message;
    e.capteurs = (i.capteurs || []).filter(function (c) { return s[c]; }).map(function (c) { return { nom: c.split(" ").slice(1).join(" "), actif: s[c].enabled !== false, present: s[c].filament_detected }; });
    e.sansFilament = e.capteurs.some(function (c) { return c.actif && c.present === false; });
    if (!i.capteursQuand || Date.now() - i.capteursQuand > 300000) {
      i.capteursQuand = Date.now();
      requete("GET", i.api.b + "/printer/objects/list", null, cleReseau(i)).then(function (r) {
        var l = (json(r) || {}).result; if (l && Array.isArray(l.objects)) i.capteurs = l.objects.filter(function (o) { return /^filament_(switch|motion)_sensor ./.test(o); });
      });
    }
    return e;
  }

  /* ---------- interrupteurs de la fiche ---------- */
  function ligne(texte, coche, change) {
    var l = document.createElement("label"), c = document.createElement("input"); l.className = "aps-inter"; c.type = "checkbox"; c.checked = coche;
    c.onchange = function () { var v = c.checked; c.blur(); Promise.resolve(change(v)).then(function (ok) { if (!ok) { c.checked = !v; dire(T.echec); } }); };
    l.appendChild(c); l.appendChild(document.createTextNode(texte)); return l;
  }
  function reglages(i, camera) {
    var e = i.etat, l = [];
    if (e.code === "horsligne" || e.code === "inconnu") return null;
    if (i.type === "creality" && e.reg) {
      var r = e.reg, envoi = function (p) { return envoyerCreality(i, p).then(function (ok) { if (ok) Object.assign(r, p); return ok; }); };
      if (camera && r.aiDetection != null && r.aiSw != null) {
        l.push(ligne(T.ia, !!(r.aiSw && r.aiDetection), function (v) { return envoi(v ? { aiSw: 1, aiDetection: 1 } : { aiDetection: 0 }); }));
        if (r.aiPausePrint != null) l.push(ligne(T.iaPause, !!r.aiPausePrint, function (v) { return envoi({ aiPausePrint: v ? 1 : 0 }); }));
        if (r.aiFirstFloor != null) l.push(ligne(T.ia1, !!(r.aiSw && r.aiFirstFloor), function (v) { return envoi(v ? { aiSw: 1, aiFirstFloor: 1 } : { aiFirstFloor: 0 }); }));
      }
      if (r.materialDetect != null) l.push(ligne(T.capteur, !!r.materialDetect, function (v) { return envoi({ materialDetect: v ? 1 : 0 }); }));
    }
    var cmd = i.api && i.api.t === "moonraker" ? commandes(i) : null;
    if (cmd) (e.capteurs || []).forEach(function (c) {
      if (!/^[\w\-.]+$/.test(c.nom)) return;
      l.push(ligne(T.capteur + (e.capteurs.length > 1 ? " (" + c.nom + ")" : ""), c.actif, function (v) { return cmd.gcode("SET_FILAMENT_SENSOR SENSOR=" + c.nom + " ENABLE=" + (v ? 1 : 0)).then(function (ok) { if (ok) c.actif = v; return ok; }); }));
    });
    if (!l.length) return null;
    var b = document.createElement("div"), h = document.createElement("div"); b.className = "blocFiche"; h.className = "sousTitre"; h.textContent = T.surv; b.appendChild(h);
    l.forEach(function (x) { b.appendChild(x); });
    return b;
  }
  return { T: T, code: code, aspect: aspect, nomEtat: nomEtat, bandeau: bandeau, creality: creality, klipper: klipper, objets: objets, reglages: reglages };
})();
