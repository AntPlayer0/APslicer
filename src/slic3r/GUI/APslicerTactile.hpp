#pragma once

// APslicer : mode tactile pour les PC hybrides (Windows qui passent en tablette).
// Préférence « aps_tactile » : "auto" (par défaut : actif quand Windows est en mode tablette sur un écran tactile),
// "oui" (toujours) ou "non" (jamais). En mode tactile, les icônes des barres d'outils du plateau sont plus grandes
// pour être touchées au doigt. Le clic droit se fait en gardant le doigt appuyé (géré par Windows) et Windows
// ouvre son clavier à l'écran quand on touche une case de texte.

#include <string>

#include "libslic3r/AppConfig.hpp"

#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

namespace Slic3r::GUI {

inline bool apslicer_mode_tactile(const AppConfig* config)
{
    const std::string choix = config != nullptr ? config->get("aps_tactile") : std::string();
    if (choix == "oui") return true;
    if (choix == "non") return false;
#ifdef _WIN32
    // SM_CONVERTIBLESLATEMODE vaut 0 quand le PC est en position tablette (écran retourné ou clavier détaché)
    return GetSystemMetrics(SM_MAXIMUMTOUCHES) > 0 && GetSystemMetrics(SM_CONVERTIBLESLATEMODE) == 0;
#else
    return false;
#endif
}

} // namespace Slic3r::GUI
