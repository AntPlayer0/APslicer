#pragma once

// APslicer : « Imprimer » n'est jamais grisé sans explication.
// L'adresse d'une imprimante est rangée dans son profil personnel (« K1 Max - Copie »). Si le profil choisi n'a pas
// d'adresse, on reprend celle d'un autre profil du MÊME modèle, ou une adresse déjà connue (APslicerCreality.hpp).
// Creality : une adresse qui ne répond plus (la box en a donné une autre) ou inconnue est cherchée sur le réseau.
// Klipper, OctoPrint, Prusa : cherchées aussi (APslicerReseau.hpp).
// La fenêtre de connexion ne s'ouvre qu'en dernier recours.
// Le profil choisi n'est pas modifié : l'adresse ne sert que pour cet envoi.
#include "APslicerCreality.hpp"
#include "APslicerPlusieurs.hpp"
#include "APslicerReseau.hpp"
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

#include <algorithm>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

#include <wx/arrstr.h>
#include <wx/busyinfo.h>
#include <wx/string.h>
#include <wx/utils.h>

namespace Slic3r::GUI {

inline std::string aps_adresse(const DynamicPrintConfig& c)
{
    const auto* o = c.option<ConfigOptionString>("print_host");
    return o == nullptr ? std::string() : o->value;
}

// Imprimantes connues du modèle choisi (une seule fois chaque adresse), celle du profil choisi en premier
inline std::vector<ApsConnexion> aps_connexions_du_modele()
{
    std::vector<ApsConnexion> liste;
    const PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb == nullptr) return liste;
    const auto* modele = pb->printers.get_edited_preset().config.option<ConfigOptionString>("printer_model");
    if (modele == nullptr || modele->value.empty()) return liste;
    std::set<std::string> vues;
    const Preset& edite = pb->printers.get_edited_preset();
    if (const std::string adresse = aps_adresse(edite.config); !adresse.empty()) {
        vues.insert(aps_hote(adresse));
        liste.push_back({edite.label(false), adresse, edite.config, {}});
    }
    for (const Preset& p : pb->printers) {
        const auto* m = p.config.option<ConfigOptionString>("printer_model");
        const std::string adresse = aps_adresse(p.config);
        if (&p == &pb->printers.get_selected_preset()) continue; // déjà en tête
        if (p.is_default || !p.is_visible || m == nullptr || m->value != modele->value || adresse.empty()) continue;
        if (vues.insert(aps_hote(adresse)).second) liste.push_back({p.label(false), adresse, p.config, {}});
    }
    for (const ApsProfilSansCompte& p : aps_autres_adresses(modele->value))
        if (vues.insert(aps_hote(aps_adresse(p.config))).second) liste.push_back({p.nom, aps_adresse(p.config), p.config, {}});
    const auto* buse = edite.config.option<ConfigOptionFloats>("nozzle_diameter"); // autre buse : redécouper
    liste.erase(std::remove_if(liste.begin(), liste.end(), [&](const ApsConnexion& c) {
        const auto* b = c.config.option<ConfigOptionFloats>("nozzle_diameter");
        return buse != nullptr && b != nullptr && b->values != buse->values;
    }), liste.end());
    return liste;
}

// Imprimantes connues d'un AUTRE modèle, ou du même modèle avec une autre buse : la plaque sera redécoupée pour elles
inline std::vector<ApsConnexion> aps_connexions_autres(const std::vector<ApsConnexion>& deja)
{
    std::vector<ApsConnexion> liste;
    const PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb == nullptr) return liste;
    const auto* pdm = pb->printers.get_edited_preset().config.option<ConfigOptionEnum<PrintHostType>>("host_type");
    if (pdm == nullptr) return liste;
    std::set<std::string> vues;
    for (const ApsConnexion& c : deja) vues.insert(aps_hote(c.adresse));
    auto ajouter = [&](const std::string& nom, const DynamicPrintConfig& c, const std::string& profil) {
        const std::string adresse = aps_adresse(c);
        if (adresse.empty() || profil.empty() || !vues.insert(aps_hote(adresse)).second) return;
        liste.push_back({nom, adresse, c, profil});
    };
    for (const Preset& p : pb->printers)
        if (!p.is_default && p.is_visible && p.printer_technology() == ptFFF && &p != &pb->printers.get_selected_preset()) ajouter(p.label(false), p.config, p.name);
    for (const ApsProfilSansCompte& p : aps_profils_sans_compte()) ajouter(p.nom, p.config, p.parent);
    return liste;
}

inline bool aps_creality(const DynamicPrintConfig& c)
{
    const auto* h = c.option<ConfigOptionEnum<PrintHostType>>("host_type");
    return h != nullptr && h->value == htCrealityPrint;
}

// « Creality K1 Max » et « K1 Max » : même modèle
inline std::string aps_nom_court(std::string n)
{
    boost::to_lower(n);
    for (const char* x : {"creality", "_cfs-c", " ", "-"}) boost::erase_all(n, x);
    return n;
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
    std::map<std::string, std::string> machines; // nom unique de la machine -> adresse(s)
    for (const CrealityHost& h : trouvees) {
        const std::string nom = h.model_name.empty() ? h.model_code : h.model_name;
        if (!mac.empty() && !h.mac.empty() ? h.mac != mac : aps_nom_court(nom) != aps_nom_court(modele)) continue;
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
    const std::string ancienne = adresse;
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
    if (ancienne != adresse && wxGetApp().app_config != nullptr) wxGetApp().app_config->erase(APS_CARNET, "vue:" + ancienne);
    aps_noter_imprimante(modele, adresse);
}

// Cherche toutes les Creality de ce modèle sur le réseau et les ajoute au carnet
inline std::vector<ApsConnexion> aps_chercher_toutes(wxWindow* parent, const std::string& modele)
{
    std::vector<CrealityHost> trouvees;
    {
        wxBusyInfo   info(_L("Looking for your printer on the network (about 10 seconds)..."), parent);
        wxBusyCursor attente;
        trouvees = CrealityHostDiscovery::scan(true);
    }
    std::set<std::string> connues; // une machine déjà connue par son autre adresse (Wi-Fi / câble) ne compte pas deux fois
    for (const ApsConnexion& c : aps_connexions_du_modele())
        if (const std::string mac = aps_carnet("mac:" + aps_hote(c.adresse)); !mac.empty()) connues.insert(mac);
    for (const CrealityHost& h : trouvees) {
        if (aps_nom_court(h.model_name.empty() ? h.model_code : h.model_name) != aps_nom_court(modele)) continue;
        if (!h.mac.empty()) { aps_noter("mac:" + h.ip, h.mac); if (!connues.insert(h.mac).second) continue; }
        aps_noter_imprimante(modele, h.ip);
    }
    return aps_connexions_du_modele();
}

// Klipper, OctoPrint, PrusaLink : cherche sur le réseau, demande laquelle, la met au carnet. Leur modèle n'est pas annoncé : la
// personne choisit toujours elle-même. Celles déjà connues ne sont pas proposées. Rend une adresse vide si rien n'est choisi.
// OctoPrint et PrusaLink demandent une clé : c'est la fenêtre de connexion, déjà remplie, qui les range (pas ici).
inline ApsTrouvee aps_chercher_et_choisir(wxWindow* parent, const DynamicPrintConfig& envoi, bool klipper_seulement)
{
    const std::string modele = envoi.has("printer_model") ? envoi.opt_string("printer_model") : std::string();
    const auto*       saveur = envoi.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor");
    std::vector<ApsTrouvee> trouvees;
    {
        wxBusyInfo   info(_L("Looking for your printer on the network (a few seconds)..."), parent);
        wxBusyCursor attente;
        trouvees = aps_chercher_reseau(saveur == nullptr || saveur->value == gcfKlipper);
    }
    std::set<std::string> connues;
    for (const ApsConnexion& c : aps_connexions_du_modele()) connues.insert(aps_hote(c.adresse));
    if (wxGetApp().app_config != nullptr && wxGetApp().app_config->has_section(APS_CARNET))
        for (const auto& [cle, valeur] : wxGetApp().app_config->get_section(APS_CARNET))
            if (boost::starts_with(cle, "vue:") && valeur != modele) connues.insert(aps_hote(cle.substr(4))); // une autre machine
    trouvees.erase(std::remove_if(trouvees.begin(), trouvees.end(), [&](const ApsTrouvee& t) { return connues.count(aps_hote(t.adresse)) != 0 || (klipper_seulement && t.type != htMoonraker); }), trouvees.end());
    if (trouvees.empty()) return {};
    wxArrayString noms;
    for (const ApsTrouvee& t : trouvees) noms.Add(from_u8(t.nom + "  (" + t.adresse + ")"));
    SingleChoiceDialog dlg(format_wxstr(_L("Which one is your %1%?"), modele), _L("Printers found on the network"), noms, 0, parent);
    const int rep = dlg.ShowModal() == wxID_OK ? dlg.GetSingleChoiceIndex() : -1;
    if (rep < 0 || size_t(rep) >= trouvees.size()) return {};
    if (trouvees[rep].type == htMoonraker) {
        aps_noter("type:" + trouvees[rep].adresse, std::to_string(int(htMoonraker)));
        aps_noter_imprimante(modele, trouvees[rep].adresse);
    }
    return trouvees[rep];
}

// Connexions que cette recherche sait trouver
inline bool aps_type_cherchable(const DynamicPrintConfig& c)
{
    const auto* h = c.option<ConfigOptionEnum<PrintHostType>>("host_type");
    return h == nullptr || h->value == htOctoPrint || h->value == htMoonraker || h->value == htPrusaLink;
}

// Prépare l'envoi : « envoi » = première imprimante, « autres » = les suivantes si plusieurs sont cochées.
// « differentes » = imprimantes pour lesquelles il faut redécouper ; seulement_differentes : aucune ne prend le G-code de la plaque.
// Renvoie false si la personne annule.
inline bool aps_preparer_envoi(wxWindow* parent, DynamicPrintConfig& envoi, std::vector<DynamicPrintConfig>& autres, std::vector<ApsConnexion>& differentes, bool& seulement_differentes)
{
    static const std::vector<std::string> CLES{"host_type", "print_host", "print_host_webui", "printhost_apikey", "printhost_cafile", "printhost_port",
                                               "printhost_authorization_type", "printhost_user", "printhost_password", "printhost_ssl_ignore_revoke",
                                               "flashforge_serial_number", "use_3mf"};
    autres.clear();
    differentes.clear();
    seulement_differentes = false;
    std::vector<ApsConnexion> liste = aps_connexions_du_modele();
    if (liste.empty() && aps_creality(envoi)) {
        const std::string modele = envoi.opt_string("printer_model"), trouvee = aps_chercher_creality(parent, modele, {});
        if (!trouvee.empty()) {
            aps_noter_imprimante(modele, trouvee);
            if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->load_printer_url(); // Appareil la montre aussi
            envoi.opt_string("print_host") = trouvee;
            return true;
        }
    }
    DynamicPrintConfig&      profil = wxGetApp().preset_bundle->printers.get_edited_preset().config;
    const DynamicPrintConfig avant  = profil;
    if (liste.empty() && aps_type_cherchable(envoi)) {
        const ApsTrouvee t = aps_chercher_et_choisir(parent, envoi, false);
        if (t.type == htMoonraker) {
            liste = aps_connexions_du_modele();
            if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->load_printer_url();
        } else if (!t.adresse.empty()) { // il ne manque que la clé
            profil.opt_string("print_host", true) = t.adresse;
            profil.set_key_value("host_type", new ConfigOptionEnum<PrintHostType>(t.type));
        }
    }
    if (liste.empty()) {
        PhysicalPrinterDialog dlg(parent);
        if (dlg.ShowModal() != wxID_OK) { profil = avant; return false; }
        if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->load_printer_url();
        envoi = wxGetApp().preset_bundle->printers.get_edited_preset().config;
        return !aps_adresse(envoi).empty();
    }
    const std::vector<ApsConnexion> autres_modeles = aps_connexions_autres(liste);
    liste.insert(liste.end(), autres_modeles.begin(), autres_modeles.end());
    if (liste.size() > 1) {
        const std::string modele = envoi.has("printer_model") ? envoi.opt_string("printer_model") : std::string();
        auto avec_autres = [](std::vector<ApsConnexion> l) { const auto a = aps_connexions_autres(l); l.insert(l.end(), a.begin(), a.end()); return l; };
        std::function<std::vector<ApsConnexion>()> chercher;
        if (aps_creality(envoi)) chercher = [avec_autres, parent, modele] { return avec_autres(aps_chercher_toutes(parent, modele)); };
        else if (aps_type_cherchable(envoi)) chercher = [avec_autres, parent, &envoi] { aps_chercher_et_choisir(parent, envoi, true); return avec_autres(aps_connexions_du_modele()); };
        ApsChoixImprimantes dlg(parent, liste, envoi, chercher);
        if (dlg.ShowModal() != wxID_OK) return false;
        liste = dlg.choisies();
        if (liste.empty()) return false;
        std::string cochees;
        for (const ApsConnexion& c : liste) cochees += (cochees.empty() ? "" : ",") + aps_hote(c.adresse);
        aps_noter("cochees", cochees);
    }
    const DynamicPrintConfig plaque = envoi;
    for (const ApsConnexion& c : liste)
        if (!c.profil.empty()) { differentes.push_back(c); aps_verifier_adresse(parent, differentes.back().config); }
    liste.erase(std::remove_if(liste.begin(), liste.end(), [](const ApsConnexion& c) { return !c.profil.empty(); }), liste.end());
    if (liste.empty()) { // la fenêtre d'envoi montre la première
        seulement_differentes = true;
        for (const std::string& cle : CLES)
            if (const ConfigOption* o = differentes.front().config.option(cle); o != nullptr) envoi.set_key_value(cle, o->clone());
        return true;
    }
    for (size_t i = 0; i < liste.size(); ++i) {
        DynamicPrintConfig c = plaque;
        for (const std::string& cle : CLES)
            if (const ConfigOption* o = liste[i].config.option(cle); o != nullptr) c.set_key_value(cle, o->clone());
        aps_verifier_adresse(parent, c);
        if (i == 0) envoi = std::move(c);
        else autres.push_back(std::move(c));
    }
    return true;
}

} // namespace Slic3r::GUI
