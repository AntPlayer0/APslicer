#pragma once

// APslicer : bouton « Partager mes réglages » près du nom de l'imprimante.
// La personne choisit quoi partager ; APslicer écrit un fichier ZIP sans ses informations privées (adresse de
// l'imprimante, clés, mots de passe, commandes de son ordinateur), puis ouvre le formulaire GitHub déjà rempli.

#include <cctype>
#include <functional>
#include <string>
#include <utility>
#include <vector>

#include <wx/filedlg.h>
#include <wx/menu.h>
#include <wx/wfstream.h>
#include <wx/zipstrm.h>

#include <boost/algorithm/string/predicate.hpp>
#include <sstream>

#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "format.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r_version.h"

namespace Slic3r::GUI {

// Ce qui peut révéler la personne, son réseau ou son ordinateur ne part jamais.
inline bool apslicer_cle_privee(const std::string& cle)
{
    for (const char* mot : {"print_host", "printhost", "serial_number", "password", "apikey", "api_key", "access_code", "user_id"})
        if (boost::contains(cle, mot)) return true;
    return cle == "post_process" || cle == "printer_agent";
}

// Réglages à partager, sans rien de privé
inline DynamicPrintConfig apslicer_config_publique(const DynamicPrintConfig& config)
{
    DynamicPrintConfig c = config;
    for (const std::string& cle : config.keys())
        if (apslicer_cle_privee(cle)) c.erase(cle);
    return c;
}

// Posé par la fenêtre principale : mène à l'onglet « Communauté » quand elle est ouverte (rend faux sinon)
inline std::function<bool(int)> apslicer_vers_communaute;

inline std::string apslicer_url(const std::string& texte)
{
    static const char* hexa = "0123456789ABCDEF";
    std::string        r;
    for (const unsigned char ch : texte)
        if (std::isalnum(ch) || ch == '-' || ch == '_' || ch == '.') r += char(ch);
        else { r += '%'; r += hexa[ch >> 4]; r += hexa[ch & 15]; }
    return r;
}

// quoi : 0 = tout, 1 = imprimante, 2 = impression, 3 = filament
inline void apslicer_partager(int quoi)
{
    if (apslicer_vers_communaute && apslicer_vers_communaute(quoi)) return;
    PresetBundle& lot = *wxGetApp().preset_bundle;
    const Preset &imprimante = lot.printers.get_edited_preset(), &impression = lot.prints.get_edited_preset(),
                 &filament   = lot.filaments.get_edited_preset();
    std::vector<std::pair<std::string, const Preset*>> choix;
    if (quoi == 0 || quoi == 1) choix.emplace_back("imprimante.json", &imprimante);
    if (quoi == 0 || quoi == 2) choix.emplace_back("impression.json", &impression);
    if (quoi == 0 || quoi == 3) choix.emplace_back("filament.json", &filament);

    wxString nom = "APslicer " + from_u8(imprimante.name) + ".zip";
    for (const wxString interdit : {"\\", "/", ":", "*", "?", "\"", "<", ">", "|"}) nom.Replace(interdit, "_");
    wxFileDialog dlg(wxGetApp().mainframe, _L("Save the settings to share"), from_u8(wxGetApp().app_config->get_last_dir()), nom,
                     "ZIP (*.zip)|*.zip", wxFD_SAVE | wxFD_OVERWRITE_PROMPT);
    if (dlg.ShowModal() != wxID_OK)
        return;
    {
        wxFFileOutputStream sortie(dlg.GetPath());
        wxZipOutputStream   zip(sortie);
        bool                bon = sortie.IsOk();
        for (const auto& [fichier, reglage] : choix) {
            if (!bon) break;
            std::ostringstream json;
            apslicer_config_publique(reglage->config).save_to_json(json, reglage->name, "User", SoftFever_VERSION);
            const std::string texte = json.str();
            bon = zip.PutNextEntry(from_u8(fichier)) && zip.WriteAll(texte.data(), texte.size());
        }
        if (!zip.Close() || !sortie.Close() || !bon) {
            show_error(wxGetApp().mainframe, _L("The file could not be saved."));
            return;
        }
    }
    MessageDialog suite(wxGetApp().mainframe,
                        _L("The file is ready, without your private information such as the address of your printer.\n\n"
                           "The sharing form now opens in your browser (a GitHub account is needed). Drop the file there, with a photo and a video of your print."),
                        _L("Share my settings"), wxOK | wxCANCEL | wxICON_INFORMATION);
    if (suite.ShowModal() != wxID_OK)
        return;
    wxLaunchDefaultBrowser(from_u8("https://github.com/AntPlayer0/APslicer/issues/new?template=partager_reglages.yml&title=" +
                                   apslicer_url("[Réglages / Settings] " + imprimante.name) + "&imprimante=" + apslicer_url(imprimante.name) +
                                   "&filament=" + apslicer_url(filament.name)));
}

inline void apslicer_menu_partager(wxWindow* bouton)
{
    wxMenu menu;
    const std::vector<std::pair<wxString, int>> lignes = {{_L("Everything"), 0}, {_L("Printer"), 1}, {_L("Print settings"), 2}, {_L("Filament"), 3}};
    for (const auto& [texte, quoi] : lignes) {
        wxMenuItem* ligne = menu.Append(wxID_ANY, texte);
        menu.Bind(wxEVT_MENU, [quoi = quoi](wxCommandEvent&) { wxGetApp().CallAfter([quoi] { apslicer_partager(quoi); }); }, ligne->GetId());
    }
    bouton->PopupMenu(&menu, 0, bouton->GetSize().GetHeight());
}

} // namespace Slic3r::GUI
