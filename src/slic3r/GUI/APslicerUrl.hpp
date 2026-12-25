#pragma once

// APslicer : liens « Ouvrir dans … » des sites de modèles (Printables, Thingiverse…).
// Dans l'onglet Modèles d'APslicer, ces liens sont gérés par APslicer lui-même (APslicerModels.hpp).
// En dehors (Brave, Chrome…), un lien « Ouvrir dans OrcaSlicer » ouvre OrcaSlicer s'il est installé. Quand aucun
// logiciel ne répond à un lien (« Ouvrir dans PrusaSlicer » sans PrusaSlicer…), APslicer y répond à sa place.

#include <initializer_list>
#include <string>

#ifdef _WIN32
#include <boost/dll/runtime_symbol_info.hpp>
#include <boost/filesystem/operations.hpp>
#include <wx/filename.h>
#include <wx/msw/registry.h>
#include <wx/string.h>
#endif

namespace Slic3r::GUI {

#ifdef _WIN32
// Le programme de désinstallation d'un logiciel est inscrit dans Windows tant que ce logiciel est installé.
inline bool apslicer_logiciel_installe(const wxString& nom)
{
    const wxString cle = "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\" + nom;
    return wxRegKey(wxRegKey::HKCU, cle).Exists() || wxRegKey(wxRegKey::HKLM, cle, wxRegKey::WOW64ViewMode_64).Exists() ||
           wxRegKey(wxRegKey::HKLM, cle, wxRegKey::WOW64ViewMode_32).Exists();
}
#endif

// « orcaslicer:// » pris par une ancienne version d'APslicer alors qu'OrcaSlicer est installé : on le rend.
inline void apslicer_liberer_url(const std::wstring& prefixe)
{
#ifdef _WIN32
    if (!apslicer_logiciel_installe("OrcaSlicer"))
        return;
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

// Prend les liens auxquels aucun logiciel présent ne répond. Un lien que la personne a décoché dans les Paramètres
// garde une commande vide : il n'est pas repris.
template<class Associer> void apslicer_prendre_liens_libres(Associer associer)
{
#ifdef _WIN32
    for (const wchar_t* prefixe : {L"orcaslicer", L"prusaslicer", L"bambustudio", L"bambustudioopen", L"cura", L"crealityprintlink"}) {
        if (std::wstring(prefixe) == L"orcaslicer" && apslicer_logiciel_installe("OrcaSlicer"))
            continue;
        wxRegKey commande(wxRegKey::HKCR, std::wstring(prefixe) + L"\\shell\\open\\command");
        if (commande.Exists()) {
            wxString valeur;
            if (!commande.QueryValue("", valeur) || valeur.IsEmpty())
                continue;
            const wxString programme = valeur.StartsWith("\"") ? valeur.Mid(1).BeforeFirst('"') : valeur.BeforeFirst(' ');
            // Programme désinstallé ou déplacé : le lien ne marche plus, il est libre. Dans le doute, on n'y touche pas.
            if (!wxFileName(programme).IsAbsolute() || !valeur.StartsWith("\"") || wxFileName::FileExists(programme))
                continue;
        }
        associer(prefixe);
    }
#else
    (void) associer;
#endif
}

} // namespace Slic3r::GUI
