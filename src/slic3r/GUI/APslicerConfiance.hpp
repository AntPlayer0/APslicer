#pragma once

// APslicer : imprimante dont les réglages n'ont pas encore été confirmés par une source sûre (noté dans
// « printer_notes » à la fabrication du catalogue). On le dit une seule fois par modèle, à son choix.

#include <string>

#include "GUI_App.hpp"
#include "I18N.hpp"
#include "NotificationManager.hpp"
#include "Plater.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/PresetBundle.hpp"

namespace Slic3r::GUI {

inline void apslicer_avertir_non_verifiee(const DynamicPrintConfig& imprimante)
{
    const auto* notes  = imprimante.option<ConfigOptionString>("printer_notes");
    const auto* modele = imprimante.option<ConfigOptionString>("printer_model");
    if (notes == nullptr || modele == nullptr || modele->value.empty())
        return;
    if (notes->value.find("Confiance : non évaluée") == std::string::npos && notes->value.find("Confiance : À VÉRIFIER") == std::string::npos)
        return;
    AppConfig* reglages = wxGetApp().app_config;
    if (reglages->get("apslicer_non_verifiee", modele->value) == "1")
        return;
    // Après la mise en place de la fenêtre : au démarrage, les messages n'existent pas encore.
    wxGetApp().CallAfter([nom = modele->value]() {
        Plater* plater = wxGetApp().plater();
        if (plater == nullptr || plater->get_notification_manager() == nullptr || wxGetApp().app_config->get("apslicer_non_verifiee", nom) == "1")
            return;
        wxGetApp().app_config->set("apslicer_non_verifiee", nom, std::string("1"));
        plater->get_notification_manager()->push_notification(
            NotificationType::CustomNotification, NotificationManager::NotificationLevel::WarningNotificationLevel,
            _u8L("The settings of this printer have not been confirmed yet. Print a small test piece first and watch the first layer."));
    });
}

} // namespace Slic3r::GUI
