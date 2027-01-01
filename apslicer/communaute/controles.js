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
const INSULTES = ("connard connasse salope salaud encule enculer pute fdp ntm batard pedophile negre bougnoule youpin youtre tapette tarlouze tafiole bamboula " +
  "fuck fucker fucking motherfucker bitch cunt whore slut faggot nigger nigga " +
  "hurensohn schlampe schwuchtel kanake fotze neger maricon hijoputa puttana frocio viado caralho kurwa czarnuch orospu ibne kankerhoer flikker " +
  "пидор пидорас хуй хуесос пизда сука ебать жид чурка").split(" ").map(plier);
const SEXE = "porn porno pornhub xvideos xnxx onlyfans hentai nsfw порно".split(" ");
// dans un pseudo, ces suites de lettres suffisent, même collées à autre chose
const DANS_PSEUDO = ("nigger nigga negre bougnoul youpin faggot tapette tarlouz tafiole encule pedophil pedofil hitler siegheil heilh kukluxklan holocaust whitepower swastika " +
  "porn hentai penis vagin couille salope connard connasse batard fuck bitch hurensohn schwuchtel maricon puttana kurwa orospu dildo sodomi blowjob gangbang levrette " +
  "пидор хуй пизд ебать порно").split(" ").map(plier);
const PSEUDO_ENTIER = new Set(("nazi nazis kkk sexe sex sexy bite chatte cul anus queue pute putes putain fdp ntm pd gouine negro neger fag kike slut whore cunt viol violeur rape rapist jihad daesh isis 1488 88hh").split(" "));
const LIENS_INTERDITS = /(^|\.)(bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|v\.gd|cutt\.ly|rb\.gy|ow\.ly|shorturl\.at|rebrand\.ly|buff\.ly|s\.id|t\.ly|tiny\.cc|adf\.ly|linktr\.ee|grabify\.link|iplogger\.(org|com|ru)|2no\.co|yip\.su|discord\.gift|ngrok(-free)?\.(io|app)|trycloudflare\.com|anonfiles\.com)$/i;
const FINS_DOUTEUSES = /\.(zip|mov|tk|ml|ga|cf|gq|click|cam|rest|quest|country|gdn|men|loan|onion)$/i;
const FICHIERS = /\.(exe|msi|msix|scr|com|pif|bat|cmd|ps1|psm1|vbs|vbe|js|jse|wsf|jar|apk|dmg|pkg|lnk|url|hta|reg|iso|img|dll|xll|docm|xlsm)([?#]|$)/i;
// noms souvent imités par les voleurs de comptes
const IMITES = "google github discord paypal printables thingiverse makerworld creality bambulab prusa3d microsoft youtube instagram facebook steamcommunity steampowered cults3d apslicer klipper3d cloudflare twitch tiktok fourthwall".split(" ");
const ARNAQUES = [/free\s*(nitro|robux|bitcoin|btc|crypto)/, /(double|multiplie\w*)\s.{0,20}(argent|bitcoin|crypto|money)/, /(send|envoie\w*|donne\w*|partage\w*)\s.{0,25}(mot de passe|password|code de (secours|verification)|recovery code)/,
  /(carte|code)s?\s(cadeau|pcs|transcash|neosurf)/, /gift\s?cards?\s.{0,15}(code|send)/, /whatsapp\s.{0,20}\+?\d{8,}/];
export const liens_de = (t) => (String(t).match(/\b(?:https?:\/\/|www\.)[^\s<>"']+/gi) || []).map((l) => (/^www/i.test(l) ? "https://" + l : l));
// tous les sites cités, même écrits sans « https:// »
export function sites_de(t) {
  const nus = String(t).match(/(?<![@\w.-])(?:[a-z0-9-]{1,63}\.)+(?:com|net|org|fr|io|gg|link|info|xyz|site|top|online|shop|store|ru|cn|me|co|app|dev|tk|ml|ga|cf|gq|live|club|pro|biz|click|zip|mov|ly|su|cc)(?![\w.-]*@)(?=[\s/:?#),;!"']|\.?\s|\.?$)/gi) || [];
  const r = new Set(nus.map((n) => n.toLowerCase()));
  for (const l of liens_de(t)) try { r.add(new URL(l).hostname.toLowerCase().replace(/\.$/, "")); } catch { /* déjà refusé par filtrer */ }
  return [...r].slice(0, 8);
}
export function site_douteux(h, listes) {
  if (h.includes("xn--") || /^[\d.]+$/.test(h) || h.includes("[") || LIENS_INTERDITS.test(h) || FINS_DOUTEUSES.test(h)) return true;
  if ((listes?.sites || []).some((s) => h === s || h.endsWith("." + s))) return true;
  const m = h.split("."), nom = m.length > 2 && /^(co|com|org|net|gov|ac)$/.test(m[m.length - 2]) ? m[m.length - 3] : m[m.length - 2] || "";
  const vrai = nom.replace(/0/g, "o").replace(/[1|]/g, "l").replace(/rn/g, "m").replace(/vv/g, "w");
  return IMITES.some((i) => (nom !== i && (vrai === i || (i.length > 5 && fautes(nom, i, 1) <= 1))) || (nom !== i && nom.includes(i) && /login|signin|secure|verif|gift|free|nitro|support|account|compte|bonus|wallet/.test(nom)));
}
// lettres d'un autre alphabet qui ressemblent aux nôtres : « рutе » se lit « pute »
const JUMELLES = { "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d", "ո": "n", "α": "a", "ο": "o", "ρ": "p", "ε": "e", "ι": "i", "κ": "k", "ν": "v", "τ": "t", "υ": "u", "ı": "i", "ł": "l", "ø": "o", "ß": "b", "ᴀ": "a", "ʙ": "b", "ᴄ": "c", "ᴅ": "d", "ᴇ": "e", "ꜰ": "f", "ɢ": "g", "ʜ": "h", "ɪ": "i", "ᴊ": "j", "ᴋ": "k", "ʟ": "l", "ᴍ": "m", "ɴ": "n", "ᴏ": "o", "ᴘ": "p", "ʀ": "r", "ꜱ": "s", "ᴛ": "t", "ᴜ": "u", "ᴠ": "v", "ᴡ": "w", "ʏ": "y", "ᴢ": "z" };
export const latiniser = (t) => [...plier(String(t).normalize("NFKD"))].map((c) => JUMELLES[c] || c).join("");
const clair = (t) => t.replace(/[@4]/g, "a").replace(/[€3]/g, "e").replace(/[1!|]/g, "i").replace(/0/g, "o").replace(/[$5]/g, "s").replace(/7/g, "t").replace(/8/g, "b").replace(/9/g, "g");
// rend null si tout va bien, sinon le motif : insulte, sexe, lien, arnaque
export function filtrer(texte, listes) {
  const t = plier(texte), lat = latiniser(texte), lettres = clair(lat);
  const epele = lettres.replace(/(?<![\p{L}\p{N}])(?:[\p{L}][\s._*-]{1,2}){2,}[\p{L}](?![\p{L}\p{N}])/gu, (m) => m.replace(/[\s._*-]/g, "")); // « p u t e », « p.u.t.e »
  const m = new Set([t, lat, lettres, epele].flatMap(mots_de).flatMap((x) => [x, x.replace(/(.)\1+/g, "$1"), x.replace(/s$/, "")]));
  const plus = (listes?.mots || []);
  if ([...INSULTES, ...plus].some((x) => m.has(x) || m.has(x.replace(/(.)\1+/g, "$1"))) || /\bfils de put/.test(lettres)) return "insulte";
  if (SEXE.some((x) => m.has(x))) return "sexe";
  for (const l of liens_de(texte)) {
    let u;
    try { u = new URL(l); } catch { return "lien"; }
    // programme à télécharger, nom et mot de passe cachés dans l'adresse, ou lien qui en cache un autre
    if (u.username || u.password || FICHIERS.test(u.pathname) || /[?&#][^=]*=(https?(:|%3a)|%68ttp|\/\/|%2f%2f)/i.test(u.search + u.hash)) return "lien";
  }
  if (sites_de(texte).some((h) => site_douteux(h, listes))) return "lien";
  return ARNAQUES.some((r) => r.test(t)) ? "arnaque" : null;
}

// ---------- pseudos ----------
// Tout ce qui ressemble au pseudo du fondateur est « déjà pris » : chiffres, autres alphabets, lettre doublée, oubliée, changée ou déplacée, mots ajoutés, écrit comme on l'entend.
const SOSIES = { "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "9": "g", "@": "a", i: "l", "|": "l", "п": "n", "и": "n", "η": "n", "ν": "n", "т": "t", "γ": "y", "υ": "y", "г": "r", "я": "r", "ӏ": "l", "ι": "l", "і": "l", "л": "l", "λ": "l", "č": "c" };
export const squelette = (p) => [...plier(String(p).normalize("NFKD")).replace(/[^\p{L}\p{N}@|]/gu, "")].map((c) => SOSIES[c] || SOSIES[JUMELLES[c]] || JUMELLES[c] || c).join("").replace(/vv/g, "w").replace(/rn/g, "m").replace(/(.)\1+/g, "$1");
const oreille = (p) => clair(latiniser(p)).replace(/[^a-z]/g, "").replace(/(ay|ai|ei|ey)/g, "e").replace(/ill?|y/g, "").replace(/(eur|eure|er|re|a|eu)$/, "r").replace(/^(en|em|am|han|hen)/, "an").replace(/h/g, "").replace(/d/g, "t").replace(/(.)\1+/g, "$1");
const MOI = squelette("antplayer"), MOI_DIT = "antpler", AILLEURS = /антп[лl][еэ][йи]?[еэ]р|αντπλ[εέα][ιϊυ]?[εέ]ρ|アントプレ[イー]?ヤー?|ｱﾝﾄﾌﾟﾚ|[앤안]트플레이어|(蚂蚁|螞蟻|アリ)玩家/iu;
export function imite(p) {
  const nus = [p, p.replace(/\d+$/, ""), p.replace(/^\d+/, ""), [...p].reverse().join("")].map(squelette);
  if (AILLEURS.test(p.normalize("NFKC").replace(/[_.\-\s]/g, "")) || oreille(p).includes(MOI_DIT)) return true;
  return nus.some((s) => {
    if (s.includes(MOI) || s.includes("playerant")) return true;
    for (let n = MOI.length - 1; n <= MOI.length + 1; n++) for (let i = 0; i + n <= s.length; i++) if (fautes(MOI, s.substr(i, n)) <= 1) return true;
    return false;
  });
}
// un seul alphabet par pseudo : mélanger du cyrillique et du latin ne sert qu'à tromper
const ALPHABETS = [/\p{Script=Latin}/u, /\p{Script=Cyrillic}/u, /\p{Script=Greek}/u, /\p{Script=Arabic}/u, /\p{Script=Hebrew}/u, /\p{Script=Thai}/u, /\p{Script=Devanagari}/u, /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/u];
export const melange = (p) => ALPHABETS.filter((r) => r.test(p)).length > 1 || /\p{L}/u.test([...p].filter((c) => !ALPHABETS.some((r) => r.test(c))).join(""));
export function pseudo_mal(p, listes) {
  const nu = latiniser(p).replace(/[^\p{L}\p{N}]/gu, ""), brut = plier(p.normalize("NFKC")).replace(/[^\p{L}\p{N}]/gu, ""), formes = [nu, clair(nu), brut].flatMap((x) => [x, x.replace(/(.)\1+/g, "$1")]), mots = [...mots_de(latiniser(p).replace(/_/g, " ")), nu, nu.replace(/\d+$/, ""), clair(nu)];
  return formes.some((f) => [...DANS_PSEUDO, ...(listes?.pseudos || [])].some((x) => f.includes(x) || f.includes(x.replace(/(.)\1+/g, "$1")))) || mots.some((m) => PSEUDO_ENTIER.has(m)) || !!filtrer(p.replace(/[_.-]/g, " "), listes);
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
// Refait l'image avec seulement ce qui sert à l'afficher : ni lieu de prise de vue, ni texte caché, ni autre fichier collé derrière. Rend null si elle est abîmée ou piégée.
const COTE = 8192; // au-delà, l'image est faite pour remplir la mémoire
export function nettoyer_image(o, mime) {
  const v = new DataView(o.buffer, o.byteOffset, o.length), bouts = [], garder = (a, b) => bouts.push(o.subarray(a, b)), bon = (l, h) => l > 0 && h > 0 && l <= COTE && h <= COTE;
  const coller = () => { const r = new Uint8Array(bouts.reduce((n, b) => n + b.length, 0)); let i = 0; for (const b of bouts) { r.set(b, i); i += b.length; } return r; };
  try {
    if (mime === "image/jpeg") {
      let i = 2, vu = false; garder(0, 2);
      for (;;) {
        if (o[i] !== 0xff) return null;
        while (o[i + 1] === 0xff) i++;
        const m = o[i + 1];
        if (m === 0xd9) { garder(i, i + 2); return vu ? { image: coller() } : null; }
        const n = v.getUint16(i + 2);
        if (n < 2 || i + 2 + n > o.length) return null;
        if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) { if (vu || !bon(v.getUint16(i + 7), v.getUint16(i + 5))) return null; vu = true; }
        if (!((m >= 0xe1 && m <= 0xef && m !== 0xee) || m === 0xfe)) garder(i, i + 2 + n);
        i += 2 + n;
        if (m === 0xda) { // les données de l'image, jusqu'au prochain repère
          const d = i;
          for (;;) { i = o.indexOf(0xff, i); if (i < 0 || i + 1 >= o.length) return null; if (o[i + 1] === 0 || (o[i + 1] >= 0xd0 && o[i + 1] <= 0xd7)) i += 2; else break; }
          garder(d, i);
        }
      }
    }
    if (mime === "image/png") {
      let i = 8; garder(0, 8);
      for (let k = 0; ; k++) {
        const n = v.getUint32(i), nom = String.fromCharCode(...o.subarray(i + 4, i + 8)), fin = i + 12 + n;
        if (fin > o.length || (k === 0) !== (nom === "IHDR")) return null;
        if (!k && !bon(v.getUint32(i + 8), v.getUint32(i + 12))) return null;
        if (["IHDR", "PLTE", "IDAT", "IEND", "tRNS", "gAMA", "sRGB", "cHRM"].includes(nom)) garder(i, fin);
        if (nom === "IEND") return { image: coller() };
        i = fin;
      }
    }
    if (mime === "image/webp") {
      const total = 8 + v.getUint32(4, true); let i = 12, vu = false;
      if (total > o.length) return null;
      garder(0, 12);
      while (i + 8 <= total) {
        const nom = String.fromCharCode(...o.subarray(i, i + 4)), n = v.getUint32(i + 4, true), fin = i + 8 + n + (n & 1);
        if (i + 8 + n > total || nom === "ANIM" || nom === "ANMF") return null;
        if (nom === "VP8X") { const e = o.slice(i, fin); if (!bon(1 + (e[12] | (e[13] << 8) | (e[14] << 16)), 1 + (e[15] | (e[16] << 8) | (e[17] << 16)))) return null; e[8] &= 0x10; bouts.push(e); }
        else if (["VP8 ", "VP8L", "ALPH"].includes(nom)) { if (nom !== "ALPH") vu = true; garder(i, Math.min(fin, o.length)); }
        i = fin;
      }
      if (!vu) return null;
      const r = coller(); new DataView(r.buffer).setUint32(4, r.length - 8, true);
      return { image: r };
    }
    if (mime === "image/gif") {
      if (!bon(v.getUint16(6, true), v.getUint16(8, true))) return null;
      let i = 13 + (o[10] & 0x80 ? 3 << ((o[10] & 7) + 1) : 0), gce = null; const tete = o.subarray(0, i), vues = [];
      garder(0, i);
      const sauter = (k) => { while (o[k]) { k += o[k] + 1; if (k >= o.length) throw 0; } return k + 1; };
      for (;;) {
        const t = o[i];
        if (t === 0x3b) { garder(i, i + 1); break; }
        if (t === 0x21) {
          const fin = sauter(i + 2);
          if (o[i + 1] === 0xf9) gce = [i, fin];
          if (o[i + 1] === 0xf9 || (o[i + 1] === 0xff && String.fromCharCode(...o.subarray(i + 3, i + 11)) === "NETSCAPE")) garder(i, fin);
          i = fin;
        } else if (t === 0x2c) {
          const fin = sauter(i + 11 + (o[i + 9] & 0x80 ? 3 << ((o[i + 9] & 7) + 1) : 0));
          garder(i, fin); vues.push([gce, [i, fin]]); gce = null; i = fin;
          if (vues.length > 400) return null;
        } else return null;
      }
      if (!vues.length) return null;
      // trois moments du GIF, chacun en image seule, pour le robot
      const moments = [...new Set([0, vues.length >> 1, vues.length - 1])].map((k) => { const m = [tete, ...vues[k].filter(Boolean).map(([a, b]) => o.subarray(a, b)), new Uint8Array([0x3b])], r = new Uint8Array(m.reduce((n, b) => n + b.length, 0)); let j = 0; for (const b of m) { r.set(b, j); j += b.length; } return r; });
      return { image: coller(), moments };
    }
  } catch { return null; }
  return null;
}
// vidéo : une suite de boîtes connues, sans rien de collé derrière
export function video_saine(o, mime) {
  if (mime === "video/webm") return true;
  const v = new DataView(o.buffer, o.byteOffset, o.length);
  let i = 0, vu = 0;
  while (i + 8 <= o.length) {
    const n = v.getUint32(i), nom = String.fromCharCode(...o.subarray(i + 4, i + 8));
    if (n < 8 || i + n > o.length || !["ftyp", "moov", "mdat", "free", "skip", "moof", "mfra", "sidx", "styp", "wide", "uuid"].includes(nom)) return false;
    if (nom === "moov" || nom === "mdat") vu++;
    i += n;
  }
  return i === o.length && vu > 1;
}
// fichiers joints : modèles 3D et textes seulement. Pas de 3MF ni de ZIP : ils peuvent cacher une commande à exécuter.
export function type_piece(o) {
  const t = (s) => [...s].every((c, k) => o[k] === c.charCodeAt(0));
  if (o.length > 84 && o.length === 84 + 50 * new DataView(o.buffer, o.byteOffset).getUint32(80, true)) return "model/stl";
  if (o.some((c) => c < 9 || (c > 13 && c < 32))) return null;
  if (t("ISO-10303-21")) return "model/step";
  if (t("solid")) return "model/stl";
  const d = new TextDecoder().decode(o.subarray(0, 4e5));
  if (/^(#!|\s*<)/.test(d)) return null;
  const modele = /^(#|\s|v |vn |vt |o |g |f |mtllib |usemtl |s )/.test(d) && /^v\s+-?[\d.]/m.test(d);
  if (!modele && o.length > 1e6) return null;
  // un OBJ peut désigner un autre fichier : jamais un chemin ni un site
  if (/^\s*(mtllib|map_\w+|call)\s.*([\\/]|:)/im.test(d)) return null;
  return modele || !controler_code(d) ? "text/plain" : null;
}
// Code ou configuration d'imprimante : rien qui lance un programme, rien de privé. Rend le motif du refus, ou null.
export function controler_code(t) {
  if (/^\s*\[?\s*gcode_shell_command|RUN_SHELL_COMMAND|\brm\s+-[a-z]*r|\b(curl|wget)\b[^\n]*\|\s*(sudo\s+)?(ba|z)?sh\b|\bsudo\s|base64\s+(-d|--decode)|powershell|os\.system|subprocess\./im.test(t)) return "code_danger";
  if (/^[^#;\n]*\b(pass(word|wd|phrase)?|mot_de_passe|api_?key|token|secret|psk|client_id)\b\s*[:=]\s*["']?[^\s"'{]{4,}/im.test(t)) return "code_prive";
  for (const l of t.split("\n")) { const m = /^\s*(max_temp)\s*[:=]\s*(\d+)/i.exec(l); if (m && Number(m[2]) > 500) return "trop_chaud"; }
  return null;
}
