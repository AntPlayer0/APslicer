#pragma once

// APslicer : imprimante perso (créée dans OrcaSlicer, Creality Print, Bambu Studio, PrusaSlicer… puis importée ou
// récupérée par le cloud) sans modèle connu : on retrouve le vrai modèle d'après son nom pour afficher son plateau
// d'origine (forme 3D + image). Seul l'affichage change : les réglages de l'imprimante restent exactement les siens.
#include "libslic3r/Preset.hpp"
#include "libslic3r/Utils.hpp"

#include <boost/filesystem.hpp>
#include <boost/property_tree/json_parser.hpp>
#include <boost/property_tree/ptree.hpp>

#include <cctype>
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

inline ApsModeleDevine apslicer_modele_devine(const Preset& preset)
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
            } catch (...) {}
        }
    }

    // nom de l'imprimante + nom de son modèle (s'il y en a un), sans la partie « - Copie », « 0.4 nozzle »…
    std::string nom = preset.name;
    if (preset.config.has("printer_model")) nom += " " + preset.config.opt_string("printer_model");
    const std::string cle = apslicer_compact(nom);
    if (auto it = cache.find(cle); it != cache.end()) return it->second;

    const Modele* choisi = nullptr;
    for (const Modele& m : index)
        if (cle.find(m.compact) != std::string::npos && (choisi == nullptr || m.compact.size() > choisi->compact.size()))
            choisi = &m; // le nom le plus précis gagne (« CR-X Pro » plutôt que « CR-X »)

    ApsModeleDevine res;
    if (choisi != nullptr) {
        try {
            boost::property_tree::ptree pt;
            boost::property_tree::read_json((profils / choisi->vendeur / choisi->fichier).string(), pt);
            const std::string bm = pt.get<std::string>("bed_model", ""), bt = pt.get<std::string>("bed_texture", "");
            boost::system::error_code ec;
            if (!bm.empty() && boost::filesystem::exists(profils / choisi->vendeur / bm, ec)) res.bed_model = (profils / choisi->vendeur / bm).string();
            if (!bt.empty() && boost::filesystem::exists(profils / choisi->vendeur / bt, ec)) res.bed_texture = (profils / choisi->vendeur / bt).string();
        } catch (...) {}
    }
    return cache[cle] = res;
}

} // namespace Slic3r::GUI
