#pragma once

// APslicer : « Imprimer » n'est jamais grisé sans explication.
// L'adresse d'une imprimante est rangée dans son profil personnel (« K1 Max - Copie »). Si le profil choisi n'a pas
// d'adresse, on reprend celle d'un autre profil du MÊME modèle ; s'il n'y en a aucun, la fenêtre de connexion s'ouvre.
// Le profil choisi n'est pas modifié : l'adresse ne sert que pour cet envoi.
#include "APslicerCreality.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "PhysicalPrinterDialog.hpp"
#include "SingleChoiceDialog.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <set>
#include <string>
#include <vector>

#include <wx/arrstr.h>
#include <wx/string.h>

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
    for (const ApsProfilSansCompte& p : aps_profils_sans_compte())
        if (p.modele == modele->value && vues.insert(aps_adresse(p.config)).second) liste.push_back({p.nom, aps_adresse(p.config), p.config});
    return liste;
}

// Prépare la configuration d'envoi. Renvoie false si la personne annule.
inline bool aps_choisir_connexion(wxWindow* parent, DynamicPrintConfig& envoi)
{
    const std::vector<ApsConnexion> liste = aps_connexions_du_modele();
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
