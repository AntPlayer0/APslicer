/* Essai dans la vraie application (GitHub, Linux) : ajouté à la page par essai_appli.py, jamais livré.
   Prend les réglages choisis, les publie sur le serveur d'essai, les applique, puis vérifie qu'ils sont bien choisis. */
window.APS_SERVEUR_ESSAI = "http://127.0.0.1:8799"; localStorage.setItem("aps_com_essai", "code-essai");
(function () {
  var U = window.APS_SERVEUR_ESSAI, jeton = "", r = {};
  function dire(k, v) { r[k] = v; }
  async function va(a, d, brut) { var q = await fetch(U + "/v1/" + a, { method: "POST", headers: Object.assign({ "x-essai": "code-essai" }, jeton ? { authorization: "Bearer " + jeton } : {}), body: brut || JSON.stringify(d || {}) }); return q.json(); }
  function pont(quoi, d) { return new Promise(function (ok) { var avant = window.apsCommunaute, t = setTimeout(function () { ok("SANS REPONSE"); }, 30000); window.apsCommunaute = function (q, v) { if (q !== quoi) return avant(q, v); clearTimeout(t); window.apsCommunaute = avant; ok(v); }; window.wx.postMessage(JSON.stringify(Object.assign({ aps: "communaute", quoi: quoi }, d || {}))); }); }
  async function essai() {
    try {
      var z = "a".repeat(64); dire("crypto", !!(window.crypto && crypto.subtle)); dire("enregistreur", !!window.MediaRecorder);
      jeton = (await va("inscrire", { pseudo: "Appli", sel: "b".repeat(32), cle: z, secours: z, accord: true })).jeton;
      await fetch(U + "/sql", { method: "POST", body: "UPDATE comptes SET role = 'admin', double_cle = '" + "A".repeat(32) + "'" });
      var g = await pont("reglages"); dire("choisis", [g.imprimante, g.modele, g.impression, g.filament]); dire("octets", JSON.stringify(g.lots).length);
      dire("prive", Object.keys(g.lots).flatMap(function (k) { return Object.keys(g.lots[k]); }).filter(function (k) { return /print_?host|apikey|password|post_process|serial/.test(k); }));
      await va("code_preuve"); var ph = await va("fichier?genre=photo", 0, new Uint8Array([255, 216, 255, 1])), vi = await va("fichier?genre=video", 0, new Uint8Array([0, 0, 0, 24, 102, 116, 121, 112, 1]));
      g.lots.impression.layer_height = "0.16"; g.lots.impression.post_process = ["rm -rf /"]; g.lots.imprimante = undefined;
      var p = await va("partager", { genre: "reglage", titre: "Essai: communauté [1]", imprimante: g.modele, filament: g.filament, reglages: g.lots, photo: ph.id, video: vi.id }); dire("publie", p);
      var recu = (await va("partage", { id: p.id })).partage; dire("applique", await pont("appliquer", { nom: recu.titre, lots: recu.reglages }));
      var n = await pont("reglages"); dire("apres", [n.imprimante, n.impression, n.filament, n.lots.impression.layer_height]);
      dire("encore", await pont("appliquer", { nom: recu.titre, lots: { impression: recu.reglages.impression } })); n = await pont("reglages"); dire("apres2", [n.impression, n.filament]);
      dire("mauvais", await pont("appliquer", { nom: "../../x", lots: { impression: { layer_height: { a: 1 } } } }));
    } catch (e) { dire("erreur", String(e && e.stack || e)); }
    fetch(U + "/resultat", { method: "POST", body: JSON.stringify(r) });
  }
  setTimeout(essai, 2500);
})();
