#pragma once

// APslicer : onglet « Communauté ». La page (resources/web/orca/communaute.html) est un fichier local ; elle parle au
// serveur de la communauté (apslicer/communaute), et à APslicer par ces messages, avec réponse dans apsCommunaute(quoi, …) :
//   {"aps":"communaute","quoi":"reglages"}                       -> noms et réglages choisis, sans rien de privé
//   {"aps":"communaute","quoi":"appliquer","nom":"…","lots":{…}} -> ajoute ces réglages à la liste, puis les choisit
//   {"aps":"communaute","quoi":"noms","cles":["layer_height"]}   -> le nom de ces réglages dans la langue d'APslicer, avec leur unité
//   {"aps":"communaute","quoi":"etat","ouverte":true}            -> le bouton « Partager » mène alors ici
//   {"aps":"communaute","quoi":"connexion_port"}                 -> écoute sur cet ordinateur, rend { port }
//   {"aps":"communaute","quoi":"connexion","url":"…","texte":"…"} -> ouvre la page de Google, GitHub ou Discord ; rend { code, etat }
//   {"aps":"communaute","quoi":"connexion_fin"}                  -> n'écoute plus
// Tout se passe dans APslicer : la page ne peut aller nulle part ailleurs. Seule exception, à la demande de la personne :
// la page de connexion de Google, GitHub ou Discord (Google refuse de s'afficher dans un autre logiciel).

#include "APslicerPartage.hpp"
#include "APslicerTheme.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "HttpServer.hpp"
#include "MainFrame.hpp"
#include "Tab.hpp"
#include "Widgets/StateColor.hpp"
#include "Widgets/WebView.hpp"
#include "slic3r/Utils/Http.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Utils.hpp"
#include "libslic3r_version.h"

#include <wx/panel.h>
#include <wx/sizer.h>
#include <wx/utils.h>
#include <wx/webview.h>

#include <boost/algorithm/string/predicate.hpp>
#include <boost/algorithm/string/replace.hpp>
#include <boost/asio/io_context.hpp>
#include <boost/asio/ip/tcp.hpp>
#include <boost/filesystem.hpp>
#include <boost/log/trivial.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <memory>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

namespace Slic3r::GUI {

// Un nom de réglage sûr : il devient aussi un nom de fichier
inline std::string apslicer_nom_recu(const std::string& titre)
{
    wxString nom;
    for (const wxUniChar c : from_u8(titre))
        nom += (c.GetValue() < 32 || wxString("\\/:*?\"<>|[]@#;").Find(c) != wxNOT_FOUND) ? wxUniChar(' ') : c;
    nom.Trim(true).Trim(false);
    while (nom.Replace("  ", " ") > 0) {}
    nom = nom.Left(60);
    while (nom.EndsWith(".") || nom.EndsWith(" ")) nom.RemoveLast();
    return into_u8(nom.empty() ? wxString("APslicer") : nom);
}

inline nlohmann::json apslicer_reglages_choisis()
{
    const PresetBundle& lot        = *wxGetApp().preset_bundle;
    const Preset &      imprimante = lot.printers.get_edited_preset(), &impression = lot.prints.get_edited_preset(),
                 &      filament   = lot.filaments.get_edited_preset();
    auto texte = [](const Preset& p) {
        std::ostringstream json;
        apslicer_config_publique(p.config).save_to_json(json, p.name, "User", SoftFever_VERSION);
        return nlohmann::json::parse(json.str());
    };
    nlohmann::json r;
    r["imprimante"]         = imprimante.name;
    r["modele"]             = imprimante.config.opt_string("printer_model");
    r["impression"]         = impression.name;
    r["filament"]           = filament.name.substr(0, filament.name.find(" @"));
    r["logiciel"] = [&imprimante]() -> std::string { // Klipper, Marlin… : sert aux filtres
        const std::string s = imprimante.config.opt_serialize("gcode_flavor");
        return boost::starts_with(s, "marlin") ? "marlin" : s == "klipper" || s == "reprapfirmware" ? s : "autre";
    }();
    r["modeles"] = nlohmann::json::array(); // les imprimantes de la personne
    std::set<std::string> vus;
    for (const Preset& p : lot.printers)
        if (const auto* m = p.config.option<ConfigOptionString>("printer_model"); p.is_visible && m != nullptr && !m->value.empty() && vus.insert(m->value).second) r["modeles"].push_back(m->value);
    r["lots"]["imprimante"] = texte(imprimante);
    r["lots"]["impression"] = texte(impression);
    r["lots"]["filament"]   = texte(filament);
    return r;
}

inline nlohmann::json apslicer_noms_reglages(const nlohmann::json& cles)
{
    nlohmann::json r = nlohmann::json::object();
    for (const auto& c : cles) {
        const ConfigOptionDef* def = c.is_string() ? print_config_def.get(c.get<std::string>()) : nullptr;
        if (def == nullptr || def->label.empty()) continue;
        const std::string nom = def->full_label.empty() ? def->label : def->full_label;
        r[c.get<std::string>()] = {{"nom", into_u8(_(from_u8(nom)))}, {"unite", def->sidetext.empty() ? std::string() : into_u8(_(from_u8(def->sidetext)))}};
    }
    return r;
}

// Ajoute les réglages reçus. Ils gardent toutes leurs valeurs, mais sont rattachés aux réglages de la personne : sans
// cela, un réglage fait pour une autre imprimante n'apparaîtrait pas dans la liste. Rend { ok, raison }.
inline nlohmann::json apslicer_appliquer_recus(const std::string& titre, const nlohmann::json& lots)
{
    PresetBundle&          pb     = *wxGetApp().preset_bundle;
    const std::string      dossier = (boost::filesystem::path(data_dir()) / "apslicer_import").string();
    boost::system::error_code ec;
    boost::filesystem::create_directories(dossier, ec);

    struct Sorte { const char* lot; const char* identifiant; PresetCollection* liste; Preset::Type type; };
    const std::vector<Sorte> sortes = {{"imprimante", "printer_settings_id", &pb.printers, Preset::TYPE_PRINTER},
                                       {"impression", "print_settings_id", &pb.prints, Preset::TYPE_PRINT},
                                       {"filament", "filament_settings_id", &pb.filaments, Preset::TYPE_FILAMENT}};
    auto parent = [](const Preset& p) { return p.is_system || p.inherits().empty() ? p.name : p.inherits(); };
    auto existe = [](const PresetCollection& liste, const std::string& nom) { return liste.find_preset(nom, false) != nullptr; };

    std::vector<std::string>                         fichiers;
    std::vector<std::pair<const Sorte*, std::string>> voulus;
    const std::string                                base = apslicer_nom_recu(titre);
    for (const Sorte& s : sortes) {
        if (!lots.contains(s.lot) || !lots[s.lot].is_object()) continue;
        nlohmann::json j = nlohmann::json::object();
        for (auto it = lots[s.lot].begin(); it != lots[s.lot].end(); ++it) {
            const bool texte = it.value().is_string();
            bool       liste = it.value().is_array();
            if (liste)
                for (const auto& v : it.value()) liste = liste && v.is_string();
            if ((texte || liste) && !apslicer_cle_privee(it.key()) && !boost::starts_with(it.key(), "compatible_")) j[it.key()] = it.value();
        }
        std::string nom = base;
        for (int n = 2; existe(*s.liste, nom) && n < 100; ++n) nom = base + " " + std::to_string(n);
        const std::string origine = j.contains("inherits") && j["inherits"].is_string() ? j["inherits"].get<std::string>() : std::string();
        j["name"]     = nom;
        j["version"]  = SoftFever_VERSION;
        j["from"]     = "User";
        // quand l'imprimante vient avec, chacun garde son modèle d'origine s'il existe ici
        j["inherits"] = lots.contains("imprimante") && !origine.empty() && existe(*s.liste, origine) ? origine : parent(s.liste->get_selected_preset());
        for (const Sorte& autre : sortes) j.erase(autre.identifiant);
        j[s.identifiant] = s.type == Preset::TYPE_FILAMENT ? nlohmann::json(std::vector<std::string>{nom}) : nlohmann::json(nom);

        const std::string chemin = (boost::filesystem::path(dossier) / (std::string("communaute_") + s.lot + ".json")).string();
        {
            boost::nowide::ofstream f(chemin, std::ios::binary | std::ios::trunc);
            f << j.dump(4, ' ', false, nlohmann::json::error_handler_t::replace);
            if (!f.good()) return {{"ok", false}, {"raison", "fichier"}};
        }
        fichiers.push_back(chemin);
        voulus.emplace_back(&s, nom);
    }
    if (fichiers.empty()) return {{"ok", false}, {"raison", "vide"}};

    AppConfig&        reglages = *wxGetApp().app_config;
    const std::string avant    = reglages.get("recent", "settings_folder");
    wxGetApp().mainframe->import_configs(fichiers, [](const std::string&) { return 0; }); // jamais remplacer un réglage existant
    reglages.set("recent", "settings_folder", avant); // la fenêtre d'import garde le dossier de la personne
    for (const auto& [s, nom] : voulus)
        if (!existe(*s->liste, nom)) return {{"ok", false}, {"raison", "refuse"}};
    bool choisis = true;
    for (const auto& [s, nom] : voulus) {
        pb.update_compatible(PresetSelectCompatibleType::Never);
        const Preset* p = static_cast<const PresetCollection&>(*s->liste).find_preset(nom, false);
        Tab*          onglet = wxGetApp().get_tab(s->type);
        choisis = p != nullptr && p->is_compatible && onglet != nullptr && onglet->select_preset(nom) && choisis;
    }
    return choisis ? nlohmann::json{{"ok", true}} : nlohmann::json{{"ok", false}, {"raison", "incompatible"}};
}

class CommunautePanel : public wxPanel
{
public:
    explicit CommunautePanel(wxWindow* parent) : wxPanel(parent, wxID_ANY)
    {
        SetBackgroundColour(StateColor::darkModeColorFor(*wxWHITE));
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        SetSizer(sizer);
        actif()   = this;
        m_adresse = adresse();
        const wxString depart = m_adresse + (voulu().empty() ? wxString() : "#partager=" + from_u8(voulu()));
        voulu().clear();
        m_page = WebView::CreateWebView(this, depart);
        if (m_page == nullptr) return;
        sizer->Add(m_page, 1, wxEXPAND);
        m_page->Bind(wxEVT_WEBVIEW_SCRIPT_MESSAGE_RECEIVED, [this](wxWebViewEvent& e) { recevoir(e.GetString()); });
        m_page->Bind(wxEVT_WEBVIEW_NEWWINDOW, [](wxWebViewEvent& e) { e.Veto(); });
        m_page->Bind(wxEVT_WEBVIEW_NAVIGATING, [](wxWebViewEvent& e) {
            const wxString u = e.GetURL().Lower();
            if (u.StartsWith("http:") || u.StartsWith("https:")) e.Veto();
        });
    }
    ~CommunautePanel() override
    {
        *m_vivant = false;
        if (actif() == this) actif() = nullptr;
    }

    // l'onglet revient à l'écran : couleur, thème ou langue ont pu changer
    bool Show(bool montrer = true) override
    {
        if (const wxString a = adresse(); montrer && m_page != nullptr && a != m_adresse) {
            m_adresse = a;
            m_page->LoadURL(a);
        }
        return wxPanel::Show(montrer);
    }

    // bouton « Partager » : rend faux tant que la communauté n'est pas ouverte pour cette personne
    static bool partager(int quoi)
    {
        if (wxGetApp().app_config == nullptr || wxGetApp().app_config->get("apslicer_communaute") != "ouverte" || wxGetApp().mainframe == nullptr)
            return false;
        static const char* noms[] = {"tout", "imprimante", "impression", "filament"};
        const std::string  nom    = noms[quoi >= 0 && quoi < 4 ? quoi : 0];
        CommunautePanel*   deja   = actif();
        if (deja == nullptr) voulu() = nom;
        wxGetApp().mainframe->select_tab(wxString("apslicer_communaute"));
        if (deja != nullptr && deja->m_page != nullptr) WebView::RunScript(deja->m_page, from_u8("window.apsPartager && window.apsPartager('" + nom + "');"));
        return true;
    }

private:
    static CommunautePanel*& actif() { static CommunautePanel* p = nullptr; return p; }
    static std::string&      voulu() { static std::string v; return v; }

    static wxString adresse()
    {
        return file_url_from_path(boost::filesystem::path(resources_dir()) / "web/orca/communaute.html") + "?accent=" + from_u8(::aptheme::accent_cstr() + 1) +
               "&lang=" + wxGetApp().current_language_code_safe() + "&theme=" + (wxGetApp().dark_mode() ? "sombre" : "clair") +
               (::aptheme::accessibilite().police == "dyslexie" ? "&dyslexie=1" : "");
    }
    void repondre(const std::string& quoi, const nlohmann::json& r)
    {
        WebView::RunScript(m_page, from_u8("window.apsCommunaute && window.apsCommunaute(" + nlohmann::json(quoi).dump() + "," +
                                           r.dump(-1, ' ', true, nlohmann::json::error_handler_t::replace) + ");"));
    }
    // Écoute le retour du navigateur, sur cet ordinateur seulement. Les ports sont ceux que le serveur accepte.
    nlohmann::json ecouter()
    {
        m_retour.reset();
        for (const int port : {13627, 13628, 13629}) {
            try {
                boost::asio::io_context        io;
                boost::asio::ip::tcp::acceptor libre(io, {boost::asio::ip::address_v4::loopback(), static_cast<boost::asio::ip::port_type>(port)});
            } catch (const std::exception&) { continue; } // déjà pris par un autre programme
            m_retour = std::make_unique<HttpServer>(static_cast<boost::asio::ip::port_type>(port));
            m_retour->set_request_handler([this, vivant = m_vivant, message = m_texte](const std::string& url) -> std::shared_ptr<HttpServer::Response> {
                if (!boost::starts_with(url, "/apslicer?")) return std::make_shared<HttpServer::ResponseNotFound>();
                nlohmann::json r = {{"code", Http::url_decode(url_get_param(url, "code"))}, {"etat", Http::url_decode(url_get_param(url, "state"))}};
                wxGetApp().CallAfter([this, vivant, r]() {
                    if (!*vivant || wxGetApp().is_closing()) return;
                    repondre("connexion", r);
                    if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->Raise();
                });
                std::string texte = *message;
                boost::replace_all(texte, "&", "&amp;");
                boost::replace_all(texte, "<", "&lt;");
                return std::make_shared<HttpServer::ResponseHtml>("<!doctype html><meta charset=utf-8><title>APslicer</title><body style=\"font:20px system-ui;text-align:center;padding:18vh 20px\">" + texte);
            });
            m_retour->start();
            return {{"port", port}};
        }
        return nullptr;
    }
    void recevoir(const wxString& texte)
    {
        nlohmann::json j = nlohmann::json::parse(into_u8(texte), nullptr, false);
        if (!j.is_object() || j.value("aps", nlohmann::json()) != "communaute" || !j.contains("quoi") || !j["quoi"].is_string()) return;
        // pas pendant l'appel de la page : choisir un réglage peut ouvrir une question
        wxGetApp().CallAfter([this, vivant = m_vivant, j = std::move(j)]() {
            if (!*vivant || wxGetApp().is_closing() || wxGetApp().preset_bundle == nullptr || wxGetApp().mainframe == nullptr) return;
            const std::string quoi = j["quoi"];
            nlohmann::json    r;
            try {
                if (quoi == "reglages") r = apslicer_reglages_choisis();
                else if (quoi == "appliquer" && j.contains("nom") && j["nom"].is_string() && j.contains("lots") && j["lots"].is_object()) r = apslicer_appliquer_recus(j["nom"], j["lots"]);
                else if (quoi == "noms" && j.contains("cles") && j["cles"].is_array()) r = apslicer_noms_reglages(j["cles"]);
                else if (quoi == "connexion_port") r = ecouter();
                else if (quoi == "connexion_fin") m_retour.reset();
                else if (quoi == "connexion") {
                    const std::string url = j.contains("url") && j["url"].is_string() ? j["url"].get<std::string>() : std::string();
                    const bool        sur = boost::starts_with(url, "https://accounts.google.com/o/oauth2/") || boost::starts_with(url, "https://github.com/login/oauth/authorize?") ||
                                     boost::starts_with(url, "https://discord.com/oauth2/authorize?");
                    if (sur && m_retour != nullptr && j.contains("texte") && j["texte"].is_string()) {
                        *m_texte = j["texte"].get<std::string>();
                        if (wxLaunchDefaultBrowser(from_u8(url))) return; // la réponse part quand le navigateur revient
                    }
                }
                else if (quoi == "etat" && j.contains("ouverte") && j["ouverte"].is_boolean()) {
                    wxGetApp().app_config->set("apslicer_communaute", j["ouverte"].get<bool>() ? "ouverte" : "fermee");
                    r = true;
                }
            } catch (const std::exception& e) {
                BOOST_LOG_TRIVIAL(error) << "APslicer communaute : " << e.what();
                r = nullptr;
            }
            if (*vivant) repondre(quoi, r);
        });
    }

    wxWebView*            m_page = nullptr;
    wxString              m_adresse;
    std::shared_ptr<bool> m_vivant = std::make_shared<bool>(true);
    std::shared_ptr<std::string> m_texte = std::make_shared<std::string>();
    std::unique_ptr<HttpServer>  m_retour;
};

} // namespace Slic3r::GUI
