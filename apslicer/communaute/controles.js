// APslicer : contrôles de la communauté, sans réseau ni base (faciles à essayer).

export const plier = (t) => String(t).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
export const mots_de = (t) => plier(t).split(/[^\p{L}\p{N}]+/u).filter(Boolean);

// ---------- recherche ----------
const VIDES = new Set(("le la les un une des de du d l et ou a au aux en pour par sur avec dans mon ma mes the an of and or for with on in my " +
  "reglage reglages setting settings profil profils profile profiles imprimante imprimantes printer printers").split(" "));
export function mots_cherches(q) {
  const tous = mots_de(q).slice(0, 8), utiles = tous.filter((m) => !VIDES.has(m));
  return utiles.length ? utiles : tous;
}
export function trigrammes(m) {
  const t = "  " + m + " ", r = new Set();
  for (let i = 0; i + 3 <= t.length; i++) r.add(t.slice(i, i + 3));
  return [...r];
}
// nombre de fautes entre deux mots (lettre en trop, oubliée, changée ou inversée)
export function fautes(a, b, max = 2) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let avant2 = [], avant = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const ligne = [i];
    for (let j = 1; j <= b.length; j++) {
      const c = a[i - 1] === b[j - 1] ? 0 : 1;
      ligne[j] = Math.min(avant[j] + 1, ligne[j - 1] + 1, avant[j - 1] + c);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) ligne[j] = Math.min(ligne[j], avant2[j - 2] + 1);
    }
    avant2 = avant; avant = ligne;
  }
  return avant[b.length];
}
export const tolerance = (m) => (m.length < 4 || /\d/.test(m) ? 0 : m.length < 6 ? 1 : 2);
// « K1 Max » se trouve aussi en tapant « k1max »
export function colles(nom) {
  const m = mots_de(nom);
  return m.slice(1).map((x, i) => m[i] + x).join(" ");
}

// ---------- messages et textes ----------
const INSULTES = ("connard connasse salope salaud encule enculer pute fdp ntm batard pedophile negre bougnoule youpin tapette tarlouze pd " +
  "fuck fucker motherfucker bitch cunt whore slut faggot nigger nigga").split(" ");
const SEXE = "porn porno pornhub xvideos xnxx onlyfans hentai nsfw".split(" ");
const LIENS_INTERDITS = /(^|\.)(bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|cutt\.ly|grabify\.link|iplogger\.(org|com)|discord\.gift|dlscord\.\w+|steamcommunlty\.\w+)$/i;
const FICHIERS = /\.(exe|msi|scr|bat|cmd|ps1|vbs|jar|apk|dmg|lnk|hta)([?#]|$)/i;
const ARNAQUES = [/free\s*(nitro|robux|bitcoin|btc|crypto)/, /(double|multiplie\w*)\s.{0,20}(argent|bitcoin|crypto|money)/, /(send|envoie\w*|donne\w*|partage\w*)\s.{0,25}(mot de passe|password|code de (secours|verification)|recovery code)/,
  /(carte|code)s?\s(cadeau|pcs|transcash|neosurf)/, /gift\s?cards?\s.{0,15}(code|send)/, /whatsapp\s.{0,20}\+?\d{8,}/];
export const liens_de = (t) => (String(t).match(/\b(?:https?:\/\/|www\.)[^\s<>"']+/gi) || []).map((l) => (/^www/i.test(l) ? "https://" + l : l));
// rend null si tout va bien, sinon le motif : insulte, sexe, lien, arnaque
export function filtrer(texte) {
  const t = plier(texte), lettres = t.replace(/[@4]/g, "a").replace(/[€3]/g, "e").replace(/[1!]/g, "i").replace(/0/g, "o").replace(/[$5]/g, "s");
  const m = new Set([...mots_de(t), ...mots_de(lettres)].flatMap((x) => [x, x.replace(/(.)\1+/g, "$1"), x.replace(/s$/, "")]));
  if (INSULTES.some((x) => m.has(x) || m.has(x.replace(/(.)\1+/g, "$1"))) || /\bfils de put/.test(lettres)) return "insulte";
  if (SEXE.some((x) => m.has(x))) return "sexe";
  for (const l of liens_de(texte)) {
    let u;
    try { u = new URL(l); } catch { return "lien"; }
    if (u.username || u.password || u.hostname.includes("xn--") || /^[\d.]+$/.test(u.hostname) || LIENS_INTERDITS.test(u.hostname) || FICHIERS.test(u.pathname)) return "lien";
  }
  return ARNAQUES.some((r) => r.test(t)) ? "arnaque" : null;
}

// ---------- réglages partagés ----------
const BUSE_MAX = { PLA: 260, PVA: 245, TPU: 270, PETG: 290, PET: 330, ABS: 300, ASA: 300, HIPS: 290, PA: 330, PC: 340, PEEK: 450, PEKK: 450, PEI: 450, PPS: 400, PPSU: 450, PSU: 450 };
const PLATEAU_MAX = { PLA: 80, PVA: 80, TPU: 90, PETG: 110, PEEK: 200, PEKK: 200, PEI: 200, PPS: 200, PPSU: 200, PSU: 200 };
// jamais repris : vie privée, et la liste des imprimantes compatibles (APslicer la refait)
const PRIVE = /^compatible_(printers|prints)$|print_?host|serial_number|password|apikey|api_key|access_code|^post_process$|^inherits_group$|user_id|^printer_agent$/;
// commandes qui réécrivent la mémoire de la machine, ses fichiers ou son logiciel, ou qui lancent un programme
const GCODE_INTERDIT = [/^M(28|29|30|92|206|301|302|304|500|502|851|928|997|999)\b/, /^(SAVE_CONFIG|RUN_SHELL_COMMAND|FIRMWARE_RESTART|RESTART|SET_KINEMATIC_POSITION|SDCARD_RESET_FILE)\b/, /^M(998|16)\b/];
const nombres = (v) => (Array.isArray(v) ? v : String(v).split(/[,;]/)).map((x) => parseFloat(x)).filter(Number.isFinite);

// lots : { imprimante?: {...}, impression?: {...}, filament?: {...} } ; rend { erreur, detail } ou { lots } nettoyés
export function controler_reglages(lots) {
  if (!lots || typeof lots !== "object" || Array.isArray(lots)) return { erreur: "reglages" };
  const noms = Object.keys(lots);
  if (!noms.length || noms.some((n) => !["imprimante", "impression", "filament"].includes(n))) return { erreur: "reglages" };
  const propres = {};
  const type = plier((lots.filament && [].concat(lots.filament.filament_type)[0]) || "").toUpperCase();
  const matiere = Object.keys(BUSE_MAX).sort((a, b) => b.length - a.length).find((m) => type.startsWith(m));
  const max_buse = BUSE_MAX[matiere] || 350, max_plateau = PLATEAU_MAX[matiere] || 130;
  for (const nom of noms) {
    const lot = lots[nom], sortie = {};
    if (!lot || typeof lot !== "object" || Array.isArray(lot)) return { erreur: "reglages" };
    for (const [cle, v] of Object.entries(lot)) {
      if (!/^[A-Za-z0-9_]{1,80}$/.test(cle)) return { erreur: "reglages", detail: cle.slice(0, 80) };
      if (PRIVE.test(cle)) continue;
      const simple = (x) => typeof x === "string" && x.length <= 20000;
      if (!(simple(v) || (Array.isArray(v) && v.length <= 256 && v.every(simple)))) return { erreur: "reglages", detail: cle };
      const n = nombres(v), trop = (max) => n.some((x) => x > max || x < 0);
      if (nom === "filament" && /^nozzle_temperature(_initial_layer)?$/.test(cle) && trop(max_buse)) return { erreur: "trop_chaud", detail: cle };
      if (nom === "filament" && /_plate_temp(_initial_layer)?$/.test(cle) && trop(max_plateau)) return { erreur: "trop_chaud", detail: cle };
      if (nom === "filament" && cle === "chamber_temperature" && trop(max_plateau > 130 ? 200 : 80)) return { erreur: "trop_chaud", detail: cle };
      if (nom === "impression" && /_speed$/.test(cle) && !/%/.test(String(v)) && trop(1500)) return { erreur: "trop_vite", detail: cle };
      if (nom === "impression" && /_acceleration$/.test(cle) && !/%/.test(String(v)) && trop(50000)) return { erreur: "trop_vite", detail: cle };
      if (/gcode/.test(cle))
        for (const ligne of [].concat(v).join("\n").split(/\r?\n|\\n/)) {
          const c = ligne.replace(/;.*/, "").trim().toUpperCase().replace(/^N\d+\s*/, "");
          if (GCODE_INTERDIT.some((r) => r.test(c))) return { erreur: "gcode", detail: c.slice(0, 60) };
          const chaud = c.match(/^M(104|109|140|190)\b.*?\b[SR](\d+(?:\.\d+)?)/);
          if (chaud && Number(chaud[2]) > (chaud[1] < 120 ? 350 : 130)) return { erreur: "trop_chaud", detail: c.slice(0, 60) };
        }
      sortie[cle] = v;
    }
    propres[nom] = sortie;
  }
  return { lots: propres };
}

// ---------- fichiers ----------
export function type_image(o) {
  const t = (i, s) => [...s].every((c, k) => o[i + k] === c.charCodeAt(0));
  if (o[0] === 0xff && o[1] === 0xd8 && o[2] === 0xff) return "image/jpeg";
  if (o[0] === 0x89 && t(1, "PNG")) return "image/png";
  if (t(0, "RIFF") && t(8, "WEBP")) return "image/webp";
  if (t(0, "GIF8")) return "image/gif";
  if (t(4, "ftyp")) return "video/mp4";
  if (o[0] === 0x1a && o[1] === 0x45 && o[2] === 0xdf && o[3] === 0xa3) return "video/webm";
  return null;
}
// fichiers joints aux messages : modèles 3D et textes seulement. Pas de 3MF ni de ZIP : ils peuvent cacher une commande à exécuter.
export function type_piece(o) {
  const t = (s) => [...s].every((c, k) => o[k] === c.charCodeAt(0));
  if (t("ISO-10303-21")) return "model/step";
  if (o.length > 84 && o.length === 84 + 50 * new DataView(o.buffer, o.byteOffset).getUint32(80, true)) return "model/stl";
  if (o.some((c) => c < 9 || (c > 13 && c < 32))) return null;
  return t("solid") ? "model/stl" : /^(#!|\s*<)/.test(String.fromCharCode(...o.slice(0, 20))) ? null : "text/plain";
}
// Code ou configuration d'imprimante : rien qui lance un programme, rien de privé. Rend le motif du refus, ou null.
export function controler_code(t) {
  if (/^\s*\[?\s*gcode_shell_command|RUN_SHELL_COMMAND|\brm\s+-[a-z]*r|\b(curl|wget)\b[^\n]*\|\s*(sudo\s+)?(ba|z)?sh\b|\bsudo\s|base64\s+(-d|--decode)|powershell|os\.system|subprocess\./im.test(t)) return "code_danger";
  if (/^[^#;\n]*\b(pass(word|wd|phrase)?|mot_de_passe|api_?key|token|secret|psk|client_id)\b\s*[:=]\s*["']?[^\s"'{]{4,}/im.test(t)) return "code_prive";
  for (const l of t.split("\n")) { const m = /^\s*(max_temp)\s*[:=]\s*(\d+)/i.exec(l); if (m && Number(m[2]) > 500) return "trop_chaud"; }
  return null;
}
