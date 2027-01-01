/* APslicer, Communauté : photos et vidéos. Tout est refait sur l'ordinateur avant l'envoi : taille réduite, et plus
   aucune information cachée (lieu de la prise de vue, modèle du téléphone). Avant, on y cherche les traces laissées par les IA. */
var APS_MEDIAS = (function () {
  // Ce que les générateurs écrivent dans leurs fichiers. L'absence de trace ne prouve rien : d'où le badge donné par une personne, et « Ça marche chez moi ».
  var TRACES = ["trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia", "Midjourney", "DALL-E", "DALL·E", "gpt-image", "OpenAI", "Made with Google AI", "Google Generative AI", "Stable Diffusion", "ComfyUI", "\"class_type\"", "\"KSampler\"",
    "negative_prompt", "Negative prompt:", "Adobe Firefly", "NovelAI", "invokeai", "sd-metadata", "Leonardo.Ai", "Black Forest Labs", "Runway", "Mistral AI", "Ideogram"];
  async function trace_ia(fichier) {
    var morceaux = fichier.size > 6e6 ? [fichier.slice(0, 4e6), fichier.slice(-2e6)] : [fichier];
    for (var i = 0; i < morceaux.length; i++) {
      var t = new TextDecoder("latin1").decode(await morceaux[i].arrayBuffer());
      for (var j = 0; j < TRACES.length; j++) {
        var large = TRACES[j].split("").join("\u0000");
        if (t.indexOf(TRACES[j]) >= 0 || t.indexOf(large) >= 0) return TRACES[j];
      }
    }
    return null;
  }
  function toile(l, h) { var c = document.createElement("canvas"); c.width = l; c.height = h; return c; }
  function en_fichier(c, type, q) { return new Promise(function (ok) { c.toBlob(ok, type, q); }); }
  // genre : { max: plus grand côté } ou { l, h } : recadré au centre à cette forme ; poids : octets au plus
  async function image(fichier, o) {
    var im;
    try { im = await createImageBitmap(fichier, { imageOrientation: "from-image" }); } catch (e) { throw new Error("image_illisible"); }
    var sx = 0, sy = 0, sl = im.width, sh = im.height, l, h;
    if (o.l) {
      var r = o.l / o.h;
      if (sl / sh > r) { sx = (sl - sh * r) / 2; sl = sh * r; } else { sy = (sh - sl / r) / 2; sh = sl / r; }
      l = Math.min(o.l, Math.round(sl)); h = Math.round(l / r);
    } else { var k = Math.min(1, o.max / Math.max(sl, sh)); l = Math.max(1, Math.round(sl * k)); h = Math.max(1, Math.round(sh * k)); }
    for (var q = 0.86; ; q -= 0.12) {
      var c = toile(l, h), d = c.getContext("2d");
      d.fillStyle = "#fff"; d.fillRect(0, 0, l, h); d.imageSmoothingQuality = "high"; d.drawImage(im, sx, sy, sl, sh, 0, 0, l, h);
      var b = await en_fichier(c, "image/webp", q);
      if (!b || b.type !== "image/webp") b = await en_fichier(c, "image/jpeg", q);
      if (b.size <= o.poids || q < 0.3) return b;
    }
  }
  // empreinte visuelle de 64 points : presque la même si la photo est réduite ou recompressée. Sert à refuser la photo d'un autre.
  async function empreinte(fichier) {
    try {
      var im = await createImageBitmap(fichier), c = toile(72, 64), p = toile(9, 8), d = p.getContext("2d"), r = ""; c.getContext("2d").drawImage(im, 0, 0, 72, 64); d.imageSmoothingQuality = "high"; d.drawImage(c, 0, 0, 9, 8);
      var o = d.getImageData(0, 0, 9, 8).data, g = function (x, y) { var i = (y * 9 + x) * 4; return o[i] * 3 + o[i + 1] * 6 + o[i + 2]; };
      for (var y = 0; y < 8; y++) { var n = 0; for (var x = 0; x < 8; x++) n = n * 2 + (g(x, y) > g(x + 1, y) + 12 ? 1 : 0); r += n.toString(16).padStart(2, "0"); }
      return r;
    } catch (e) { return ""; }
  }
  // 10 secondes au plus, 720 points de haut au plus, sans le son
  function video(fichier, debut, avance) {
    return new Promise(function (ok, rate) {
      var v = document.createElement("video"), url = URL.createObjectURL(fichier), type = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm", "video/mp4"].filter(function (t) { return window.MediaRecorder && MediaRecorder.isTypeSupported(t); })[0];
      function fin(e, r) { clearTimeout(garde); URL.revokeObjectURL(url); v.removeAttribute("src"); e ? rate(new Error(e)) : ok(r); }
      var garde = setTimeout(function () { fin("video_illisible"); }, 60000);
      if (!type) return fin("video_impossible");
      v.muted = true; v.playsInline = true; v.onerror = function () { fin("video_illisible"); };
      v.onloadedmetadata = function () { if (!v.videoWidth) return fin("video_illisible"); v.currentTime = Math.max(0, Math.min(debut || 0, (isFinite(v.duration) ? v.duration : 1e9) - 0.5)); };
      v.onseeked = function () {
        v.onseeked = null;
        var k = Math.min(1, 1280 / Math.max(v.videoWidth, v.videoHeight), 720 / Math.min(v.videoWidth, v.videoHeight)), c = toile(Math.round(v.videoWidth * k / 2) * 2, Math.round(v.videoHeight * k / 2) * 2), d = c.getContext("2d"), parts = [], marche = true;
        var m = new MediaRecorder(c.captureStream(24), { mimeType: type, videoBitsPerSecond: 1500000 }), t0 = v.currentTime;
        m.ondataavailable = function (e) { if (e.data.size) parts.push(e.data); };
        m.onstop = function () { var b = new Blob(parts, { type: type.split(";")[0] }); b.size ? fin(null, b) : fin("video_illisible"); };
        function pas() {
          if (!marche) return;
          d.drawImage(v, 0, 0, c.width, c.height);
          var s = v.currentTime - t0, total = Math.min(10, (isFinite(v.duration) ? v.duration : 1e9) - t0);
          if (avance) avance(Math.min(1, s / total));
          if (v.ended || s >= 10) { marche = false; v.pause(); setTimeout(function () { m.stop(); }, 80); } else setTimeout(pas, 40);
        }
        d.drawImage(v, 0, 0, c.width, c.height); m.start(1000);
        v.play().then(pas, function () { marche = false; fin("video_illisible"); });
      };
      v.src = url;
    });
  }
  function duree(fichier) { return new Promise(function (ok) { var v = document.createElement("video"), u = URL.createObjectURL(fichier); v.onloadedmetadata = function () { URL.revokeObjectURL(u); ok(isFinite(v.duration) ? v.duration : 0); }; v.onerror = function () { URL.revokeObjectURL(u); ok(-1); }; v.src = u; }); }
  return { empreinte: empreinte, trace_ia: trace_ia, image: image, video: video, duree: duree };
})();
