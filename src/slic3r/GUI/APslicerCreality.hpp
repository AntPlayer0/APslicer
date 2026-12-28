#pragma once
#include <algorithm>
#include <cstdlib>

// APslicer : onglet « Appareil » des imprimantes Creality (hôte « Creality Print ») : au lieu de la seule page web
// de l'imprimante, une page APslicer avec la caméra en direct au-dessus et la page de l'imprimante en dessous
// (resources/web/orca/creality.html).
// La caméra des K1 / K2 passe en WebRTC. Le navigateur cache l'adresse de l'ordinateur sous un nom « …local »
// que l'imprimante ne sait pas lire : la vidéo partait alors vers nulle part. On donne donc à la page la vraie
// adresse de l'ordinateur sur le réseau de l'imprimante (comme le fait Creality Print).
#include "APslicerTheme.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/Http.hpp"
#include "slic3r/Utils/NetworkAgentFactory.hpp"
#include "slic3r/Utils/CrealityPrint.hpp"
#include "slic3r/Utils/PrintHost.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/Config.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/property_tree/json_parser.hpp>
#include <boost/property_tree/ptree.hpp>

#include <boost/log/trivial.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <exception>
#include <map>
#include <set>
#include <sstream>
#include <vector>

#include <wx/string.h>

namespace Slic3r::GUI {

// Page de l'onglet Appareil pour une seule imprimante.
inline wxString apslicer_url_une_imprimante(const DynamicPrintConfig& cfg, const wxString& url)
{
    if (url.empty() || !cfg.has("host_type") || cfg.option<ConfigOptionEnum<PrintHostType>>("host_type")->value != htCrealityPrint)
        return url;
    std::string hote = cfg.opt_string("print_host");
    if (const auto pos = hote.find(';'); pos != std::string::npos) hote.resize(pos); // adresse Wi-Fi d'abord
    boost::trim(hote);
    if (hote.find("://") == std::string::npos) hote = "http://" + hote;
    const std::string ip = Http::get_host_from_url(hote);
    if (ip.empty()) return url;
    const std::string locale = apslicer_ip_locale_vers(ip);
    return file_url_from_path(boost::filesystem::path(resources_dir()) / "web/orca/creality.html") + "?ip=" + from_u8(ip) + "&accent=" + from_u8(::aptheme::accent_cstr() + 1) + "&lang=" + wxGetApp().current_language_code_safe() +
           (locale.empty() ? wxString() : "&local=" + from_u8(locale));
}

// « Mes imprimantes » : dès qu'une imprimante a une adresse réseau (profils d'imprimante ou imprimantes
// physiques), l'onglet Appareil montre d'abord un panneau avec toutes les imprimantes. Un clic ouvre les contrôles
// et la caméra de celle choisie, un bouton « Retour » ramène au panneau, sans changer l'imprimante du plateau
// (resources/web/orca/mes_imprimantes.html).
// Image de l'imprimante (la même que dans l'assistant de choix : resources/profiles/<marque>/<modèle>_cover.png)
inline std::string apslicer_image_modele(const std::string& modele)
{
    if (modele.empty()) return {};
    static std::map<std::string, std::string> cache;
    if (auto it = cache.find(modele); it != cache.end()) return it->second;
    std::string trouve;
    boost::system::error_code ec;
    const boost::filesystem::path profils = boost::filesystem::path(resources_dir()) / "profiles";
    for (boost::filesystem::directory_iterator it(profils, ec), fin; !ec && it != fin; it.increment(ec)) {
        if (!boost::filesystem::is_directory(it->path(), ec)) continue;
        const boost::filesystem::path image = it->path() / (modele + "_cover.png");
        if (boost::filesystem::exists(image, ec)) { trouve = into_u8(file_url_from_path(image)); break; }
    }
    return cache[modele] = trouve;
}

// Une personne connectée à un compte (Orca Cloud…) ne voit plus les imprimantes enregistrées avant, SANS compte
// (dossier user/default) : leur adresse réseau disparaissait. On relit ces adresses, sans rien modifier.
struct ApsProfilSansCompte { std::string nom, modele; DynamicPrintConfig config; std::string parent; }; // parent : préréglage chargé
inline std::vector<ApsProfilSansCompte> aps_profils_sans_compte()
{
    std::vector<ApsProfilSansCompte> liste;
    PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb == nullptr || wxGetApp().app_config == nullptr || wxGetApp().app_config->get("preset_folder").empty()) return liste; // déjà chargés
    boost::system::error_code ec;
    const boost::filesystem::path dossier = boost::filesystem::path(data_dir()) / PRESET_USER_DIR / DEFAULT_USER_FOLDER_NAME / PRESET_PRINTER_NAME;
    for (boost::filesystem::directory_iterator it(dossier, ec), fin; !ec && it != fin; it.increment(ec)) {
        if (it->path().extension() != ".json") continue;
        try {
            boost::nowide::ifstream f(it->path().string());
            const nlohmann::json    j = nlohmann::json::parse(f);
            if (j.value("print_host", std::string()).empty()) continue;
            const Preset* parent = static_cast<const PresetCollection&>(pb->printers).find_preset(j.value("inherits", std::string()), false);
            if (parent == nullptr) continue;
            ApsProfilSansCompte p{j.value("name", std::string()), parent->config.opt_string("printer_model"), parent->config, parent->name};
            ConfigSubstitutionContext sub(ForwardCompatibilitySubstitutionRule::EnableSilent);
            for (const char* cle : {"host_type", "print_host", "print_host_webui", "printhost_apikey", "printhost_port", "printhost_authorization_type",
                                    "printhost_user", "printhost_password", "printhost_cafile", "printhost_ssl_ignore_revoke",
                                    "flashforge_serial_number", "use_3mf"})
                if (j.contains(cle) && j[cle].is_string()) p.config.set_deserialize_nothrow(cle, j[cle].get<std::string>(), sub);
            liste.push_back(std::move(p));
        } catch (const std::exception& e) {
            BOOST_LOG_TRIVIAL(warning) << "APslicer : profil sans compte illisible : " << e.what();
        }
    }
    return liste;
}

// Carnet d'adresses d'APslicer (section « apslicer_adresses » du fichier de réglages), hors des profils et des comptes :
//   « vue:<adresse> » = modèle de l'imprimante à cette adresse ; « mac:<adresse> » = numéro unique de l'imprimante ;
//   « type:<adresse> » = sorte de connexion (Klipper, OctoPrint…) trouvée toute seule ;
//   « suite:<adresse> » = nouvelle adresse, quand la box en a donné une autre à la même imprimante.
constexpr const char* APS_CARNET = "apslicer_adresses";
inline std::string aps_carnet(const std::string& cle)
{
    return wxGetApp().app_config == nullptr ? std::string() : wxGetApp().app_config->get(APS_CARNET, cle);
}
inline void aps_noter(const std::string& cle, const std::string& valeur)
{
    if (wxGetApp().app_config != nullptr && !valeur.empty() && aps_carnet(cle) != valeur) wxGetApp().app_config->set(APS_CARNET, cle, valeur);
}

inline void aps_noter_imprimante(const std::string& modele, const std::string& adresse) { if (!adresse.empty()) aps_noter("vue:" + adresse, modele); }

// Toutes les adresses connues pour un modèle en dehors des profils chargés. « Appareil » et « Imprimer » lisent la MÊME liste :
// avant, Appareil trouvait l'imprimante parmi les machines déjà vues, et Imprimer redemandait son adresse.
inline std::vector<ApsProfilSansCompte> aps_autres_adresses(const std::string& modele)
{
    std::vector<ApsProfilSansCompte> liste;
    if (modele.empty() || wxGetApp().preset_bundle == nullptr || wxGetApp().app_config == nullptr) return liste;
    for (ApsProfilSansCompte& p : aps_profils_sans_compte())
        if (p.modele == modele) liste.push_back(std::move(p));
    const DynamicPrintConfig& cfg = wxGetApp().preset_bundle->printers.get_edited_preset().config;
    if (!cfg.has("printer_model") || cfg.opt_string("printer_model") != modele || !cfg.has("print_host")) return liste;
    auto ajouter = [&](const std::string& nom, const std::string& adresse) {
        if (adresse.empty()) return;
        ApsProfilSansCompte p{nom, modele, cfg};
        p.config.opt_string("print_host") = adresse;
        if (const std::string type = aps_carnet("type:" + adresse); !type.empty())
            p.config.set_key_value("host_type", new ConfigOptionEnum<PrintHostType>(PrintHostType(std::atoi(type.c_str()))));
        liste.push_back(std::move(p));
    };
    if (wxGetApp().app_config->has_section(APS_CARNET))
        for (const auto& [cle, valeur] : wxGetApp().app_config->get_section(APS_CARNET))
            if (valeur == modele && boost::starts_with(cle, "vue:")) ajouter(modele, cle.substr(4));
    std::string id_modele; // les machines déjà vues portent l'identifiant du modèle
    for (const auto& marque : wxGetApp().preset_bundle->vendors)
        for (const auto& m : marque.second.models)
            if (m.name == modele) id_modele = m.model_id;
    if (!id_modele.empty())
        for (const auto& [id, m] : wxGetApp().app_config->get_local_machines()) {
            if (m.printer_type != id_modele || m.printer_agent_id == BBL_PRINTER_AGENT_ID) continue;
            ajouter(m.dev_name.empty() ? modele : m.dev_name, m.printer_agent_id == CREALITYPRINT_PRINTER_AGENT_ID ? m.dev_ip : Http::get_host_from_url(m.dev_ip));
        }
    return liste;
}

// Vrai quand l'onglet montre le mur « Mes imprimantes » (au moins 2 imprimantes connectées).
inline bool& apslicer_mur_actif()
{
    static bool actif = false;
    return actif;
}

// Nom de l'onglet : « Appareil » avec 0 ou 1 imprimante connectée, « Mes imprimantes » à partir de 2.
inline void apslicer_signaler_mur(bool actif)
{
    if (apslicer_mur_actif() == actif) return;
    apslicer_mur_actif() = actif;
    wxGetApp().CallAfter([] { if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->apslicer_nom_onglet_appareil(); });
}

inline wxString apslicer_url_appareil(const DynamicPrintConfig& cfg, const wxString& url)
{
    struct Imprimante { std::string nom, url, apercu, type, base, cle, image, profil; bool actuelle; std::string modele; bool klipper; };
    std::vector<Imprimante> liste;
    std::set<std::string>   hotes;
    auto ajouter = [&](const std::string& nom, DynamicPrintConfig c, bool actuelle, std::string modele = {}, std::string profil = {}) {
        if (modele.empty() && c.has("printer_model")) modele = c.opt_string("printer_model");
        std::string hote = c.has("print_host") && c.has("host_type") ? c.opt_string("print_host") : std::string();
        if (const auto pos = hote.find(';'); pos != std::string::npos) hote.resize(pos);
        boost::trim(hote);
        // APslicer : une imprimante sans adresse réseau n'est pas connectée : elle n'apparaît pas dans Appareil
        // (le mur ne montre que les imprimantes connectées, et seulement à partir de 2)
        if (hote.empty()) return;
        if (!hotes.insert(hote).second) return;
        c.opt_string("print_host") = hote;
        const std::string web = PrintHost::get_print_host_webui(&c);
        if (web.empty()) return;
        const auto type = c.option<ConfigOptionEnum<PrintHostType>>("host_type")->value;
        std::string apercu; // image fixe de la caméra (Klipper / OctoPrint) ; les Creality K1/K2 n'en ont pas
        if (type != htCrealityPrint) {
            std::string base = web;
            while (!base.empty() && base.back() == '/') base.pop_back();
            apercu = base + "/webcam/?action=snapshot";
        }
        std::string base = hote.find("://") == std::string::npos ? "http://" + hote : hote;
        while (!base.empty() && base.back() == '/') base.pop_back();
        const std::string cle = c.has("printhost_apikey") ? c.opt_string("printhost_apikey") : std::string();
        liste.push_back({nom, into_u8(apslicer_url_une_imprimante(c, from_u8(web))), apercu,
                         type == htCrealityPrint ? "creality" : "reseau", base, cle, apslicer_image_modele(modele), profil, actuelle, modele, type == htMoonraker});
    };

    // l'imprimante du plateau en premier
    PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb) {
        const Preset& edite = pb->printers.get_edited_preset();
        ajouter(edite.label(false), cfg, true, {}, edite.name);
        for (const Preset& p : pb->printers) {
            if (p.is_default || !p.is_visible || &p == &pb->printers.get_selected_preset()) continue;
            ajouter(p.label(false), p.config, false, {}, p.name);
        }
        for (const PhysicalPrinter& pp : pb->physical_printers) {
            const Preset* pr = pp.get_preset_names().empty() ? nullptr : static_cast<const PresetCollection&>(pb->printers).find_preset(*pp.get_preset_names().begin(), false);
            ajouter(pp.name, pp.config, false, pr && pr->config.has("printer_model") ? pr->config.opt_string("printer_model") : std::string(), pr ? pr->name : std::string());
        }
    }
    for (const ApsProfilSansCompte& p : aps_profils_sans_compte()) ajouter(p.nom, p.config, false, p.modele);
    if (cfg.has("printer_model"))
        for (const ApsProfilSansCompte& p : aps_autres_adresses(cfg.opt_string("printer_model"))) ajouter(p.nom, p.config, false, p.modele);
    // un modèle déjà présent avec son adresse réseau n'a pas besoin de sa case « hors ligne »
    {
        std::set<std::string> en_reseau;
        for (const Imprimante& i : liste) if (i.type != "local" && !i.modele.empty()) en_reseau.insert(i.modele);
        liste.erase(std::remove_if(liste.begin(), liste.end(), [&](const Imprimante& i) { return i.type == "local" && en_reseau.count(i.modele); }), liste.end());
    }
    // Une seule imprimante (ou aucune joignable) : l'onglet Appareil d'origine. À partir de 2 : « Mes imprimantes ».
    const bool mur = liste.size() >= 2 && !std::all_of(liste.begin(), liste.end(), [](const Imprimante& i) { return i.type == "local"; });
    apslicer_signaler_mur(mur);
    if (!mur) {
        // Klipper seul : sa page, avec le filament et la vidéo accélérée au-dessus. OctoPrint seul (avec sa clé) : sa fiche.
        const auto* h = cfg.option<ConfigOptionEnum<PrintHostType>>("host_type");
        const bool reseau = liste.size() == 1 && liste.front().actuelle && h != nullptr && (h->value == htMoonraker || h->value == htOctoPrint);
        if (!reseau) {
            // le profil choisi n'a pas d'adresse, mais ce modèle est connecté dans un autre profil
            if (url.empty() && liste.size() == 1 && cfg.has("printer_model") && liste.front().modele == cfg.opt_string("printer_model"))
                return from_u8(liste.front().url);
            return apslicer_url_une_imprimante(cfg, url);
        }
    }

    boost::property_tree::ptree arbre, tableau;
    for (const Imprimante& i : liste) {
        boost::property_tree::ptree e;
        e.put("nom", i.nom);
        e.put("url", i.url);
        e.put("apercu", i.apercu);
        e.put("actuelle", i.actuelle ? "1" : "0");
        e.put("type", i.type);
        e.put("base", i.base);
        e.put("cle", i.cle);
        e.put("image", i.image);
        e.put("profil", i.profil);
        e.put("klipper", i.klipper ? "1" : "0");
        tableau.push_back({"", e});
    }
    arbre.add_child("imprimantes", tableau);
    std::ostringstream json;
    boost::property_tree::write_json(json, arbre, false);
    return file_url_from_path(boost::filesystem::path(resources_dir()) / "web/orca/mes_imprimantes.html") + "?accent=" + from_u8(::aptheme::accent_cstr() + 1) + "&lang=" + wxGetApp().current_language_code_safe() + "#" +
           from_u8(Http::url_encode(json.str()));
}

} // namespace Slic3r::GUI
