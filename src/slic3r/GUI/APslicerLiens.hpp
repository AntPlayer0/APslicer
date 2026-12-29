#pragma once

// APslicer : lit les liens « ouvrir dans un logiciel » des sites de modèles (Printables, MakerWorld, Creality Cloud…) :
// prusaslicer://open?file=…, orcaslicer://…, bambustudio://…, crealityprint://… Sans interface, pour être testé.
#include <wx/string.h>
#include <wx/uri.h>

#include <string>

namespace Slic3r::GUI {

// Adresse web du fichier contenue dans un lien de logiciel ; vide si l'adresse est une page web ou ne contient pas de fichier.
// L'adresse du fichier est décodée juste ce qu'il faut : la décoder une fois de trop casse les noms avec des espaces ou des accents
// et les adresses signées (MakerWorld).
inline wxString aps_fichier_du_lien(const wxString& url)
{
    const wxString bas = url.Lower();
    if (bas.StartsWith("http://") || bas.StartsWith("https://") || bas.StartsWith("about:") || bas.StartsWith("data:") ||
        bas.StartsWith("blob:") || bas.StartsWith("javascript:") || bas.StartsWith("mailto:") || !bas.Contains("://"))
        return {};
    auto debut = [](const wxString& s) {
        const int https = s.Find("https://");
        return https != wxNOT_FOUND ? https : s.Find("http://");
    };
    if (const int i = debut(url); i != wxNOT_FOUND) { // adresse écrite telle quelle
        wxString f = url.Mid(i);
        if (const int fin = f.Find("&name="); fin != wxNOT_FOUND) f = f.Left(fin);
        else if (!f.Contains("?") && f.Contains("&")) f = f.BeforeFirst('&');
        f.Replace(" ", "%20");
        return f;
    }
    // adresse encodée : ce qui suit le premier « & » appartient au lien, pas au fichier
    wxString reste = url.AfterFirst('?');
    if (reste.IsEmpty()) reste = url.Mid(url.Find("://") + 3);
    while (!reste.IsEmpty()) {
        wxString f = reste.BeforeFirst('&');
        reste      = reste.AfterFirst('&');
        for (int tour = 0; tour < 3 && debut(f) == wxNOT_FOUND && f.Contains("%"); ++tour) f = wxURI::Unescape(f);
        if (const int i = debut(f); i != wxNOT_FOUND) {
            f = f.Mid(i);
            f.Replace(" ", "%20");
            return f;
        }
    }
    return {};
}

// Nom donné au fichier par le lien (« &name=… »), sans dossier ni caractère interdit ; vide si absent.
inline wxString aps_nom_du_lien(const wxString& url)
{
    const int i = url.Find("&name=");
    if (i == wxNOT_FOUND) return {};
    wxString n = wxURI::Unescape(url.Mid(i + 6).BeforeFirst('&'));
    if (n.Contains("%")) n = wxURI::Unescape(n);
    wxString propre;
    for (const wxUniChar c : n)
        propre += c < 32 || wxString("\\/:*?\"<>|").Find(c) != wxNOT_FOUND ? wxUniChar('_') : c;
    propre.Trim().Trim(false);
    while (propre.StartsWith(".")) propre.Remove(0, 1);
    return propre.Length() > 120 ? wxString() : propre;
}

} // namespace Slic3r::GUI
