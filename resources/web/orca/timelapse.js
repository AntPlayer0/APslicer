/* APslicer : vidéo accélérée. Une image par couche (ou toutes les 15 s si l'imprimante ne dit pas sa couche), prise par la
   caméra pendant l'impression et gardée sur cet ordinateur ; la vidéo (WebM) est fabriquée quand on la télécharge, donc la
   vitesse se choisit après coup, et la même impression peut être téléchargée à plusieurs vitesses.
   Même code pour les Creality (caméra affichée, creality.html) et pour Klipper / OctoPrint (image de la caméra lue par APslicer). */
(function () {
  var T = apsTexte({
    titre: "Vidéo accélérée", marche: "Enregistrer la vidéo accélérée", vitesse: "Vitesse", noms: ["Lente", "Normale", "Rapide"],
    telecharger: "Télécharger la vidéo", images: "images", fabrique: "Fabrication", aucune: "Pas encore d'images pour cette impression.", ratee: "La vidéo n'a pas pu être faite. Réessayez."
  }, {
    titre: "Time-lapse", marche: "Record the time-lapse", vitesse: "Speed", noms: ["Slow", "Normal", "Fast"],
    telecharger: "Download the video", images: "frames", fabrique: "Making the video", aucune: "No frames yet for this print.", ratee: "The video could not be made. Try again."
  });
  var PAR_SECONDE = [15, 30, 60]; // images de l'impression par seconde de vidéo : 2 fois moins vite, normal, 2 fois plus vite

  function lire(c, sinon) { try { var v = localStorage.getItem(c); return v == null ? sinon : v; } catch (e) { return sinon; } }
  function garder(c, v) { try { localStorage.setItem(c, v); } catch (e) {} }

  /* ---------- images gardées sur cet ordinateur ---------- */
  var base = null;
  function bd() {
    if (base) return Promise.resolve(base);
    return new Promise(function (ok, ko) {
      var r = indexedDB.open("aps_timelapse", 1);
      r.onupgradeneeded = function () { r.result.createObjectStore("images", { autoIncrement: true }).createIndex("job", "job"); };
      r.onsuccess = function () { base = r.result; ok(base); };
      r.onerror = function () { ko(r.error); };
    });
  }
  function ajouter(job, n, blob) {
    return bd().then(function (b) { return new Promise(function (ok, ko) { var t = b.transaction("images", "readwrite"); t.objectStore("images").add({ job: job, n: n, blob: blob }); t.oncomplete = ok; t.onerror = t.onabort = function () { ko(t.error); }; }); });
  }
  function images(job) {
    return bd().then(function (b) { return new Promise(function (ok) {
      var res = [], r = b.transaction("images").objectStore("images").index("job").openCursor(IDBKeyRange.only(job));
      r.onsuccess = function () { var c = r.result; if (c) { res.push(c.value); c.continue(); } else ok(res.sort(function (a, z) { return a.n - z.n; })); };
      r.onerror = function () { ok(res); };
    }); });
  }
  // Une seule impression gardée par imprimante ; les autres imprimantes ne sont pas touchées
  function oublier(cle, job) {
    return bd().then(function (b) { var r = b.transaction("images", "readwrite").objectStore("images").openCursor();
      r.onsuccess = function () { var c = r.result; if (c) { var j = String(c.value.job); if (j !== job && (j.indexOf("|") < 0 || j.indexOf(cle + "|") === 0)) c.delete(); c.continue(); } }; }).catch(function () {});
  }

  function style() {
    if (document.getElementById("aps-tl-style")) return;
    var s = document.createElement("style"); s.id = "aps-tl-style";
    s.textContent =
      ".aps-tl { display: inline-flex; align-items: center; gap: 10px; flex-wrap: wrap; font-size: 13px; color: #ddd; }" +
      ".aps-tl-inter { position: relative; width: 38px; height: 20px; border-radius: 10px; background: #666; border: 0; padding: 0 !important; cursor: pointer; transition: background .2s; flex: 0 0 auto; }" +
      ".aps-tl-inter::after { content: ''; position: absolute; left: 2px; top: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: transform .2s; }" +
      ".aps-tl-inter[aria-checked=true] { background: #2f8f46; }" +
      ".aps-tl-inter[aria-checked=true]::after { transform: translateX(18px); }" +
      ".aps-tl-rec { width: 9px; height: 9px; border-radius: 50%; background: #777; flex: 0 0 auto; }" +
      ".aps-tl-rec.prise { animation: aps-tl-flash .6s ease-out; }" +
      ".aps-tl-rec.vif { background: #ff5a4f; }" +
      "@keyframes aps-tl-flash { 0% { transform: scale(1.9); } 100% { transform: scale(1); } }" +
      ".aps-tl-reg { position: relative; width: 132px; height: 22px; flex: 0 0 auto; transition: opacity .2s; }" +
      ".aps-tl-rail { position: absolute; left: 9px; right: 9px; top: 9px; height: 4px; border-radius: 2px; background: #666; }" +
      ".aps-tl-plein { position: absolute; left: 0; top: 0; height: 4px; border-radius: 2px; background: var(--aps-clair, #E8590C); transition: width .18s ease-out; }" +
      ".aps-tl-cran { position: absolute; top: 7px; width: 8px; height: 8px; margin-left: -4px; border-radius: 50%; background: #999; }" +
      ".aps-tl-bouton { position: absolute; top: 2px; width: 18px; height: 18px; margin-left: -9px; border-radius: 50%; background: #fff; border: 3px solid var(--aps-clair, #E8590C); box-sizing: border-box; transition: left .18s ease-out; }" +
      ".aps-tl-reg input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }" +
      ".aps-tl-reg:focus-within .aps-tl-bouton { box-shadow: 0 0 0 3px rgba(255,255,255,.5); }" +
      ".aps-tl-nom { min-width: 58px; }" +
      ".aps-tl button.aps-tl-dl { background: #3a3a3a; color: #fff; border: 0; border-radius: 6px; padding: 7px 14px; cursor: pointer; font-size: 13px; font-family: inherit; }" +
      ".aps-tl button.aps-tl-dl:disabled { opacity: .5; cursor: default; }" +
      "@media (prefers-reduced-motion: reduce) { .aps-tl *, .aps-tl *::after { transition: none !important; animation: none !important; } }";
    document.head.appendChild(s);
  }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }

  /* cle : adresse de l'imprimante ; prendre : function () -> Promise<Blob ou null>, l'image de la caméra maintenant.
     Renvoie { z: les réglages à afficher, suivre: function ({ etat: 1 impression, 5 pause, autre ; fichier ; couche ou null }) } */
  function creer(cle, prendre) {
    style();
    var c = "aps_tl_" + cle, tl = { id: "", n: 0, etat: 0, couche: null, quand: 0 }, occupe = false, fab = false;
    try { tl = Object.assign(tl, JSON.parse(lire(c, "{}"))); } catch (e) {}
    function noter() { garder(c, JSON.stringify(tl)); }
    var actif = lire(c + "_actif", "1") !== "0", v = Math.max(0, Math.min(2, +lire("aps_tl_vitesse", "1") || 0));

    var z = el("div", "aps-tl"), rec = el("span", "aps-tl-rec"), inter = el("button", "aps-tl-inter");
    z.onclick = function (e) { e.stopPropagation(); };
    inter.type = "button"; inter.setAttribute("role", "switch"); inter.setAttribute("aria-label", T.marche); inter.title = T.marche;
    var reg = el("div", "aps-tl-reg"), rail = el("div", "aps-tl-rail"), plein = el("div", "aps-tl-plein"), bt = el("div", "aps-tl-bouton"), r = el("input");
    r.type = "range"; r.min = 0; r.max = 2; r.step = 1; r.setAttribute("aria-label", T.vitesse); r.title = T.vitesse;
    rail.appendChild(plein); reg.appendChild(rail);
    [0, 1, 2].forEach(function (k) { var p = el("span", "aps-tl-cran"); p.style.left = "calc(9px + (100% - 18px) * " + k / 2 + ")"; reg.appendChild(p); });
    reg.appendChild(bt); reg.appendChild(r);
    var nom = el("span", "aps-tl-nom"), nb = el("span"), dl = el("button", "aps-tl-dl"); dl.type = "button";
    [rec, el("span", "", T.titre), inter, reg, nom, nb, dl].forEach(function (x) { z.appendChild(x); });

    function duree() { return tl.n / PAR_SECONDE[v]; }
    function maj() {
      inter.setAttribute("aria-checked", actif ? "true" : "false");
      rec.className = "aps-tl-rec" + (actif && tl.etat === 1 ? " vif" : "");
      r.value = v; bt.style.left = "calc(9px + (100% - 18px) * " + v / 2 + ")"; plein.style.width = v * 50 + "%";
      nom.textContent = T.noms[v]; r.setAttribute("aria-valuetext", T.noms[v]);
      if (fab) return;
      var s = duree(), txt = s < 10 ? s.toLocaleString(APS_REGION, { maximumFractionDigits: 1 }) : String(Math.round(s));
      dl.textContent = T.telecharger + (tl.n ? " (" + txt + " s)" : "");
      nb.textContent = tl.n ? tl.n + " " + (tl.n > 1 ? T.images : T.images.replace(/s$/, "")) : ""; // à part : on télécharge une vidéo, pas des images
      dl.disabled = !tl.n; dl.title = tl.n ? "" : T.aucune;
    }
    inter.onclick = function (e) { e.stopPropagation(); actif = !actif; garder(c + "_actif", actif ? "1" : "0"); maj(); };
    r.oninput = function () { v = +r.value; garder("aps_tl_vitesse", v); maj(); };

    function capturer() {
      if (occupe) return;
      occupe = true; var job = tl.id;
      Promise.resolve().then(prendre).then(function (blob) {
        if (!blob || job !== tl.id) return;
        var n = tl.n + 1;
        return ajouter(job, n, blob).then(function () { if (job !== tl.id) return; tl.n = n; tl.quand = Date.now(); noter(); maj(); rec.classList.remove("prise"); void rec.offsetWidth; rec.classList.add("prise"); });
      }).catch(function () {}).then(function () { occupe = false; });
    }
    function suivre(d) {
      if (d.etat != null) {
        var avant = tl.etat; tl.etat = +d.etat;
        if (tl.etat === 1 && avant !== 1 && avant !== 5) { // nouvelle impression
          tl.id = cle + "|" + String(d.fichier || "impression") + "@" + Date.now(); tl.n = 0; tl.couche = null; tl.quand = 0; noter(); oublier(cle, tl.id);
        }
        if (avant !== tl.etat) { noter(); maj(); }
      }
      if (tl.etat !== 1 || !actif || !tl.id) return;
      if (d.couche != null) { if (+d.couche !== tl.couche) { tl.couche = +d.couche; noter(); capturer(); } }
      else if (tl.couche == null && d.sansCouche && Date.now() - tl.quand > 15000) capturer();
    }

    /* ---------- fabriquer et enregistrer ---------- */
    async function choisirFichier(nomFichier) { // fenêtre « Enregistrer sous » ; sinon le dossier Téléchargements
      if (!window.showSaveFilePicker) return null;
      try { return await window.showSaveFilePicker({ suggestedName: nomFichier, types: [{ description: "WebM", accept: { "video/webm": [".webm"] } }] }); }
      catch (e) { if (e && e.name === "AbortError") throw e; return null; }
    }
    async function fabriquer(liste, vitesse) {
      var premiere = await createImageBitmap(liste[0].blob), cv = document.createElement("canvas");
      cv.width = premiere.width; cv.height = premiere.height;
      var ctx = cv.getContext("2d"), flux = cv.captureStream(30), morceaux = [];
      var type = MediaRecorder.isTypeSupported("video/webm;codecs=vp9") ? "video/webm;codecs=vp9" : "video/webm";
      var enr = new MediaRecorder(flux, { mimeType: type, videoBitsPerSecond: 8000000 });
      enr.ondataavailable = function (e) { if (e.data && e.data.size) morceaux.push(e.data); };
      var fini = new Promise(function (ok, ko) { enr.onstop = ok; enr.onerror = function () { ko(enr.error); }; });
      ctx.drawImage(premiere, 0, 0); enr.start();
      // la vidéo reste à 30 images par seconde au plus : en « Rapide », une image sur deux
      var saut = PAR_SECONDE[vitesse] > 30 ? 2 : 1, pas = 1000 * saut / PAR_SECONDE[vitesse], debut = performance.now(), k = 0;
      for (var i = 0; i < liste.length; i += saut, k++) {
        var im = null; try { im = await createImageBitmap(liste[i].blob); } catch (e) {}
        var attente = debut + k * pas - performance.now(); if (attente > 0) await new Promise(function (ok) { setTimeout(ok, attente); });
        if (im) { ctx.drawImage(im, 0, 0, cv.width, cv.height); im.close(); }
        dl.textContent = T.fabrique + " " + Math.round(i * 100 / liste.length) + " %";
      }
      await new Promise(function (ok) { setTimeout(ok, 500); }); // la dernière image reste un peu
      enr.stop(); await fini;
      return new Blob(morceaux, { type: "video/webm" });
    }
    dl.onclick = async function (ev) {
      ev.stopPropagation();
      if (!tl.n || fab) return;
      var job = tl.id, vitesse = v, fichier = job.replace(/^[^|]*\|/, "").replace(/@\d+$/, "").split(/[\\/]/).pop().replace(/\.[^.]*$/, "").replace(/[^\w-]+/g, "_");
      var nomFichier = "APslicer_video_acceleree_" + fichier + "_" + ["lente", "normale", "rapide"][vitesse] + ".webm", ou;
      try { ou = await choisirFichier(nomFichier); } catch (e) { return; } // annulé
      fab = true; dl.disabled = true; var rate = false;
      try {
        var liste = await images(job); if (!liste.length) throw 0;
        var video = await fabriquer(liste, vitesse);
        if (ou) { var w = await ou.createWritable(); await w.write(video); await w.close(); }
        else {
          var a = document.createElement("a"); a.href = URL.createObjectURL(video); a.download = nomFichier; document.body.appendChild(a); a.click();
          setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 60000);
        }
      } catch (e) { rate = true; }
      fab = false; maj(); if (rate) { dl.textContent = T.ratee; setTimeout(maj, 5000); }
    };
    maj();
    return { z: z, suivre: suivre };
  }
  window.APSTimelapse = { creer: creer };
})();
