// Une fausse base D1 et un faux KV, sur SQLite, pour essayer le serveur sans Cloudflare (node >= 22.5)
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";
export function env_local(chemin = ":memory:") {
  const db = new DatabaseSync(chemin);
  db.exec(readFileSync(new URL("./schema.sql", import.meta.url), "utf8"));
  const prep = (sql, v = []) => {
    const lance = (mode) => {
      const s = db.prepare(sql);
      // « ?1 » répété : SQLite attend un seul paramètre, comme D1
      if (mode === "first") return s.get(...v) ?? null;
      if (/^\s*(select|with)|returning/i.test(sql)) return { results: s.all(...v), meta: { changes: 0 } };
      return { results: [], meta: { changes: Number(s.run(...v).changes) } };
    };
    return { bind: (...n) => { if (n.length > 100) throw new Error("trop de paramètres pour D1"); if (n.some((y) => y === undefined || typeof y === "boolean")) throw new Error("type refusé par D1 : " + sql); return prep(sql, n); }, first: async () => lance("first"), all: async () => lance("all"), run: async () => lance("run"), lance };
  };
  const kv = new Map();
  return { db, kv, GRAIN: "essai", CODE_ESSAI: "code-essai",
    BASE: { prepare: (s) => prep(s), batch: async (l) => { db.exec("BEGIN"); try { const r = l.map((s) => s.lance("all")); db.exec("COMMIT"); return r; } catch (e) { db.exec("ROLLBACK"); throw e; } } },
    FICHIERS: { get: async (k) => (kv.has(k) ? new Uint8Array(kv.get(k).v).buffer : null), put: async (k, v, o) => void kv.set(k, { v, o }), getWithMetadata: async (k) => { const r = kv.get(k); return r ? { value: new Uint8Array(r.v).buffer, metadata: r.o.metadata } : { value: null, metadata: null }; }, delete: async (k) => void kv.delete(k) } };
}
