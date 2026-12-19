#pragma once

// APslicer : imprimante perso (créée dans OrcaSlicer, Creality Print, Bambu Studio, PrusaSlicer… puis importée ou
// récupérée par le cloud) sans modèle connu : on retrouve le vrai modèle d'après son nom pour afficher son plateau
// d'origine (forme 3D + image). Seul l'affichage change : les réglages de l'imprimante restent exactement les siens.
#include "libslic3r/Config.hpp"
#include "libslic3r/Point.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/Utils.hpp"

#include <boost/filesystem.hpp>
#include <boost/log/trivial.hpp>
#include <boost/property_tree/json_parser.hpp>
#include <boost/property_tree/ptree.hpp>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iterator>
#include <sstream>
#include <utility>
#include <map>
#include <string>
#include <vector>

namespace Slic3r::GUI {

struct ApsModeleDevine
{
    std::string bed_model, bed_texture; // chemins complets ; vides si rien trouvé
};

// "Creality CR-X Pro" -> "crealitycrxpro" (minuscules, sans espaces ni tirets)
inline std::string apslicer_compact(const std::string& s)
{
    std::string out;
    for (unsigned char c : s)
        if (std::isalnum(c)) out += char(std::tolower(c));
    return out;
}

// Taille (X, Y) en mm d'un fichier STL (binaire ou texte) ; {0, 0} s'il est illisible.
inline std::pair<double, double> apslicer_taille_stl(const std::string& chemin)
{
    static std::map<std::string, std::pair<double, double>> cache;
    if (auto it = cache.find(chemin); it != cache.end()) return it->second;
    std::pair<double, double> res{0., 0.};
    std::ifstream f(chemin, std::ios::binary);
    std::string d((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    double x0 = 1e30, x1 = -1e30, y0 = 1e30, y1 = -1e30;
    auto point = [&](double x, double y) { x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); };
    uint32_t n = 0;
    if (d.size() >= 84) std::memcpy(&n, d.data() + 80, 4);
    if (d.size() >= 84 && d.size() == 84 + size_t(n) * 50) {
        for (uint32_t i = 0; i < n; ++i)
            for (int k = 1; k <= 3; ++k) {
                float v[3];
                std::memcpy(v, d.data() + 84 + size_t(i) * 50 + k * 12, 12);
                point(v[0], v[1]);
            }
    } else {
        std::istringstream in(d);
        std::string mot;
        while (in >> mot)
            if (mot == "vertex") { double x, y, z; if (in >> x >> y >> z) point(x, y); }
    }
    if (x1 > x0 && y1 > y0) res = {x1 - x0, y1 - y0};
    return cache[chemin] = res;
}

inline ApsModeleDevine apslicer_modele_devine(const Preset& preset, const Pointfs& forme = Pointfs())
{
    struct Modele { std::string compact, vendeur, fichier; };
    static std::vector<Modele> index;
    static bool                pret = false;
    static std::map<std::string, ApsModeleDevine> cache;

    const boost::filesystem::path profils = boost::filesystem::path(resources_dir()) / "profiles";
    if (!pret) {
        pret = true;
        boost::system::error_code ec;
        for (boost::filesystem::directory_iterator it(profils, ec), fin; !ec && it != fin; it.increment(ec)) {
            if (it->path().extension() != ".json") continue;
            try {
                boost::property_tree::ptree pt;
                boost::property_tree::read_json(it->path().string(), pt);
                const std::string vendeur = it->path().stem().string();
                if (auto liste = pt.get_child_optional("machine_model_list"))
                    for (const auto& m : *liste) {
                        const std::string nom = m.second.get<std::string>("name", ""), sous = m.second.get<std::string>("sub_path", "");
                        if (apslicer_compact(nom).size() >= 6 && !sous.empty()) index.push_back({apslicer_compact(nom), vendeur, sous});
                    }
            } catch (const std::exception& e) { BOOST_LOG_TRIVIAL(warning) << "APslicer plateau devine : " << it->path().string() << " illisible : " << e.what(); }
        }
    }

    // taille du plateau de CETTE imprimante (zone imprimable)
    double lx = 0., ly = 0.;
    const auto* zone = preset.config.option<ConfigOptionPoints>("printable_area");
    const Pointfs& points = !forme.empty() ? forme : (zone != nullptr ? zone->values : forme);
    if (!points.empty()) {
        double x0 = 1e30, x1 = -1e30, y0 = 1e30, y1 = -1e30;
        for (const Vec2d& q : points) { x0 = std::min(x0, q.x()); x1 = std::max(x1, q.x()); y0 = std::min(y0, q.y()); y1 = std::max(y1, q.y()); }
        lx = x1 - x0; ly = y1 - y0;
    }

    std::string nom = preset.name;
    if (preset.config.has("printer_model")) nom += " " + preset.config.opt_string("printer_model");
    const std::string cle = apslicer_compact(nom);
    const std::string cle_cache = cle + "|" + std::to_string(int(lx)) + "x" + std::to_string(int(ly));
    if (auto it = cache.find(cle_cache); it != cache.end()) return it->second;

    // Modèles candidats : leur nom (ou au moins son début, ex. « voron24 » pour une « Voron 2.4 perso »)
    // se retrouve dans le nom de l'imprimante. Le plus précis d'abord.
    std::vector<std::pair<size_t, const Modele*>> candidats;
    for (const Modele& m : index)
        for (size_t l = m.compact.size(); l >= 6; --l)
            if (cle.find(m.compact.substr(0, l)) != std::string::npos) {
                candidats.push_back({l, &m});
                break;
            }
    std::stable_sort(candidats.begin(), candidats.end(), [](const auto& a, const auto& b) { return a.first > b.first; });

    // Le plateau 3D d'origine n'est gardé que s'il a la taille de celui de l'imprimante (un peu plus grand à cause
    // du bord) : jamais un petit plateau sur une grande imprimante, jamais de plateau de travers.
    auto taille_ok = [&](const std::string& stl) {
        if (lx <= 0. || ly <= 0.) return false;
        const auto [sx, sy] = apslicer_taille_stl(stl);
        return sx >= lx - 3. && sy >= ly - 3. && sx <= lx * 1.2 + 25. && sy <= ly * 1.2 + 25.;
    };
    ApsModeleDevine res;
    size_t          meilleur = 0;
    double          ecart    = 1e30;
    for (const auto& [score, m] : candidats) {
        if (score < meilleur) break; // un nom moins précis ne passe qu'à défaut d'un plus précis
        try {
            boost::property_tree::ptree pt;
            boost::property_tree::read_json((profils / m->vendeur / m->fichier).string(), pt);
            const std::string bm = pt.get<std::string>("bed_model", ""), bt = pt.get<std::string>("bed_texture", "");
            boost::system::error_code ec;
            const boost::filesystem::path stl = profils / m->vendeur / bm, tex = profils / m->vendeur / bt;
            if (bm.empty() || !boost::filesystem::exists(stl, ec) || !taille_ok(stl.string())) continue;
            const auto [sx, sy] = apslicer_taille_stl(stl.string());
            const double e = std::abs(sx - lx) + std::abs(sy - ly);
            if (meilleur == 0 || e < ecart) {
                meilleur = score; ecart = e;
                res.bed_model   = stl.string();
                res.bed_texture = !bt.empty() && boost::filesystem::exists(tex, ec) ? tex.string() : std::string();
            }
        } catch (...) {}
    }
    BOOST_LOG_TRIVIAL(info) << "APslicer plateau devine : \"" << preset.name << "\" " << lx << "x" << ly << " -> " << index.size() << " modeles, "
                            << candidats.size() << " candidats, plateau=\"" << res.bed_model << "\"";
    return cache[cle_cache] = res;
}

} // namespace Slic3r::GUI
