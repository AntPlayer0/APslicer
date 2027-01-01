// APslicer : la porte d'entrée de la communauté.
// Le logiciel demande ici, une fois au lancement, quel serveur est en service. L'adresse du serveur n'est donc jamais écrite
// dans le logiciel : pour déménager, on copie les données ailleurs, puis on change une ligne de la table « porte ».
// Aucune page d'administration : rien à pirater. Les valeurs se changent depuis le compte Cloudflare.
const ETATS = new Set(["fermee", "ouverte", "lecture"]); // lecture : le serveur est en panne, on lit la copie

export function reponse_porte(lignes) {
  const v = Object.fromEntries(lignes.map((l) => [l.cle, l.valeur]));
  let etat = ETATS.has(v.etat) ? v.etat : "fermee";
  const adresse = (texte) => {
    try {
      const u = new URL(texte);
      return u.protocol === "https:" && !u.username && !u.password ? u.origin : null;
    } catch {
      return null;
    }
  };
  const serveur = etat === "fermee" ? null : adresse(etat === "lecture" ? v.copie : v.serveur);
  if (serveur === null) etat = "fermee"; // jamais « ouverte » sans adresse sûre
  return { version: 1, etat, serveur };
}

export default {
  async fetch(request, env) {
    const entetes = {
      "content-type": "application/json; charset=utf-8",
      "access-control-allow-origin": "*", // la page de la communauté est un fichier local
      "x-content-type-options": "nosniff",
      "content-security-policy": "default-src 'none'",
    };
    if (new URL(request.url).pathname !== "/v1/porte") return new Response("{}", { status: 404, headers: entetes });
    if (request.method !== "GET" && request.method !== "HEAD")
      return new Response("{}", { status: 405, headers: { ...entetes, allow: "GET, HEAD" } });
    try {
      const { results } = await env.BASE.prepare("SELECT cle, valeur FROM porte").all();
      return Response.json(reponse_porte(results), { headers: { ...entetes, "cache-control": "public, max-age=60" } });
    } catch (e) {
      console.error(JSON.stringify({ message: "base illisible", erreur: String(e) }));
      return new Response("{}", { status: 503, headers: { ...entetes, "cache-control": "no-store" } });
    }
  },
};
