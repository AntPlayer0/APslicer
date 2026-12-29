/* APslicer : panneaux réglables de l'onglet Appareil.
   - bandeau(el, cle, titre) : le bandeau au-dessus de la page d'une imprimante. Toute la ligne du titre le cache ou le montre ; son bord du bas se
     tire pour changer sa hauteur.
   - plier(zone) : chaque partie de la fiche se ferme et s'ouvre de la même façon, en cliquant n'importe où sur sa ligne de titre.
   - cote(el, cle) : la fiche à droite du mur. Son bord gauche se tire pour changer sa largeur ; le contenu se met sur 2 colonnes quand il y a la place.
   Double-clic sur un bord : taille automatique. Le choix est gardé sur cet ordinateur. */
var APSPanneau = (function () {
  var T = apsTexte({ cacher: "Cacher le panneau", montrer: "Afficher le panneau", tirer: "Tirer pour changer la taille, double-clic pour la taille automatique" },
                   { cacher: "Hide the panel", montrer: "Show the panel", tirer: "Drag to change the size, double-click for the automatic size" });
  var st = document.createElement("style");
  st.textContent =
    ".aps-bandeau { overflow: auto; box-sizing: border-box; }" +
    ".aps-bandeau.replie { display: none !important; }" +
    ".aps-bandeau, .aps-bandeau .aps-fil { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; }" +
    ".aps-bandeau .aps-fil, .aps-bandeau .aps-fil-t, .aps-bandeau .aps-fil-ligne { margin: 0; }" +
    ".aps-bandeau .aps-fil > .aps-fil-aide { display: none; }" + // l'explication reste dans la fiche
    ".aps-bandeau .aps-fil-t { display: none; }" + // déjà dans la ligne de titre
    ".aps-titre { display: flex; align-items: center; justify-content: space-between; gap: 10px; cursor: pointer; user-select: none; border-radius: 5px; }" +
    ".aps-titre:hover { background: rgba(255,255,255,.08); } .aps-titre:focus-visible { outline: 2px solid var(--aps-clair, #E8590C); outline-offset: -2px; }" +
    ".aps-titre svg { width: 14px; height: 8px; margin: 0 8px; flex: 0 0 auto; transition: transform .15s; } .aps-titre[aria-expanded=true] svg { transform: rotate(180deg); }" +
    ".aps-entete { flex: none; padding: 5px 2px 5px 10px; font-size: 13px; font-weight: 600; background: #333; color: #eee; border-radius: 0; }" +
    ".aps-bord { flex: 0 0 auto; height: 7px; background: #2a2a2a; border-bottom: 1px solid #444; cursor: ns-resize; touch-action: none; }" +
    "#murFiche .aps-titre { margin: 0 -6px 4px; padding: 5px 0 5px 6px; } .aps-plie > :not(.aps-titre) { display: none !important; }" +
    ".aps-cote { flex: 0 0 8px; cursor: ew-resize; touch-action: none; background: #26292e; border-left: 1px solid #34373d; }" +
    ".aps-bord:hover, .aps-cote:hover, .aps-tire { background: var(--aps, #E8590C) !important; }";
  document.head.appendChild(st);
  function lire(c) { try { return JSON.parse(localStorage.getItem("aps_panneau_" + c)) || {}; } catch (e) { return {}; } }
  function garder(c, v) { try { localStorage.setItem("aps_panneau_" + c, JSON.stringify(v)); } catch (e) {} }

  // Ligne de titre cliquable partout, avec un « V » à droite (vers le bas : ouvrir, vers le haut : fermer)
  function titrer(h, ouvert, change) {
    h.classList.add("aps-titre"); h.tabIndex = 0; h.setAttribute("role", "button");
    h.insertAdjacentHTML("beforeend", '<svg viewBox="0 0 14 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 1.5 7 6.5l5-5"/></svg>');
    function montrer(o) { h.setAttribute("aria-expanded", o ? "true" : "false"); h.title = o ? T.cacher : T.montrer; }
    h.onclick = function (e) { e.stopPropagation(); change(); if (e.detail) h.blur(); };
    h.onkeydown = function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); change(); } };
    montrer(ouvert); return montrer;
  }
  function plier(zone) {
    var v = lire("parties");
    Array.prototype.forEach.call(zone.querySelectorAll(".blocFiche > .sousTitre, .aps-fil > .aps-fil-t"), function (h) {
      var bloc = h.parentNode, c = h.textContent;
      if (h.classList.contains("aps-titre")) return;
      var montrer = titrer(h, !v[c], function () { if (v[c]) delete v[c]; else v[c] = 1; bloc.classList.toggle("aps-plie", !!v[c]); montrer(!v[c]); garder("parties", v); });
      bloc.classList.toggle("aps-plie", !!v[c]);
    });
  }

  // La capture du pointeur suit la souris même au-dessus de la page de l'imprimante (iframe)
  function tirer(poignee, debut, pendant, fin) {
    poignee.addEventListener("pointerdown", function (e) {
      if (e.button || e.target !== poignee) return;
      var d = debut(); if (d == null) return;
      e.preventDefault(); poignee.setPointerCapture(e.pointerId); poignee.classList.add("aps-tire");
      var x = e.clientX, y = e.clientY;
      function bouge(ev) { pendant(d, ev.clientX - x, ev.clientY - y); }
      function lache() { poignee.removeEventListener("pointermove", bouge); poignee.classList.remove("aps-tire"); fin(); }
      poignee.addEventListener("pointermove", bouge);
      poignee.addEventListener("lostpointercapture", lache, { once: true });
    });
  }

  function bandeau(el, cle, titre) {
    var v = lire(cle), b = document.createElement("div"), h = document.createElement("div");
    el.classList.add("aps-bandeau"); b.className = "aps-bord"; b.title = T.tirer; h.className = "aps-entete"; h.textContent = titre;
    el.parentNode.insertBefore(h, el); el.parentNode.insertBefore(b, el.nextSibling);
    var montrer = titrer(h, !v.ferme, function () { v.ferme = !v.ferme; appliquer(); garder(cle, v); }), vu = true;
    function appliquer() {
      el.classList.toggle("replie", !!v.ferme); b.style.display = v.ferme || !vu ? "none" : "";
      el.style.maxHeight = v.h ? v.h + "px" : "45vh"; montrer(!v.ferme);
    }
    tirer(b, function () { return el.offsetHeight; }, function (h0, dx, dy) {
      var n = h0 + dy; if (n >= el.scrollHeight) delete v.h; else v.h = Math.max(24, Math.round(n));
      appliquer();
    }, function () { garder(cle, v); });
    b.ondblclick = function () { delete v.h; appliquer(); garder(cle, v); };
    appliquer();
    return { voir: function (oui) { vu = oui; el.style.display = h.style.display = oui ? "" : "none"; appliquer(); } };
  }

  function cote(el, cle) {
    var v = lire(cle), b = document.createElement("div");
    b.className = "aps-cote"; b.title = T.tirer; el.parentNode.insertBefore(b, el); el.style.boxSizing = "border-box";
    function appliquer() { el.style.width = v.l ? "clamp(280px, " + v.l + "vw, 75vw)" : ""; } // en part de l'écran : suit la fenêtre
    tirer(b, function () { return el.offsetWidth; }, function (l, dx) { v.l = Math.round((l - dx) / window.innerWidth * 1000) / 10; appliquer(); }, function () { garder(cle, v); });
    b.ondblclick = function () { delete v.l; appliquer(); garder(cle, v); };
    appliquer();
    return { voir: function (oui) { b.style.display = oui ? "" : "none"; } };
  }
  return { bandeau: bandeau, cote: cote, plier: plier };
})();
