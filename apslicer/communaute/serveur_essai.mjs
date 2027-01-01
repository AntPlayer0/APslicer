// Serveur d'essai sur cet ordinateur, sans Cloudflare : node serveur_essai.mjs [port]. POST /sql et /resultat : seulement pour les essais.
import http from "node:http";
import serveur from "./worker.js";
import { env_local } from "./base_locale.mjs";
const env = env_local();
http.createServer(async (q, r) => {
  const l = [];
  for await (const c of q) l.push(c);
  const corps = Buffer.concat(l);
  if (q.url === "/sql" || q.url === "/resultat") {
    let t = "ok";
    if (q.url === "/sql") try { env.db.exec(corps.toString()); } catch (e) { t = String(e); } else console.log("RESULTAT " + corps);
    r.writeHead(200, { "access-control-allow-origin": "*" }); return r.end(t);
  }
  const a = await serveur.fetch(new Request("http://essai" + q.url, { method: q.method, headers: { ...q.headers, "cf-connecting-ip": String(Math.random()) }, body: ["GET", "HEAD", "OPTIONS"].includes(q.method) ? undefined : corps }), env);
  r.writeHead(a.status, Object.fromEntries(a.headers)); r.end(Buffer.from(await a.arrayBuffer()));
}).listen(Number(process.argv[2]) || 8799, "127.0.0.1");
