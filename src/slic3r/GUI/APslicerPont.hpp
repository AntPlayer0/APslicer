#pragma once

// APslicer : le « pont » entre les pages de l'onglet Appareil et APslicer.
// Les pages (resources/web/orca/mes_imprimantes.html, missing_connection.html) sont des fichiers locaux :
// le navigateur intégré leur interdit de questionner les imprimantes du réseau (Moonraker, OctoPrint refusent
// les pages sans adresse web). Elles envoient donc leur demande à APslicer, qui fait la requête et leur rend
// la réponse. Messages reçus (JSON, via window.wx.postMessage) :
//   {"aps":"http","id":N,"methode":"GET"|"POST","url":"http://…","corps":"…","entetes":{"X-Api-Key":"…"}}
//     -> réponse : window.apsReponse(N, statut_http, "corps")  (statut 0 = injoignable)
//   {"aps":"connecter"} -> ouvre la fenêtre de connexion de l'imprimante (adresse Wi-Fi + adresse câble)
//   {"aps":"fenetre","url":"…","titre":"…"} -> ouvre la page dans une fenêtre à part (à poser sur un 2e écran) ;
//     seulement les pages d'APslicer (file:// dans ses ressources) et les adresses du réseau local
//   {"aps":"stat","n":N} -> statistique anonyme, seulement si l'utilisateur a dit oui dans la page : APslicer
//     envoie une tranche (« 1 », « 2-3 », « 4-5 », « 6-10 », « 11-20 », « 21+ » imprimantes) au compteur
//     APSLICER_STATS_URL. Ni nom, ni adresse d'imprimante, ni identifiant, ni cookie. Vide = rien n'est envoyé.
// Seules les adresses http(s) du réseau local sont acceptées (10.x, 172.16-31.x, 192.168.x, 169.254.x,
// .local, noms sans point) : une page ne peut pas faire envoyer de requêtes vers Internet.

#include "APslicerCreality.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "PhysicalPrinterDialog.hpp"
#include "Tab.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "slic3r/Utils/Http.hpp"
#include "Widgets/WebView.hpp"
#include "libslic3r/Utils.hpp"

#include <wx/base64.h>
#include <wx/frame.h>
#include <wx/sizer.h>

#include <wx/webview.h>

#include <boost/algorithm/string/predicate.hpp>
#include <boost/filesystem.hpp>
#include <nlohmann/json.hpp>

#include <functional>
#include <memory>
#include <regex>
#include <string>

namespace Slic3r::GUI {

// Compteur anonyme (GoatCounter, sans cookie, ne garde pas les adresses IP) : tableau sur apslicer.goatcounter.com.
inline const char* APSLICER_STATS_URL = "https://apslicer.goatcounter.com";

inline std::string apslicer_tranche(long n)
{
    if (n <= 1) return "1";
    if (n <= 3) return "2-3";
    if (n <= 5) return "4-5";
    if (n <= 10) return "6-10";
    if (n <= 20) return "11-20";
    return "21-plus";
}

inline bool apslicer_adresse_locale(const std::string& url)
{
    static const std::regex re(R"(^https?://([^/:\[\]]+)(:\d+)?(/.*)?$)", std::regex::icase);
    std::smatch m;
    if (!std::regex_match(url, m, re)) return false;
    const std::string hote = m[1].str();
    static const std::regex ip(R"(^(\d+)\.(\d+)\.(\d+)\.(\d+)$)");
    std::smatch p;
    if (std::regex_match(hote, p, ip)) {
        const int a = std::stoi(p[1]), b = std::stoi(p[2]);
        return a == 10 || a == 127 || (a == 172 && b >= 16 && b <= 31) || (a == 192 && b == 168) || (a == 169 && b == 254);
    }
    return boost::iends_with(hote, ".local") || boost::iends_with(hote, ".lan") || hote.find('.') == std::string::npos;
}

bool apslicer_pont(std::function<wxWebView*()> navigateur, const wxString& texte, const std::shared_ptr<bool>& vivant);

// Une fenêtre à part avec sa propre page (et son propre pont)
inline void apslicer_fenetre(const std::string& url, const std::string& titre)
{
    auto* f = new wxFrame(nullptr, wxID_ANY, from_u8(titre.empty() ? std::string("APslicer") : "APslicer - " + titre), wxDefaultPosition,
                          wxSize(1100, 760));
    f->SetIcon(wxGetApp().mainframe ? wxGetApp().mainframe->GetIcon() : wxNullIcon);
    auto* s = new wxBoxSizer(wxVERTICAL);
    wxWebView* w = WebView::CreateWebView(f, from_u8(url));
    if (w == nullptr) { f->Destroy(); return; }
    auto vivant = std::make_shared<bool>(true);
    w->Bind(wxEVT_WEBVIEW_SCRIPT_MESSAGE_RECEIVED, [w, vivant](wxWebViewEvent& e) { apslicer_pont([w]() { return w; }, e.GetString(), vivant); });
    w->Bind(wxEVT_WEBVIEW_NEWWINDOW, [](wxWebViewEvent& e) { if (!e.GetURL().empty()) wxLaunchDefaultBrowser(e.GetURL()); e.Veto(); });
    f->Bind(wxEVT_CLOSE_WINDOW, [vivant, f](wxCloseEvent&) { *vivant = false; f->Destroy(); });
    s->Add(w, 1, wxEXPAND);
    f->SetSizer(s);
    f->Show();
}

// Traite un message du pont. Retourne true s'il était pour APslicer (sinon la page de l'imprimante le reçoit).
// navigateur() rend le navigateur actuel de l'onglet (il peut être recréé pendant une requête).
inline bool apslicer_pont(std::function<wxWebView*()> navigateur, const wxString& texte, const std::shared_ptr<bool>& vivant)
{
    nlohmann::json j;
    try { j = nlohmann::json::parse(into_u8(texte)); } catch (...) { return false; }
    if (!j.is_object() || !j.contains("aps")) return false;
    const std::string quoi = j.value("aps", "");

    if (quoi == "connecter") {
        wxGetApp().CallAfter([]() {
            PhysicalPrinterDialog dlg(wxGetApp().mainframe);
            if (dlg.ShowModal() == wxID_OK && wxGetApp().mainframe)
                wxGetApp().mainframe->load_printer_url();
        });
        return true;
    }
    // {"aps":"plateau","profil":"<nom du profil d'imprimante>"} : met cette imprimante sur le plateau et ouvre l'aperçu
    // (seulement un profil d'imprimante existant ; s'il y a des modifications non enregistrées, APslicer pose sa question habituelle)
    if (quoi == "plateau") {
        const std::string profil = j.value("profil", "");
        if (profil.empty()) return true;
        wxGetApp().CallAfter([profil]() {
            if (wxGetApp().is_closing() || wxGetApp().preset_bundle == nullptr || wxGetApp().mainframe == nullptr) return;
            if (static_cast<const PresetCollection&>(wxGetApp().preset_bundle->printers).find_preset(profil, false) == nullptr) return;
            if (Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER); tab != nullptr &&
                wxGetApp().preset_bundle->printers.get_selected_preset_name() != profil)
                tab->select_preset(profil);
            wxGetApp().mainframe->select_tab(wxString(TAB_ID_PREVIEW));
        });
        return true;
    }
    // {"aps":"mur","n":2} : nombre d'imprimantes montrées (certaines peuvent être retirées) : « Appareil » pour une seule, sinon « Mes imprimantes »
    if (quoi == "mur") {
        apslicer_signaler_mur(j.value("n", 0) >= 2);
        return true;
    }
    // {"aps":"bobine","hote":"192.168.1.20","texte":"PLA noir · 820 g"} : bobine montée, rappelée au moment d'envoyer (APslicerPlusieurs.hpp)
    if (quoi == "bobine") {
        const std::string hote = j.value("hote", "");
        wxString texte = from_u8(j.value("texte", "")).Left(80);
        texte.Replace("\n", " ");
        static const std::regex simple(R"(^[A-Za-z0-9.\-]{1,80}$)");
        if (std::regex_match(hote, simple))
            wxGetApp().CallAfter([hote, t = into_u8(texte)] { if (wxGetApp().app_config != nullptr) wxGetApp().app_config->set("apslicer_adresses", "bobine:" + hote, t); });
        return true;
    }
    if (quoi == "fenetre") {
        const std::string url   = j.value("url", "");
        const std::string titre = j.value("titre", "");
        // une page d'APslicer (resources/web/orca) ou une imprimante du réseau local, rien d'autre
        const bool page_aps = boost::istarts_with(url, "file:") && boost::icontains(url, "/web/orca/");
        if (page_aps || apslicer_adresse_locale(url))
            wxGetApp().CallAfter([url, titre]() { apslicer_fenetre(url, titre); });
        return true;
    }
    if (quoi == "stat") {
        const std::string base = APSLICER_STATS_URL;
        if (base.empty() || !boost::istarts_with(base, "https://")) return true;
        const long n = j.value("n", 0L);
        if (n < 1) return true;
        // seule la tranche part : l'adresse est construite ici, la page ne choisit rien d'autre
        Http::get(base + "/count?p=%2Fimprimantes%2F" + apslicer_tranche(n) + "&t=APslicer")
            .timeout_connect(5)
            .timeout_max(10)
            .on_complete([](std::string, unsigned) {})
            .on_error([](std::string, std::string, unsigned) {})
            .perform();
        return true;
    }
    if (quoi != "http") return true;

    const long        id      = j.value("id", 0L);
    const std::string url     = j.value("url", "");
    const std::string methode = j.value("methode", "GET");
    auto repondre = [navigateur, vivant, id](unsigned statut, std::string corps) {
        wxGetApp().CallAfter([navigateur, vivant, id, statut, corps = std::move(corps)]() {
            if (!vivant || !*vivant) return;
            wxWebView* nav = navigateur();
            if (nav == nullptr) return;
            const std::string js = "window.apsReponse && window.apsReponse(" + std::to_string(id) + "," + std::to_string(statut) + "," +
                                   nlohmann::json(corps).dump() + ");";
            nav->RunScript(from_u8(js));
        });
    };
    if (!apslicer_adresse_locale(url)) { repondre(0, "adresse refusee"); return true; }

    Http h = methode == "POST" ? Http::post(url) : Http::get(url);
    h.timeout_connect(3).timeout_max(10);
    if (j.contains("entetes") && j["entetes"].is_object())
        for (auto it = j["entetes"].begin(); it != j["entetes"].end(); ++it)
            if (it.value().is_string()) h.header(it.key(), it.value().get<std::string>());
    if (methode == "POST") {
        h.header("Content-Type", "application/json");
        h.set_post_body(j.value("corps", std::string()));
    }
    const bool image = j.value("image", false); // image de caméra : rendue en base64
    if (image) h.size_limit(8 * 1024 * 1024);
    h.on_complete([repondre, image](std::string corps, unsigned statut) { repondre(statut, image ? into_u8(wxBase64Encode(corps.data(), corps.size())) : std::move(corps)); })
     .on_error([repondre](std::string corps, std::string, unsigned statut) { repondre(statut, std::move(corps)); })
     .perform();
    return true;
}

} // namespace Slic3r::GUI
