#pragma once

// APslicer : une imprimante Klipper ignore une commande qu'elle ne connaît pas et continue. Si le G-code de départ appelle
// une macro absente (PRINT_START…), elle imprimerait à froid et sans prise d'origine. On le vérifie donc avant de lancer.

#include <algorithm>
#include <cctype>
#include <functional>
#include <istream>
#include <set>
#include <string>

#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

namespace apsmacros {

inline std::string majuscules(std::string s)
{
    std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c) { return char(std::toupper(c)); });
    return s;
}

// Seulement les noms habituels d'une macro de départ : une commande propre à la machine ne doit jamais bloquer à tort
inline bool macro_de_depart(const std::string& nom)
{
    for (const char* debut : {"PRINT_START", "START_PRINT", "PRINT_BEGIN", "BEGIN_PRINT", "START_GCODE", "_PRINT_START", "_START_PRINT"})
        if (nom.rfind(debut, 0) == 0) return true;
    return false;
}

// Macros de départ appelées avant la première couche
inline std::set<std::string> macros_du_depart(std::istream& gcode)
{
    std::set<std::string> macros;
    std::string           ligne;
    for (int n = 0; n < 20000 && std::getline(gcode, ligne); ++n) {
        if (ligne.rfind(";LAYER_CHANGE", 0) == 0 || ligne.rfind("; CHANGE_LAYER", 0) == 0) break;
        const size_t debut = ligne.find_first_not_of(" \t");
        if (debut == std::string::npos || ligne[debut] == ';') continue;
        if (const std::string nom = majuscules(ligne.substr(debut, ligne.find_first_of(" \t\r;", debut) - debut)); macro_de_depart(nom)) macros.insert(nom);
    }
    return macros;
}

// Réponse de /printer/objects/list. Vide si la réponse ne permet pas de conclure (pas Klipper, ou aucune macro visible).
inline std::set<std::string> macros_connues(const std::string& reponse)
{
    std::set<std::string> connues;
    const nlohmann::json  j = nlohmann::json::parse(reponse, nullptr, false);
    if (!j.is_object() || !j.contains("result") || !j["result"].is_object() || !j["result"].contains("objects") || !j["result"]["objects"].is_array()) return connues;
    for (const auto& objet : j["result"]["objects"])
        if (objet.is_string())
            if (const std::string nom = objet.get<std::string>(); nom.rfind("gcode_macro ", 0) == 0) connues.insert(majuscules(nom.substr(12)));
    return connues;
}

// Première macro de départ que l'imprimante ne connaît pas, ou vide. « lire » fait la requête et rend faux si elle échoue.
inline std::string macro_absente(const std::string& fichier, const std::function<bool(const std::string& chemin, std::string& reponse)>& lire)
{
    boost::nowide::ifstream flux(fichier, std::ios::binary);
    const std::set<std::string> voulues = macros_du_depart(flux);
    if (voulues.empty()) return {};
    std::string objets;
    if (!lire("printer/objects/list", objets)) return {};
    const std::set<std::string> connues = macros_connues(objets);
    if (connues.empty()) return {};
    // Une commande ajoutée par un module (certaines machines d'usine) n'est pas une macro, mais figure dans l'aide
    std::string aide;
    if (!lire("printer/gcode/help", aide)) return {};
    aide = majuscules(aide);
    for (const std::string& nom : voulues)
        if (connues.count(nom) == 0 && aide.find('"' + nom + '"') == std::string::npos) return nom;
    return {};
}

} // namespace apsmacros
