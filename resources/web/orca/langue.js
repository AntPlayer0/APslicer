/* APslicer : langue des pages de l'onglet Appareil. APslicer donne la sienne dans l'adresse (« ?lang=de_DE ») ; sinon, celle du navigateur.
   Les textes sont écrits en français et en anglais dans chaque page ; langues/<langue>.js traduit l'anglais. Un texte absent reste en anglais. */
var APS_LANG = (function () {
  var l = (new URLSearchParams(location.search).get("lang") || navigator.language || "en").replace("-", "_"), c = l.slice(0, 2).toLowerCase();
  var connues = ["ca", "cs", "de", "es", "eu", "hu", "it", "ja", "ko", "lt", "nl", "pl", "ru", "sv", "th", "tr", "uk", "vi"];
  if (c === "zh") return /tw|hk|mo|hant/i.test(l) ? "zh_TW" : "zh_CN";
  if (c === "pt") return "pt_BR";
  return c === "fr" || connues.indexOf(c) >= 0 ? c : "en";
})();
var APS_REGION = APS_LANG === "en" ? "en-US" : APS_LANG.replace("_", "-"); // écriture des nombres
document.documentElement.lang = APS_REGION;
if (APS_LANG !== "en" && APS_LANG !== "fr") document.write('<script src="langues/' + APS_LANG + '.js"><\/script>');
function apsTexte(fr, en) {
  if (APS_LANG === "fr") return fr;
  var d = window.APS_DICO || {};
  return (function traduire(o) {
    if (typeof o === "string") return d[o] || o;
    if (!o || typeof o !== "object") return o;
    var r = Array.isArray(o) ? [] : {};
    Object.keys(o).forEach(function (k) { r[k] = traduire(o[k]); });
    return r;
  })(en);
}
