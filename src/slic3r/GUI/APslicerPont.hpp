#pragma once

// APslicer : le « pont » entre les pages de l'onglet Appareil et APslicer.
// Les pages (resources/web/orca/mes_imprimantes.html, missing_connection.html) sont des fichiers locaux :
// le navigateur intégré leur interdit de questionner les imprimantes du réseau (Moonraker, OctoPrint refusent
// les pages sans adresse web). Elles envoient donc leur demande à APslicer, qui fait la requête et leur rend
// la réponse. Messages reçus (JSON, via window.wx.postMessage) :
//   {"aps":"http","id":N,"methode":"GET"|"POST","url":"http://…","corps":"…","entetes":{"X-Api-Key":"…"}}
//     -> réponse : window.apsReponse(N, statut_http, "corps")  (statut 0 = injoignable)
//   {"aps":"connecter"} -> ouvre la fenêtre de connexion de l'imprimante (adresse Wi-Fi + adresse câble)
// Seules les adresses http(s) du réseau local sont acceptées (10.x, 172.16-31.x, 192.168.x, 169.254.x,
// .local, noms sans point) : une page ne peut pas faire envoyer de requêtes vers Internet.

#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "PhysicalPrinterDialog.hpp"
#include "slic3r/Utils/Http.hpp"

#include <wx/webview.h>

#include <boost/algorithm/string/predicate.hpp>
#include <nlohmann/json.hpp>

#include <functional>
#include <memory>
#include <regex>
#include <string>

namespace Slic3r::GUI {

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
    h.on_complete([repondre](std::string corps, unsigned statut) { repondre(statut, std::move(corps)); })
     .on_error([repondre](std::string corps, std::string, unsigned statut) { repondre(statut, std::move(corps)); })
     .perform();
    return true;
}

} // namespace Slic3r::GUI
