/* APslicer : la couleur principale choisie dans les Paramètres, pour les pages de l'onglet Appareil (« ?accent=RRGGBB »).
   --aps : la couleur ; --aps-sur : texte lisible posé dessus ; --aps-clair : la même, éclaircie juste assez pour se voir sur le fond sombre. */
(function () {
  var h = (new URLSearchParams(location.search).get("accent") || "").replace(/^#/, "");
  if (!/^[0-9a-f]{6}$/i.test(h)) h = "E8590C";
  var c = [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); });
  function lum(c) { var l = c.map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2]; }
  function contraste(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function hex(c) { return "#" + c.map(function (v) { return ("0" + Math.round(v).toString(16)).slice(-2); }).join(""); }
  var fond = [42, 42, 42], clair = c;
  for (var t = 0; t < 1 && contraste(clair, fond) < 3.2; t += 0.04) clair = c.map(function (v) { return v + (255 - v) * t; });
  var r = document.documentElement.style;
  r.setProperty("--aps", hex(c)); r.setProperty("--aps-clair", hex(clair));
  r.setProperty("--aps-sur", contraste([255, 255, 255], c) >= 2.4 || contraste([255, 255, 255], c) > contraste([38, 46, 48], c) ? "#ffffff" : "#262e30");
  r.setProperty("--aps-voile", "rgba(" + clair.map(Math.round).join(",") + ",.45)");
})();
