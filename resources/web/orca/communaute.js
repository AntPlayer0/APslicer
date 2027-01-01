/* APslicer, onglet « Communauté ». Trois parties : Découvrir, Messages, Mon profil. Serveur : apslicer/communaute/worker.js.
   Les textes des gens sont toujours posés comme du texte (jamais comme du HTML). */
(function () {
  "use strict";
  var T = apsTexte, PORTE = "https://apslicer-porte.antplayer345.workers.dev/v1/porte", ESSAI = "https://apslicer-communaute.antplayer345.workers.dev", DISCORD = "https://discord.gg/GpDeFfbHCJ";
  var params = new URLSearchParams(location.search), page = document.getElementById("page"), haut = document.getElementById("haut"), cote = document.getElementById("cote");
  var S = { serveur: null, essai: lire("essai"), jeton: lire("jeton"), moi: null, compte: {}, ici: null, avant: [] }, minuteur = 0, tour = 0;

  // ---------- outils ----------
  function lire(k) { try { return localStorage.getItem("aps_com_" + k); } catch (e) { return null; } }
  function garder(k, v) { try { v === null ? localStorage.removeItem("aps_com_" + k) : localStorage.setItem("aps_com_" + k, v); } catch (e) {} }
  function F(t) { var a = arguments; return t.replace(/\{(\d)\}/g, function (m, i) { return a[Number(i) + 1]; }); } // « {0} » dans un texte
  function h(type, o) {
    var e = document.createElement(type), enfants = [].slice.call(arguments, 2);
    Object.keys(o || {}).forEach(function (k) {
      var v = o[k];
      if (v === undefined || v === null || v === false) return;
      if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v);
      else if (k === "style") Object.keys(v).forEach(function (s) { s.slice(0, 2) === "--" ? e.style.setProperty(s, v[s]) : (e.style[s] = v[s]); });
      else if (k === "class") e.className = v;
      else if (k === "value" || k === "checked" || k === "muted") e[k] = v;
      else e.setAttribute(k, v === true ? "" : v);
    });
    (function poser(l) { l.forEach(function (c) { if (Array.isArray(c)) poser(c); else if (c !== null && c !== undefined && c !== false) e.append(c); }); })(enfants);
    return e;
  }
  function remplir(e) { e.replaceChildren(); [].slice.call(arguments, 1).flat(9).forEach(function (c) { if (c || c === 0) e.append(c); }); }
  var DESSINS = { code: "M9 7l-5 5 5 5M15 7l5 5-5 5", outil: "M14.5 6.5a4 4 0 0 1 5 5l-2.5-2.5-2 2 2.5 2.5a4 4 0 0 1-5-5L5 16v3h3z", bas: "M6 9l6 6 6-6", filtre: "M4 6h16M7 12h10M10 18h4", maison: "M4 11l8-7 8 7v9h-5v-6H9v6H4z", cle: "M15 4a5 5 0 1 0-4.6 7L4 17.4V20h3v-2h2v-2h2l2-2.2A5 5 0 0 0 15 4zM16 8v.01", profil: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4 3.6-7 8-7s8 3 8 7", fil: "M4 5h16v6H4zM4 14h16v5H4z", grille: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", piece: "M14 3H6v18h12V7zM14 3v4h4M9 13h6M9 17h6", sourire: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM8.5 14.5a4.5 4.5 0 0 0 7 0M9 9.5v.01M15 9.5v.01", croix: "M6 6l12 12M18 6L6 18",
    cherche: "M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13zM20 20l-4.8-4.8", coeur: "M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z", etoile: "M12 4l2.4 5 5.6.7-4.1 3.8 1.1 5.5-5-2.8-5 2.8 1.1-5.5L4 9.7l5.6-.7z",
    bulle: "M4 5h16v11H10l-4.5 3.5V16H4z", cloche: "M6.5 16V11a5.5 5.5 0 0 1 11 0v5l1.5 2H5zM10 20.5h4", ok: "M5 12.5l4.5 4.5L19 7.5", plus: "M12 5v14M5 12h14", points: "M6 12h.01M12 12h.01M18 12h.01", retour: "M15 5l-7 7 7 7", image: "M4 5h16v14H4zM4 16l5-5 4 4 3-3 4 4M15.5 9h.01",
    video: "M4 6h11v12H4zM15 10.5l5-3v9l-5-3z", envoi: "M4 12l16-7-5 15-3.5-6z", groupe: "M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM3.5 19c0-3 2.5-5 5.5-5s5.5 2 5.5 5M16 6a2.7 2.7 0 0 1 0 5M17 14.2c2.2.5 3.5 2.3 3.5 4.8", bouclier: "M12 4l7 2.5v5c0 4.2-3 7.3-7 8.5-4-1.2-7-4.3-7-8.5v-5z", ranger: "M4 7h6l2 2h8v10H4zM12 11.5v5M9.5 14h5", horloge: "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 8v4.5l3 1.5", reglages: "M5 7h9M18 7h1M5 12h2M11 12h8M5 17h7M16 17h3M16 9V5M9 14v-4M14 19v-4",
  };
  function dessin(n) { var s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = document.createElementNS(s.namespaceURI, "path"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", DESSINS[n]); s.append(p); return s; }
  function bouton(texte, action, classe, icone, o) { return h("button", Object.assign({ type: "button", class: classe || "", onclick: action }, o || {}), icone && dessin(icone), texte); }
  function petit(icone, nom, action, classe) { return bouton(null, action, "nu " + (classe || ""), icone, { "aria-label": nom, title: nom }); }
  function bulle(t) { var b = h("div", { class: "bulle" }, t); document.getElementById("bulles").append(b); setTimeout(function () { b.remove(); }, 4500); }
  function fichier_url(id) { return S.serveur + "/v1/fichier/" + id; }
  function couleur_de(t) { var n = 0; for (var i = 0; i < t.length; i++) n = (n * 31 + t.charCodeAt(i)) % 360; return "hsl(" + n + ",42%,38%)"; }
  function rond(p, taille) {
    var st = { width: taille + "px", height: taille + "px", fontSize: Math.round(taille * 0.42) + "px" }, nom = p.pseudo || p.nom || "?";
    return p.photo ? h("img", { class: "rond", src: fichier_url(p.photo), alt: "", style: st, loading: "lazy" }) : h("span", { class: "rond", "aria-hidden": "true", style: Object.assign(st, { background: couleur_de(nom) }) }, Array.from(nom)[0].toUpperCase());
  }
  function quand(t) {
    var s = (t - Date.now()) / 1000, a = Math.abs(s), f = new Intl.RelativeTimeFormat(APS_REGION, { numeric: "auto" });
    return a < 60 ? T("à l’instant", "just now") : a < 3600 ? f.format(Math.round(s / 60), "minute") : a < 86400 ? f.format(Math.round(s / 3600), "hour") : a < 2592000 ? f.format(Math.round(s / 86400), "day") : new Date(t).toLocaleDateString(APS_REGION, { day: "numeric", month: "short", year: "numeric" });
  }
  function nombre(n) { return new Intl.NumberFormat(APS_REGION, { notation: n > 9999 ? "compact" : "standard" }).format(n); }
  function avec_liens(t) { // un lien ne s'ouvre qu'après avoir montré où il mène
    return t.split(/(\bhttps?:\/\/[^\s<>"']+)/gi).map(function (m, i) { return i % 2 ? h("a", { href: "#", onclick: function (e) { e.preventDefault(); sortir(m); } }, m) : m; });
  }
  function copier(t) { // sans droit spécial : marche aussi dans la page du logiciel
    var z = h("textarea", { value: t, style: { position: "fixed", opacity: 0 } }); (document.querySelector("dialog[open]") || document.body).append(z); z.select();
    var ok = false; try { ok = document.execCommand("copy"); } catch (e) {} z.remove(); return ok;
  }
  // rien ne sort d'APslicer : un lien montre son adresse, et se copie
  function sortir(url) {
    var i = h("input", { value: url, readonly: true, "aria-label": T("Adresse du lien", "Link address") }), d = fenetre(T("Ce lien mène hors d’APslicer", "This link leads outside APslicer"), [i, h("p", { class: "doux petit" }, T("APslicer ne l’ouvre pas. Vous pouvez le copier. Ne donnez jamais votre mot de passe APslicer sur un autre site.", "APslicer does not open it. You can copy it. Never give your APslicer password on another site.")),
      h("div", { class: "rang" }, bouton(T("Copier le lien", "Copy the link"), function () { if (copier(url)) { d.close(); bulle(T("Lien copié.", "Link copied.")); } else i.select(); }, "fort"), bouton(T("Fermer", "Close"), function () { d.close(); }))]);
  }
  function erreur(e) {
    var c = e && e.code || e && e.message, filtres = {
      insulte: T("Ce texte contient une insulte. Changez-le, puis réessayez.", "This text contains an insult. Change it, then try again."), sexe: T("Le contenu sexuel est interdit ici.", "Sexual content is not allowed here."),
      lien: T("Ce lien est refusé : raccourci, programme ou adresse douteuse. Mettez l’adresse complète du site.", "This link is refused: shortened, program or doubtful address. Use the full address of the site."), arnaque: T("Ce texte ressemble à une arnaque connue.", "This text looks like a known scam."),
      robot: T("Le robot a refusé ce texte : il paraît violent ou dangereux. Changez-le, puis réessayez.", "The bot refused this text: it seems violent or dangerous. Change it, then try again."),
    }, l = {
      reseau: T("Pas de connexion à la communauté. Vérifiez Internet, puis réessayez.", "No connection to the community. Check your internet, then try again."), serveur: T("La communauté a un souci. Réessayez dans un instant.", "The community has a problem. Try again in a moment."),
      fermee: T("La communauté n’est pas encore ouverte, ou ce code n’est pas le bon.", "The community is not open yet, or this code is wrong."), identifiants: T("Le pseudo ou le mot de passe n’est pas bon.", "The username or the password is wrong."), code_secours: T("Le pseudo ou le code de secours n’est pas bon.", "The username or the recovery code is wrong."),
      code_double: T("Ce code n’est pas bon, ou il a déjà servi. Attendez le suivant.", "This code is wrong or was already used. Wait for the next one."), pseudo: T("Le pseudo peut contenir des lettres, des chiffres, des points, des tirets et des traits bas.", "The username may contain letters, digits, dots, hyphens and underscores."), pseudo_mal: T("Ce pseudo n’est pas accepté ici. Choisissez-en un autre.", "This username is not accepted here. Choose another one."), pseudo_pris: T("Ce pseudo est déjà pris.", "This username is already taken."),
      trop_de_demandes: T("C’est beaucoup d’un coup. Attendez un peu, puis réessayez.", "That’s a lot at once. Wait a little, then try again."), banni: T("Ce compte est suspendu.", "This account is suspended."), reconnecter: T("Reconnectez-vous pour continuer.", "Log in again to continue."), introuvable: T("Ce contenu n’existe plus, ou il n’est pas visible pour vous.", "This no longer exists, or you can’t see it."),
      image_refusee: T("Cette image est refusée : contenu sexuel, haineux ou violent, ou arnaque.", "This image is refused: sexual, hateful or violent content, or a scam."), image_piegee: T("Cette image est abîmée ou cache autre chose. Essayez-en une autre.", "This image is damaged or hides something else. Try another one."),
      protege: T("Ce compte est bloqué pour le protéger : il envoyait la même chose partout, comme un compte volé. Revenez avec « Mot de passe oublié » et votre code de secours, ou avec Google, GitHub ou Discord.", "This account is locked to protect it: it was sending the same thing everywhere, like a stolen account. Come back with “Forgotten password” and your recovery code, or with Google, GitHub or Discord."),
      recent: T("Par sécurité, déconnectez-vous, reconnectez-vous, puis recommencez dans le quart d’heure.", "For safety, log out, log in again, then retry within 15 minutes."),
      vide: T("Il manque un texte, ou il est trop court.", "A text is missing or too short."), trop_long: T("Le texte est trop long.", "The text is too long."), preuves: F(T("Il manque : {0}", "Missing: {0}"), T("Photo de votre impression", "Photo of your print")), photo_connue: T("Cette photo a déjà été publiée par quelqu’un d’autre. Mettez la vôtre.", "Someone else has already published this photo. Use your own."), part_pleine: T("Vous avez utilisé toute votre place. Supprimez d’anciennes publications.", "You have used all your space. Delete some old posts."), regle_groupe: T("Ce groupe n’accepte pas ce type de message.", "This group does not accept this kind of message."), modifs: T("Écrivez ce qui a été modifié sur l’imprimante.", "Write what was changed on the printer."),
      trop_chaud: T("Une température est trop haute pour être partagée sans risque", "A temperature is too high to be shared safely"), trop_vite: T("Une vitesse ou une accélération est trop haute", "A speed or an acceleration is too high"), gcode: T("Une commande du G-code peut dérégler l’imprimante des autres", "A G-code command could upset other people’s printers"), reglages: T("Ces réglages ne sont pas lisibles", "These settings can’t be read"),
      fichier: T("Le fichier a expiré. Choisissez-le à nouveau.", "The file has expired. Choose it again."), fichier_lourd: T("Le fichier est trop lourd.", "The file is too big."), fichier_type: T("Ce type de fichier n’est pas accepté.", "This type of file is not accepted."), plein: T("La communauté n’a plus de place pour les photos et vidéos. AntPlayer est prévenu.", "The community has no room left for photos and videos. AntPlayer has been told."),
      pas_ami: T("Vous devez être amis pour vous écrire.", "You must be friends to write to each other."), pas_le_droit: T("Vous n’avez pas le droit de faire ça ici.", "You are not allowed to do that here."), trop_tard: T("Quelqu’un a répondu il y a plus d’une minute : ce message ne se modifie plus. Vous pouvez encore le supprimer.", "Someone replied more than a minute ago: this message can’t be edited any more. You can still delete it."),
      invitation_refusee: T("Cette personne n’accepte pas votre invitation.", "This person doesn’t accept your invitation."), double_obligatoire: T("La double vérification est obligatoire pour les modérateurs. Activez-la dans Mon profil.", "Two-step verification is required for moderators. Turn it on in My profile."), double_autre: T("Cette personne doit d’abord activer la double vérification dans son profil.", "This person must first turn on two-step verification in their profile."), pseudo_faux: T("Le pseudo ne correspond pas.", "The username does not match."), choix: T("Ce choix n’est pas possible.", "This choice is not possible."), groupe_plein: T("Ce groupe est plein.", "This group is full."),
      image_illisible: T("Cette image ne s’ouvre pas. Essayez en JPG ou PNG.", "This image can’t be opened. Try JPG or PNG."), video_illisible: T("Cette vidéo ne s’ouvre pas. Essayez en MP4 (H.264).", "This video can’t be opened. Try MP4 (H.264)."), video_impossible: T("Ce système ne sait pas préparer les vidéos.", "This system can’t prepare videos."), code_danger: T("Ce code lance un programme ou une commande système : c’est refusé, pour protéger tout le monde.", "This code runs a program or a system command: it is refused, to protect everyone."), code_prive: T("Ce code contient un mot de passe ou une clé. Retirez-les avant de publier.", "This code contains a password or a key. Remove them before publishing."), porte_refusee: T("La connexion n’a pas abouti. Recommencez.", "The login did not go through. Start again."), porte_panne: T("Ce service ne répond pas. Réessayez dans un instant.", "This service is not answering. Try again in a moment."), ia: T("Ce fichier porte la trace d’un générateur d’images par IA. Il faut une vraie photo ou vidéo de votre impression.", "This file carries the trace of an AI image generator. A real photo or video of your print is required."),
    };
    var t = c === "filtre" ? filtres[e.detail] : l[c] || l.serveur;
    return e && e.detail && c !== "filtre" ? t + " (" + e.detail + ")" : t;
  }

  // ---------- serveur ----------
  async function appel(action, d, brut) {
    var r, j, en = {};
    if (S.essai) en["x-essai"] = S.essai;
    if (S.jeton) en.authorization = "Bearer " + S.jeton;
    try { r = await fetch(S.serveur + "/v1/" + action, { method: "POST", headers: en, body: brut || JSON.stringify(d || {}) }); j = await r.json(); } catch (e) { throw { code: "reseau" }; }
    if (r.ok) return j;
    if (j.erreur === "reconnecter" || (j.erreur === "banni" && S.jeton)) { S.jeton = null; S.moi = null; garder("jeton", null); barre(); }
    throw { code: j.erreur, detail: j.detail };
  }
  async function essayer(f, zone) { // montre l'erreur près du bouton si possible, sinon en bas
    try { if (zone) zone.textContent = ""; return await f(); } catch (e) { var t = erreur(e); if (zone) { zone.textContent = t; zone.scrollIntoView({ block: "nearest" }); } else bulle(t); return null; }
  }
  async function occupe(b, f) { b.disabled = true; try { return await f(); } finally { b.disabled = false; } }
  var hexa = function (o) { return Array.from(new Uint8Array(o), function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); };
  function hasard(n) { return crypto.getRandomValues(new Uint8Array(n)); }
  async function cle_de(mdp, sel) { // le mot de passe reste sur cet ordinateur
    var k = await crypto.subtle.importKey("raw", new TextEncoder().encode(mdp.normalize("NFKC")), "PBKDF2", false, ["deriveBits"]);
    return hexa(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(sel), iterations: 600000 }, k, 256));
  }
  async function cle_secours(c) { return hexa(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("secours|" + c.toUpperCase().replace(/[^A-Z0-9]/g, "")))); }
  function code_secours() { var l = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; return Array.from(hasard(20), function (o, i) { return (i && i % 4 === 0 ? "-" : "") + l[o & 31]; }).join(""); }

  // ---------- fenêtres ----------
  function fenetre(titre, contenu, classe) {
    var d = h("dialog", { class: classe || "", "aria-label": titre }, h("div", { class: "pile" }, titre && h("h2", null, titre), contenu));
    d.addEventListener("close", function () { d.remove(); });
    d.addEventListener("click", function (e) { if (e.target === d && classe) d.close(); });
    document.body.append(d); d.showModal(); return d;
  }
  function demander(titre, contenu, oui, danger) {
    return new Promise(function (ok) {
      var r = false, d = fenetre(titre, [contenu, h("div", { class: "rang" }, bouton(oui, function () { r = true; d.close(); }, danger ? "danger" : "fort"), bouton(T("Annuler", "Cancel"), function () { d.close(); }))]);
      d.addEventListener("close", function () { ok(r); });
    });
  }
  function demander_texte(titre, aide, valeur, oui, long) {
    return new Promise(function (ok) {
      var r = null, i = h(long ? "textarea" : "input", { value: valeur || "", "aria-label": titre, maxlength: long ? 2000 : 300 }), d;
      var f = h("form", { class: "pile", onsubmit: function (e) { e.preventDefault(); if (!i.value.trim()) return; r = i.value; d.close(); } }, aide && h("p", { class: "doux" }, aide), i, h("div", { class: "rang" }, h("button", { class: "fort" }, oui), bouton(T("Annuler", "Cancel"), function () { d.close(); })));
      d = fenetre(titre, f); i.focus(); d.addEventListener("close", function () { ok(r); });
    });
  }
  async function machines() { // { miennes, autres }, gardé pendant la visite
    if (!S.machines) { var r = await Promise.all([pont("reglages"), appel("imprimantes").catch(function () { return { imprimantes: [] }; })]), m = r[0] || {}, u = {}, mi = [m.modele].concat(m.modeles || []).filter(function (x) { return x && !u[x.toLowerCase()] && (u[x.toLowerCase()] = 1); }); S.machines = { miennes: mi, autres: r[1].imprimantes.filter(function (x) { return !u[x.nom.toLowerCase()]; }), actuelle: m.modele || "" }; setTimeout(function () { S.machines = null; }, 300000); }
    return S.machines;
  }
  function champ_machine() { var id = "m" + Math.random().toString(36).slice(2), i = h("input", { maxlength: 120, list: id }), l = h("datalist", { id: id }); machines().then(function (m) { if (!i.value) { i.value = m.actuelle; i.dispatchEvent(new Event("input", { bubbles: true })); } remplir(l, m.miennes.concat(m.autres.map(function (x) { return x.nom; })).map(function (n) { return h("option", { value: n }); })); document.body.append(l); }); return i; }
  async function choisir_machine(b, actuelle, action) {
    var m = await machines(), liste = h("div", { class: "defilant" }), q = h("input", { type: "search", placeholder: T("Chercher une imprimante", "Search a printer"), "aria-label": T("Chercher une imprimante", "Search a printer"), oninput: voir_ });
    function ligne(nom, valeur, n) { return h("button", { type: "button", class: "salon", "aria-current": valeur === (actuelle || "") ? "page" : null, onclick: function () { fermer(); action(valeur); } }, h("span", null, nom), n ? h("small", { class: "doux pousse" }, n) : null); }
    function voir_() {
      var k = q.value.toLowerCase().split(/\s+/).filter(Boolean), bon = function (n) { n = n.toLowerCase().replace(/\s+/g, ""); return k.every(function (x) { return n.indexOf(x) >= 0; }); }, a = m.miennes.filter(bon), z = m.autres.filter(function (x) { return bon(x.nom); });
      remplir(liste, !k.length && ligne(T("Toutes les imprimantes", "All printers"), ""), a.length > 0 && [h("h3", null, T("Mes imprimantes", "My printers")), a.map(function (n) { return ligne(n, n); })], z.length > 0 && [h("h3", null, T("Dans la communauté", "In the community")), z.slice(0, 80).map(function (x) { return ligne(x.nom, x.nom, x.n); })], !a.length && !z.length && h("p", { class: "doux" }, T("Aucun résultat trouvé", "No results found")));
    }
    voir_(); var fermer = panneau(b, h("div", { class: "pile choix-machine" }, q, liste)); q.focus();
  }
  function panneau(b, contenu) { // sous un bouton ; un clic ailleurs le ferme
    var z = b.getBoundingClientRect(), m = h("div", { class: "menu panneau" }, contenu);
    function fermer() { m.remove(); document.removeEventListener("pointerdown", dehors, true); document.removeEventListener("keydown", touche, true); }
    function dehors(e) { if (!m.contains(e.target)) fermer(); } function touche(e) { if (e.key === "Escape") { fermer(); b.focus(); } }
    document.body.append(m); m.style.left = Math.max(8, Math.min(z.left, innerWidth - m.offsetWidth - 8)) + "px"; m.style.top = z.bottom + 4 + "px"; m.style.maxHeight = innerHeight - z.bottom - 16 + "px";
    document.addEventListener("pointerdown", dehors, true); document.addEventListener("keydown", touche, true); return fermer;
  }
  async function trouver(titre, aide, nom, action) { // quelqu'un, par son pseudo
    var n = await demander_texte(titre, aide, "", T("Chercher", "Search")); if (!n) return;
    var r = await essayer(function () { return appel("chercher", { quoi: "profil", q: n }); }); if (!r) return;
    var l = r.resultats.filter(function (p) { return p.id !== S.moi.id; }), d = fenetre(T("Personnes trouvées", "People found"), [l.length ? h("div", null, l.slice(0, 8).map(function (p) { return h("div", { class: "ligne" }, rond(p, 36), h("b", null, p.pseudo), h("div", { class: "pousse" }, bouton(nom, function (e) { action(p, e.currentTarget, d); }))); })) : h("p", null, T("Aucun résultat trouvé", "No results found")), h("div", null, bouton(T("Fermer", "Close"), function () { d.close(); }))]);
  }
  function menu(b, choix) {
    var z = b.getBoundingClientRect(), m = h("div", { class: "menu", role: "menu" }, choix.filter(Boolean).map(function (c) { return h("button", { type: "button", role: "menuitem", class: c[2] || "", onclick: function () { fermer(); c[1](); } }, c[0]); }));
    function fermer() { m.remove(); document.removeEventListener("pointerdown", dehors, true); document.removeEventListener("keydown", touche, true); }
    function dehors(e) { if (!m.contains(e.target)) fermer(); } function touche(e) { if (e.key === "Escape") { fermer(); b.focus(); } }
    document.body.append(m); m.style.left = Math.max(8, Math.min(z.left, innerWidth - m.offsetWidth - 8)) + "px"; m.style.top = (z.bottom + m.offsetHeight + 8 > innerHeight ? Math.max(8, z.top - m.offsetHeight - 4) : z.bottom + 4) + "px";
    document.addEventListener("pointerdown", dehors, true); document.addEventListener("keydown", touche, true); m.firstChild.focus();
  }
  var EMOJIS = "😀 😂 😅 😊 😍 😎 🤔 😮 😢 😡 🥳 😴 👍 👎 👏 🙏 💪 👋 ✌️ 🤝 ❤️ 🔥 ⭐ ✨ 🎉 💯 ✅ ❌ ⚠️ ❓ 💡 🔧 🔩 ⚙️ 🖨️ 🧵 📐 📏 🌡️ 💨 💧 ⏱️ 📷 🎥 📦 🚀 🐛 ☕".split(" ");
  function emojis(b, te) {
    menu(b, EMOJIS.map(function (x) { return [x, function () { var i = te.selectionStart; te.setRangeText(x, i, te.selectionEnd, "end"); te.focus(); }]; }));
    document.querySelector("body > .menu").classList.add("emojis"); var m = document.querySelector("body > .menu"), z = b.getBoundingClientRect(); m.style.top = Math.max(8, z.top - m.offsetHeight - 6) + "px"; m.style.left = Math.max(8, Math.min(z.left, innerWidth - m.offsetWidth - 8)) + "px";
  }
  var vivant = Date.now(); ["pointermove", "pointerdown", "keydown", "wheel"].forEach(function (n) { addEventListener(n, function () { vivant = Date.now(); }, { passive: true }); });
  setInterval(function () { if (S.jeton && S.serveur && !document.hidden && !parti()) rafraichir(); }, 90000); // pastilles des messages et des groupes
  function parti() { return Date.now() - vivant > 300000; } // cinq minutes sans bouger
  function choisir_fichier(accepte) { return new Promise(function (ok) { var i = h("input", { type: "file", accept: accepte }); i.onchange = function () { ok(i.files[0] || null); }; i.oncancel = function () { ok(null); }; i.click(); }); }
  async function signaler(genre, id) {
    if (!compte_requis()) return;
    var r = await demander_texte(T("Signaler", "Report"), genre === "message" ? T("Un modérateur verra ce message et les quatre d’avant, rien d’autre.", "A moderator will see this message and the four before it, nothing else.") : T("Dites en une phrase ce qui ne va pas. La personne ne saura pas que c’est vous.", "Say in one sentence what is wrong. The person won’t know it was you."), "", T("Envoyer le signalement", "Send the report"), true);
    if (r && await essayer(function () { return appel("signaler", { genre: genre, id: id, raison: r }); })) bulle(T("Merci. Un modérateur va regarder.", "Thank you. A moderator will look at it."));
  }

  // ---------- déplacements ----------
  function peut(d) { var c = S.compte.chef; return !!c && (c.patron || c.droits.indexOf(d) >= 0); }
  function compte_requis() { if (S.moi) return true; aller("entrer", { puis: S.ici }); return false; }
  function aller(vue, o, sans_memoire) {
    if (S.ici && !sans_memoire && S.ici.vue !== "entrer") S.avant.push(S.ici);
    if (S.avant.length > 30) S.avant.shift();
    S.ici = { vue: vue, o: o || {} }; clearTimeout(minuteur); tour++;
    page.replaceChildren(); page.scrollTop = 0; barre();
    return VUES[vue](S.ici.o, tour);
  }
  function retour() { var p = S.avant.pop() || { vue: "decouvrir", o: {} }; aller(p.vue, p.o, true); }
  function encore(t) { return t === tour; } // la page a-t-elle changé pendant l'attente ?
  function lien_retour() { return h("div", null, bouton(T("Retour", "Back"), retour, "nu", "retour")); }
  // à gauche, des icônes : l'accueil, les messages, mes groupes. À côté, les salons ou les conversations.
  function publier_quoi(e) {
    if (!compte_requis()) return;
    menu(e.currentTarget, [[T("Mes réglages", "My settings"), function () { aller("partager"); }], [T("Un code ou une config", "A code or a config"), function () { aller("config"); }], [T("Une modification de mon imprimante", "A change to my printer"), function () { aller("modif"); }], [T("Une question", "A question"), function () { aller("question"); }], [T("Une astuce", "A tip"), function () { aller("question", { astuce: true }); }]]);
  }
  function rail(nom, contenu, ici, action, n) { return h("button", { type: "button", class: "rail", title: nom, "aria-label": nom, "aria-current": ici ? "page" : null, onclick: action }, contenu, n ? h("span", { class: "pastille" }, n === true ? "" : n) : null); }
  function salon(icone, nom, ici, action, n) { return h("button", { type: "button", class: "salon", "aria-current": ici ? "page" : null, onclick: action }, dessin(icone), h("span", null, nom), n ? h("span", { class: "pastille" }, n) : null); }
  function saut(vue, o) { return function () { S.avant = []; aller(vue, o, true); }; }
  function barre() {
    var c = S.compte, chef = c.chef, v = S.ici ? S.ici.vue : "", o = S.ici ? S.ici.o : {}, connu = !!S.serveur, messages = v === "messages", moi_ici = v === "reglages" || (v === "profil" && (!o.id || (S.moi && o.id === S.moi.id)));
    document.body.classList.toggle("nue", !connu); document.body.classList.toggle("vue-messages", messages);
    if (!connu) { haut.replaceChildren(); cote.replaceChildren(); return; }
    remplir(haut, rail(T("Découvrir", "Discover"), dessin("maison"), !messages && !moi_ici && v !== "moderation" && v !== "notifs", saut("decouvrir", {})),
      S.moi && [rail(T("Messages", "Messages"), dessin("bulle"), messages && (o.fil || "")[0] !== "g", saut("messages", {}), (c.non_lus || 0) + (c.demandes || 0) + (c.invitations || 0)), h("i", { class: "trait" }),
        h("div", { class: "mes-groupes" }, (c.groupes || []).map(function (g) { var la = messages && o.fil === "g:" + g.id, b = rail(g.nom, rond(g, 44), la, saut("messages", { fil: "g:" + g.id }), !!g.nouveau && !la); b.oncontextmenu = function (e) { e.preventDefault(); menu_groupe(b, g); }; return b; }), rail(T("Nouveau groupe", "New group"), dessin("plus"), false, function () { fiche_groupe(null, async function (id) { await rafraichir(); aller("messages", { fil: "g:" + id }, true); }); }))],
      h("div", { class: "pied" }, chef && h("span", { class: "etroit-seul" }, rail(T("Modération", "Moderation"), dessin("bouclier"), v === "moderation", saut("moderation", {}), chef.attente + chef.signalements)), S.moi && rail(T("Notifications", "Notifications"), dessin("cloche"), v === "notifs", saut("notifs", {}), c.notifs), S.moi && h("span", { class: "etroit-seul" }, rail(T("Mon profil", "My profile"), rond(S.moi, 40), moi_ici, saut("profil", {}))), !S.moi && h("span", { class: "etroit-seul" }, rail(T("Se connecter", "Log in"), dessin("profil"), v === "entrer", compte_requis))));
    if (!cote.firstChild) cote.append(h("h2", null), h("div", { class: "corps-cote" }), h("div", { class: "qui-suis-je" }), poignee_cote());
    var q = v === "decouvrir" ? o.quoi || "reglage" : "", corps = cote.children[1]; cote.firstChild.textContent = messages ? T("Messages", "Messages") : T("Communauté", "Community");
    function canal(k, icone, nom) { return salon(icone, nom, q === k, saut("decouvrir", { quoi: k })); }
    if (messages && S.liste) { if (corps.firstChild !== S.liste) corps.replaceChildren(S.liste); }
    else remplir(corps, h("div", { class: "rang publie" }, bouton(T("Publier", "Publish"), publier_quoi, "fort", "plus")),
      canal("reglage", "reglages", T("Réglages", "Settings")), canal("config", "code", T("Codes et configs", "Codes and configs")), canal("modif", "outil", T("Modifications", "Modifications")), h("h3", null, T("Entraide", "Help each other")), canal("question", "bulle", T("Questions", "Questions")), canal("astuce", "etoile", T("Astuces", "Tips")), h("h3", null, T("Trouver", "Find")), canal("profil", "profil", T("Personnes", "People")), canal("groupe", "groupe", T("Groupes", "Groups")),
      S.moi && [h("h3", null, T("À moi", "Mine")), salon("fil", T("Mes publications", "My posts"), moi_ici && v === "profil" && (o.quoi || "partages") === "partages", saut("profil", {})), salon("etoile", T("Favoris", "Favourites"), moi_ici && o.quoi === "favoris", saut("profil", { quoi: "favoris" })), salon("ranger", T("Collections", "Collections"), moi_ici && o.quoi === "collections", saut("profil", { quoi: "collections" }))],
      chef && [h("h3", null, T("Équipe", "Team")), salon("bouclier", T("Modération", "Moderation"), v === "moderation", saut("moderation", {}), chef.attente + chef.signalements)],
      S.moi && S.moi.role !== "membre" && !S.moi.double && h("div", { class: "boite demande" }, h("p", { class: "petit" }, T("Pour utiliser vos droits, activez la double vérification : un code sur votre téléphone.", "To use your rights, turn on two-step verification: a code on your phone.")), bouton(T("Activer", "Turn on"), activer_double, "fort", "bouclier")));
    remplir(cote.children[2], S.moi ? [h("button", { type: "button", class: "qui", onclick: saut("profil", {}) }, rond(S.moi, 34), h("span", null, h("b", null, S.moi.pseudo), h("small", { class: "doux" }, S.moi.role === "admin" ? T("Fondateur", "Founder") : S.moi.role === "modo" ? T("Administrateur", "Administrator") : T("Connecté", "Logged in")))), petit("reglages", T("Paramètres de mon profil", "My profile settings"), saut("reglages", {}), "pousse")] : bouton(T("Se connecter", "Log in"), compte_requis, "fort"));
  }
  function menu_groupe(b, g) { // clic droit, ou les trois points
    var chef = g.role === "fondateur" || g.role === "admin";
    menu(b, [[T("Ouvrir", "Open"), saut("messages", { fil: "g:" + g.id })], [T("Membres", "Members"), function () { membres(g.id); }], [T("Inviter des amis", "Invite friends"), function () { inviter(g.id); }], chef && [T("Paramètres du groupe", "Group settings"), async function () { var r = await essayer(function () { return appel("groupe", { id: g.id }); }); if (r) fiche_groupe(r.groupe, function () { rafraichir(); aller("messages", { fil: "g:" + g.id }, true); }); }], [T("Quitter le groupe", "Leave the group"), function () { quitter(g.id); }, "danger"]]);
  }
  async function quitter(id) { if (await demander(T("Quitter ce groupe ?", "Leave this group?"), T("Vous ne verrez plus ses messages.", "You will no longer see its messages."), T("Quitter", "Leave"), true) && await essayer(function () { return appel("groupe_entrer", { id: id, oui: false }); })) { await rafraichir(); aller("messages", {}, true); } }
  function cocher_amis(l) { // la liste de mes amis, à cocher, avec recherche dès qu'elle est longue
    var k = l.map(function (p) { return h("input", { type: "checkbox", value: p.id }); }), lignes = l.map(function (p, i) { return h("label", { class: "case ami" }, k[i], rond(p, 28), h("b", null, p.pseudo)); }), q = h("input", { type: "search", placeholder: T("Chercher un ami", "Search a friend"), "aria-label": T("Chercher un ami", "Search a friend"), oninput: function () { lignes.forEach(function (e, i) { e.hidden = l[i].pseudo.toLowerCase().indexOf(q.value.trim().toLowerCase()) < 0; }); } });
    return { zone: h("div", { class: "amis-a-cocher" }, l.length > 6 && q, l.length ? h("div", { class: "defilant" }, lignes) : h("p", { class: "doux" }, T("Vous n’avez pas encore d’amis à inviter.", "You don’t have friends to invite yet."))), choisis: function () { return k.filter(function (c) { return c.checked; }).map(function (c) { return c.value; }); } };
  }
  async function envoyer_invitations(id, l) { var n = 0; for (var i = 0; i < l.length; i++) if (await essayer(function () { return appel("groupe_inviter", { groupe: id, id: l[i] }); })) n++; if (n) bulle(F(T("Invitations envoyées : {0}", "Invitations sent: {0}"), n)); }
  async function inviter(id) {
    var r = await essayer(async function () { return Promise.all([appel("groupe", { id: id }), appel("amis")]); }); if (!r) return;
    var dedans = r[0].membres.map(function (p) { return p.id; }), c = cocher_amis(r[1].amis.filter(function (p) { return dedans.indexOf(p.id) < 0; })), d = fenetre(T("Inviter des amis", "Invite friends"), [c.zone, h("div", { class: "rang" }, bouton(T("Inviter", "Invite"), async function (e) { await occupe(e.currentTarget, async function () { await envoyer_invitations(id, c.choisis()); }); d.close(); }, "fort"), bouton(T("Chercher un pseudo", "Search a username"), function () { d.close(); trouver(T("Inviter avec un pseudo", "Invite by username"), T("Écrivez son pseudo. La personne devra accepter.", "Type their username. They will have to accept."), T("Inviter", "Invite"), async function (p, b) { if (await essayer(function () { return appel("groupe_inviter", { groupe: id, id: p.id }); })) { b.textContent = T("Demande envoyée", "Request sent"); b.disabled = true; } }); }, "", "cherche"), bouton(T("Annuler", "Cancel"), function () { d.close(); }))]);
  }
  function poignee_cote() {
    var b = h("div", { class: "poignee", role: "separator", tabindex: 0, "aria-label": T("Largeur de la liste", "Width of the list") });
    function large(n) { n = Math.max(200, Math.min(460, n)); document.documentElement.style.setProperty("--large", n + "px"); garder("large", n); }
    b.onpointerdown = function (e) { b.setPointerCapture(e.pointerId); b.onpointermove = function (v) { large(v.clientX - haut.offsetWidth); }; }; b.onpointerup = function () { b.onpointermove = null; }; b.onkeydown = function (e) { var d = { ArrowLeft: -20, ArrowRight: 20 }[e.key]; if (d) large(cote.offsetWidth + d); };
    large(Number(lire("large")) || 248); return b;
  }
  async function rafraichir() { if (!S.jeton) return; try { var r = await appel("moi"); S.moi = r.moi; S.compte = r; barre(); } catch (e) {} }

  // ---------- morceaux ----------
  var BADGES = { nouveau: [T("Nouveau", "New"), "horloge"], verifie: [T("Preuve vérifiée", "Proof checked"), "ok"], confirme: [T("Confirmé par d’autres", "Confirmed by others"), "groupe"], attente: [T("En vérification", "Being checked"), "horloge"], refuse: [T("Refusé", "Refused"), "bouclier"] };
  function badge(p) { var b = p.etat === "attente" || p.etat === "refuse" ? p.etat : p.badge; return b ? h("span", { class: "badge b-" + b }, dessin(BADGES[b][1]), BADGES[b][0]) : null; }
  function qui(p, taille) { return h("button", { class: "qui", type: "button", onclick: function (e) { e.stopPropagation(); aller("profil", { id: p.id }); } }, rond(p, taille || 26), h("b", null, p.pseudo), p.role === "admin" || p.role === "modo" ? h("span", { class: "petit doux" }, p.role === "admin" ? T("Fondateur", "Founder") : T("Administrateur", "Administrator")) : null); }
  function carte(p) {
    function ouvre() { aller("partage", { id: p.id }); }
    return h("article", { class: "carte ouvre", onclick: ouvre }, p.photo && h("img", { class: "vue", src: fichier_url(p.photo), alt: "", loading: "lazy" }),
      h("div", { class: "corps" }, badge(p), h("h3", null, h("button", { type: "button", onclick: function (e) { e.stopPropagation(); ouvre(); } }, p.titre)), p.imprimante && h("p", { class: "petit" }, p.imprimante), p.filament && h("p", { class: "petit doux" }, p.filament), valeurs(p), p.genre === "question" && p.texte && h("p", { class: "petit doux" }, p.texte.slice(0, 140) + (p.texte.length > 140 ? "…" : "")),
        h("div", { class: "bas" }, qui(p.auteur, 22), h("span", { class: "pousse", title: T("J’aime", "Likes") }, dessin("coeur"), nombre(p.aimes)), h("span", { title: T("Réponses", "Replies") }, dessin("bulle"), nombre(p.reponses)))));
  }
  // un réglage se lit d'un coup d'œil : ses valeurs d'abord, la photo en petit, comme preuve
  var VALEURS = [["couche", T("Couche", "Layer"), " mm"], ["vitesse", T("Vitesse", "Speed"), " mm/s"], ["parois", T("Parois", "Walls"), ""], ["remplissage", T("Remplissage", "Infill"), ""], ["buse", T("Buse", "Nozzle"), " °C"], ["lit", T("Plateau", "Bed"), " °C"]];
  function valeurs(p) { var l = VALEURS.filter(function (v) { return p.resume && p.resume[v[0]]; }); return l.length > 0 && h("div", { class: "valeurs" }, l.map(function (v) { var x = p.resume[v[0]]; return h("div", null, h("small", null, v[1]), h("b", null, x.replace("%", " %").replace(".", (1.5).toLocaleString(APS_REGION)[1]) + v[2])); })); }
  var LOGICIELS = [["klipper", "Klipper"], ["marlin", "Marlin"], ["reprapfirmware", "RepRapFirmware"], ["octoprint", "OctoPrint"], ["mainsail", "Mainsail"], ["fluidd", "Fluidd"], ["klipperscreen", "KlipperScreen"], ["autre", T("Autre", "Other")]];
  function genre_de(p) { var l = LOGICIELS.filter(function (x) { return x[0] === p.logiciel && x[0] !== "autre"; })[0], r = p.resume || {}, t = [l && l[1], r.lignes && F(T("Lignes : {0}", "Lines: {0}"), r.lignes), r.photos && F(T("Photos : {0}", "Photos: {0}"), r.photos), r.fichiers > 0 && F(T("Plans : {0}", "Plans: {0}"), r.fichiers)].filter(Boolean); return t.length > 0 && h("div", { class: "rang serre" }, t.map(function (x) { return h("span", { class: "puce" }, x); })); }
  function bouton_essai(p) { return bouton(T("Essayer ce réglage", "Try these settings"), async function (e) { var b = e.currentTarget, r = p.reglages ? { partage: p } : await essayer(function () { return appel("partage", { id: p.id }); }); if (r) appliquer(r.partage, b); }, "fort", "reglages"); }
  function poste(p) {
    function ouvre() { aller("partage", { id: p.id }); }
    var mien = S.moi && S.moi.id === p.auteur.id, regl = p.genre === "reglage";
    return h("article", { class: "poste" }, h("div", { class: "rang" }, qui(p.auteur, 30), h("span", { class: "doux petit" }, quand(p.cree)), h("span", { class: "pousse" }, badge(p))),
      h("div", { class: "contenu" }, h("div", null, h("h3", null, h("button", { type: "button", onclick: ouvre }, p.titre)), (p.imprimante || p.filament) && h("p", { class: "machine" }, [p.imprimante, p.filament].filter(Boolean).join(" · ")), valeurs(p), genre_de(p), p.resume && p.resume.debut && h("pre", { class: "code-brut apercu", onclick: ouvre }, p.resume.debut), p.texte && h("p", { class: "texte doux" }, p.texte.slice(0, 220) + (p.texte.length > 220 ? "…" : ""))), p.photo && h("img", { src: fichier_url(p.photo), alt: T("Photo de l’impression", "Photo of the print"), loading: "lazy", onclick: function () { voir(p.photo); } })),
      h("div", { class: "rang actions" }, regl && bouton_essai(p), p.genre === "config" && bouton(T("Voir le code", "View the code"), ouvre, "fort", "code"), p.genre === "modif" && bouton(T("Voir la modification", "View the modification"), ouvre, "fort", "outil"), (regl || p.genre === "config") && !mien && marque(p, "confirme", T("Ça marche chez moi", "Works for me"), "ok", p.confirmes), marque(p, "aime", T("J’aime", "Like"), "coeur", p.aimes), bouton(T("Répondre", "Reply") + (p.reponses ? " " + nombre(p.reponses) : ""), ouvre, "", "bulle"), petit("ranger", T("Ranger", "Save"), function () { ranger(p.id); })));
  }
  function grille(l) { return h("div", { class: "grille" }, l.map(carte)); }
  function vide(icone, titre, texte, action) { return h("div", { class: "vide" }, dessin(icone), h("h2", null, titre), texte && h("p", null, texte), action); }
  function personne(p, droite) { return h("div", { class: "ligne" }, qui(p, 38), p.bio && h("span", { class: "doux petit" }, p.bio.slice(0, 80)), h("div", { class: "pousse rang" }, droite)); }
  function champ(nom, e, o) { o = o || {}; return h("label", { class: "champ" }, h("span", { class: o.oblige ? "oblige" : "" }, nom), e, o.aide && h("small", { class: "doux" }, o.aide)); }
  function choix(liste, actif, change, nom) { return h("div", { class: "choix", role: "group", "aria-label": nom }, liste.map(function (c) { return h("button", { type: "button", "aria-pressed": String(c[0] === actif), onclick: function () { change(c[0]); } }, c[1]); })); }
  function marque(p, genre, nom, icone, n) { // J'aime, favori, « ça marche chez moi »
    var oui = (p.moi || []).indexOf(genre) >= 0, b = bouton(null, async function () {
      if (!compte_requis()) return;
      await occupe(b, async function () { if (await essayer(function () { return appel("marquer", { genre: genre, id: p.id, oui: !oui }); })) { oui = !oui; if (n !== undefined) n += oui ? 1 : -1; p.moi = (p.moi || []).filter(function (g) { return g !== genre; }).concat(oui ? [genre] : []); dire(); } });
    });
    function dire() { b.className = oui ? "actif plein" : ""; b.setAttribute("aria-pressed", oui); b.replaceChildren(dessin(icone), nom + (n ? " " + nombre(n) : "")); }
    dire(); return b;
  }
  async function ranger(id) {
    if (!compte_requis()) return;
    var r = await essayer(function () { return appel("collections", { partage: id }); }); if (!r) return;
    var zone = h("div", { class: "pile" }), d;
    function ligne(c) { var k = h("input", { type: "checkbox", checked: !!c.dedans, onchange: async function () { if (!await essayer(function () { return appel("collection_modifier", { id: c.id, partage: id, oui: k.checked }); })) k.checked = !k.checked; } }); return h("label", { class: "case" }, k, c.nom); }
    r.collections.forEach(function (c) { zone.append(ligne(c)); });
    var i = h("input", { placeholder: T("Par exemple : Mes réglages PETG", "For example: My PETG settings"), "aria-label": T("Nouvelle collection", "New collection"), maxlength: 60 });
    d = fenetre(T("Ranger dans une collection", "Save to a collection"), [zone, h("form", { class: "rang", onsubmit: async function (e) { e.preventDefault(); var n = i.value.trim(); if (!n) return; var c = await essayer(function () { return appel("collection_creer", { nom: n }); }); if (c && await essayer(function () { return appel("collection_modifier", { id: c.id, partage: id }); })) { zone.append(ligne({ id: c.id, nom: n, dedans: 1 })); i.value = ""; } } }, h("div", { style: { flex: 1 } }, i), h("button", null, T("Créer", "Create"))), h("div", null, bouton(T("Terminé", "Done"), function () { d.close(); }, "fort"))]);
  }

  // ---------- pont avec APslicer ----------
  var attente_pont = {};
  window.apsCommunaute = function (quoi, r) { if (attente_pont[quoi]) { attente_pont[quoi](r); delete attente_pont[quoi]; } };
  function pont(quoi, d) {
    return new Promise(function (ok) {
      if (!window.wx || !window.wx.postMessage) return ok(window.APS_PONT_ESSAI ? window.APS_PONT_ESSAI(quoi, d) : null);
      attente_pont[quoi] = ok; window.wx.postMessage(JSON.stringify(Object.assign({ aps: "communaute", quoi: quoi }, d)));
    });
  }

  // ---------- pages ----------
  var NOMS = { imprimante: T("Imprimante", "Printer"), impression: T("Impression", "Print settings"), filament: T("Filament", "Filament") };
  var VUES = {
    fermee: function () {
      page.append(h("div", { class: "cadre etroit" }, vide("groupe", T("La communauté arrive bientôt", "The community is coming soon"), T("Vous pourrez y partager vos réglages avec des preuves, poser vos questions et vous entraider. Uniquement autour d’APslicer et de l’impression 3D.", "You will be able to share your settings with proof, ask questions and help each other. Only about APslicer and 3D printing."),
        [bouton(T("En attendant, rejoignez le Discord", "Meanwhile, join us on Discord"), function () { sortir(DISCORD); }, "fort"), bouton(T("J’ai un code de testeur", "I have a tester code"), async function () {
          var c = await demander_texte(T("Code de testeur", "Tester code"), "", "", T("Entrer", "Enter")); if (!c) return;
          S.essai = c.trim(); S.serveur = S.serveur_essai; if (await essayer(function () { return appel("chercher", {}); })) { garder("essai", S.essai); pont("etat", { ouverte: true }); S.avant = []; aller("decouvrir", {}, true); } else { S.essai = null; S.serveur = null; }
        }, "nu")])));
    },
    panne: function () { page.append(h("div", { class: "cadre" }, vide("horloge", T("La communauté ne répond pas", "The community is not answering"), T("Vérifiez votre connexion Internet. Tout le reste d’APslicer marche sans elle.", "Check your internet connection. The rest of APslicer works without it."), bouton(T("Réessayer", "Try again"), demarrer, "fort")))); },

    decouvrir: async function (o, t) {
      o.quoi = o.quoi || "reglage"; o.tri = o.tri || "recent"; var guet = null; o.f = o.f || {}; if (o.imprimante === undefined) o.imprimante = lire("machine") || "";
      var i = h("input", { type: "search", value: o.q || "", maxlength: 100, placeholder: T("Cherchez une imprimante, un filament, une question…", "Search a printer, a filament, a question…"), "aria-label": T("Rechercher", "Search") }), zone = h("div", { class: "pile", "aria-live": "polite" }), options = h("div", { class: "rang" }), attente, demande = 0;
      function utiles() { return { suivis: !!S.moi, logiciel: o.quoi === "reglage" || o.quoi === "config", surs: o.quoi === "reglage" || o.quoi === "config", matiere: o.quoi === "reglage", contient: o.quoi === "reglage", etat_machine: o.quoi === "reglage" }; }
      function nb_filtres() { var u = utiles(); return Object.keys(u).filter(function (k) { return u[k] && o.f[k]; }).length; }
      function filtres(b) {
        var u = utiles(), change = function (k) { return function (e) { o.f[k] = e.target.type === "checkbox" ? e.target.checked : e.target.value; chercher(); nom(); }; };
        function nom() { b.lastChild.textContent = T("Filtres", "Filters") + (nb_filtres() ? " · " + nb_filtres() : ""); b.classList.toggle("actif", nb_filtres() > 0); }
        function liste(k, titre, l) { return u[k] && champ(titre, h("select", { onchange: change(k) }, [["", T("Tout", "All")]].concat(l).map(function (c) { return h("option", { value: c[0], selected: (o.f[k] || "") === c[0] }, c[1]); }))); }
        var p = panneau(b, h("div", { class: "pile filtres" }, u.suivis && h("label", { class: "case" }, h("input", { type: "checkbox", checked: !!o.f.suivis, onchange: change("suivis") }), T("Seulement ceux que je suis", "Only people I follow")), u.surs && h("label", { class: "case" }, h("input", { type: "checkbox", checked: !!o.f.surs, onchange: change("surs") }), T("Seulement ce qui est vérifié ou confirmé", "Only checked or confirmed")),
          liste("logiciel", T("Logiciel de l’imprimante", "Printer software"), LOGICIELS), liste("matiere", T("Filament", "Filament"), ["PLA", "PETG", "ABS", "ASA", "TPU", "PA", "PC", "PVA"].map(function (x) { return [x, x]; })), liste("contient", T("Contient", "Contains"), [["impression", NOMS.impression], ["filament", NOMS.filament], ["imprimante", NOMS.imprimante]]), liste("etat_machine", T("Imprimante", "Printer"), [["origine", T("D’origine", "Original")], ["modifiee", T("Modifiée", "Modified")]]),
          h("div", { class: "rang" }, bouton(T("Tout effacer", "Clear all"), function () { o.f = {}; p(); dessiner_options(); chercher(); }), bouton(T("Terminé", "Done"), function () { p(); }, "fort"))));
      }
      function publications() { return o.quoi !== "profil" && o.quoi !== "groupe"; }
      function en_grille() { return lire("grille") === "1"; }
      function dessiner_options() {
        var liste_ = [["reglage", T("Réglages", "Settings")], ["config", T("Codes et configs", "Codes and configs")], ["modif", T("Modifications", "Modifications")], ["question", T("Questions", "Questions")], ["astuce", T("Astuces", "Tips")], ["profil", T("Personnes", "People")], ["groupe", T("Groupes", "Groups")]];
        remplir(options, h("span", { class: "etroit-seul" }, choix(liste_, o.quoi, function (v) { o.quoi = v; barre(); dessiner_options(); chercher(); }, T("Chercher dans", "Search in"))), h("h1", null, liste_.filter(function (l) { return l[0] === o.quoi; })[0][1]),
          publications() && [o.quoi !== "astuce" && bouton(h("span", { class: "coupe" }, o.imprimante || T("Toutes les imprimantes", "All printers")), function (e) { choisir_machine(e.currentTarget, o.imprimante, function (m) { o.imprimante = m; garder("machine", m || null); dessiner_options(); chercher(); }); }, o.imprimante ? "actif" : "", "bas"),
          bouton(T("Filtres", "Filters") + (nb_filtres() ? " · " + nb_filtres() : ""), function (e) { filtres(e.currentTarget); }, nb_filtres() ? "actif" : "", "filtre"),
            h("select", { class: "court" + "", "aria-label": T("Trier", "Sort"), onchange: function (e) { o.tri = e.target.value; chercher(); } }, [["recent", T("Plus récents", "Most recent")], ["aimes", T("Plus aimés", "Most liked")]].concat(o.quoi === "reglage" ? [["verifie", T("Mieux prouvés", "Best proven")]] : []).map(function (c) { return h("option", { value: c[0], selected: c[0] === o.tri }, c[1]); })), petit(en_grille() ? "fil" : "grille", en_grille() ? T("Afficher en fil", "Show as a feed") : T("Afficher en grille", "Show as a grid"), function () { garder("grille", en_grille() ? null : "1"); dessiner_options(); chercher(); })]);
      }
      async function chercher(suite) {
        var n = ++demande; o.q = i.value.trim(); if (!suite) o.page = 0;
        var r = await essayer(function () { return appel("chercher", { q: o.q, quoi: o.quoi, tri: o.tri, page: o.page, suivis: !!o.f.suivis, imprimante: o.quoi !== "astuce" ? o.imprimante || undefined : undefined, logiciel: o.f.logiciel, matiere: o.quoi === "reglage" ? o.f.matiere : undefined, contient: o.quoi === "reglage" ? o.f.contient : undefined, etat_machine: o.quoi === "reglage" ? o.f.etat_machine : undefined, surs: (o.quoi === "reglage" || o.quoi === "config") && !!o.f.surs }); });
        if (!encore(t) || n !== demande) return;
        if (!suite) { zone.replaceChildren(); zone.classList.toggle("defile", publications() && !en_grille()); }
        if (!r) { if (!suite) zone.append(h("div", null, bouton(T("Réessayer", "Try again"), function () { chercher(); }))); return; }
        if (r.compris && !suite) zone.append(h("p", { class: "doux" }, F(T("Résultats pour « {0} »", "Results for “{0}”"), r.compris)));
        var l = r.resultats;
        if (!l.length && !suite) zone.append(o.q ? vide("cherche", T("Aucun résultat trouvé", "No results found"), T("Personne n’en a encore parlé. Lancez le sujet !", "Nobody has talked about it yet. Start the topic!"), bouton(T("Poser la question", "Ask the question"), function () { if (compte_requis()) aller("question", { titre: o.q }); }, "fort"))
          : o.quoi === "groupe" ? vide("groupe", T("Aucun groupe public", "No public group"), T("Créez le premier depuis Messages.", "Create the first one from Messages.")) : vide(o.quoi === "question" ? "bulle" : o.quoi === "astuce" ? "etoile" : "reglages", o.f.suivis ? T("Rien de nouveau ici", "Nothing new here") : o.quoi === "astuce" ? T("Rien pour l’instant", "Nothing yet") : o.quoi === "question" ? T("Aucune question pour l’instant", "No questions yet") : T("Aucun réglage partagé pour l’instant", "No shared settings yet"), o.f.suivis ? T("Les personnes que vous suivez n’ont encore rien publié.", "The people you follow haven’t published anything yet.") : T("Soyez la première personne à en publier.", "Be the first to publish one."),
            bouton(o.quoi === "question" ? T("Poser une question", "Ask a question") : o.quoi === "astuce" ? T("Partager une astuce", "Share a tip") : T("Partager mes réglages", "Share my settings"), function () { if (compte_requis()) aller(o.quoi === "reglage" ? "partager" : "question", { astuce: o.quoi === "astuce" }); }, "fort")));
        var ancien = zone.querySelector(".encore"); if (ancien) ancien.remove();
        if (l.length) zone.append(o.quoi === "profil" ? h("div", { class: "boite" }, l.map(function (p) { return personne(p, h("span", { class: "doux petit" }, F(T("Abonnés : {0}", "Followers: {0}"), nombre(p.abonnes)))); })) : o.quoi === "groupe" ? h("div", { class: "boite" }, l.map(ligne_groupe)) : en_grille() ? grille(l) : h("div", { class: "file" }, l.map(poste)));
        if (guet) guet.disconnect();
        if (r.suite) { // la suite arrive en défilant ; le bouton reste pour le clavier
          var encore_ = h("div", { class: "encore" }, bouton(T("Voir la suite", "Show more"), function () { if (guet) guet.disconnect(); o.page++; chercher(true); })); zone.append(encore_);
          guet = new IntersectionObserver(function (v) { if (v[0].isIntersecting && encore(t)) encore_.firstChild.click(); }, { root: page, rootMargin: "500px" }); guet.observe(encore_);
        }
      }
      i.oninput = function () { clearTimeout(attente); attente = setTimeout(chercher, 450); };
      dessiner_options();
      page.append(h("div", { class: "entete-salon" }, h("form", { class: "cherche", role: "search", onsubmit: function (e) { e.preventDefault(); clearTimeout(attente); chercher(); } }, dessin("cherche"), i), options), h("div", { class: "cadre" }, zone));
      chercher();
    },

    partage: async function (o, t) {
      var cadre = h("div", { class: "cadre pile" }, lien_retour()); page.append(cadre);
      var r = await essayer(function () { return appel("partage", { id: o.id }); }); if (!encore(t)) return; if (!r) return retour();
      var p = r.partage, mien = S.moi && S.moi.id === p.auteur.id, chef = peut("signalements");
      var liste = h("div"), te = h("textarea", { placeholder: p.genre === "question" ? T("Votre réponse", "Your answer") : T("Une question ou un conseil sur ce réglage", "A question or a tip about these settings"), "aria-label": T("Répondre", "Reply"), maxlength: 2000 }), er = h("p", { class: "erreur", role: "alert" });
      function reponse(a) { return h("div", { class: "ligne", style: { alignItems: "flex-start" } }, h("div", { style: { flex: 1, minWidth: 0 } }, h("div", { class: "rang" }, qui(a.auteur, 26), h("span", { class: "doux petit" }, quand(a.cree))), h("p", { class: "texte", style: { margin: "6px 0" } }, avec_liens(a.texte)), marque(a, "aime_reponse", T("Utile", "Helpful"), "coeur", a.aimes)),
        petit("points", T("Plus d’options", "More options"), function (e) { var moi = S.moi && S.moi.id === a.auteur.id; menu(e.currentTarget, [!moi && [T("Signaler", "Report"), function () { signaler("reponse", a.id); }], (moi || chef) && [T("Supprimer", "Delete"), async function () { if (await essayer(function () { return appel("supprimer_reponse", { id: a.id }); })) aller("partage", o, true); }, "danger"]]); })); }
      r.reponses.forEach(function (a) { liste.append(reponse(a)); });
      var infos = h("dl");
      [[T("Imprimante", "Printer"), p.imprimante], [T("État", "Condition"), p.genre === "reglage" && (p.modifiee ? F(T("Modifiée : {0}", "Modified: {0}"), p.modifs) : T("D’origine", "Original"))], [T("Filament", "Filament"), p.filament], [T("Contient", "Contains"), p.quoi && p.quoi.split(",").map(function (q) { return NOMS[q]; }).join(", ")]].forEach(function (l) { if (l[1]) infos.append(h("dt", null, l[0]), h("dd", null, l[1])); });
      var cote = h("aside", { class: "colle pile" }, h("div", { class: "boite pile" }, badge(p), h("h1", null, p.titre), h("div", { class: "rang" }, qui(p.auteur, 30), h("span", { class: "doux petit" }, quand(p.cree))), p.etat === "attente" && h("p", null, T("Une personne regarde vos preuves. Ensuite, tout le monde verra ce réglage.", "A person is checking your proof. Then everyone will see these settings.")), p.motif && h("p", { class: "erreur" }, p.motif), valeurs(p), infos.children.length > 0 && infos,
        p.genre === "reglage" && bouton_essai(p), genre_de(p),
        h("div", { class: "rang" }, marque(p, "aime", T("J’aime", "Like"), "coeur", p.aimes), (p.genre === "reglage" || p.genre === "config") && !mien && marque(p, "confirme", T("Ça marche chez moi", "Works for me"), "ok", p.confirmes), marque(p, "favori", T("Favori", "Favourite"), "etoile"), bouton(T("Ranger", "Save"), function () { ranger(p.id); }, "", "ranger"),
          petit("points", T("Plus d’options", "More options"), function (e) { menu(e.currentTarget, [!mien && [T("Signaler", "Report"), function () { signaler("partage", p.id); }], (mien || chef) && [T("Supprimer", "Delete"), async function () { if (await demander(F(T("Supprimer « {0} » ?", "Delete “{0}”?"), p.titre), T("Les réponses partent aussi. C’est définitif.", "The replies go too. This can’t be undone."), T("Supprimer", "Delete"), true) && await essayer(function () { return appel("supprimer_partage", { id: p.id }); })) { bulle(T("C’est supprimé.", "Deleted.")); retour(); } }, "danger"]]); }))),
        peut("preuves") && (p.genre === "reglage" || p.genre === "config") && (p.etat !== "visible" || !p.revu) && (!mien || S.compte.chef.patron) && juge(p));
      var medias = (p.photo || p.video) && h("div", { class: "medias" + (p.genre === "reglage" ? " preuve" : "") }, p.photo && h("img", { class: "grand", src: fichier_url(p.photo), alt: T("Photo de l’impression", "Photo of the print"), onclick: function () { voir(p.photo); } }), p.video && h("video", { src: fichier_url(p.video), controls: true, loop: true, muted: true, playsinline: true, preload: "metadata" }));
      cadre.append(h("div", { class: "fiche" }, h("div", { class: "pile" }, p.genre !== "reglage" && medias, p.texte && h("p", { class: "texte" }, avec_liens(p.texte)), p.reglages && tableau(p.reglages), p.extra && p.extra.code && bloc_code(p), p.extra && p.extra.photos && p.extra.photos.length > 0 && h("div", { class: "galerie" }, p.extra.photos.map(function (i) { return h("img", { src: fichier_url(i), alt: T("Photo", "Photo"), loading: "lazy", onclick: function () { voir(i); } }); })), p.extra && p.extra.fichiers && p.extra.fichiers.length > 0 && h("div", { class: "rang" }, p.extra.fichiers.map(function (f) { return bouton(f.nom, function (e) { recuperer(f.id, f.nom, e.currentTarget); }, "piece", "piece"); })), p.genre === "reglage" && medias,
        h("h2", null, p.genre === "question" ? T("Réponses", "Answers") : T("Discussion", "Discussion")), r.reponses.length ? liste : h("p", { class: "doux" }, T("Personne n’a encore répondu.", "Nobody has replied yet.")),
        p.etat === "visible" && (S.moi ? h("form", { class: "pile", onsubmit: async function (e) { e.preventDefault(); var b = e.submitter; await occupe(b, async function () { if (await essayer(function () { return appel("repondre", { id: p.id, texte: te.value }); }, er) && encore(t)) aller("partage", o, true); }); } }, te, er, h("div", null, h("button", { class: "fort" }, T("Répondre", "Reply")))) : h("div", null, bouton(T("Se connecter pour répondre", "Log in to reply"), compte_requis)))), cote));
    },

    question: async function (o, t) {
      if (!compte_requis()) return;
      var ti = h("input", { value: o.titre || "", maxlength: 120, placeholder: o.astuce ? "" : T("Par exemple : ma première couche se décolle", "For example: my first layer comes off") }), im = h("input", { maxlength: 120 }), te = h("textarea", { maxlength: 4000 }), ph = zone_photo("photo", { max: 1600, poids: 500000 }, false);
      pont("reglages").then(function (r) { if (r && !im.value) im.value = r.imprimante || ""; });
      page.append(h("div", { class: "cadre etroit pile" }, lien_retour(), h("h1", null, o.astuce ? T("Partager une astuce", "Share a tip") : T("Poser une question", "Ask a question")), formulaire([champ(o.astuce ? T("Titre", "Title") : T("Votre question", "Your question"), ti, { oblige: true }), champ(T("Votre imprimante", "Your printer"), im), champ(T("Explique un peu plus", "Explain a little more"), te), o.astuce ? champ(T("Photo", "Photo"), ph.zone) : champ(T("Une photo du problème", "A photo of the problem"), ph.zone, { aide: T("Ça aide beaucoup à vous répondre.", "It really helps people answer you.") })],
        function () { return [ti.value.trim().length < 4 && (o.astuce ? T("Titre", "Title") : T("Votre question", "Your question"))]; }, async function () { return appel("partager", { genre: o.astuce ? "astuce" : "question", titre: ti.value, imprimante: im.value, texte: te.value, photo: await ph.envoyer() }); }))); ti.focus();
    },

    partager: async function (o, t) { // une seule page ; APslicer remplit ce qu'il sait, il reste surtout la photo
      if (!compte_requis()) return;
      var r = await pont("reglages"); if (!encore(t)) return;
      var cadre = h("div", { class: "cadre etroit pile" }, lien_retour()); page.append(cadre);
      if (!r || !r.lots) return cadre.append(vide("reglages", T("Ouvrez cette page dans APslicer", "Open this page in APslicer"), T("Il y prend l’imprimante, le filament et les réglages choisis.", "It takes the printer, filament and settings you chose.")));
      var modele = r.modele || r.imprimante, memoire = {}; try { memoire = JSON.parse(lire("machines") || "{}"); } catch (e) {}
      var garde = { impression: true, filament: true, imprimante: false }, modif = memoire[modele] === undefined ? null : memoire[modele] !== "", form;
      if (o.quoi) Object.keys(garde).forEach(function (k) { garde[k] = o.quoi === "tout" || o.quoi === k; });
      var ti = h("input", { maxlength: 120, value: [r.filament, modele].filter(Boolean).join(" · ").slice(0, 120) }), mo = h("input", { maxlength: 300, value: memoire[modele] || "", placeholder: T("Par exemple : direct drive, Klipper", "For example: direct drive, Klipper") }), te = h("textarea", { maxlength: 4000, placeholder: T("Pièce imprimée, temps, conseils…", "Printed part, time, tips…") });
      var ph = zone_photo("photo", { max: 1600, poids: 500000 }, true), vi = zone_video(), zm = h("div", { hidden: !modif }, champ(T("Ce qui a changé", "What was changed"), mo, { oblige: true }));
      form = formulaire([champ(T("Photo de votre impression", "Photo of your print"), ph.zone, { oblige: true }), champ(T("Titre", "Title"), ti, { oblige: true }),
        h("fieldset", { class: "boite pile" }, h("legend", { class: "oblige" }, h("b", null, T("Votre imprimante est…", "Your printer is…"))), h("div", { class: "rang" }, [[false, T("D’origine", "Original")], [true, T("Modifiée", "Modified")]].map(function (c) { return h("label", { class: "case" }, h("input", { type: "radio", name: "modif", checked: modif === c[0], onchange: function () { modif = c[0]; zm.hidden = !modif; } }), c[1]); })), zm),
        champ(T("Description (conseillée)", "Description (recommended)"), te), champ(T("Vidéo (conseillée)", "Video (recommended)"), vi.zone, { aide: T("10 secondes gardées, sans le son.", "10 seconds kept, without sound.") }),
        h("details", null, h("summary", null, T("Ce que vous partagez", "What you share")), h("div", { class: "pile" }, [["impression", r.impression], ["filament", r.filament], ["imprimante", r.imprimante]].map(function (l) { return h("label", { class: "case" }, h("input", { type: "checkbox", checked: garde[l[0]], onchange: function (e) { garde[l[0]] = e.target.checked; } }), h("span", null, h("b", null, NOMS[l[0]]), h("br"), h("span", { class: "doux" }, l[1]))); }))),
        h("p", { class: "doux petit" }, T("Votre adresse d’imprimante, vos clés et vos mots de passe ne sont jamais envoyés.", "Your printer’s address, your keys and your passwords are never sent.") + " " + T("Les images faites par une IA sont refusées.", "AI-made images are refused."))],
      function () { return [!ph.pret() && T("Photo", "Photo"), ti.value.trim().length < 4 && T("Titre", "Title"), (modif === null || (modif && !mo.value.trim())) && T("Votre imprimante est…", "Your printer is…"), !garde.impression && !garde.filament && !garde.imprimante && T("Ce que vous partagez", "What you share")]; },
      async function () {
        var lots = {}; Object.keys(garde).forEach(function (k) { if (garde[k] && r.lots[k]) lots[k] = r.lots[k]; });
        var a = await ph.envoyer(), b = await vi.envoyer(), q = await appel("partager", { genre: "reglage", titre: ti.value, texte: te.value, imprimante: modele, logiciel: r.logiciel, filament: r.filament, modifiee: modif, modifs: modif ? mo.value : "", reglages: lots, photo: a, video: b || undefined, trace: ph.trace() });
        memoire[modele] = modif ? mo.value.trim() : ""; garder("machines", JSON.stringify(memoire)); return q;
      });
      cadre.append(h("h1", null, T("Partager mes réglages", "Share my settings")), form);
    },

    config: function (o) {
      if (!compte_requis()) return;
      var ti = h("input", { maxlength: 120, placeholder: T("Par exemple : macro de purge pour Klipper", "For example: purge macro for Klipper") }), im = champ_machine(), lo = h("select", null, [["", T("Choisir", "Choose")]].concat(LOGICIELS).map(function (c) { return h("option", { value: c[0] }, c[1]); })), co = h("textarea", { class: "code-brut", maxlength: 60000, spellcheck: "false", rows: 12 }), no = h("input", { maxlength: 80, value: "printer.cfg" }), te = h("textarea", { maxlength: 4000 });
      var f = formulaire([champ(T("Titre", "Title"), ti, { oblige: true }), h("div", { class: "deux" }, champ(T("Logiciel de l’imprimante", "Printer software"), lo, { oblige: true }), champ(T("Votre imprimante", "Your printer"), im)),
        champ(T("Le code", "The code"), co, { oblige: true, aide: T("Collez-le ici, ou prenez-le dans un fichier. Retirez vos mots de passe et vos clés.", "Paste it here, or take it from a file. Remove your passwords and keys.") }), h("div", { class: "rang" }, bouton(T("Choisir un fichier", "Choose a file"), async function () { var x = await choisir_fichier(".cfg,.conf,.txt,.gcode,.g,.ini,.h,.json,.yaml,.yml,.css"); if (!x) return; if (x.size > 60000) return bulle(erreur({ code: "fichier_lourd", detail: "60 Ko" })); co.value = await x.text(); no.value = x.name; co.dispatchEvent(new Event("input", { bubbles: true })); }, "", "piece"), h("div", { style: { flex: 1 } }, champ(T("Nom du fichier", "File name"), no))), champ(T("Description (conseillée)", "Description (recommended)"), te)],
      function () { return [ti.value.trim().length < 4 && T("Titre", "Title"), !lo.value && T("Logiciel de l’imprimante", "Printer software"), co.value.trim().length < 10 && T("Le code", "The code")]; },
      async function () { return appel("partager", { genre: "config", titre: ti.value, imprimante: im.value, logiciel: lo.value, code: co.value, code_nom: no.value, texte: te.value }); });
      page.append(h("div", { class: "cadre etroit pile" }, lien_retour(), h("h1", null, T("Publier un code ou une config", "Publish a code or a config")), f)); ti.focus();
    },

    modif: function (o) {
      if (!compte_requis()) return;
      var ti = h("input", { maxlength: 120, placeholder: T("Par exemple : caisson chauffé fait maison", "For example: homemade heated enclosure") }), im = champ_machine(), te = h("textarea", { maxlength: 4000, rows: 6, placeholder: T("Ce que vous avez changé, pourquoi, et comment le refaire.", "What you changed, why, and how to do it again.") }), ph = zone_plusieurs("photo", 6), pl = zone_plusieurs("fichier", 3);
      page.append(h("div", { class: "cadre etroit pile" }, lien_retour(), h("h1", null, T("Publier une modification", "Publish a modification")), formulaire([champ(T("Titre", "Title"), ti, { oblige: true }), champ(T("Votre imprimante", "Your printer"), im, { oblige: true }), h("fieldset", { class: "boite pile" }, h("legend", { class: "oblige" }, h("b", null, T("Photos et schémas", "Photos and diagrams"))), ph.zone), champ(T("Explications (conseillées)", "Explanation (recommended)"), te), h("fieldset", { class: "boite pile" }, h("legend", null, h("b", null, T("Plans et pièces", "Plans and parts"))), pl.zone, h("small", { class: "doux" }, "STL, STEP, OBJ, TXT, CFG · 8 Mo"))],
        function () { return [ti.value.trim().length < 4 && T("Titre", "Title"), im.value.trim().length < 2 && T("Votre imprimante", "Your printer"), !ph.nombre() && T("Photos et schémas", "Photos and diagrams")]; },
        async function () { var p = await ph.envoyer(), f = await pl.envoyer(); return appel("partager", { genre: "modif", titre: ti.value, imprimante: im.value, texte: te.value, photo: p[0].id, photos: p.slice(1).map(function (x) { return x.id; }), fichiers: f }); }))); ti.focus();
    },

    notifs: async function (o, t) {
      var cadre = h("div", { class: "cadre etroit pile" }, lien_retour(), h("h1", null, T("Notifications", "Notifications"))); page.append(cadre);
      var r = await essayer(function () { return appel("notifs"); }); if (!r || !encore(t)) return;
      S.compte.notifs = 0; barre();
      var DIT = { reponse: T("{0} a répondu à votre publication", "{0} replied to your post"), aime: T("{0} aime votre publication", "{0} likes your post"), confirme: T("{0} confirme que votre réglage marche", "{0} confirms that your settings work"), aime_reponse: T("{0} trouve votre réponse utile", "{0} finds your reply helpful"), suivi: T("{0} vous suit", "{0} follows you"), demande_ami: T("{0} veut être votre ami", "{0} wants to be your friend"), ami: T("{0} a accepté votre demande d’ami", "{0} accepted your friend request"), invitation: T("{0} vous invite dans un groupe", "{0} invites you to a group"),
        demande_groupe: T("{0} veut entrer dans votre groupe", "{0} wants to join your group"), accepte_groupe: T("{0} vous a accepté dans le groupe", "{0} accepted you into the group"), nouveau: T("{0} a publié quelque chose", "{0} published something"), publie: T("Votre réglage est vérifié et visible par tous", "Your settings are checked and visible to everyone"), preuve_ok: T("Votre réglage a reçu le badge « Preuve vérifiée »", "Your settings received the “Proof checked” badge"), refuse: T("Votre réglage n’a pas été accepté. Regardez pourquoi.", "Your settings were not accepted. See why."), averti: T("Avertissement de la modération : {0}", "Warning from the moderation: {0}"), connexion: T("Nouvelle connexion à votre compte : {0}. Ce n’est pas vous ? Changez votre mot de passe.", "New login to your account: {0}. Not you? Change your password.") };
      var ou = function (c) { var m = String(c).split(" "), n = m[1]; try { n = new Intl.DisplayNames([document.documentElement.lang || "en"], { type: "region" }).of(m[1]); } catch (e) {} return m[0] + " · " + n; };
      cadre.append(r.notifs.length ? h("div", { class: "boite" }, r.notifs.map(function (n) {
        var seul = n.genre === "publie" || n.genre === "preuve_ok" || n.genre === "refuse" || n.genre === "averti" || n.genre === "connexion";
        return h("button", { class: "fil", type: "button", onclick: function () { if (n.genre === "averti") regles(); else if (n.genre === "connexion") aller("reglages"); else if (["suivi", "ami"].indexOf(n.genre) >= 0) aller("profil", { id: n.cible }); else if (["demande_ami", "invitation"].indexOf(n.genre) >= 0) aller("messages"); else if (/groupe$/.test(n.genre)) aller("messages", { groupe: n.cible }); else if (n.genre !== "aime_reponse") aller("partage", { id: n.cible }); } }, seul ? h("span", { class: "rond", style: { width: "36px", height: "36px", background: "var(--haut)", color: "var(--texte)" } }, dessin("bouclier")) : rond(n, 36), h("div", null, h("span", { style: { fontWeight: n.lu ? 400 : 600 } }, F(DIT[n.genre] || "", n.genre === "averti" ? n.cible : n.genre === "connexion" ? ou(n.cible) : n.pseudo || "?")), h("br"), h("span", { class: "doux petit" }, quand(n.cree))));
      })) : vide("cloche", T("Rien pour l’instant", "Nothing yet"), T("Les réponses et les nouveautés des personnes que vous suivez arriveront ici.", "Replies and news from the people you follow will arrive here.")));
    },

    profil: async function (o, t) {
      if (!o.id && !compte_requis()) return;
      var id = o.id || S.moi.id, mien = S.moi && id === S.moi.id, cadre = h("div", { class: "cadre" }, S.avant.length > 0 && lien_retour()); page.append(cadre);
      var r = await essayer(function () { return appel("profil", { id: id }); }); if (!encore(t)) return; if (!r) return retour();
      var p = r.profil, l = r.lien, zone = h("div", { class: "pile" }), refaire = function () { aller("profil", o, true); }, agir = async function (a, d) { if (await essayer(function () { return appel(a, Object.assign({ id: id }, d)); })) { rafraichir(); if (encore(t)) refaire(); } };
      var actions = mien ? [bouton(T("Publier", "Publish"), publier_quoi, "fort", "plus"), bouton(T("Modifier mon profil", "Edit my profile"), function () { aller("reglages"); }, "", "reglages")] : S.moi ? [
        l.ami === "oui" ? bouton(T("Écrire", "Write"), function () { aller("messages", { fil: fil_de(id) }); }, "fort", "bulle") : l.ami === "recue" ? bouton(T("Accepter comme ami", "Accept as friend"), function () { agir("ami"); }, "fort", "ok") : bouton(l.ami === "envoyee" ? T("Demande envoyée", "Request sent") : T("Ajouter en ami", "Add as friend"), function () { agir("ami"); }, "", "plus", { disabled: l.ami === "envoyee" || l.bloque }),
        bouton(l.suivi ? T("Suivi", "Following") : T("Suivre", "Follow"), function () { agir("suivre", { oui: !l.suivi }); }, l.suivi ? "actif" : "", null, { disabled: l.bloque }),
        petit("points", T("Plus d’options", "More options"), function (e) { menu(e.currentTarget, [[l.favori ? T("Retirer des favoris", "Remove from favourites") : T("Mettre en favori", "Add to favourites"), function () { agir("marquer", { genre: "favori_profil", oui: !l.favori }); }], l.ami !== "non" && [l.ami === "oui" ? T("Retirer de mes amis", "Remove from my friends") : T("Annuler la demande", "Cancel the request"), function () { agir("ami", { oui: false }); }], [T("Signaler", "Report"), function () { signaler("profil", id); }], [l.bloque ? T("Débloquer", "Unblock") : T("Bloquer", "Block"), async function () { if (l.bloque || await demander(F(T("Bloquer {0} ?", "Block {0}?"), p.pseudo), T("Vous ne verrez plus ce que l’autre publie et vous ne pourrez plus vous écrire.", "You will no longer see each other’s posts or be able to write to each other."), T("Bloquer", "Block"), true)) agir("bloquer", { oui: !l.bloque }); }, "danger"],
          ].concat(pouvoirs(p, refaire))); })] : [bouton(T("Suivre", "Follow"), compte_requis)];
      cadre.append(h("div", { class: "banniere", style: { backgroundImage: p.banniere ? "url(" + fichier_url(p.banniere) + ")" : "", backgroundColor: p.couleur || "" } }), h("div", { class: "tete" }, rond(p, 104), h("div", { class: "nom" }, h("h1", null, p.pseudo), h("p", { class: "doux" }, F(T("Abonnés : {0}", "Followers: {0}"), nombre(p.abonnes)) + " · " + F(T("Abonnements : {0}", "Following: {0}"), nombre(p.suivis)))), h("div", { class: "rang" }, actions)), p.banni > Date.now() ? h("p", { class: "erreur", style: { margin: "0 18px 18px" } }, sanction(p)) : "", p.bio ? h("p", { class: "texte", style: { margin: "0 18px 18px" } }, avec_liens(p.bio)) : "", zone);
      var quoi = o.quoi || "partages";
      function montrer(q) {
        o.quoi = quoi = q; if (S.ici.o === o) barre(); var d = h("div");
        zone.replaceChildren(h("div", null, choix([["partages", T("Publications", "Posts")]].concat(mien ? [["favoris", T("Favoris", "Favourites")]] : [], mien || r.collections.length ? [["collections", T("Collections", "Collections")]] : []), q, montrer, T("Afficher", "Show"))), d);
        if (q === "partages") d.append(r.partages.length ? grille(r.partages) : vide("reglages", mien ? T("Vous n’avez encore rien publié", "You haven’t published anything yet") : T("Aucune publication", "No posts"), null, mien && bouton(T("Publier", "Publish"), publier_quoi, "fort", "plus")));
        if (q === "collections") d.append(r.collections.length ? h("div", { class: "boite" }, r.collections.map(function (c) { return h("div", { class: "ligne" }, h("button", { class: "qui", type: "button", onclick: function () { aller("collection", { id: c.id }); } }, dessin("ranger"), h("b", null, c.nom)), h("span", { class: "doux petit" }, c.n + " · " + (c.publique ? T("visible par tous", "visible to everyone") : T("privée", "private")))); })) : vide("ranger", T("Aucune collection", "No collections"), T("Ouvrez un réglage et cliquez sur « Ranger » pour créer la première.", "Open some settings and click “Save” to create the first one.")));
        if (q === "favoris") essayer(function () { return appel("favoris"); }).then(function (f) { if (!f || !encore(t) || quoi !== q) return; d.append(f.partages.length || f.profils.length ? h("div", { class: "pile" }, f.profils.length > 0 && h("div", { class: "boite" }, f.profils.map(function (x) { return personne(x); })), f.partages.length > 0 && grille(f.partages)) : vide("etoile", T("Aucun favori", "No favourites"), T("Mettez un réglage en favori pour le retrouver ici.", "Add settings to your favourites to find them here."))); });
      }
      montrer(quoi);
    },

    collection: async function (o, t) {
      var cadre = h("div", { class: "cadre pile" }, lien_retour()); page.append(cadre);
      var r = await essayer(function () { return appel("collection", { id: o.id }); }); if (!encore(t)) return; if (!r) return retour();
      var c = r.collection, mien = S.moi && c.compte === S.moi.id, modifier = async function (d) { if (await essayer(function () { return appel("collection_modifier", Object.assign({ id: c.id }, d)); })) d.supprimer ? retour() : aller("collection", o, true); };
      cadre.append(h("div", { class: "rang" }, h("h1", null, c.nom), h("span", { class: "doux" }, c.pseudo + " · " + (c.publique ? T("visible par tous", "visible to everyone") : T("privée", "private"))), mien && h("div", { class: "pousse rang" }, bouton(c.publique ? T("Rendre privée", "Make private") : T("Rendre visible par tous", "Make visible to everyone"), function () { modifier({ publique: !c.publique }); }), petit("points", T("Plus d’options", "More options"), function (e) { menu(e.currentTarget, [[T("Renommer", "Rename"), async function () { var n = await demander_texte(T("Renommer", "Rename"), "", c.nom, T("Enregistrer", "Save")); if (n) modifier({ nom: n }); }], [T("Supprimer", "Delete"), async function () { if (await demander(T("Supprimer cette collection ?", "Delete this collection?"), T("Les réglages qu’elle contient restent en ligne.", "The settings in it stay online."), T("Supprimer", "Delete"), true)) modifier({ supprimer: true }); }, "danger"]]); }))), r.partages.length ? grille(r.partages) : vide("ranger", T("Cette collection est vide", "This collection is empty")));
    },

    reglages: function () {
      if (!compte_requis()) return;
      var m = S.moi, er = h("p", { class: "erreur", role: "alert" }), ps = h("input", { value: m.pseudo, maxlength: 24 }), bi = h("textarea", { value: m.bio, maxlength: 400 }), co = h("input", { type: "color", value: m.couleur || "#3a3d44", style: { width: "70px", height: "40px", padding: "3px" } }), photo = zone_photo("avatar", { l: 400, h: 400, poids: 200000 }, false, m.photo), ban = zone_photo("banniere", { l: 1600, h: 400, poids: 500000 }, false, m.banniere);
      var theme = lire("theme") || "auto", taille = lire("taille") || "14";
      function bloc(titre) { return h("section", { class: "boite pile" }, h("h2", null, titre), [].slice.call(arguments, 1)); }
      async function mdp(titre, aide) { return new Promise(function (ok) { var i = h("input", { type: "password", autocomplete: "current-password", "aria-label": T("Mot de passe", "Password") }), v = null, d = fenetre(titre, h("form", { class: "pile", onsubmit: function (e) { e.preventDefault(); v = i.value; d.close(); } }, h("p", null, aide), i, h("div", { class: "rang" }, h("button", { class: "fort" }, T("Continuer", "Continue")), bouton(T("Annuler", "Cancel"), function () { d.close(); })))); d.addEventListener("close", function () { ok(v); }); }); }
      async function ma_cle(x) { return cle_de(x, (await appel("sel", { pseudo: S.moi.pseudo })).sel); }
      page.append(h("div", { class: "cadre etroit pile" }, lien_retour(), h("h1", null, T("Paramètres de mon profil", "My profile settings")),
        bloc(T("Profil", "Profile"), h("div", { class: "deux" }, champ(T("Photo", "Photo"), photo.zone, { aide: T("Recadrée en rond toute seule.", "Cropped to a circle automatically.") }), champ(T("Bannière", "Banner"), ban.zone, { aide: T("Recadrée en large toute seule.", "Cropped to a wide shape automatically.") })), champ(T("Pseudo", "Username"), ps, { aide: T("Trois changements par mois au plus.", "Three changes a month at most.") }), champ(T("Présentation", "About me"), bi), champ(T("Couleur derrière ma bannière", "Colour behind my banner"), co), er,
          h("div", null, bouton(T("Enregistrer", "Save"), async function (e) { await occupe(e.currentTarget, async function () { var r = await essayer(async function () { var d = { pseudo: ps.value.trim(), bio: bi.value, couleur: co.value }, a = await photo.envoyer(), b = await ban.envoyer(); if (a !== m.photo) d.photo = a; if (b !== m.banniere) d.banniere = b; return appel("modifier_moi", d); }, er); if (r) { m = S.moi = r.moi; barre(); bulle(T("C’est enregistré.", "Saved.")); } }); }, "fort"))),
        bloc(T("Apparence", "Appearance"), h("div", { class: "rang" }, choix([["auto", T("Comme APslicer", "Like APslicer")], ["sombre", T("Sombre", "Dark")], ["clair", T("Clair", "Light")]], theme, function (v) { garder("theme", v); apparence(); aller("reglages", {}, true); }, T("Thème", "Theme")), choix([["14", T("Texte normal", "Normal text")], ["16", T("Grand", "Large")], ["18", T("Très grand", "Very large")]], taille, function (v) { garder("taille", v); apparence(); aller("reglages", {}, true); }, T("Taille du texte", "Text size")))),
        bloc(T("Qui peut m’inviter dans un groupe ?", "Who can invite me to a group?"), choix([["tous", T("Tout le monde", "Everyone")], ["amis", T("Mes amis", "My friends")], ["personne", T("Personne", "Nobody")]], m.invitations, async function (v) { var r = await essayer(function () { return appel("modifier_moi", { invitations: v }); }); if (r) { S.moi = r.moi; aller("reglages", {}, true); } }, T("Invitations", "Invitations"))),
        bloc(T("Sécurité", "Security"), h("p", { class: "doux" }, T("La double vérification demande un code de votre téléphone en plus du mot de passe. Il faut une application de codes gratuite, comme Aegis ou Google Authenticator.", "Two-step verification asks for a code from your phone on top of the password. You need a free code app, such as Aegis or Google Authenticator.")), h("div", { class: "rang" }, m.double ? bouton(T("Retirer la double vérification", "Turn off two-step verification"), async function () { var c = await demander_texte(T("Code de votre application", "Code from your app"), "", "", T("Retirer", "Turn off")); if (c && await essayer(function () { return appel("double_retirer", { code: c }); })) { S.moi.double = false; aller("reglages", {}, true); } }) : bouton(T("Activer la double vérification", "Turn on two-step verification"), activer_double, "", "bouclier"),
          m.mdp && bouton(T("Changer de mot de passe", "Change my password"), async function () { var a = await mdp(T("Votre mot de passe actuel", "Your current password"), ""); if (!a) return; var n = await mdp(T("Nouveau mot de passe", "New password"), T("8 caractères au moins.", "At least 8 characters.")); if (!n) return; if (Array.from(n).length < 8) return bulle(T("Il faut au moins 8 caractères.", "At least 8 characters are needed.")); var s = hexa(hasard(16)); if (await essayer(async function () { return appel("mot_de_passe", { ancienne: await ma_cle(a), sel: s, cle: await cle_de(n, s) }); })) bulle(T("Mot de passe changé. Les autres appareils sont déconnectés.", "Password changed. Other devices are logged out.")); }),
          bouton(T("Déconnecter les autres appareils", "Log out other devices"), async function () { if (await essayer(function () { return appel("sortir_partout"); })) bulle(T("C’est fait.", "Done.")); }))),
        bloc(T("Personnes bloquées", "Blocked people"), (function () { var z = h("div", null); essayer(function () { return appel("bloques"); }).then(function (r) { if (r) z.append(r.profils.length ? h("div", null, r.profils.map(function (p) { return personne(p, bouton(T("Débloquer", "Unblock"), async function () { if (await essayer(function () { return appel("bloquer", { id: p.id, oui: false }); })) aller("reglages", {}, true); })); })) : h("p", { class: "doux" }, T("Personne.", "Nobody."))); }); return z; })()),
        bloc(T("Mon compte", "My account"), h("div", { class: "rang" }, bouton(T("Me déconnecter", "Log out"), async function () { try { await appel("sortir"); } catch (e) {} deconnecter(); }), bouton(T("Télécharger mes données", "Download my data"), async function () { var r = await essayer(function () { return appel("mes_donnees"); }); if (r) enregistrer("APslicer_mes_donnees.json", JSON.stringify(r, null, 2)); }),
          bouton(T("Supprimer mon compte", "Delete my account"), async function () { if (!m.mdp) { var n = await demander_texte(T("Supprimer votre compte ?", "Delete your account?"), T("Tout ce que vous avez publié part aussi, et c’est définitif. Pour confirmer, écrivez votre pseudo.", "Everything you published goes too, and this can’t be undone. To confirm, type your username."), "", T("Supprimer", "Delete")); if (n && await essayer(function () { return appel("supprimer_compte", { pseudo: n.trim() }); })) { deconnecter(); bulle(T("Votre compte est effacé.", "Your account is erased.")); } return; } var a = await mdp(T("Supprimer votre compte ?", "Delete your account?"), T("Votre profil, vos publications, vos messages et vos fichiers seront effacés. C’est définitif. Écrivez votre mot de passe pour confirmer.", "Your profile, posts, messages and files will be erased. This can’t be undone. Type your password to confirm.")); if (a && await essayer(async function () { return appel("supprimer_compte", { cle: await ma_cle(a) }); })) { deconnecter(); bulle(T("Votre compte est effacé.", "Your account is erased.")); } }, "danger")))));
    },

    entrer: function (o) { // créer un compte, se connecter, mot de passe oublié
      var mode = o.mode || "entrer", er = h("p", { class: "erreur", role: "alert" }), ps = h("input", { maxlength: 24, autocomplete: "username", autocapitalize: "off", spellcheck: "false" }), mp = h("input", { type: "password", autocomplete: mode === "entrer" ? "current-password" : "new-password" }), se = h("input", { placeholder: "XXXX-XXXX-XXXX-XXXX-XXXX", autocomplete: "off" }), portes = h("div", { class: "pile portes" }), titre = { entrer: T("Se connecter", "Log in"), creer: T("Créer mon compte", "Create my account"), secours: T("Mot de passe oublié", "Forgotten password") }[mode];
      function vers(m) { aller("entrer", { mode: m, puis: o.puis }, true); }
      async function reussi(j) { S.jeton = j; garder("jeton", j); await rafraichir(); var p = o.puis; S.avant = p && p.vue !== "decouvrir" ? [{ vue: "decouvrir", o: {} }] : []; p ? aller(p.vue, p.o, true) : aller("decouvrir", {}, true); }
      async function valider(e) {
        e.preventDefault(); var b = e.submitter || e.target.querySelector("button.fort");
        await occupe(b, async function () {
          await essayer(async function () {
            var pseudo = ps.value.trim();
            if (mode !== "entrer" && Array.from(mp.value).length < 8) { er.textContent = T("Il faut au moins 8 caractères.", "At least 8 characters are needed."); return; }
            if (mode === "entrer") {
              var d = { pseudo: pseudo, cle: await cle_de(mp.value, (await appel("sel", { pseudo: pseudo })).sel) }, r = await appel("entrer", d);
              if (r.double) { d.code = await demander_texte(T("Code de votre application", "Code from your app"), T("Ouvrez votre application de codes et recopiez les 6 chiffres.", "Open your code app and copy the 6 digits."), "", T("Entrer", "Enter")); if (!d.code) return; r = await appel("entrer", d); }
              return reussi(r.jeton);
            }
            var s = hexa(hasard(16)), code = code_secours(), c = await cle_de(mp.value, s), k = await cle_secours(code), v = mode === "creer" ? null : { pseudo: pseudo, secours: await cle_secours(se.value), sel: s, cle: c, nouveau_secours: k }, q = v ? await appel("secours", v) : await appel("inscrire", { pseudo: pseudo, sel: s, cle: c, secours: k, accord: true });
            if (q.double) { v.code = await demander_texte(T("Code de votre application", "Code from your app"), T("Ouvrez votre application de codes et recopiez les 6 chiffres.", "Open your code app and copy the 6 digits."), "", T("Entrer", "Enter")); if (!v.code) return; q = await appel("secours", v); }
            await montrer_code(code, pseudo); await reussi(q.jeton);
          }, er);
        });
      }
      if (mode !== "secours") appel("portes").then(function (r) {
        var b = function (n) { return bouton(F(T("Continuer avec {0}", "Continue with {0}"), PORTES[n]), function () { par_porte(n, reussi); }, "grand porte"); }, tete = r.portes.filter(function (n) { return n !== "discord"; }), suite = r.portes.filter(function (n) { return n === "discord"; });
        if (r.portes.length) remplir(portes, tete.map(b), suite.length > 0 && bouton(T("Plus", "More"), function (e) { e.currentTarget.replaceWith.apply(e.currentTarget, suite.map(b)); }, "nu"), h("p", { class: "ou doux petit" }, T("ou avec un pseudo", "or with a username")));
      }).catch(function () {});
      page.append(h("div", { class: "centre" }, h("div", { class: "boite pile entree" }, h("h1", null, titre), portes, h("form", { class: "pile", onsubmit: valider }, champ(T("Pseudo", "Username"), ps), mode === "secours" && champ(T("Code de secours", "Recovery code"), se, { aide: T("Il vous a été donné à la création du compte.", "You were given it when you created the account.") }), champ(mode === "entrer" ? T("Mot de passe", "Password") : T("Choisissez un mot de passe", "Choose a password"), mp, { aide: mode !== "entrer" && T("8 caractères au moins.", "At least 8 characters.") }), er, h("button", { class: "fort grand" }, titre)),
        mode === "creer" && accord(), h("div", { class: "rang" }, mode === "creer" ? bouton(T("J’ai déjà un compte", "I already have an account"), function () { vers("entrer"); }, "nu") : bouton(T("Créer un compte", "Create an account"), function () { vers("creer"); }, "nu"), mode === "entrer" && bouton(T("Mot de passe oublié", "Forgotten password"), function () { vers("secours"); }, "nu"))))); ps.focus();
    },

    messages: async function (o, t) {
      if (!compte_requis()) return;
      var liste = S.liste = h("div", { class: "liste" }), echange = h("section", { class: "echange" }), cadre = h("div", { class: "discussions" }), ouvert = null, tirage = 0, boite = (o.fil || "")[0] === "g" || o.groupe ? "groupes" : (o.fil ? "amis" : lire("boite")) === "groupes" ? "groupes" : "amis";
      cadre.append(echange); page.append(cadre); document.body.classList.remove("ouverte"); barre();
      echange.append(vide("bulle", T("Choisissez une conversation", "Choose a conversation"), T("Seuls vos amis peuvent vous écrire. Un robot bloque les insultes, les arnaques et les liens dangereux.", "Only your friends can write to you. A bot blocks insults, scams and dangerous links.")));
      async function charger_liste() {
        var r = await essayer(async function () { var l = await Promise.all([appel("fils"), appel("amis")]); return { fils: l[0].fils, a: l[1] }; }); if (!r || !encore(t)) return;
        var agir = function (a, d) { return async function () { if (await essayer(function () { return appel(a, d); })) { await rafraichir(); if (encore(t)) charger_liste(); } }; };
        var groupes = boite === "groupes", nom_fil = function (f) { return f.num ? (f.fil[0] === "g" && f.auteur ? f.auteur + " : " : "") + (f.efface ? T("Message supprimé", "Deleted message") : f.texte || f.fichier_nom || T("Photo", "Photo")) : T("Dites bonjour !", "Say hello!"); };
        function onglet_(v, nom, attend) { var n = r.fils.filter(function (f) { return (f.fil[0] === "g") === (v === "groupes") && f.nouveau && f.fil !== ouvert; }).length + attend; return h("button", { type: "button", "aria-pressed": String(boite === v), onclick: function () { boite = v; garder("boite", v); charger_liste(); } }, nom, n ? h("span", { class: "pastille" }, n) : null); }
        var fils = r.fils.filter(function (f) { return (f.fil[0] === "g") === groupes; });
        remplir(liste, h("div", { class: "choix large", role: "group", "aria-label": T("Afficher", "Show") }, onglet_("amis", T("Amis", "Friends"), r.a.recues.length), onglet_("groupes", T("Groupes", "Groups"), r.a.invitations.length)),
          groupes ? bouton(T("Nouveau groupe", "New group"), function () { fiche_groupe(null, async function (id) { await rafraichir(); aller("messages", { fil: "g:" + id }, true); }); }, "", "plus") : bouton(T("Nouvel ami", "New friend"), ajouter_ami, "", "plus"),
          !groupes && r.a.recues.map(function (p) { return h("div", { class: "boite demande" }, h("p", null, F(T("{0} veut être votre ami", "{0} wants to be your friend"), p.pseudo)), h("div", { class: "rang" }, bouton(T("Accepter", "Accept"), agir("ami", { id: p.id }), "fort"), bouton(T("Refuser", "Decline"), agir("ami", { id: p.id, oui: false })))); }),
          groupes && r.a.invitations.map(function (g) { return h("div", { class: "boite demande" }, h("p", null, F(T("Invitation dans le groupe « {0} »", "Invitation to the group “{0}”"), g.nom)), h("div", { class: "rang" }, bouton(T("Accepter", "Accept"), agir("groupe_entrer", { id: g.id }), "fort"), bouton(T("Refuser", "Decline"), agir("groupe_entrer", { id: g.id, oui: false })))); }),
          fils.length ? fils.map(function (f) { return h("button", { class: "fil", type: "button", "aria-current": String(ouvert === f.fil), "data-fil": f.fil, onclick: function () { ouvrir(f.fil, f); } }, rond({ nom: f.nom || "?", photo: f.photo }, 40), h("div", null, h("b", null, f.nom), h("p", { class: "doux petit" }, nom_fil(f))), f.nouveau && ouvert !== f.fil && h("span", { class: "pastille", "aria-label": T("Nouveau", "New") }, "•")); })
            : h("p", { class: "doux", style: { padding: "12px" } }, groupes ? T("Créez un groupe, ou cherchez-en un dans Découvrir.", "Create a group, or look for one in Discover.") : T("Ajoutez un ami avec son pseudo pour commencer à discuter.", "Add a friend by username to start talking.")));
        return r.fils;
      }
      async function presents(id, z) {
        try {
          var g = await appel("groupe", { id: id }), N = [["fondateur", T("Fondateur", "Founder")], ["admin", T("Administrateurs", "Administrators")], ["modo", T("Modérateurs", "Moderators")], ["membre", T("Membres", "Members")]]; if (!encore(t) || ouvert !== "g:" + id) return;
          remplir(z, N.map(function (r) { var l = g.membres.filter(function (p) { return p.role === r[0]; }); return l.length > 0 && [h("h3", null, r[1] + " · " + l.length), l.map(function (p) { var b = h("button", { type: "button", class: "salon", onclick: function () { aller("profil", { id: p.id }); }, oncontextmenu: function (e) { e.preventDefault(); menu(b, [[T("Voir le profil", "View profile"), function () { aller("profil", { id: p.id }); }], p.id !== S.moi.id && [T("Ajouter en ami", "Add as friend"), async function () { if (await essayer(function () { return appel("ami", { id: p.id }); })) bulle(T("Demande envoyée", "Request sent")); }], p.id !== S.moi.id && [T("Son rôle dans le groupe", "Their role in the group"), function () { membres(id); }]]); } }, rond(p, 30), h("span", null, p.pseudo)); return b; })]; }));
        } catch (e) { z.hidden = true; }
      }
      function ajouter_ami() { trouver(T("Ajouter un ami", "Add a friend"), T("Écrivez son pseudo. La personne devra accepter.", "Type their username. They will have to accept."), T("Demander", "Send request"), async function (p, b) { if (await essayer(function () { return appel("ami", { id: p.id }); })) { b.textContent = T("Demande envoyée", "Request sent"); b.disabled = true; charger_liste(); } }); }
      async function ouvrir(fil, f) {
        ouvert = o.fil = fil; document.body.classList.add("ouverte"); (S.compte.groupes || []).forEach(function (g) { if (fil === "g:" + g.id) g.nouveau = 0; }); barre(); liste.querySelectorAll(".fil").forEach(function (b) { var ici = b.dataset.fil === fil; b.setAttribute("aria-current", ici); if (ici) { var p = b.querySelector(".pastille"); if (p) p.remove(); } });
        var n = ++tirage, colle = true, mots = h("div", { class: "mots", role: "log", onscroll: function () { colle = mots.scrollHeight - mots.scrollTop - mots.clientHeight < 90; } }), te = h("textarea", { rows: 1, maxlength: 2000, placeholder: T("Votre message", "Your message"), "aria-label": T("Votre message", "Your message") }), er = h("p", { class: "erreur", role: "alert", style: { padding: "0 18px" } }), dernier = 0, heure = 0, vus = {}, joint = null, jointe = h("div", { class: "rang petit doux jointe-nom", hidden: true }), prec = null, repos = 4000, role = null, interdits = [];
        var groupe = fil[0] === "g" ? fil.slice(2) : null, autre = groupe ? null : fil.slice(2).split(":").filter(function (x) { return x !== S.moi.id; })[0];
        function mot(m) {
          var moi = m.auteur === S.moi.id, suite = prec && prec.auteur === m.auteur && m.cree - prec.cree < 300000; prec = m;
          var e = h("div", { class: "mot" + (moi ? " moi" : "") + (suite ? " suite" : "") }, rond({ pseudo: m.pseudo || "?", photo: m.avatar }, 34), h("div", { class: "corps-mot" }, h("div", { class: "entete rang serre" }, h("b", null, m.pseudo || "?"), h("span", { class: "doux petit" }, " " + new Date(m.cree).toLocaleString(APS_REGION, { dateStyle: "short", timeStyle: "short" }))), m.efface ? h("p", { class: "doux" }, T("Message supprimé", "Deleted message")) : [m.texte && h("p", { class: "texte" }, avec_liens(m.texte), m.modifie ? h("span", { class: "doux petit" }, " " + T("(modifié)", "(edited)")) : null), m.photo && h("img", { class: "jointe", src: fichier_url(m.photo), alt: T("Photo", "Photo"), onload: function () { if (colle) mots.scrollTop = mots.scrollHeight; }, onclick: function () { voir(m.photo); } }), m.fichier && (m.cree < Date.now() - 30 * 864e5 ? h("p", { class: "doux petit" }, m.fichier_nom + " · " + T("fichier expiré", "file expired")) : bouton(m.fichier_nom, function (e) { var b = e.currentTarget; occupe(b, function () { return essayer(async function () { var q = await fetch(fichier_url(m.fichier)); if (!q.ok) throw { code: "introuvable" }; enregistrer(m.fichier_nom, await q.blob()); return true; }); }); }, "piece", "piece"))]),
            !m.efface && h("div", { class: "outils" }, petit("points", T("Plus d’options", "More options"), function (ev) { menu(ev.currentTarget, [moi && m.texte && [T("Modifier", "Edit"), async function () { var v = await demander_texte(T("Modifier le message", "Edit the message"), "", m.texte, T("Enregistrer", "Save"), true); if (v && await essayer(function () { return appel("modifier_message", { num: m.num, texte: v }); })) lire_suite(); }], !moi && [T("Signaler", "Report"), function () { signaler("message", m.num); }], (moi || ["fondateur", "admin", "modo"].indexOf(role) >= 0) && [T("Supprimer", "Delete"), async function () { if (await essayer(function () { return appel("modifier_message", { num: m.num, supprimer: true }); })) lire_suite(); }, "danger"]]); })));
          return e;
        }
        function ajouter(l, debut) { var bas = mots.scrollHeight - mots.scrollTop - mots.clientHeight < 80, memoire = prec; if (debut) prec = null; var neufs = [], rien = mots.querySelector(".aucun"); if (rien && l.length) rien.remove(); l.forEach(function (m) { if (vus[m.num]) { var g = prec; prec = null; var e = mot(m); prec = g; if (vus[m.num].classList.contains("suite")) e.classList.add("suite"); vus[m.num].replaceWith(e); vus[m.num] = e; } else neufs.push(vus[m.num] = mot(m)); dernier = Math.max(dernier, m.num); }); if (debut) { prec = memoire; mots.prepend.apply(mots, neufs); } else { mots.append.apply(mots, neufs); if (bas && neufs.length) mots.scrollTop = mots.scrollHeight; var apercu = liste.querySelector(".fil[aria-current=true] p"), fin = l[l.length - 1]; if (apercu && fin && fin.num === dernier) apercu.textContent = (groupe ? fin.pseudo + " : " : "") + (fin.efface ? T("Message supprimé", "Deleted message") : fin.texte || fin.fichier_nom || T("Photo", "Photo")); } return neufs.length; }
        async function lire_suite() { // 4 s quand ça parle, jusqu'à 30 s au calme, une minute si la personne est partie ; rien si l'onglet n'est pas visible : le serveur gratuit tient
          clearTimeout(minuteur); if (!encore(t) || n !== tirage) return;
          if (!document.hidden) try { var r = await appel("messages", dernier ? { fil: fil, apres: dernier, depuis: heure } : { fil: fil }); if (!encore(t) || n !== tirage) return; heure = r.heure; repos = ajouter(r.messages) ? 4000 : Math.min(parti() ? 60000 : 30000, repos * 1.35); } catch (e) { if (e.code === "introuvable") { bulle(erreur(e)); return aller("messages", {}, true); } repos = 20000; }
          clearTimeout(minuteur); minuteur = setTimeout(lire_suite, repos);
        }
        echange.onpointerenter = function () { if (repos > 15000) { repos = 4000; lire_suite(); } };
        function joindre(j) { joint = j; jointe.hidden = !j; remplir(jointe, j && [j.nom, petit("croix", T("Retirer", "Remove"), function () { joindre(null); })]); te.focus(); }
        async function envoyer() {
          if (!te.value.trim() && !joint) return; var v = te.value, j = joint; te.disabled = true;
          var r = await essayer(async function () { var id = j && (await appel("fichier?genre=" + j.genre, null, j.blob)).id; return appel("ecrire", { fil: fil, texte: v, photo: j && j.genre === "message" ? id : undefined, fichier: j && j.genre === "fichier" ? id : undefined, fichier_nom: j && j.genre === "fichier" ? j.nom : undefined }); }, er);
          te.disabled = false; if (r) { te.value = ""; joindre(null); te.style.height = ""; repos = 4000; lire_suite(); } te.focus();
        }
        te.oninput = function () { te.style.height = "auto"; te.style.height = Math.min(160, te.scrollHeight + 2) + "px"; }; te.onkeydown = function (e) { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); envoyer(); } };
        var cotes = h("aside", { class: "presents", hidden: !groupe }), nom = f ? f.nom : "…", bi, bf, be, plus = h("div", null);
        echange.replaceChildren(h("header", null, petit("retour", T("Retour", "Back"), function () { ouvert = null; tirage++; clearTimeout(minuteur); document.body.classList.remove("ouverte"); charger_liste(); }, "retour"), rond({ nom: nom, photo: f && f.photo }, 34), h("h2", null, nom), h("div", { class: "pousse" }, groupe ? bouton(T("Membres", "Members"), function () { membres(groupe); }, "", "groupe") : bouton(T("Voir le profil", "View profile"), function () { aller("profil", { id: autre }); }, ""))), h("div", { class: "salle" }, h("div", { class: "fil-mots" }, mots, er, jointe, h("form", { class: "saisie", onsubmit: function (e) { e.preventDefault(); envoyer(); } }, bi = petit("image", T("Joindre une photo ou un GIF", "Attach a photo or a GIF"), async function () { var x = await choisir_fichier("image/*"); if (!x) return; var b = await essayer(async function () { if (x.type === "image/gif") { if (x.size > 1.5e6) throw { code: "fichier_lourd", detail: "1,5 Mo" }; return x; } return APS_MEDIAS.image(x, { max: 1600, poids: 400000 }); }, er); if (b) joindre({ genre: "message", blob: b, nom: x.name }); }), bf = petit("piece", T("Joindre un fichier : STL, STEP, OBJ ou texte", "Attach a file: STL, STEP, OBJ or text"), async function () { var x = await choisir_fichier(".stl,.step,.stp,.obj,.txt"); if (!x) return; if (x.size > 8e6) { er.textContent = erreur({ code: "fichier_lourd", detail: "8 Mo" }); return; } er.textContent = ""; joindre({ genre: "fichier", blob: x, nom: x.name }); }), be = petit("sourire", T("Émojis", "Emojis"), function (e) { emojis(e.currentTarget, te); }), te, h("button", { class: "fort", "aria-label": T("Envoyer", "Send") }, dessin("envoi")))), cotes));
        if (groupe) presents(groupe, cotes);
        var r = await essayer(function () { return appel("messages", { fil: fil }); }); if (!encore(t) || n !== tirage) return; if (!r) return;
        role = r.role; if (role === "membre" && r.regles) { interdits = r.regles.interdits.split(","); bi.hidden = interdits.indexOf("images") >= 0; bf.hidden = interdits.indexOf("fichiers") >= 0; be.hidden = interdits.indexOf("emojis") >= 0; if (r.regles.ecrire === "chefs") echange.querySelector(".saisie").replaceChildren(h("p", { class: "doux" }, T("Seuls les administrateurs et les modérateurs peuvent écrire ici.", "Only administrators and moderators can write here."))); } heure = r.heure; ajouter(r.messages); mots.scrollTop = mots.scrollHeight; if (!r.messages.length) mots.append(h("p", { class: "doux aucun", style: { margin: "auto" } }, T("Aucun message pour l’instant.", "No messages yet.")));
        if (r.messages.length === 50) { plus.append(bouton(T("Messages plus anciens", "Older messages"), async function (e) { var b = e.currentTarget; await occupe(b, async function () { var premier = Math.min.apply(null, Object.keys(vus).map(Number)), a = await essayer(function () { return appel("messages", { fil: fil, avant: premier }); }); if (!a) return; var avant = mots.scrollHeight; plus.remove(); ajouter(a.messages, true); mots.scrollTop += mots.scrollHeight - avant; if (a.messages.length === 50) mots.prepend(plus); }); })); mots.prepend(plus); mots.scrollTop = mots.scrollHeight; }
        te.focus(); minuteur = setTimeout(lire_suite, repos);
      }
      (function surveiller() { setTimeout(function () { if (!encore(t)) return; if (!document.hidden && !parti() && !document.querySelector("dialog, .menu")) charger_liste(); surveiller(); }, 90000); })();
      var fils = await charger_liste(); if (!encore(t) || !fils) return;
      var voulu = o.fil || (o.groupe && "g:" + o.groupe), f = voulu && fils.filter(function (x) { return x.fil === voulu; })[0];
      if (f) ouvrir(f.fil, f);
      if (o.groupe) membres(o.groupe);
    },

    moderation: async function (o, t) {
      var cadre = h("div", { class: "cadre pile" }, h("h1", null, T("Modération", "Moderation"))); page.append(cadre);
      var c = S.compte.chef; if (c && c.patron) cadre.append(h("div", null, h("p", { class: "doux" }, F(T("Place utilisée pour les photos et vidéos : {0}", "Space used for photos and videos: {0}"), Math.round(c.place / c.place_max * 100) + " %")), h("progress", { max: c.place_max, value: c.place })));
      var er = h("p", { class: "erreur" }), suite = h("div", { class: "pile" }); cadre.append(er, suite); var r = await essayer(function () { return appel("a_voir"); }, er); if (!r || !encore(t)) return;
      remplir(suite, peut("preuves") && [h("h2", null, T("Réglages à vérifier", "Settings to check")), r.attente.length ? h("div", { class: "grille" }, r.attente.map(function (p) { return carte(p); })) : h("p", { class: "doux" }, T("Rien à vérifier.", "Nothing to check."))], peut("signalements") && [h("h2", null, T("Signalements", "Reports")), r.signalements.length ? r.signalements.map(function (s) {
        var classer = function (d) { return async function () { if (await essayer(function () { return appel("classer", Object.assign({ id: s.id }, d)); })) { rafraichir(); aller("moderation", {}, true); } }; };
        return h("div", { class: "boite pile" }, h("p", null, h("b", null, s.raison)), h("p", { class: "doux petit" }, (s.auteur || "?") + " → " + (s.vise_pseudo || "?") + " · " + quand(s.cree)), h("p", { class: "texte" }, s.extrait), h("div", { class: "rang" }, s.genre === "partage" && bouton(T("Ouvrir", "Open"), function () { aller("partage", { id: s.cible }); }), s.genre === "groupe" && S.compte.chef.patron && bouton(T("Supprimer le groupe", "Delete the group"), async function () { if (await demander(T("Supprimer le groupe", "Delete the group"), T("Tous ses messages partent aussi. C’est définitif.", "All its messages go too. This can’t be undone."), T("Supprimer", "Delete"), true) && await essayer(function () { return appel("supprimer_groupe", { id: s.cible }); })) classer({})(); }, "danger"), s.vise && bouton(T("Voir le profil", "View profile"), function () { aller("profil", { id: s.vise }); }), s.genre === "message" && bouton(T("Supprimer le message", "Delete the message"), classer({ effacer: true }), "danger"), s.genre === "reponse" && bouton(T("Supprimer la réponse", "Delete the reply"), async function () { if (await essayer(function () { return appel("supprimer_reponse", { id: s.cible }); })) classer({})(); }, "danger"), bouton(T("Rien à signaler", "Nothing wrong"), classer({ remettre: true }))));
      }) : h("p", { class: "doux" }, T("Aucun signalement.", "No reports."))], r.sanctions && r.sanctions.length > 0 && [h("h2", null, T("Comptes sanctionnés", "Sanctioned accounts")), h("div", { class: "boite" }, r.sanctions.map(function (p) { return h("div", { class: "ligne souple" }, qui(p, 34), h("span", { class: "doux petit" }, sanction(p)), h("div", { class: "pousse" }, (peut("bannir") || p.banni < Date.now() + 31 * 864e5) && bouton(T("Lever la sanction", "Lift the penalty"), async function () { if (await essayer(function () { return appel("bannir", { id: p.id, jours: 0 }); })) aller("moderation", {}, true); }))); }))],
        r.equipe && [h("div", { class: "rang" }, h("h2", null, T("Administrateurs", "Administrators")), h("div", { class: "pousse" }, bouton(T("Ajouter quelqu’un", "Add someone"), function () { trouver(T("Ajouter quelqu’un", "Add someone"), T("Écrivez son pseudo, puis cochez ce que cette personne a le droit de faire.", "Type their username, then tick what this person is allowed to do."), T("Choisir", "Choose"), function (p, b, d) { d.close(); droits(p, function () { aller("moderation", {}, true); }); }); }, "fort", "plus"))), r.equipe.length ? h("div", { class: "boite" }, r.equipe.map(function (p) { return h("div", { class: "ligne souple" }, qui(Object.assign({}, p, { role: "" }), 34), h("span", { class: "doux petit" }, p.droits.split(",").map(function (k) { return DROITS[k]; }).join(" · ")), h("div", { class: "pousse" }, bouton(T("Changer ses droits", "Change their rights"), function () { droits(p, function () { aller("moderation", {}, true); }); }))); })) : h("p", { class: "doux" }, T("Rien pour l’instant", "Nothing yet"))],
        r.journal && [h("h2", null, T("Historique", "History")), r.journal.length ? h("div", { class: "boite" }, r.journal.map(function (l) { return h("div", { class: "ligne" }, h("div", null, h("span", null, F(FAIT[l.action] || "{0} → {1}", l.auteur || T("Robot de modération", "Moderation bot"), l.vise)), l.detail && h("p", { class: "doux petit texte" }, l.action === "droits" ? l.detail.split(",").map(function (k) { return DROITS[k] || k; }).join(" · ") : l.detail)), h("span", { class: "doux petit pousse" }, quand(l.cree))); })) : h("p", { class: "doux" }, T("Rien pour l’instant", "Nothing yet"))]);
    },
  };

  // ---------- pouvoirs : le fondateur peut tout, un administrateur seulement ce qui est coché ----------
  var DROITS = { preuves: T("Vérifier les preuves", "Check the proof"), signalements: T("Traiter les signalements", "Handle reports"), suspendre: T("Suspendre jusqu’à 30 jours", "Suspend for up to 30 days"), bannir: T("Bannir pour toujours", "Ban for good") };
  var FAIT = { avertir: T("{0} a averti {1}", "{0} warned {1}"), suspendre: T("{0} a suspendu {1}", "{0} suspended {1}"), bannir: T("{0} a banni {1}", "{0} banned {1}"), lever: T("{0} a levé la sanction de {1}", "{0} lifted the penalty of {1}"), droits: T("{0} a changé les droits de {1}", "{0} changed the rights of {1}"), retirer: T("{0} a retiré un texte de {1}", "{0} removed a text by {1}"), supprimer: T("{0} a supprimé le compte {1}", "{0} deleted the account {1}"), groupe: T("{0} a supprimé le groupe {1}", "{0} deleted the group {1}"), abri: T("{0} a mis à l’abri le compte {1} : il paraît volé", "{0} locked the account {1}: it seems stolen"), image: T("{0} a refusé une image de {1}", "{0} refused an image from {1}") };
  function sanction(p) { return (p.banni > Date.now() + 400 * 864e5 ? T("Banni", "Banned") : F(T("Suspendu jusqu’au {0}", "Suspended until {0}"), new Date(p.banni).toLocaleDateString(document.documentElement.lang || undefined))) + (p.sanction ? " · " + p.sanction : ""); }
  function pouvoirs(p, fini) {
    var c = S.compte.chef; if (!c || p.role === "admin" || (p.role === "modo" && !c.patron)) return [];
    var punir = function (nom, action, d) { return [nom, async function () { var m = await demander_texte(nom + " : " + p.pseudo, T("La personne lira cette phrase.", "The person will read this sentence."), "", nom); if (m && await essayer(function () { return appel(action, Object.assign({ id: p.id, motif: m }, d)); })) { bulle(T("C’est fait.", "Done.")); fini(); } }, "danger"]; }, puni = p.banni > Date.now(), long = p.banni > Date.now() + 31 * 864e5;
    return [peut("signalements") && punir(T("Avertir", "Warn"), "avertir"), !puni && peut("suspendre") && punir(T("Suspendre 7 jours", "Suspend for 7 days"), "bannir", { jours: 7 }), !puni && peut("suspendre") && punir(T("Suspendre 30 jours", "Suspend for 30 days"), "bannir", { jours: 30 }), !long && peut("bannir") && punir(T("Bannir pour toujours", "Ban for good"), "bannir", { jours: 36500 }),
      puni && peut(long ? "bannir" : "suspendre") && [T("Lever la sanction", "Lift the penalty"), async function () { if (await essayer(function () { return appel("bannir", { id: p.id, jours: 0 }); })) fini(); }],
      c.patron && [p.role === "modo" ? T("Changer ses droits", "Change their rights") : T("Nommer administrateur", "Make administrator"), function () { droits(p, fini); }],
      c.patron && [T("Supprimer le compte", "Delete the account"), async function () { var m = await demander_texte(F(T("Supprimer le compte de {0} ?", "Delete {0}’s account?"), p.pseudo), T("Tout ce que cette personne a publié part aussi, et c’est définitif. Elle pourra créer un autre compte : pour la bloquer, bannissez-la plutôt. Pour confirmer, écrivez son pseudo.", "Everything this person published goes too, and this can’t be undone. They can create another account: to keep them out, ban them instead. To confirm, type their username."), "", T("Supprimer", "Delete")); if (m && await essayer(function () { return appel("supprimer", { id: p.id, pseudo: m }); })) { bulle(T("C’est fait.", "Done.")); aller("moderation", {}, true); } }, "danger"]];
  }
  function droits(p, fini) { // le fondateur coche ce que la personne a le droit de faire
    var a = (p.droits || "").split(","), er = h("p", { class: "erreur", role: "alert" }), cases = Object.keys(DROITS).map(function (k) { return h("input", { type: "checkbox", value: k, checked: a.indexOf(k) >= 0 }); });
    var envoyer = function (role) { return async function () { var l = cases.filter(function (c) { return c.checked; }).map(function (c) { return c.value; }); if (await essayer(function () { return appel("role", { id: p.id, role: role, droits: l }); }, er)) { d.close(); bulle(T("C’est fait.", "Done.")); fini(); } }; };
    var d = fenetre(F(T("Ce que {0} a le droit de faire", "What {0} is allowed to do"), p.pseudo), [cases.map(function (c) { return h("label", { class: "case" }, c, DROITS[c.value]); }), h("p", { class: "doux petit" }, T("Vous seul pouvez nommer des administrateurs, supprimer un compte et voir l’historique.", "Only you can appoint administrators, delete an account and see the history.")), er,
      h("div", { class: "rang" }, bouton(T("Enregistrer", "Save"), envoyer("modo"), "fort"), bouton(T("Annuler", "Cancel"), function () { d.close(); }), p.role === "modo" && bouton(T("Retirer tous ses droits", "Remove all their rights"), envoyer("membre"), "danger"))]);
  }

  // ---------- suites ----------
  function fil_de(id) { return "d:" + [S.moi.id, id].sort().join(":"); }
  function voir(id) { var d = fenetre("", h("img", { src: fichier_url(id), alt: "", onclick: function () { d.close(); } }), "image"); }
  function enregistrer(nom, texte) { var u = URL.createObjectURL(texte instanceof Blob ? texte : new Blob([texte], { type: "text/plain" })), a = h("a", { href: u, download: nom }); document.body.append(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 5000); }
  function deconnecter() { S.jeton = null; S.moi = null; S.compte = {}; garder("jeton", null); S.avant = []; aller("decouvrir", {}, true); }
  function ligne_groupe(g) { return h("div", { class: "ligne" }, rond(g, 38), h("div", { style: { minWidth: 0 } }, h("b", null, g.nom), g.texte && h("p", { class: "doux petit" }, g.texte.slice(0, 120))), h("div", { class: "pousse rang" }, h("span", { class: "doux petit" }, F(T("Membres : {0}", "Members: {0}"), nombre(g.membres))), bouton(T("Demander à entrer", "Ask to join"), async function (e) { if (!compte_requis()) return; var b = e.currentTarget; if (await essayer(function () { return appel("groupe_entrer", { id: g.id }); })) { b.textContent = T("Demande envoyée", "Request sent"); b.disabled = true; } }))); }
  function recuperer(id, nom, b) { return occupe(b, function () { return essayer(async function () { var q = await fetch(fichier_url(id)); if (!q.ok) throw { code: "introuvable" }; enregistrer(nom, await q.blob()); return true; }); }); }
  function bloc_code(p) {
    var c = p.extra.code, nom = p.extra.nom || "code.txt";
    return h("div", { class: "pile" }, h("p", { class: "avis" }, T("Lisez ce code avant de l’utiliser, et gardez une copie du vôtre. Une mauvaise config peut abîmer l’imprimante.", "Read this code before using it, and keep a copy of yours. A wrong config can damage the printer.")), h("div", { class: "rang" }, h("b", null, nom), h("div", { class: "pousse rang" }, bouton(T("Copier", "Copy"), function () { if (copier(c)) bulle(T("Copié.", "Copied.")); }, "", "code"), bouton(T("Télécharger", "Download"), function () { enregistrer(nom, c); }, "", "piece"))), h("pre", { class: "code-brut" }, c));
  }
  function tableau(lots) { // les réglages en clair, avec le nom qu'ils ont dans APslicer
    var cles = {}, z = Object.keys(lots).map(function (k) { return h("div", null, h("h3", { style: { margin: "10px 0 6px" } }, NOMS[k]), h("div", { class: "reglages" }, h("table", null, h("tbody", null, Object.keys(lots[k]).sort().map(function (c) { var v = lots[k][c], a = h("td", null, c), b = h("td", { class: "texte" }, Array.isArray(v) ? v.join(", ") : v); (cles[c] = cles[c] || []).push([a, b]); return h("tr", null, a, b); }))))); });
    pont("noms", { cles: Object.keys(cles) }).then(function (n) { Object.keys(n || {}).forEach(function (c) { (cles[c] || []).forEach(function (l) { l[0].textContent = n[c].nom; l[0].title = c; if (n[c].unite && /\d$/.test(l[1].textContent)) l[1].append(" " + n[c].unite); }); }); });
    return h("details", { open: true }, h("summary", null, T("Voir tous les réglages", "See all the settings")), z);
  }
  async function appliquer(p, b) {
    var r = await pont("reglages");
    if (!r) return bulle(T("Ouvrez cette page dans APslicer pour essayer ce réglage.", "Open this page in APslicer to try these settings."));
    var autre = r.modele && p.imprimante && r.modele !== p.imprimante, contenu = [h("p", null, T("APslicer ajoute ce réglage à votre liste. Les vôtres ne changent pas.", "APslicer adds these settings to your list. Yours don’t change."))];
    if (autre) contenu.push(h("p", { class: "erreur" }, F(T("Attention : ce réglage est pour {0}, et votre imprimante est {1}.", "Careful: these settings are for {0}, and your printer is {1}."), p.imprimante, r.modele)));
    if (p.modifiee) contenu.push(h("p", null, F(T("L’imprimante de départ est modifiée : {0}", "The original printer is modified: {0}"), p.modifs)));
    if (p.badge === "nouveau") contenu.push(h("p", null, T("Personne n’a encore confirmé ce réglage. Surveillez le début de l’impression.", "Nobody has confirmed these settings yet. Watch the start of the print.")));
    if (!await demander(F(T("Essayer « {0} » ?", "Try “{0}”?"), p.titre), contenu, T("Ajouter à APslicer", "Add to APslicer"))) return;
    await occupe(b, async function () { var a = await pont("appliquer", { nom: p.titre, lots: p.reglages }); bulle(a && a.ok ? T("C’est ajouté et choisi. Si ça marche, revenez cliquer sur « Ça marche chez moi ».", "Added and selected. If it works, come back and click “Works for me”.") : a && a.raison === "incompatible" ? T("Ajouté, mais il ne va pas avec votre imprimante : il n’a pas été choisi.", "Added, but it doesn’t fit your printer: it was not selected.") : T("APslicer n’a pas pu ajouter ce réglage.", "APslicer could not add these settings.")); });
  }
  function juge(p) {
    var agir = function (d) { return async function () { if (await essayer(function () { return appel("juger", Object.assign({ id: p.id }, d)); })) { bulle(T("C’est fait.", "Done.")); await rafraichir(); aller("moderation", {}, true); } }; };
    return h("div", { class: "boite pile" }, h("h2", null, T("Vérifier les preuves", "Check the proof")), h("p", null, p.genre === "config" ? T("Ce code est-il propre et sans danger ?", "Is this code clean and safe?") : T("La photo ou la vidéo montre-t-elle une vraie impression faite avec ces réglages ?", "Does the photo or video show a real print made with these settings?")), h("div", { class: "rang" }, bouton(T("Preuve bonne", "Proof is good"), agir({ avis: "verifie" }), "fort", "ok"), bouton(T("Laisser sans badge", "Leave without badge"), agir({ avis: "visible" })), bouton(T("Refuser", "Refuse"), async function () { var m = await demander_texte(T("Pourquoi ?", "Why?"), T("La personne lira cette phrase.", "The person will read this sentence."), "", T("Refuser", "Refuse")); if (m) agir({ avis: "refuse", motif: m })(); }, "danger")));
  }
  function depot(icone, texte, accepte, recevoir) {
    var b = h("button", { type: "button", class: "depot", onclick: async function (e) { e.preventDefault(); var f = await choisir_fichier(accepte); if (f) recevoir(f); } }, dessin(icone), h("span", { class: "doux" }, texte));
    b.ondragover = function (e) { e.preventDefault(); b.classList.add("dessus"); }; b.ondragleave = function () { b.classList.remove("dessus"); }; b.ondrop = function (e) { e.preventDefault(); b.classList.remove("dessus"); if (e.dataTransfer.files[0]) recevoir(e.dataTransfer.files[0]); };
    return b;
  }
  // le bouton « Publier » reste gris tant qu'il manque une réponse obligatoire, et dit laquelle
  function formulaire(champs, manque, envoyer) {
    var b = h("button", { class: "fort" }, T("Publier", "Publish")), reste = h("span", { class: "doux petit", "aria-live": "polite" }), er = h("p", { class: "erreur", role: "alert" }), av = h("progress", { hidden: true }), occupe_ = false;
    function voir_() { var l = manque().filter(Boolean); b.disabled = occupe_ || l.length > 0; reste.textContent = l.length ? F(T("Il manque : {0}", "Missing: {0}"), l.join(", ").replace(/…/g, "")) : ""; }
    var f = h("form", { class: "pile", oninput: voir_, onchange: voir_, onsubmit: async function (e) {
      e.preventDefault(); voir_(); if (b.disabled) return; occupe_ = true; voir_(); av.hidden = false;
      var q = await essayer(envoyer, er); occupe_ = false; av.hidden = true; voir_(); if (!q) return er.scrollIntoView({ block: "center" });
      bulle(q.etat === "visible" ? T("C’est publié.", "Published.") : T("C’est envoyé. Une personne va vérifier vos preuves.", "Sent. A person will check your proof.")); S.avant.pop(); aller("partage", { id: q.id });
    } }, champs, h("p", { class: "avis" }, T("Ici, tout est gratuit : rien ne se vend et personne ne gagne d’argent. En publiant, vous confirmez que c’est à vous et vous l’offrez à tous, libre de droits.", "Everything here is free: nothing is sold and nobody earns money. By publishing, you confirm it is yours and you give it to everyone, free of rights.")), er, av, h("div", { class: "rang publier" }, b, reste));
    f.addEventListener("fichier", voir_); voir_(); return f;
  }
  // plusieurs photos, ou plusieurs plans : on ajoute, on retire
  function zone_plusieurs(genre, max) {
    var l = [], zone = h("div", { class: "pile" }), er = h("p", { class: "erreur" }), liste = h("div", { class: genre === "photo" ? "galerie" : "pile" }), b = depot(genre === "photo" ? "image" : "piece", genre === "photo" ? T("Cliquez, ou glissez une image", "Click, or drop an image") : T("Cliquez, ou glissez un fichier", "Click, or drop a file"), genre === "photo" ? "image/png,image/jpeg,image/webp" : ".stl,.step,.stp,.obj,.txt,.cfg,.conf", async function (f) {
      var r = await essayer(async function () { if (genre === "photo") return APS_MEDIAS.image(f, { max: 1600, poids: 450000 }); if (f.size > 8e6) throw { code: "fichier_lourd", detail: "8 Mo" }; if (!/\.(stl|step|stp|obj|txt|cfg|conf)$/i.test(f.name)) throw { code: "fichier_type" }; return f; }, er); if (r) { l.push({ blob: r, nom: f.name }); montrer(); }
    });
    function montrer() { b.hidden = l.length >= max; remplir(liste, l.map(function (x) { return h("div", { class: genre === "photo" ? "vignette" : "rang" }, genre === "photo" ? h("img", { src: URL.createObjectURL(x.blob), alt: "" }) : h("span", { class: "coupe" }, x.nom), petit("croix", T("Retirer", "Remove"), function () { l.splice(l.indexOf(x), 1); montrer(); })); })); prevenir(zone); }
    zone.append(liste, b, er);
    return { zone: zone, nombre: function () { return l.length; }, envoyer: async function () { for (var i = 0; i < l.length; i++) if (!l[i].id) l[i].id = (await appel("fichier?genre=" + genre, null, l[i].blob)).id; return l.map(function (x) { return { id: x.id, nom: x.nom }; }); } };
  }
  function prevenir(e) { e.dispatchEvent(new Event("fichier", { bubbles: true })); }
  function zone_photo(genre, forme, preuve, deja) { // preuve : on y cherche les traces d'IA
    var pret = null, id = deja || null, trace = "", zone = h("div"), er = h("p", { class: "erreur" }), b = depot("image", T("Cliquez, ou glissez une image", "Click, or drop an image"), "image/png,image/jpeg,image/webp", async function (f) {
      var r = await essayer(async function () { if (preuve && await APS_MEDIAS.trace_ia(f)) throw { code: "ia" }; return APS_MEDIAS.image(f, forme); }, er); if (r) { trace = preuve ? await APS_MEDIAS.empreinte(r) : ""; pret = r; id = null; prevenir(zone); b.replaceChildren(h("img", { src: URL.createObjectURL(r), alt: "" }), h("span", { class: "petit doux" }, Math.round(r.size / 1000) + " Ko")); }
    });
    if (deja) b.replaceChildren(h("img", { src: fichier_url(deja), alt: "" }));
    zone.append(b, er);
    return { zone: zone, trace: function () { return trace; }, pret: function () { return !!(pret || id); }, envoyer: async function () { if (!id && pret) id = (await appel("fichier?genre=" + genre, null, pret)).id; return id; } };
  }
  function zone_video() {
    var pret = null, id = null, zone = h("div"), er = h("p", { class: "erreur" }), b = depot("video", T("Cliquez, ou glissez une vidéo", "Click, or drop a video"), "video/*", async function (f) {
      pret = null; id = null;
      var d = await APS_MEDIAS.duree(f), debut = 0; if (d < 0) { er.textContent = erreur({ code: "video_illisible" }); return; }
      if (d > 11) { debut = await debut_video(f, d); if (debut === null) return; }
      var av = h("progress", { max: 1, value: 0 }); b.disabled = true; b.replaceChildren(h("span", null, T("Préparation de la vidéo…", "Preparing the video…")), av);
      var r = await essayer(async function () { if (await APS_MEDIAS.trace_ia(f)) throw { code: "ia" }; return APS_MEDIAS.video(f, debut, function (x) { av.value = x; }); }, er); b.disabled = false;
      if (r) { pret = r; b.replaceChildren(h("video", { src: URL.createObjectURL(r), muted: true, autoplay: true, loop: true, playsinline: true }), h("span", { class: "petit doux" }, (r.size / 1e6).toLocaleString(APS_REGION, { maximumFractionDigits: 1 }) + " Mo")); } else b.replaceChildren(dessin("video"), h("span", { class: "doux" }, T("Cliquez, ou glissez une vidéo", "Click, or drop a video")));
    });
    zone.append(b, er);
    return { zone: zone, pret: function () { return !!(pret || id); }, envoyer: async function () { if (!id && pret) id = (await appel("fichier?genre=video", null, pret)).id; return id; } };
  }
  function debut_video(f, duree) { // laquelle des secondes garder
    return new Promise(function (ok) { var v = h("video", { src: URL.createObjectURL(f), muted: true, playsinline: true, style: { maxWidth: "100%", maxHeight: "45vh" } }), i = h("input", { type: "range", min: 0, max: Math.max(0, duree - 10), step: 0.1, value: 0, "aria-label": T("Début", "Start"), oninput: function () { v.currentTime = Number(i.value); } }), r = null, d = fenetre(T("Choisissez le début des 10 secondes", "Choose where the 10 seconds start"), [v, i, h("div", { class: "rang" }, bouton(T("Garder ces 10 secondes", "Keep these 10 seconds"), function () { r = Number(i.value); d.close(); }, "fort"), bouton(T("Annuler", "Cancel"), function () { d.close(); }))]); d.addEventListener("close", function () { URL.revokeObjectURL(v.src); ok(r); }); });
  }
  function montrer_code(code, pseudo) {
    return new Promise(function (ok) { var k = h("input", { type: "checkbox", onchange: function () { b.disabled = !k.checked; } }), b = bouton(T("Continuer", "Continue"), function () { d.close(); }, "fort", null, { disabled: true }), d = fenetre(T("Gardez votre code de secours", "Keep your recovery code"), [h("p", null, T("Si vous oubliez votre mot de passe, seul ce code permet de revenir. Il ne sera plus jamais montré.", "If you forget your password, only this code lets you back in. It will never be shown again.")), h("div", { class: "code long" }, code), h("div", null, bouton(T("L’enregistrer dans un fichier", "Save it to a file"), function () { enregistrer("APslicer_code_de_secours_" + pseudo + ".txt", "APslicer\n" + pseudo + "\n" + code + "\n"); })), h("label", { class: "case" }, k, T("Je l’ai mis à l’abri", "I have put it somewhere safe")), h("div", null, b)]); d.addEventListener("cancel", function (e) { e.preventDefault(); }); d.addEventListener("close", ok); });
  }
  function accord() { return h("p", { class: "doux petit" }, T("En continuant, vous acceptez les règles et vous avez 15 ans ou plus, ou l’accord d’un parent.", "By continuing, you accept the rules and you are 15 or older, or have a parent’s permission."), " ", h("button", { type: "button", class: "lien", onclick: regles }, T("Les règles", "The rules"))); }
  // un autre compte : sa page s'ouvre dans le navigateur, on dit oui, et APslicer reprend tout seul
  var PORTES = { google: "Google", github: "GitHub", discord: "Discord" };
  async function par_porte(nom, reussi) {
    var b64 = function (o) { return btoa(String.fromCharCode.apply(null, new Uint8Array(o))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }, verif = b64(hasard(48)), defi = b64(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verif)));
    var p = await pont("connexion_port"); if (!p || !p.port) return bulle(erreur({ code: "porte_panne" }));
    var q = await essayer(function () { return appel("porte_ouvrir", { nom: nom, port: p.port, defi: defi }); }); if (!q) return pont("connexion_fin");
    var fini = false, er = h("p", { class: "erreur", role: "alert" }), corps = h("div", { class: "pile" }, h("p", null, T("Votre navigateur s’ouvre. Choisissez votre compte, puis revenez ici.", "Your browser opens. Choose your account, then come back here.")), h("progress", null), h("div", null, bouton(T("Annuler", "Cancel"), function () { d.close(); }))), d = fenetre(F(T("Continuer avec {0}", "Continue with {0}"), PORTES[nom]), [corps, er]);
    d.addEventListener("close", function () { if (!fini) { fini = true; pont("connexion_fin"); } });
    var v = await pont("connexion", { url: q.url, texte: T("C’est bon. Vous pouvez revenir dans APslicer.", "All good. You can go back to APslicer.") }); if (fini) return; setTimeout(function () { pont("connexion_fin"); }, 1500);
    if (!v || !v.code || v.etat !== q.etat) { corps.replaceChildren(h("div", null, bouton(T("Fermer", "Close"), function () { d.close(); }))); er.textContent = erreur({ code: "porte_refusee" }); return; }
    var code;
    while (!fini) {
      var e = {}, r = await appel("porte_entrer", { ticket: q.ticket, reponse: v.code, verif: verif, code: code }).catch(function (x) { e = x; });
      if (r && r.jeton) { fini = true; d.close(); return reussi(r.jeton); }
      if (r && r.nouveau) {
        var ps = h("input", { maxlength: 24, autocapitalize: "off", spellcheck: "false" });
        remplir(corps, h("form", { class: "pile", onsubmit: async function (ev) { ev.preventDefault(); await occupe(ev.submitter, async function () { var f = await essayer(function () { return appel("porte_finir", { ticket: q.ticket, pseudo: ps.value.trim(), accord: true }); }, er); if (f) { fini = true; d.close(); reussi(f.jeton); } }); } }, champ(T("Choisissez votre pseudo", "Choose your username"), ps, { oblige: true }), accord(), h("div", null, h("button", { class: "fort" }, T("Créer mon compte", "Create my account"))))); ps.focus(); return;
      }
      if (!r) er.textContent = erreur(e);
      if (!r && e.code !== "code_double") return corps.replaceChildren(h("div", null, bouton(T("Fermer", "Close"), function () { d.close(); })));
      code = await demander_texte(T("Code de votre application", "Code from your app"), T("Ouvrez votre application de codes et recopiez les 6 chiffres.", "Open your code app and copy the 6 digits."), "", T("Entrer", "Enter")); if (!code) return d.close();
    }
  }
  async function activer_double() {
    var r = await essayer(function () { return appel("double_preparer"); }); if (!r) return;
    var i = h("input", { inputmode: "numeric", autocomplete: "one-time-code", maxlength: 7, "aria-label": T("Code à 6 chiffres", "6-digit code") }), er = h("p", { class: "erreur", role: "alert" }), d = fenetre(T("Double vérification", "Two-step verification"), h("form", { class: "pile", onsubmit: async function (e) { e.preventDefault(); if (await essayer(function () { return appel("double_activer", { cle: r.cle, code: i.value }); }, er)) { S.moi.double = true; d.close(); bulle(T("La double vérification est active.", "Two-step verification is on.")); await rafraichir(); aller(S.compte.chef ? "moderation" : "reglages", {}, true); } } }, h("p", null, T("1. Dans votre application de codes, choisissez « Ajouter », puis « Saisir une clé ».", "1. In your code app, choose “Add”, then “Enter a key”.")), h("p", null, T("2. Recopiez cette clé :", "2. Copy this key:")), h("div", { class: "code long" }, r.cle.replace(/(.{4})(?=.)/g, "$1 ")), h("p", null, T("3. Écrivez le code à 6 chiffres qui s’affiche.", "3. Type the 6-digit code it shows.")), i, er, h("div", { class: "rang" }, h("button", { class: "fort" }, T("Activer", "Turn on")), bouton(T("Annuler", "Cancel"), function () { d.close(); }))));
  }
  function regles() {
    var d = fenetre(T("Les règles de la communauté", "The community rules"), [h("ul", { style: { margin: 0, paddingLeft: "20px" } }, [T("On parle d’APslicer et d’impression 3D. Pour le reste, il y a le Discord.", "We talk about APslicer and 3D printing. For the rest, there is the Discord."), T("Tout est gratuit et libre de droits. Rien ne se vend, et personne ne gagne d’argent ici.", "Everything is free, and free of rights. Nothing is sold, and nobody earns money here."), T("On reste poli. Insultes, haine et harcèlement sont interdits.", "We stay polite. Insults, hate and harassment are forbidden."), T("Aucun contenu sexuel.", "No sexual content."), T("Les preuves sont de vraies photos et vidéos de vos impressions.", "Proof means real photos and videos of your prints."), T("Aucune arnaque, aucun fichier dangereux, aucune demande de mot de passe.", "No scams, no dangerous files, no asking for passwords."), T("Un robot avec IA aide à traiter les signalements. Il peut avertir ou suspendre 7 jours, et un administrateur peut corriger sa décision.", "An AI bot helps handle reports. It can warn or suspend for 7 days, and an administrator can correct its decision.")].map(function (x) { return h("li", null, x); })), h("h3", null, T("Votre sécurité", "Your safety")), h("p", null, T("Un robot regarde les images, les textes publics et les sites cités. Nous notons le pays et le système de vos connexions, jamais votre adresse, pour vous prévenir si quelqu’un entre dans votre compte.", "A bot checks images, public texts and the sites mentioned. We note the country and system of your logins, never your address, to warn you if someone gets into your account.")), h("h3", null, T("Vos données", "Your data")), h("p", null, T("Nous gardons votre pseudo, ce que vous publiez et vos messages. Pas d’adresse mail, pas de publicité, pas de suivi. Les messages ne sont pas chiffrés de bout en bout : un robot les filtre à l’envoi, et un modérateur ne lit que ceux qui sont signalés. Vous pouvez tout télécharger ou tout effacer depuis votre profil.", "We keep your username, what you publish and your messages. No email address, no ads, no tracking. Messages are not end-to-end encrypted: a bot filters them when sent, and a moderator only reads those that are reported. You can download or erase everything from your profile.")), h("div", null, bouton(T("J’ai compris", "Got it"), function () { d.close(); }, "fort"))]);
  }
  async function fiche_groupe(g, fini) {
    var amis = g ? null : cocher_amis(((await appel("amis").catch(function () {})) || { amis: [] }).amis);
    var n = h("input", { value: g ? g.nom : "", maxlength: 60 }), te = h("textarea", { value: g ? g.texte : "", maxlength: 400 }), pu = h("input", { type: "checkbox", checked: !!(g && g.public) }), ec = h("input", { type: "checkbox", checked: !!(g && g.ecrire === "chefs") }), non = g ? g.interdits.split(",") : [], envois = [["images", T("Photos et GIF", "Photos and GIFs")], ["fichiers", T("Fichiers", "Files")], ["liens", T("Liens", "Links")], ["emojis", T("Émojis", "Emojis")], ["inviter", T("Invitations à d’autres personnes", "Invitations to other people")]].map(function (c) { return [h("input", { type: "checkbox", value: c[0], checked: non.indexOf(c[0]) < 0 }), c[1]]; }), ph = zone_photo("avatar", { l: 400, h: 400, poids: 200000 }, false, g && g.photo), er = h("p", { class: "erreur", role: "alert" });
    var d = fenetre(g ? T("Paramètres du groupe", "Group settings") : T("Nouveau groupe", "New group"), h("form", { class: "pile", onsubmit: async function (e) { e.preventDefault(); var b = e.submitter; await occupe(b, async function () { var r = await essayer(async function () { var v = { nom: n.value, texte: te.value, public: pu.checked, ecrire: ec.checked ? "chefs" : "tous" }, p = await ph.envoyer(); if (p && (!g || p !== g.photo)) v.photo = p; v.interdits = envois.filter(function (c) { return !c[0].checked; }).map(function (c) { return c[0].value; }); if (g) v.id = g.id; return appel(g ? "groupe_modifier" : "groupe_creer", v); }, er); if (r) { if (amis && amis.choisis().length) await envoyer_invitations(r.id, amis.choisis()); d.close(); fini(r.id || g.id); } }); } }, champ(T("Nom", "Name"), n, { oblige: true }), champ(T("De quoi parle-t-on ?", "What is it about?"), te), amis && h("fieldset", { class: "boite pile" }, h("legend", null, h("b", null, T("Inviter des amis", "Invite friends"))), amis.zone), champ(T("Photo", "Photo"), ph.zone), h("label", { class: "case" }, pu, T("Le groupe se trouve dans la recherche. Chacun peut demander à entrer.", "The group can be found in search. Anyone can ask to join.")), h("label", { class: "case" }, ec, T("Seuls les administrateurs et les modérateurs peuvent écrire.", "Only administrators and moderators can write.")), h("fieldset", { class: "boite pile" }, h("legend", null, h("b", null, T("Les membres peuvent envoyer", "Members can send"))), envois.map(function (c) { return h("label", { class: "case" }, c[0], c[1]); })), er, h("div", { class: "rang" }, h("button", { class: "fort" }, g ? T("Enregistrer", "Save") : T("Créer le groupe", "Create the group")), bouton(T("Annuler", "Cancel"), function () { d.close(); }))));
  }
  async function membres(id) {
    var r = await essayer(async function () { var l = await Promise.all([appel("groupe", { id: id }), appel("amis")]); l[0].amis = l[1].amis; return l[0]; }); if (!r) return;
    var RANG = { fondateur: 3, admin: 2, modo: 1, membre: 0 }, mien = RANG[r.role] || 0, chef = mien > 0, d, NOM = { fondateur: T("Fondateur", "Founder"), admin: T("Administrateur", "Administrator"), modo: T("Modérateur", "Moderator"), membre: T("Membre", "Member"), invite: T("Invité", "Invited"), demande: T("Demande à entrer", "Asks to join"), banni: T("Banni", "Banned") }, refaire = function () { d.close(); membres(id); };
    var agir = function (p, a) { return async function () { if (await essayer(function () { return appel("groupe_membre", { groupe: id, id: p.id, action: a }); })) refaire(); }; }, dedans = r.membres.map(function (p) { return p.id; }), a_inviter = r.amis.filter(function (p) { return dedans.indexOf(p.id) < 0; });
    var PEUT = { fondateur: T("Peut tout faire : nommer les administrateurs, donner ou supprimer le groupe.", "Can do everything: appoint administrators, hand over or delete the group."), admin: T("Nomme les modérateurs et choisit les règles du groupe.", "Appoints moderators and chooses the group rules."), modo: T("Invite, accepte, retire ou bannit un membre, et supprime des messages.", "Invites, accepts, removes or bans members, and deletes messages."), membre: T("Écrit et partage, selon les règles du groupe.", "Writes and shares, according to the group rules.") };
    d = fenetre(r.groupe.nom, [r.groupe.texte && h("p", { class: "doux" }, r.groupe.texte), h("div", null, r.membres.map(function (p) { var lui = RANG[p.role], role = lui !== undefined, droit = p.id !== S.moi.id && mien > (role ? lui : -1) && mien > 0; return h("div", { class: "ligne" }, rond(p, 34), h("div", null, h("b", null, p.pseudo), h("p", { class: "doux petit" }, NOM[p.role])), h("div", { class: "pousse rang" }, droit && p.role === "demande" && bouton(T("Accepter", "Accept"), agir(p, "accepter"), "fort"), droit && petit("points", T("Plus d’options", "More options"), function (e) { var z = e.currentTarget; menu_dans(d, z, [role && mien === 3 && lui !== 2 && [T("Nommer administrateur", "Make administrator"), agir(p, "admin")], role && mien >= 2 && lui !== 1 && [T("Nommer modérateur", "Make moderator"), agir(p, "modo")], role && mien >= 2 && lui > 0 && [T("Remettre simple membre", "Make a simple member"), agir(p, "membre")],
      role && mien === 3 && [T("Donner le groupe", "Hand over the group"), async function () { if (await demander(F(T("Donner le groupe à {0} ?", "Hand the group over to {0}?"), p.pseudo), T("Cette personne devient fondateur, et vous devenez administrateur.", "This person becomes founder, and you become administrator."), T("Donner le groupe", "Hand over the group"), true)) agir(p, "ceder")(); }, "danger"], p.role === "banni" ? [T("Lever le bannissement", "Lift the ban"), agir(p, "pardonner")] : [T("Retirer du groupe", "Remove from the group"), agir(p, "expulser"), "danger"], p.role !== "banni" && [T("Bannir du groupe", "Ban from the group"), agir(p, "bannir"), "danger"]]); }))); })),
      h("details", null, h("summary", null, T("Qui peut faire quoi", "Who can do what")), h("dl", null, Object.keys(PEUT).map(function (k) { return [h("dt", null, NOM[k]), h("dd", null, PEUT[k])]; }))),
      (chef || (r.role === "membre" && r.groupe.interdits.split(",").indexOf("inviter") < 0)) && h("div", null, bouton(T("Inviter des amis", "Invite friends"), function () { d.close(); inviter(id); }, "", "plus")),
      h("div", { class: "rang" }, bouton(T("Fermer", "Close"), function () { d.close(); }, "fort"), mien >= 2 && bouton(T("Paramètres du groupe", "Group settings"), function () { d.close(); fiche_groupe(r.groupe, function () { aller("messages", { fil: "g:" + id }, true); }); }), mien < 2 && bouton(T("Signaler", "Report"), function () { d.close(); signaler("groupe", id); }), mien === 3 && bouton(T("Supprimer le groupe", "Delete the group"), async function () { d.close(); if (await demander(T("Supprimer le groupe", "Delete the group"), T("Tous ses messages partent aussi. C’est définitif.", "All its messages go too. This can’t be undone."), T("Supprimer", "Delete"), true) && await essayer(function () { return appel("groupe_modifier", { id: id, supprimer: true }); })) aller("messages", {}, true); }, "danger"), bouton(T("Quitter le groupe", "Leave the group"), function () { d.close(); quitter(id); }, "danger"))]);
  }
  function menu_dans(d, b, l) { menu(b, l); d.append(document.querySelector("body > .menu")); } // au-dessus de la fenêtre ouverte
  function apparence() {
    var r = document.documentElement, th = lire("theme") || "auto", clair = th === "clair" || (th === "auto" && params.get("theme") === "clair");
    r.classList.toggle("clair", clair); r.classList.toggle("dyslexie", params.get("dyslexie") === "1"); r.style.setProperty("--t", (Number(lire("taille")) || 14) + "px"); r.style.colorScheme = clair ? "light" : "dark";
    // sur fond clair, la couleur choisie est foncée juste assez pour se lire
    var a = getComputedStyle(r).getPropertyValue("--aps").trim(), c = [1, 3, 5].map(function (i) { return parseInt(a.substr(i, 2), 16); }), lum = function (v) { var l = v.map(function (x) { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2]; }, f = c;
    for (var k = 1; k > 0 && 1.05 / (lum(f) + 0.05) < 5; k -= 0.04) f = c.map(function (x) { return x * k; });
    r.style.setProperty("--aps-fonce", "rgb(" + f.map(Math.round).join(",") + ")");
    var e = c; for (var j = 0; j < 1 && (lum(e) + 0.05) / (lum([42, 42, 42]) + 0.05) < 4.6; j += 0.04) e = c.map(function (x) { return x + (255 - x) * j; });
    r.style.setProperty("--aps-clair", "rgb(" + e.map(Math.round).join(",") + ")");
  }

  async function demarrer() {
    S.avant = []; S.ici = null;
    var force = window.APS_SERVEUR_ESSAI, p;
    try { p = force ? { etat: "fermee" } : await (await fetch(PORTE)).json(); } catch (e) { if (!S.essai) return aller("panne", {}, true); p = { etat: "fermee" }; }
    S.serveur_essai = force || ESSAI; S.serveur = p.etat !== "fermee" && /^https:\/\//.test(p.serveur || "") ? p.serveur : S.essai ? S.serveur_essai : null;
    pont("etat", { ouverte: !!S.serveur });
    if (!S.serveur) return aller("fermee", {}, true);
    if (S.jeton) await rafraichir();
    var o = new URLSearchParams(location.hash.slice(1)); // « #partager=tout » : bouton « Partager » d'APslicer
    o.get("partager") ? aller("partager", { quoi: o.get("partager") }, true) : aller("decouvrir", {}, true);
  }
  window.apsPartager = function (quoi) { if (S.serveur) aller("partager", { quoi: quoi }); };
  document.addEventListener("visibilitychange", function () { if (!document.hidden) rafraichir(); });
  setInterval(function () { if (!document.hidden) rafraichir(); }, 120000);
  apparence(); demarrer();
})();
