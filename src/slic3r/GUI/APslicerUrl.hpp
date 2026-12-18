#pragma once

// APslicer : liens « Ouvrir dans … » des sites de modèles (Printables, Thingiverse…).
// Dans l'onglet Modèles d'APslicer, ces liens sont gérés par APslicer lui-même (APslicerModels.hpp).
// En dehors (Brave, Chrome…), un lien « Ouvrir dans OrcaSlicer » doit ouvrir OrcaSlicer, pas APslicer :
// APslicer s'inscrit donc seulement pour ses propres liens « apslicer:// », et retire l'inscription
// « orcaslicer:// » qu'une ancienne version d'APslicer aurait prise (OrcaSlicer la refait à son lancement).

#include <string>

#ifdef _WIN32
#include <boost/dll/runtime_symbol_info.hpp>
#include <boost/filesystem/operations.hpp>
#include <wx/msw/registry.h>
#include <wx/string.h>
#endif

namespace Slic3r::GUI {

inline void apslicer_liberer_url(const std::wstring& prefixe)
{
#ifdef _WIN32
    wxRegKey commande(wxRegKey::HKCU, L"Software\\Classes\\" + prefixe + L"\\shell\\open\\command");
    if (!commande.Exists())
        return;
    wxString valeur;
    if (!commande.QueryValue("", valeur))
        return;
    boost::system::error_code ec;
    const boost::filesystem::path nous = boost::filesystem::canonical(boost::dll::program_location(), ec);
    if (ec)
        return;
    if (!valeur.Lower().Contains(wxString(nous.wstring()).Lower()))
        return; // inscrit par un autre logiciel (OrcaSlicer…) : on n'y touche pas
    wxRegKey racine(wxRegKey::HKCU, L"Software\\Classes\\" + prefixe);
    racine.DeleteSelf();
#else
    (void) prefixe;
#endif
}

} // namespace Slic3r::GUI
