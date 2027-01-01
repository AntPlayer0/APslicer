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
      var ph = await va("fichier?genre=photo", 0, Uint8Array.from(atob("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAFA3PEY8MlBGQUZaVVBfeMiCeG5uePWvuZHI////////////////////////////////////////////////////2wBDAVVaWnhpeOuCguv/////////////////////////////////////////////////////////////////////////wAARCAAIAAgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwAooorA3P/Z"), function (c) { return c.charCodeAt(0); })), boite = function (n) { return [0, 0, 0, 9].concat(n.split("").map(function (c) { return c.charCodeAt(0); }), [1]); }, vi = await va("fichier?genre=video", 0, new Uint8Array([].concat(boite("ftyp"), boite("moov"), boite("mdat"))));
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
