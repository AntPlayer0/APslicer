import assert from "node:assert/strict";
import { test } from "node:test";
import porte, { reponse_porte } from "./worker.js";
const L = (o) => Object.entries(o).map(([cle, valeur]) => ({ cle, valeur }));
const env = (o) => ({ BASE: { prepare: () => ({ all: async () => { if (!o) throw new Error("x"); return { results: L(o) }; } }) } });
const va = (chemin, o, method = "GET") => porte.fetch(new Request("https://p.test" + chemin, { method }), env(o));

test("fermée par défaut, et sans adresse sûre", () => {
  const f = { version: 1, etat: "fermee", serveur: null };
  for (const o of [{}, { etat: "bidon", serveur: "https://a.fr" }, { etat: "ouverte" }, { etat: "ouverte", serveur: "http://a.fr" },
    { etat: "ouverte", serveur: "https://moi:secret@a.fr" }, { etat: "fermee", serveur: "https://a.fr" }, { etat: "lecture", serveur: "https://a.fr" }])
    assert.deepEqual(reponse_porte(L(o)), f);
});
test("déménager = changer une ligne", () => {
  assert.equal(reponse_porte(L({ etat: "ouverte", serveur: "https://ancien.fr/x" })).serveur, "https://ancien.fr");
  assert.equal(reponse_porte(L({ etat: "ouverte", serveur: "https://nouveau.fr" })).serveur, "https://nouveau.fr");
});
test("panne : on lit la copie", () =>
  assert.deepEqual(reponse_porte(L({ etat: "lecture", serveur: "https://a.fr", copie: "https://b.fr" })), { version: 1, etat: "lecture", serveur: "https://b.fr" }));
test("réponses", async () => {
  assert.equal((await va("/", {})).status, 404);
  assert.equal((await va("/v1/porte", {}, "POST")).status, 405);
  assert.equal((await va("/v1/porte", null)).status, 503);
  const r = await va("/v1/porte", { etat: "fermee" });
  assert.equal(r.status, 200); assert.equal((await r.json()).etat, "fermee");
});
