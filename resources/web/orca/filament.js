/* APslicer : « Filament restant » dans l'onglet Appareil.
   - Bobines lues par l'imprimante (boîtier multicouleur CFS des Creality, puce RFID) : pourcentage donné
     par l'imprimante, tel quel (message « boxsInfo » du port 9999).
   - Toutes les autres bobines : on indique que la bobine est neuve (son poids), puis APslicer retire le
     filament utilisé pendant chaque impression (longueur envoyée par l'imprimante : Creality
     « usedMaterialLength », Klipper « filament_used », en mm), convertie en grammes.
   Le suivi est gardé sur cet ordinateur, une bobine par imprimante. */
(function () {
  var fr = (navigator.language || "").toLowerCase().indexOf("fr") === 0;
  var T = fr ? {
    titre: "Filament", bobine: "Bobine", nonSuivie: "non suivie", neuve: "Bobine neuve", corriger: "Corriger",
    poids: "Poids de filament de la bobine neuve, en grammes (souvent 1000 g) :",
    reste: "Combien de grammes reste-t-il sur la bobine ?", sur: "sur", vide: "vide", externe: "Bobine externe",
    boite: "Boîtier", inconnu: "?", aide: "Estimation : APslicer retire le filament de chaque impression."
  } : {
    titre: "Filament", bobine: "Spool", nonSuivie: "not tracked", neuve: "New spool", corriger: "Correct",
    poids: "Filament weight of the new spool, in grams (often 1000 g):",
    reste: "How many grams are left on the spool?", sur: "of", vide: "empty", externe: "External spool",
    boite: "Box", inconnu: "?", aide: "Estimate: APslicer subtracts the filament of each print."
  };
  // 1,75 mm de diamètre, densité du PLA (1,24 g/cm³) : grammes par mm de filament
  var G_PAR_MM = Math.PI * 0.875 * 0.875 * 1.24 / 1000;

  function lire(cle) { try { return JSON.parse(localStorage.getItem("aps_bob_" + cle) || "null"); } catch (e) { return null; } }
  function garder(cle, b) { try { localStorage.setItem("aps_bob_" + cle, JSON.stringify(b)); } catch (e) {} }

  // Couleur d'une puce Creality : un caractère de remplissage puis RRGGBB (« #0ffffff ») : on garde les 6 derniers
  function couleur(c) {
    if (typeof c !== "string") return "#888";
    var h = c.replace(/^#/, "").trim();
    if (/^[0-9a-f]{7,8}$/i.test(h)) h = h.slice(-6);
    return /^[0-9a-f]{6}$/i.test(h) ? "#" + h : "#888";
  }

  // L'imprimante envoie la longueur utilisée par l'impression en cours : on retire la différence depuis la
  // dernière lecture (une nouvelle impression repart de zéro).
  function suivre(cle, etat) {
    var b = lire(cle);
    if (!b || etat.utilise_mm == null || isNaN(etat.utilise_mm)) return;
    var mm = +etat.utilise_mm, fichier = etat.fichier || "";
    if (b.fichier !== fichier || mm < (b.mm || 0)) { b.fichier = fichier; b.mm = 0; }
    var delta = mm - (b.mm || 0);
    if (delta > 0) {
      b.reste = Math.max(0, b.reste - delta * G_PAR_MM);
      b.mm = mm;
      garder(cle, b);
    }
  }

  function barre(pct, coul) {
    var p = document.createElement("div"); p.className = "aps-fil-barre";
    var r = document.createElement("div"); r.style.width = Math.max(0, Math.min(100, pct)) + "%";
    r.style.background = pct <= 10 ? "#c0392b" : (coul || "#2f8f46"); p.appendChild(r);
    return p;
  }

  function style() {
    if (document.getElementById("aps-fil-style")) return;
    var s = document.createElement("style"); s.id = "aps-fil-style";
    s.textContent =
      ".aps-fil { margin-top: 10px; font-size: 13px; color: #ddd; }" +
      ".aps-fil-t { font-weight: 600; margin-bottom: 4px; }" +
      ".aps-fil-ligne { display: flex; align-items: center; gap: 8px; margin: 3px 0; flex-wrap: wrap; }" +
      ".aps-fil-cases { display: flex; gap: 6px; flex-wrap: wrap; }" +
      ".aps-fil-case { display: flex; align-items: center; gap: 6px; background: #2f2f2f; border-radius: 6px; padding: 4px 8px; min-width: 0; }" +
      ".aps-fil-pastille { width: 14px; height: 14px; border-radius: 50%; border: 1px solid #666; flex: 0 0 auto; }" +
      ".aps-fil-barre { height: 6px; width: 120px; max-width: 100%; background: #444; border-radius: 3px; overflow: hidden; }" +
      ".aps-fil-barre div { height: 100%; }" +
      ".aps-fil button { background: #3a3a3a; color: #fff; border: 0; border-radius: 6px; padding: 4px 10px; cursor: pointer; font-size: 12px; }" +
      ".aps-fil-aide { font-size: 11px; color: #999; }";
    document.head.appendChild(s);
  }

  // Bloc « Filament » d'une imprimante. etat : { cfs: [...boîtiers], utilise_mm, fichier }
  function bloc(cle, etat, redessiner) {
    style();
    etat = etat || {};
    suivre(cle, etat);
    var z = document.createElement("div"); z.className = "aps-fil";
    var t = document.createElement("div"); t.className = "aps-fil-t"; t.textContent = T.titre; z.appendChild(t);

    // Bobines lues par l'imprimante (CFS)
    var boites = Array.isArray(etat.cfs) ? etat.cfs : [];
    boites.forEach(function (bx) {
      var mats = Array.isArray(bx.materials) ? bx.materials : [];
      if (!mats.length) return;
      var l = document.createElement("div"); l.className = "aps-fil-ligne";
      var n = document.createElement("span"); n.textContent = +bx.type === 1 ? T.externe : T.boite + " " + bx.id; l.appendChild(n);
      var cases = document.createElement("div"); cases.className = "aps-fil-cases";
      mats.forEach(function (m) {
        var c = document.createElement("div"); c.className = "aps-fil-case";
        var p = document.createElement("span"); p.className = "aps-fil-pastille"; p.style.background = couleur(m.color); c.appendChild(p);
        var nom = document.createElement("span"); nom.textContent = (m.type || m.name || "–"); c.appendChild(nom);
        var pct = m.percent != null && !isNaN(+m.percent) && +m.percent >= 0 ? Math.round(+m.percent) : null;
        if (pct != null) { c.appendChild(barre(pct, couleur(m.color))); var v = document.createElement("span"); v.textContent = pct + " %"; c.appendChild(v); }
        else { var v2 = document.createElement("span"); v2.textContent = T.inconnu; c.appendChild(v2); }
        cases.appendChild(c);
      });
      l.appendChild(cases); z.appendChild(l);
    });

    // Bobine suivie par APslicer
    var b = lire(cle);
    var l2 = document.createElement("div"); l2.className = "aps-fil-ligne";
    var s = document.createElement("span"); s.textContent = T.bobine + " : "; l2.appendChild(s);
    if (b && b.total > 0) {
      var pct2 = Math.round(b.reste * 100 / b.total);
      l2.appendChild(barre(pct2));
      var v3 = document.createElement("span");
      v3.textContent = pct2 + " % (" + Math.round(b.reste) + " g " + T.sur + " " + Math.round(b.total) + " g)" + (b.reste <= 0 ? " · " + T.vide : "");
      l2.appendChild(v3);
    } else {
      var v4 = document.createElement("span"); v4.textContent = T.nonSuivie; l2.appendChild(v4);
    }
    var bn = document.createElement("button"); bn.textContent = T.neuve;
    bn.onclick = function (ev) {
      ev.stopPropagation();
      var r = prompt(T.poids, b && b.total ? Math.round(b.total) : 1000);
      var g = parseFloat(String(r || "").replace(",", "."));
      if (g > 0) { garder(cle, { total: g, reste: g, fichier: etat.fichier || "", mm: +etat.utilise_mm || 0 }); if (redessiner) redessiner(); }
    };
    l2.appendChild(bn);
    if (b && b.total > 0) {
      var bc = document.createElement("button"); bc.textContent = T.corriger;
      bc.onclick = function (ev) {
        ev.stopPropagation();
        var r = prompt(T.reste, Math.round(b.reste));
        var g = parseFloat(String(r || "").replace(",", "."));
        if (g >= 0) { b.reste = Math.min(g, Math.max(g, b.total)); if (g > b.total) b.total = g; garder(cle, b); if (redessiner) redessiner(); }
      };
      l2.appendChild(bc);
    }
    z.appendChild(l2);
    if (b && b.total > 0) { var a = document.createElement("div"); a.className = "aps-fil-aide"; a.textContent = T.aide; z.appendChild(a); }
    return z;
  }

  window.APSFilament = { bloc: bloc, suivre: suivre };
})();
