#pragma once

// APslicer : « Imprimer » n'est jamais grisé sans explication.
// L'adresse d'une imprimante est rangée dans son profil personnel (« K1 Max - Copie »). Si le profil choisi n'a pas
// d'adresse, on reprend celle d'un autre profil du MÊME modèle, ou une adresse déjà connue (APslicerCreality.hpp).
// Creality : une adresse qui ne répond plus (la box en a donné une autre) ou inconnue est cherchée sur le réseau.
// La fenêtre de connexion ne s'ouvre qu'en dernier recours.
// Le profil choisi n'est pas modifié : l'adresse ne sert que pour cet envoi.
#include "APslicerCreality.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "MsgDialog.hpp"
#include "format.hpp"
#include "slic3r/Utils/CrealityHostDiscovery.hpp"
#include "slic3r/Utils/Http.hpp"
#include "PhysicalPrinterDialog.hpp"
#include "SingleChoiceDialog.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <boost/algorithm/string.hpp>
#include <nlohmann/json.hpp>

#include <map>
#include <set>
#include <string>
#include <vector>

#include <wx/arrstr.h>
#include <wx/busyinfo.h>
#include <wx/string.h>
#include <wx/utils.h>

namespace Slic3r::GUI {

struct ApsConnexion { std::string nom, adresse; DynamicPrintConfig config; };

inline std::string aps_adresse(const DynamicPrintConfig& c)
{
    const auto* o = c.option<ConfigOptionString>("print_host");
    return o == nullptr ? std::string() : o->value;
}

// Profils du même modèle qui ont une adresse réseau (une seule fois chaque adresse)
inline std::vector<ApsConnexion> aps_connexions_du_modele()
{
    std::vector<ApsConnexion> liste;
    const PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb == nullptr) return liste;
    const auto* modele = pb->printers.get_edited_preset().config.option<ConfigOptionString>("printer_model");
    if (modele == nullptr || modele->value.empty()) return liste;
    std::set<std::string> vues;
    for (const Preset& p : pb->printers) {
        const auto* m = p.config.option<ConfigOptionString>("printer_model");
        const std::string adresse = aps_adresse(p.config);
        if (p.is_default || !p.is_visible || m == nullptr || m->value != modele->value || adresse.empty()) continue;
        if (vues.insert(adresse).second) liste.push_back({p.label(false), adresse, p.config});
    }
    for (const ApsProfilSansCompte& p : aps_autres_adresses(modele->value))
        if (vues.insert(aps_adresse(p.config)).second) liste.push_back({p.nom, aps_adresse(p.config), p.config});
    return liste;
}

inline bool aps_creality(const DynamicPrintConfig& c)
{
    const auto* h = c.option<ConfigOptionEnum<PrintHostType>>("host_type");
    return h != nullptr && h->value == htCrealityPrint;
}

// L'imprimante répond-elle à cette adresse ? Son numéro unique (mac) est noté au passage.
inline bool aps_creality_repond(const std::string& adresse)
{
    bool ok = false;
    const std::string url = (adresse.find("://") == std::string::npos ? "http://" : "") + adresse;
    Http::get(boost::trim_right_copy_if(url, boost::is_any_of("/")) + "/info")
        .timeout_connect(3)
        .timeout_max(4)
        .on_complete([&](std::string corps, unsigned) {
            ok = true;
            const nlohmann::json j = nlohmann::json::parse(corps, nullptr, false);
            if (j.is_object() && j.contains("mac") && j["mac"].is_string()) aps_noter("mac:" + Http::get_host_from_url(url), j["mac"].get<std::string>());
        })
        .on_error([&](std::string, std::string, unsigned statut) { ok = statut != 0; }) // une réponse, même en erreur : elle est là
        .perform_sync();
    return ok;
}

// Cherche l'imprimante sur le réseau (environ 10 s). mac : celle qu'on veut retrouver, vide = n'importe laquelle de ce modèle.
// Wi-Fi et câble de la même machine sont réunis : « adresse1;adresse2 ».
inline std::string aps_chercher_creality(wxWindow* parent, const std::string& modele, const std::string& mac)
{
    std::vector<CrealityHost> trouvees;
    {
        wxBusyInfo  info(_L("Looking for your printer on the network (about 10 seconds)..."), parent);
        wxBusyCursor attente;
        trouvees = CrealityHostDiscovery::scan(true);
    }
    auto court = [](std::string n) { boost::to_lower(n); boost::erase_all(n, "creality"); boost::erase_all(n, " "); boost::erase_all(n, "-"); return n; };
    std::map<std::string, std::string> machines; // nom unique de la machine -> adresse(s)
    for (const CrealityHost& h : trouvees) {
        const std::string nom = h.model_name.empty() ? h.model_code : h.model_name;
        if (!mac.empty() && !h.mac.empty() ? h.mac != mac : court(nom) != court(modele)) continue;
        if (!h.mac.empty()) aps_noter("mac:" + h.ip, h.mac);
        std::string& a = machines[h.service_name.empty() ? h.ip : h.service_name];
        a += (a.empty() ? "" : ";") + h.ip;
    }
    if (machines.empty()) return {};
    if (machines.size() == 1) {
        const std::string adresse = machines.begin()->second;
        if (!mac.empty() && aps_carnet("mac:" + adresse.substr(0, adresse.find(';'))) == mac) return adresse; // la même machine, sûr
        MessageDialog dlg(parent, format_wxstr(_L("%1% found on the network (%2%). Print on it?"), modele, adresse), _L_CONTEXT("Print", "Verb"), wxICON_QUESTION | wxYES_NO);
        return dlg.ShowModal() == wxID_YES ? adresse : std::string();
    }
    wxArrayString            noms;
    std::vector<std::string> adresses;
    for (const auto& [nom, a] : machines) { noms.Add(from_u8(modele + "  (" + a + ")")); adresses.push_back(a); }
    SingleChoiceDialog dlg(_L("Which printer should print this plate?"), _L_CONTEXT("Print", "Verb"), noms, 0, parent);
    const int rep = dlg.ShowModal() == wxID_OK ? dlg.GetSingleChoiceIndex() : -1;
    return rep >= 0 && size_t(rep) < adresses.size() ? adresses[rep] : std::string();
}

// Creality : si l'adresse prévue ne répond plus, retrouver la même imprimante à sa nouvelle adresse.
inline void aps_verifier_adresse(wxWindow* parent, DynamicPrintConfig& envoi)
{
    std::string adresse = aps_adresse(envoi);
    if (!aps_creality(envoi) || adresse.empty() || adresse.find(';') != std::string::npos) return; // deux adresses : l'envoi choisit celle qui répond
    const std::string modele = envoi.opt_string("printer_model");
    const std::string hote   = Http::get_host_from_url(adresse.find("://") == std::string::npos ? "http://" + adresse : adresse);
    if (const std::string suite = aps_carnet("suite:" + hote); !suite.empty() && suite != adresse) adresse = suite;
    bool ok;
    { wxBusyCursor attente; ok = adresse.find(';') != std::string::npos || aps_creality_repond(adresse); }
    if (!ok) {
        const std::string neuve = aps_chercher_creality(parent, modele, aps_carnet("mac:" + hote));
        if (neuve.empty()) return; // éteinte ou introuvable : l'envoi affichera l'erreur habituelle
        adresse = neuve;
        aps_noter("suite:" + hote, neuve);
    }
    envoi.opt_string("print_host") = adresse;
    aps_noter("modele:" + modele, adresse);
}

// Prépare la configuration d'envoi. Renvoie false si la personne annule.
inline bool aps_choisir_connexion(wxWindow* parent, DynamicPrintConfig& envoi)
{
    const std::vector<ApsConnexion> liste = aps_connexions_du_modele();
    if (liste.empty() && aps_creality(envoi)) {
        const std::string trouvee = aps_chercher_creality(parent, envoi.opt_string("printer_model"), {});
        if (!trouvee.empty()) {
            envoi.opt_string("print_host") = trouvee;
            aps_noter("modele:" + envoi.opt_string("printer_model"), trouvee);
            if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->load_printer_url(); // Appareil la montre aussi
            return true;
        }
    }
    if (liste.empty()) {
        PhysicalPrinterDialog dlg(parent);
        if (dlg.ShowModal() != wxID_OK) return false;
        if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->load_printer_url();
        envoi = wxGetApp().preset_bundle->printers.get_edited_preset().config;
        return !aps_adresse(envoi).empty();
    }
    size_t choix = 0;
    if (liste.size() > 1) {
        wxArrayString noms;
        for (const ApsConnexion& c : liste) noms.Add(from_u8(c.nom + "  (" + c.adresse + ")"));
        SingleChoiceDialog dlg(_L("Which printer should print this plate?"), _L_CONTEXT("Print", "Verb"), noms, 0, parent);
        const int rep = dlg.ShowModal() == wxID_OK ? dlg.GetSingleChoiceIndex() : -1;
        if (rep < 0 || size_t(rep) >= liste.size()) return false;
        choix = size_t(rep);
    }
    for (const char* cle : {"host_type", "print_host", "print_host_webui", "printhost_apikey", "printhost_cafile", "printhost_port",
                            "printhost_authorization_type", "printhost_user", "printhost_password", "printhost_ssl_ignore_revoke",
                            "flashforge_serial_number", "use_3mf"})
        if (const ConfigOption* o = liste[choix].config.option(cle); o != nullptr) envoi.set_key_value(cle, o->clone());
    return true;
}

} // namespace Slic3r::GUI
