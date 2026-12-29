/* APslicer : caméras de « Mes imprimantes ».
   - Le sens de l'image (retournée, miroir, tournée) est lu dans l'imprimante : Klipper (Moonraker) et OctoPrint le connaissent déjà.
     Deux boutons permettent de le corriger à la main ; ce choix est gardé sur cet ordinateur, pour chaque imprimante.
   - Les Creality K1 / K2 envoient une vidéo en direct (WebRTC) et non des photos : elle est ouverte ici comme dans creality.html. L'imprimante
     ne sert qu'un appareil à la fois : la vidéo est coupée dès qu'elle n'est plus à l'écran. */
var APSCam = (function () {
  var T = apsTexte({
    tourner: "Tourner l'image", miroir: "Effet miroir", charge: "Connexion \u00e0 la cam\u00e9ra\u2026",
    pas_cam: "Cam\u00e9ra indisponible pour l'instant. L'imprimante n'envoie la vid\u00e9o qu'\u00e0 un seul appareil \u00e0 la fois : fermez la cam\u00e9ra sur votre t\u00e9l\u00e9phone ou dans Creality Print. APslicer r\u00e9essaie tout seul toutes les quelques secondes."
  }, {
    tourner: "Rotate the picture", miroir: "Mirror", charge: "Connecting to the camera\u2026",
    pas_cam: "Camera unavailable for now. The printer sends video to one device at a time: close the camera on your phone or in Creality Print. APslicer retries by itself every few seconds."
  });
  var st = document.createElement("style");
  st.textContent = ".aps-cam-outils { position: absolute; right: 6px; top: 6px; display: flex; gap: 4px; z-index: 2; opacity: .75; }" +
    ".aps-cam-outils:hover, .aps-cam-outils:focus-within { opacity: 1; }" +
    ".aps-cam-outils button { background: rgba(0,0,0,.6); color: #fff; border: 1px solid rgba(255,255,255,.35); border-radius: 6px; min-width: 28px; height: 28px; padding: 0 6px; cursor: pointer; font-size: 15px; line-height: 1; }" +
    ".aps-cam-msg { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; text-align: center; padding: 10px; font-size: 12px; color: #ddd; }";
  document.head.appendChild(st);

  /* ---------- sens de l'image ---------- */
  function cle(i) { return "aps_cam_" + hote(i).split(":")[0]; }
  function main(i) {
    if (!i.camMain) { try { i.camMain = JSON.parse(localStorage.getItem(cle(i))) || {}; } catch (e) { i.camMain = {}; } }
    return i.camMain;
  }
  // Suite de transformations, dans l'ordre CSS : d'abord le choix de la personne, puis le réglage de l'imprimante
  function etapes(i) {
    var m = main(i), a = i.camAuto || {}, l = [];
    if (m.miroir) l.push(["s", -1, 1]);
    if (m.tour) l.push(["r", m.tour]);
    if (a.fh) l.push(["s", -1, 1]);
    if (a.fv) l.push(["s", 1, -1]);
    if (a.tour) l.push(["r", a.tour]);
    return l;
  }
  function quart(i) { return ((main(i).tour || 0) + ((i.camAuto || {}).tour || 0)) % 180 !== 0; }
  function orienter(el, i) {
    var css = etapes(i).map(function (e) { return e[0] === "r" ? "rotate(" + e[1] + "deg)" : "scale(" + e[1] + "," + e[2] + ")"; }).join(" ");
    if (quart(i)) css = "scale(.5625) " + css; // image 16/9 debout dans un cadre 16/9
    if (el.style.transform !== css) el.style.transform = css;
    el.style.objectFit = quart(i) ? "contain" : "";
  }
  // La même chose pour une photo enregistrée (vidéo accélérée)
  function orienterPhoto(blob, i) {
    var l = etapes(i);
    if (!blob || !l.length) return Promise.resolve(blob);
    return createImageBitmap(blob).then(function (im) {
      var c = document.createElement("canvas"), q = quart(i), x = c.getContext("2d");
      c.width = q ? im.height : im.width; c.height = q ? im.width : im.height;
      x.translate(c.width / 2, c.height / 2);
      l.forEach(function (e) { if (e[0] === "r") x.rotate(e[1] * Math.PI / 180); else x.scale(e[1], e[2]); });
      x.drawImage(im, -im.width / 2, -im.height / 2); im.close();
      return new Promise(function (ok) { c.toBlob(function (b) { ok(b || blob); }, "image/jpeg", 0.92); });
    }).catch(function () { return blob; });
  }
  function outils(i, change) {
    var z = document.createElement("div"); z.className = "aps-cam-outils";
    [["\u21bb", T.tourner, function (m) { m.tour = ((m.tour || 0) + 90) % 360; }], ["\u21c6", T.miroir, function (m) { m.miroir = !m.miroir; }]].forEach(function (b) {
      var x = document.createElement("button"); x.type = "button"; x.textContent = b[0]; x.title = b[1]; x.setAttribute("aria-label", b[1]);
      x.onclick = function (ev) {
        ev.stopPropagation(); var m = main(i); b[2](m);
        try { localStorage.setItem(cle(i), JSON.stringify(m)); } catch (e) {}
        change(); x.blur();
      };
      z.appendChild(x);
    });
    return z;
  }

  /* ---------- réglage de la caméra gardé dans l'imprimante ---------- */
  function adresse(i, u) { // adresse donnée par l'imprimante : souvent « /webcam/… » ou « 127.0.0.1 », vue depuis elle-même
    if (!u) return "";
    try {
      var r = new URL(u, i.apercu || i.base);
      if (r.hostname === "127.0.0.1" || r.hostname === "localhost") r.hostname = new URL(i.base).hostname;
      return /^https?:$/.test(r.protocol) ? r.href : "";
    } catch (e) { return ""; }
  }
  function noter(i, a, url) {
    i.camAuto = a;
    url = adresse(i, url);
    if (!url || url === i.apercu) return;
    var t = new Image(); t.onload = function () { i.apercu = url; }; // gardée seulement si elle donne bien une image
    t.src = url + (url.indexOf("?") < 0 ? "?" : "&") + "t=" + Date.now();
  }
  function lire(i) {
    if (!i.api || i.camLue && Date.now() - i.camLue < 60000) return; // relu chaque minute : un changement dans Klipper est suivi
    i.camLue = Date.now();
    if (i.api.t === "moonraker") requete("GET", i.api.b + "/server/webcams/list", null, cleReseau(i)).then(function (r) {
      var d = json(r), l = d && d.result && d.result.webcams;
      if (!Array.isArray(l)) return;
      var w = l.filter(function (x) { return x && x.enabled !== false; })[0];
      if (w) noter(i, { fh: !!w.flip_horizontal, fv: !!w.flip_vertical, tour: +w.rotation || 0 }, w.snapshot_url);
    });
    else if (i.api.t === "octoprint") requete("GET", i.api.b + "/api/settings", null, cleReseau(i)).then(function (r) {
      var d = json(r), w = d && d.webcam;
      if (w) noter(i, { fh: !!w.flipH, fv: !!w.flipV, tour: w.rotate90 ? 270 : 0 }, w.snapshotUrl);
    });
  }

  /* ---------- vidéo en direct des Creality (même échange que creality.html) ---------- */
  var directs = {};
  function fermer(d) { d.numero++; d.ok = false; d.encours = false; if (d.pc) { try { d.pc.close(); } catch (e) {} d.pc = null; } d.video.srcObject = null; }
  function direct(i) {
    var d = directs[i.base];
    if (!d) {
      var q = new URLSearchParams((i.url.split("?")[1] || "").split("#")[0]);
      d = directs[i.base] = { video: document.createElement("video"), msg: document.createElement("div"), ip: hote(i).split(":")[0], locale: q.get("local") || "", numero: 0, ok: false, pc: null, encours: false, quand: 0 };
      d.video.autoplay = true; d.video.muted = true; d.video.playsInline = true;
      d.msg.className = "aps-cam-msg"; d.msg.textContent = T.charge;
    }
    if (!d.pc && !d.encours && Date.now() - d.quand > 6000) ouvrir(d);
    return d;
  }
  function ouvrir(d) {
    if (!window.RTCPeerConnection) { d.quand = Date.now(); d.msg.textContent = T.pas_cam; return; } // certains Linux n'ont pas la vidéo en direct
    var n = ++d.numero, p = new RTCPeerConnection({ iceServers: [] });
    d.encours = true; d.quand = Date.now(); d.pc = p;
    function rate() { if (n !== d.numero) { try { p.close(); } catch (e) {} return; } fermer(d); d.quand = Date.now(); d.msg.textContent = T.pas_cam; montrer(d); }
    p.addTransceiver("video", { direction: "recvonly" });
    p.ontrack = function (e) { d.video.srcObject = e.streams[0] || new MediaStream([e.track]); d.video.play().catch(function () {}); };
    p.createOffer().then(function (o) { return p.setLocalDescription(o); }).then(function () {
      return new Promise(function (ok) {
        if (p.iceGatheringState === "complete") return ok();
        p.onicegatheringstatechange = function () { if (p.iceGatheringState === "complete") ok(); };
        setTimeout(ok, 2000);
      });
    }).then(function () {
      var sdp = p.localDescription.sdp;
      if (d.locale) sdp = sdp.replace(/[0-9a-f-]+\.local/g, d.locale);
      return fetch("http://" + d.ip + ":8000/call/webrtc_local", { method: "POST", headers: { "Content-Type": "plain/text" }, body: btoa(JSON.stringify({ type: "offer", sdp: sdp })) });
    }).then(function (r) { return r.text(); }).then(function (t) {
      if (n !== d.numero) throw 0;
      return p.setRemoteDescription({ type: "answer", sdp: JSON.parse(atob(t.trim())).sdp });
    }).then(function () {
      return new Promise(function (ok, ko) { var t = setTimeout(ko, 10000); d.video.onloadeddata = function () { clearTimeout(t); ok(); }; });
    }).then(function () {
      if (n !== d.numero) throw 0;
      d.ok = true; d.encours = false; montrer(d);
      p.onconnectionstatechange = function () { if (d.pc === p && /failed|disconnected|closed/.test(p.connectionState)) rate(); };
      var avant = -1, veille = setInterval(function () { // image figée : on relance
        if (d.pc !== p) return clearInterval(veille);
        p.getStats().then(function (s) {
          var k = 0; s.forEach(function (x) { if (x.type === "inbound-rtp") k = x.framesDecoded || 0; });
          if (k === avant) { clearInterval(veille); rate(); } avant = k;
        }).catch(function () {});
      }, 8000);
    }).catch(rate);
  }
  function montrer(d) { d.video.style.display = d.ok ? "" : "none"; d.msg.style.display = d.ok || d.photo ? "none" : ""; }
  // Met la vidéo dans un cadre ; photo : ce cadre montre déjà une image fixe (anciens micrologiciels, port 8080)
  function poser(i, cadre, photo) {
    var d = direct(i); d.photo = !!photo;
    if (d.video.parentNode !== cadre) { cadre.appendChild(d.video); cadre.appendChild(d.msg); }
    if (d.ok && d.video.paused) d.video.play().catch(function () {});
    montrer(d); orienter(d.video, i);
    return d;
  }
  function fermerTout() { Object.keys(directs).forEach(function (k) { if (directs[k].pc) fermer(directs[k]); directs[k].quand = 0; }); }
  setInterval(function () {
    Object.keys(directs).forEach(function (k) { var d = directs[k], c = d.video.parentNode; if (d.pc && !(c && c.isConnected && c.offsetParent) && Date.now() - d.quand > 3000) { fermer(d); d.quand = 0; } });
  }, 3000);
  window.addEventListener("beforeunload", fermerTout);

  return { lire: lire, orienter: orienter, orienterPhoto: orienterPhoto, outils: outils, poser: poser, fermerTout: fermerTout };
})();
