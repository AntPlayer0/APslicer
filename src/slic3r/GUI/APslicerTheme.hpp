#pragma once
// APslicer : couleur principale choisie par l'utilisateur (Préférences > Apparence).
// Toutes les teintes d'accent de l'interface (boutons, survols, icônes, vue 3D) viennent d'ici.
// La couleur est lue au démarrage (GUI_App) ; un changement s'applique au prochain lancement.

#include <algorithm>
#include <cstdio>
#include <string>

#include <wx/colour.h>

#include "libslic3r/Color.hpp"

namespace aptheme {

// Couleur par défaut d'APslicer.
inline const char* default_hex() { return "#E8590C"; }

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
inline float        rf() { return palette().r / 255.f; }
inline float        gf() { return palette().g / 255.f; }
inline float        bf() { return palette().b / 255.f; }

} // namespace aptheme
