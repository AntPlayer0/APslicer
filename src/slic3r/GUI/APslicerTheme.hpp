#pragma once

#include <cmath>
// APslicer : couleur principale choisie par l'utilisateur (Préférences > Apparence).
// Toutes les teintes d'accent de l'interface (boutons, survols, icônes, vue 3D) viennent d'ici.
// La couleur est lue au démarrage (GUI_App) ; un changement s'applique au prochain lancement.

#include <algorithm>
#include <cstdio>
#include <string>

#include <wx/colour.h>
#include <wx/stattext.h>
#include <wx/window.h>

#include "libslic3r/Color.hpp"

namespace aptheme {

// Couleur par défaut d'APslicer.
inline const char* default_hex() { return "#E8590C"; }

// Augmente à chaque changement de couleurs : les caches d'icônes (BitmapCache) se vident alors d'eux-mêmes,
// pour que les cases à cocher, interrupteurs et icônes prennent la nouvelle couleur sans redémarrer.
inline int& generation()
{
    static int g = 0;
    return g;
}

struct Palette
{
    int         r = 232, g = 89, b = 12;
    std::string hex = "#E8590C";
    std::string shade[9]; // 0 accent, 1 foncé (mode sombre), 2 appuyé, 3 survol, 4..8 de plus en plus clair
};

inline std::string mix_hex(int r, int g, int b, int tr, int tg, int tb, double t)
{
    char buf[8];
    auto m = [t](int a, int c) { return std::clamp(int(a * (1.0 - t) + c * t + 0.5), 0, 255); };
    std::snprintf(buf, sizeof(buf), "#%02X%02X%02X", m(r, tr), m(g, tg), m(b, tb));
    return buf;
}

inline Palette& palette()
{
    static Palette p = [] {
        Palette q;
        q.shade[0] = q.hex;
        return q;
    }();
    return p;
}

// Choisit la couleur (format "#RRGGBB"). Une valeur invalide est ignorée.
inline void set_accent(const std::string& hex)
{
    unsigned r = 0, g = 0, b = 0;
    if (hex.size() != 7 || hex[0] != '#' || std::sscanf(hex.c_str() + 1, "%02x%02x%02x", &r, &g, &b) != 3)
        return;
    Palette& p = palette();
    p.r = int(r); p.g = int(g); p.b = int(b);
    p.hex = mix_hex(p.r, p.g, p.b, 0, 0, 0, 0.0);
    const double vers_noir[] = {0.0, 0.35, 0.15};
    for (int i = 0; i < 3; ++i) p.shade[i] = mix_hex(p.r, p.g, p.b, 0, 0, 0, vers_noir[i]);
    const double vers_blanc[] = {0.15, 0.30, 0.50, 0.70, 0.88, 0.94};
    for (int i = 0; i < 6; ++i) p.shade[3 + i] = mix_hex(p.r, p.g, p.b, 255, 255, 255, vers_blanc[i]);
    Slic3r::apslicer_accent_rgb()[0] = p.r / 255.f;
    Slic3r::apslicer_accent_rgb()[1] = p.g / 255.f;
    Slic3r::apslicer_accent_rgb()[2] = p.b / 255.f;
    ++generation();
}

inline const char* shade(int i)
{
    Palette& p = palette();
    if (p.shade[1].empty()) set_accent(p.hex);
    return p.shade[std::clamp(i, 0, 8)].c_str();
}

inline const char* accent_cstr() { return shade(0); }
inline wxColour     accent() { return wxColour(shade(0)); }
inline wxColour     colour(int i) { return wxColour(shade(i)); }
// Couleur i au format 0xRRGGBB (pour StateColor et les couleurs écrites en nombre)
inline unsigned long hexl(int i)
{
    unsigned r = 0, g = 0, b = 0;
    std::sscanf(shade(i) + 1, "%02x%02x%02x", &r, &g, &b);
    return (r << 16) | (g << 8) | b;
}
inline wxColour fond_actuel(bool sombre); // fond des fenêtres : celui choisi, sinon celui d'origine
// Couleur principale éclaircie juste ce qu'il faut pour se lire sur un fond sombre (écart de contraste demandé, règle
// WCAG : 3 pour un dessin, 4,5 pour un texte). Une couleur déjà assez claire n'est pas changée.
inline std::string accent_sur_sombre(double contraste = 3.2)
{
    auto lum = [](int r, int g, int b) {
        auto l = [](int v) { const double x = v / 255.0; return x <= 0.03928 ? x / 12.92 : std::pow((x + 0.055) / 1.055, 2.4); };
        return 0.2126 * l(r) + 0.7152 * l(g) + 0.0722 * l(b);
    };
    const Palette& p    = palette();
    const wxColour f    = fond_actuel(true);
    const double   fond = lum(f.Red(), f.Green(), f.Blue());
    for (double t = 0.0; t < 1.0; t += 0.04) {
        const std::string h = mix_hex(p.r, p.g, p.b, 255, 255, 255, t);
        unsigned r = 0, g = 0, b = 0;
        std::sscanf(h.c_str() + 1, "%02x%02x%02x", &r, &g, &b);
        if ((lum(int(r), int(g), int(b)) + 0.05) / (fond + 0.05) >= contraste) return h;
    }
    return "#FFFFFF";
}
// Écart de contraste entre deux couleurs (WCAG : 1 = identiques, 21 = noir sur blanc).
inline double contraste(const wxColour& a, const wxColour& b)
{
    auto l = [](int v) { const double x = v / 255.0; return x <= 0.03928 ? x / 12.92 : std::pow((x + 0.055) / 1.055, 2.4); };
    auto lum = [&l](const wxColour& c) { return 0.2126 * l(c.Red()) + 0.7152 * l(c.Green()) + 0.0722 * l(c.Blue()); };
    const double x = lum(a), y = lum(b);
    return (std::max(x, y) + 0.05) / (std::min(x, y) + 0.05);
}
// Texte illisible sur son fond (blanc sur jaune, par exemple) : noir ou blanc, celui qui se lit le mieux.
inline wxColour texte_lisible(const wxColour& texte, const wxColour& fond)
{
    if (!texte.IsOk() || !fond.IsOk() || fond.Alpha() < 255 || contraste(texte, fond) >= 2.4) return texte;
    const wxColour noir(0x26, 0x2E, 0x30), blanc(255, 255, 255);
    return contraste(noir, fond) > contraste(blanc, fond) ? noir : blanc;
}
// Contour d'une pastille de couleur (bobine, filament) : foncé autour d'une couleur claire, clair autour d'une couleur foncée. Il se
// détache de la pastille, donc on la voit aussi sur un fond de la même couleur : blanc sur blanc, noir sur noir, rouge sur rouge…
inline wxColour contour(const wxColour& c)
{
    const wxColour fonce(60, 60, 60), clair(230, 230, 230);
    const wxColour plein(c.Red(), c.Green(), c.Blue());
    return contraste(fonce, plein) >= contraste(clair, plein) ? fonce : clair;
}
// Couleur principale assombrie juste ce qu'il faut pour se lire sur un fond clair (jaune, blanc cassé…).
inline std::string accent_sur_clair(double mini = 2.4)
{
    const Palette& p    = palette();
    const wxColour fond = fond_actuel(false);
    for (double t = 0.0; t < 1.0; t += 0.04)
        if (const std::string h = mix_hex(p.r, p.g, p.b, 0, 0, 0, t); contraste(wxColour(h), fond) >= mini) return h;
    return "#000000";
}
inline wxColour accent_texte(bool sombre) { return wxColour(sombre ? accent_sur_sombre(4.5) : accent_sur_clair(3.0)); }
// Cadre d'un bouton rempli : le même que le bouton, sauf si sa couleur se confond avec le fond (bleu encre sur noir…).
inline wxColour accent_bord(bool sombre)
{
    if (contraste(accent(), fond_actuel(sombre)) >= 1.6) return accent();
    return wxColour(sombre ? accent_sur_sombre(3.0) : accent_sur_clair(3.0));
}

// Mode sombre : les teintes claires de la couleur principale (fond d'un élément choisi, d'un champ actif…)
// deviennent une teinte sombre de cette couleur, pour que le texte clair reste lisible. Marche avec
// n'importe quelle couleur principale, même choisie après le lancement.
inline bool dark_accent_shade(const wxColour& c, wxColour& out)
{
    if (!c.IsOk()) return false;
    static const double force[] = {0.85, 0.70, 0.55, 0.42, 0.32, 0.25}; // part de couleur principale, teintes 3 à 8
    for (int i = 3; i <= 8; ++i) {
        const wxColour t(shade(i));
        if (t.Red() == c.Red() && t.Green() == c.Green() && t.Blue() == c.Blue()) {
            const Palette& p = palette();
            out = wxColour(mix_hex(p.r, p.g, p.b, 0x2D, 0x2F, 0x33, 1.0 - force[i - 3]).c_str());
            return true;
        }
    }
    return false;
}

// Mode sombre, filet de sécurité : toute couleur très claire et colorée (fond de sélection, champ actif…)
// qui n'a pas d'équivalent sombre devient une teinte sombre de la même couleur. Le blanc et les gris
// purs ne sont pas touchés (ils ont leurs propres équivalents).
inline bool dark_light_tint(const wxColour& c, wxColour& out)
{
    if (!c.IsOk()) return false;
    const int mx = std::max({int(c.Red()), int(c.Green()), int(c.Blue())}), mn = std::min({int(c.Red()), int(c.Green()), int(c.Blue())});
    if (mn < 185 || mx - mn < 10) return false;
    // remonter à la couleur pure (la teinte claire = couleur mêlée de blanc), puis la poser sur le fond sombre
    const double t = mn / 255.0; // part de blanc
    auto pur = [t](int v) { return std::clamp(int((v - 255.0 * t) / std::max(0.05, 1.0 - t) + 0.5), 0, 255); };
    out = wxColour(mix_hex(pur(c.Red()), pur(c.Green()), pur(c.Blue()), 0x2D, 0x2F, 0x33, 0.62).c_str());
    return true;
}

// Accessibilité (Paramètres > Général > Accessibilité) : police, taille du texte, contraste et daltonisme.
struct Accessibilite
{
    std::string police;          // vide = d'origine, « dyslexie », « lisible »
    int         taille = 100;    // en %
    bool        contraste = false;
    std::string vision;          // vide, « rouge_vert » (deutan et protan) ou « bleu_jaune » (tritan)
    int         generation = 0;  // augmente à chaque changement : la vue 3D recharge alors sa police
};

inline Accessibilite& accessibilite()
{
    static Accessibilite a;
    return a;
}

// Le chinois, le japonais, le coréen et le thaï gardent leur police : les polices adaptées n'ont pas ces écritures.
inline void set_accessibilite(const std::string& police, const std::string& taille, bool contraste, const std::string& vision, const std::string& langue)
{
    Accessibilite& a = accessibilite();
    const std::string l = langue.substr(0, 2);
    a.police    = l == "zh" || l == "ja" || l == "ko" || l == "th" ? std::string() : police;
    a.taille    = taille == "110" ? 110 : taille == "120" ? 120 : 100;
    a.contraste = contraste;
    a.vision    = vision;
    ++a.generation;
    ++generation();
}

inline const char* police_nom()
{
    const std::string& p = accessibilite().police;
    return p == "dyslexie" ? "APslicer Lecture" : p == "lisible" ? "Atkinson Hyperlegible Next" : "";
}

inline std::string police_fichier(bool gras)
{
    const std::string& p = accessibilite().police;
    return p == "dyslexie" ? (gras ? "APslicer_Lecture_Bold.ttf" : "APslicer_Lecture_Regular.ttf") :
           p == "lisible"  ? (gras ? "AtkinsonHyperlegibleNext_Bold.ttf" : "AtkinsonHyperlegibleNext_Regular.ttf") : "";
}

// Couleurs qui portent un sens (vert = bon, rouge = problème) : bleu et orange pour qui confond le rouge et le vert,
// rouge et bleu-vert francs pour qui confond le bleu et le jaune. Couleurs d'Okabe et Ito, faites pour cela.
// Contraste renforcé : les gris moyens deviennent nets.
inline wxColour couleur_accessible(const wxColour& c, bool sombre)
{
    const Accessibilite& a = accessibilite();
    if (!c.IsOk() || c.Alpha() != wxALPHA_OPAQUE || (!a.contraste && a.vision.empty())) return c;
    const int r = c.Red(), g = c.Green(), b = c.Blue(), mx = std::max({r, g, b}), mn = std::min({r, g, b}), ecart = mx - mn;
    if (a.contraste && ecart < 18) {
        if (!sombre && mx > 85 && mx < 180) return wxColour(0x33, 0x36, 0x3A);
        if (sombre && mx >= 128 && mx < 215) return wxColour(0xE9, 0xEA, 0xEB); // pas une couleur du tableau clair/sombre : elle ne doit pas être convertie deux fois
        if (sombre && mx >= 0x24 && mx < 0x42) return wxColour(r * 45 / 100, g * 45 / 100, b * 45 / 100); // fonds presque noirs
        return c;
    }
    if (a.vision.empty() || ecart < 90) return c;
    if (const wxColour principale = accent(); principale == c) return c; // couleur choisie par la personne
    const double teinte = mx == r ? 60. * (g - b) / ecart : mx == g ? 120. + 60. * (b - r) / ecart : 240. + 60. * (r - g) / ecart;
    if (a.vision == "rouge_vert") {
        if (teinte > 80. && teinte < 172.) return sombre ? wxColour(0x56, 0xB4, 0xE9) : wxColour(0x00, 0x72, 0xB2);
        if (teinte > -20. && teinte < 12.) return sombre ? wxColour(0xE6, 0x9F, 0x00) : wxColour(0xD5, 0x5E, 0x00);
    } else {
        if (teinte > 80. && teinte < 172.) return wxColour(0x00, 0x9E, 0x73);
        if (teinte > 40. && teinte <= 65.) return wxColour(0xCC, 0x79, 0xA7);
    }
    return c;
}

// Couleurs du texte et du fond choisies par l'utilisateur (Préférences > Apparence).
// Vide = couleurs d'origine. Elles remplacent les teintes de texte et de fond de fenêtre
// des deux modes (clair et sombre) partout où l'interface passe par StateColor.
struct UserColours
{
    bool     has_text = false, has_bg = false;
    wxColour text, bg;
};

inline UserColours& user_colours()
{
    static UserColours u;
    return u;
}

inline wxColour fond_actuel(bool sombre)
{
    const UserColours& u = user_colours();
    return u.has_bg ? u.bg : sombre ? wxColour(0x36, 0x36, 0x3C) : wxColour(255, 255, 255);
}
// Couleur principale des pages web, à la fois remplie (texte blanc dessus) et dessinée sur le fond de la page : assez foncée
// pour le blanc, assez claire pour se détacher d'une page sombre.
inline std::string accent_web(bool sombre)
{
    const Palette& p = palette();
    const wxColour page(0x2D, 0x2D, 0x31);
    auto bonne = [&](const wxColour& c) { return contraste(*wxWHITE, c) >= 3.0 && (!sombre || contraste(c, page) >= 2.9); };
    if (bonne(accent())) return p.hex;
    const int vers = contraste(*wxWHITE, accent()) < 3.0 ? 0 : 255;
    for (double t = 0.04; t < 1.0; t += 0.02)
        if (const std::string h = mix_hex(p.r, p.g, p.b, vers, vers, vers, t); bonne(wxColour(h))) return h;
    return p.hex;
}
// Un fond choisi décide du mode (dessins clairs sur un fond foncé, et l'inverse) : 1 sombre, 0 clair, -1 pas de fond choisi.
inline int mode_du_fond(const std::string& bg)
{
    unsigned r = 0, g = 0, b = 0;
    if (bg.size() != 7 || bg[0] != '#' || std::sscanf(bg.c_str() + 1, "%02x%02x%02x", &r, &g, &b) != 3) return -1;
    const wxColour c((unsigned char) r, (unsigned char) g, (unsigned char) b);
    return contraste(*wxWHITE, c) >= contraste(*wxBLACK, c) ? 1 : 0;
}

inline void set_user_colours(const std::string& text, const std::string& bg, bool sombre = false)
{
    auto ok = [](const std::string& h) { return h.size() == 7 && h[0] == '#' && wxColour(h).IsOk(); };
    UserColours& u = user_colours();
    u.has_text = ok(text);
    u.has_bg   = ok(bg);
    if (u.has_text) u.text = wxColour(text);
    if (u.has_bg) u.bg = wxColour(bg);
    // Fond choisi sans couleur de texte : le texte se règle tout seul pour rester lisible (clair sur fond sombre,
    // foncé sur fond clair).
    if (u.has_bg && !u.has_text) {
        if (u.bg == *wxBLACK) u.bg = wxColour(1, 1, 1); // le noir pur sert aussi de couleur de texte : il serait converti en blanc
        const bool fonce = mode_du_fond(bg) == 1;
        u.has_text = true;
        u.text     = fonce ? wxColour(0xE5, 0xE5, 0xE5) : wxColour(0x26, 0x2E, 0x30);
        if (contraste(u.text, u.bg) < 4.5) u.text = fonce ? *wxWHITE : *wxBLACK; // fond gris moyen
    }
    (void) sombre; // le choix de l\'utilisateur est respecté (avertissement dans les Paramètres)
    ++generation();
}

// Remplace une teinte de texte ou de fond d'origine (déjà passée en mode sombre si besoin) par celle de l'utilisateur.
// quoi : 0 = texte ou fond, 1 = fond seulement, 2 = texte seulement
inline wxColour user_colour_for(const wxColour& c, int quoi = 0)
{
    const UserColours& u = user_colours();
    if ((!u.has_text && !u.has_bg) || !c.IsOk() || c.Alpha() != wxALPHA_OPAQUE) return c;
    // une couleur déjà choisie par l'utilisateur n'est pas remplacée une deuxième fois (fond noir pris pour un texte noir)
    if (u.has_bg && quoi != 2 && c == u.bg) return c;
    if (u.has_text && quoi != 1 && c == u.text) return c;
    const unsigned long rgb = (unsigned long) (c.Red() << 16 | c.Green() << 8 | c.Blue());
    switch (rgb) {
    // fonds de fenêtre : clair, puis sombre
    case 0xFFFFFF: case 0xFEFFFF: case 0x2D2D31: case 0x242428:
        return u.has_bg && quoi != 2 ? u.bg : c;
    // fonds un peu plus foncés (bandeaux de titre, panneaux) : même teinte, à peine plus sombre
    case 0xF8F8F8: case 0xF4F4F4: case 0xF1F1F1: case 0xF0F0F0: case 0x36363C: case 0x36363B: case 0x36363D:
        return u.has_bg && quoi != 2 ? wxColour(mix_hex(u.bg.Red(), u.bg.Green(), u.bg.Blue(), 0, 0, 0, 0.04)) : c;
    // textes : clair, puis sombre
    case 0x363636: case 0x262E30: case 0x000000: case 0x323A3D: case 0x323A3C: case 0x303A3C:
    case 0xB2B3B5: case 0xEFEFF0: case 0xE5E5E4: case 0xE5E5E6: case 0xE5E5E5:
        return u.has_text && quoi != 1 ? u.text : c;
    default: return c;
    }
}

// Applique les couleurs du texte et du fond à une fenêtre et à tout ce qu'elle contient
// (pour les panneaux qui posent leurs couleurs eux-mêmes, sans passer par StateColor).
inline void recolour_tree(wxWindow* w)
{
    const UserColours& u = user_colours();
    if (w == nullptr || (!u.has_text && !u.has_bg)) return;
    const wxColour bg = user_colour_for(w->GetBackgroundColour(), 1);
    if (bg != w->GetBackgroundColour()) w->SetBackgroundColour(bg);
    // Texte : seulement s'il a été choisi exprès, ou pour un texte simple. Les boutons dessinés à la main
    // (bouton Découper…) prennent SetForegroundColour comme couleur de leur texte : on n'y touche pas.
    if (w->UseForegroundColour() || dynamic_cast<wxStaticText*>(w) != nullptr) {
        wxColour fg = user_colour_for(w->GetForegroundColour(), 2);
        // Le texte doit rester lisible sur le fond de CETTE fenêtre (certaines fenêtres, comme les préférences,
        // gardent leur fond d'origine) : si l'écart de clarté est trop faible, on prend un texte clair ou foncé.
        const wxColour fond = w->GetBackgroundColour();
        auto clarte = [](const wxColour& c) { return 0.299 * c.Red() + 0.587 * c.Green() + 0.114 * c.Blue(); };
        if (fg != w->GetForegroundColour() && fond.IsOk() && std::abs(clarte(fg) - clarte(fond)) < 90.)
            fg = clarte(fond) < 128. ? wxColour(0xE5, 0xE5, 0xE5) : wxColour(0x26, 0x2E, 0x30);
        if (fg != w->GetForegroundColour()) w->SetForegroundColour(fg);
    }
    for (wxWindow* child : w->GetChildren())
        recolour_tree(child);
}

// Site à ouvrir la prochaine fois que l'onglet Modèles s'affiche (vide = aucun)
inline std::string& site_modeles_demande() { static std::string s; return s; }

inline float        rf() { return palette().r / 255.f; }
inline float        gf() { return palette().g / 255.f; }
inline float        bf() { return palette().b / 255.f; }

} // namespace aptheme
