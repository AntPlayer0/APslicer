#pragma once

// APslicer : imprimantes Bambu Lab : ouvrir la plaque découpée dans Bambu Connect, le programme officiel de Bambu Lab pour les autres
// slicers (https://wiki.bambulab.com/en/software/bambu-connect). On lui passe un fichier par son adresse prévue pour ça ; la connexion
// à l'imprimante et l'impression se font chez lui. Rien n'est contourné.
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "PartPlate.hpp"
#include "Plater.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/ASCIIFolding.hpp"
#include "slic3r/Utils/Http.hpp"

#include <boost/filesystem.hpp>

#include <exception>
#include <string>

#include <wx/string.h>
#include <wx/utils.h>
#ifdef __WINDOWS__
#include <wx/msw/registry.h>
#endif

namespace Slic3r::GUI {

inline void aps_ouvrir_bambu_connect(Plater* plater)
{
    PartPlate* plaque = plater->get_partplate_list().get_curr_plate();
    if (plaque == nullptr) return;
#ifdef __WINDOWS__
    if (!wxRegKey(wxRegKey::HKCR, "bambu-connect").Exists()) {
        MessageDialog dlg(plater, _L("Bambu Connect is not installed on this computer. It is the free program made by Bambu Lab to print from other slicers. Open its page?"),
                          "Bambu Connect", wxICON_QUESTION | wxYES_NO);
        if (dlg.ShowModal() == wxID_YES) wxLaunchDefaultBrowser("https://wiki.bambulab.com/en/software/bambu-connect");
        return;
    }
#endif
    if (plater->send_gcode(plater->get_partplate_list().get_curr_plate_index(), nullptr) < 0) {
        show_error(plater, _L("Abnormal print file data. Please slice again"));
        return;
    }
    try {
        // Bambu Connect attend un « .gcode.3mf » : une copie à son nom, dans le dossier des fichiers temporaires
        boost::filesystem::path source(plaque->get_tmp_gcode_path());
        source.replace_extension("3mf");
        std::string nom = fold_utf8_to_ascii(into_u8(plater->get_project_filename("")));
        nom = boost::filesystem::path(nom).stem().string();
        if (nom.empty()) nom = "APslicer";
        const boost::filesystem::path fichier = source.parent_path() / (nom + ".gcode.3mf");
        boost::filesystem::copy_file(source, fichier, boost::filesystem::copy_options::overwrite_existing);
        const std::string url = "bambu-connect://import-file?path=" + Http::url_encode(fichier.string()) + "&name=" + Http::url_encode(nom) + "&version=1.0.0";
        if (!wxLaunchDefaultBrowser(from_u8(url))) show_error(plater, _L("Bambu Connect could not be opened."));
    } catch (const std::exception& e) {
        show_error(plater, from_u8(e.what()));
    }
}

} // namespace Slic3r::GUI
