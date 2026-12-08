#pragma once
// APslicer : sauvegarde et restauration de tous les réglages (imprimantes, filaments, profils
// d'impression enregistrés et préférences) dans un seul fichier .zip.
// - Fichier > Exporter > « Sauvegarder mes réglages » et Fichier > Importer > « Restaurer mes réglages ».
// - Avant une mise à jour, APslicer propose la sauvegarde ; si la personne accepte, l'explorateur de
//   fichiers s'ouvre pour choisir où l'enregistrer, pour qu'elle sache où le fichier se trouve.
// Le zip contient le dossier « user » du dossier de données et le fichier de configuration.

#include <cstdlib>
#include <memory>
#include <string>

#include <boost/filesystem.hpp>

#include <wx/datetime.h>
#include <wx/dirdlg.h>
#include <wx/filedlg.h>
#include <wx/msgdlg.h>
#include <wx/wfstream.h>
#include <wx/zipstrm.h>

#include "libslic3r/AppConfig.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/GUI/GUI_App.hpp"
#include "slic3r/GUI/I18N.hpp"
#include "slic3r/GUI/format.hpp"

namespace Slic3r::GUI::apslicer {

namespace fs = boost::filesystem;

// Écrit la sauvegarde dans le dossier `dir` ; renvoie le chemin du zip, vide en cas d'échec.
inline wxString backup_to(const wxString& dir)
{
    const fs::path data(Slic3r::data_dir());
    const wxString name = "APslicer_sauvegarde_" + wxDateTime::Now().Format("%Y-%m-%d_%H-%M") + ".zip";
    const wxString out_path = dir + wxFILE_SEP_PATH + name;
    wxFFileOutputStream out(out_path);
    if (!out.IsOk())
        return {};
    wxZipOutputStream zip(out);
    auto add_file = [&zip](const fs::path& file, const std::string& entry) {
        wxFFileInputStream in(wxString::FromUTF8(file.string()));
        if (!in.IsOk())
            return;
        zip.PutNextEntry(wxString::FromUTF8(entry));
        zip.Write(in);
    };
    boost::system::error_code ec;
    const fs::path user = data / "user";
    if (fs::is_directory(user, ec))
        for (fs::recursive_directory_iterator it(user, ec), end; !ec && it != end; it.increment(ec))
            if (fs::is_regular_file(it->path(), ec))
                add_file(it->path(), fs::relative(it->path(), data, ec).generic_string());
    const fs::path conf(wxGetApp().app_config->config_path());
    if (fs::is_regular_file(conf, ec))
        add_file(conf, conf.filename().string());
    return zip.Close() && out.Close() ? out_path : wxString();
}

// Demande où enregistrer, puis sauvegarde. Renvoie false seulement si l'écriture a échoué.
inline bool backup_dialog(wxWindow* parent)
{
    wxDirDialog dlg(parent, _L("Choose where to save the backup of your settings"), wxGetHomeDir(),
                    wxDD_DEFAULT_STYLE | wxDD_DIR_MUST_EXIST);
    if (dlg.ShowModal() != wxID_OK)
        return true;
    const wxString path = backup_to(dlg.GetPath());
    if (path.empty()) {
        wxMessageBox(_L("The backup could not be written in this folder."), _L("Back up my settings"), wxOK | wxICON_ERROR, parent);
        return false;
    }
    // TRN %1% is the full path of the backup file.
    wxMessageBox(format_wxstr(_L("Your settings are saved in:\n%1%"), path), _L("Back up my settings"), wxOK | wxICON_INFORMATION, parent);
    return true;
}

// Avant une mise à jour : propose la sauvegarde. Renvoie false si la personne annule la mise à jour.
inline bool backup_before_update(wxWindow* parent)
{
    wxMessageDialog ask(parent,
                        _L("Do you want to save a backup of your printers, filaments, profiles and settings before updating? "
                           "If something goes wrong, you can restore them with File > Import > Restore my settings."),
                        _L("Back up my settings"), wxYES_NO | wxCANCEL | wxICON_QUESTION);
    ask.SetYesNoCancelLabels(_L("Back up"), _L("Update without backup"), _L("Cancel"));
    switch (ask.ShowModal()) {
    case wxID_YES: return backup_dialog(parent);
    case wxID_NO: return true;
    default: return false;
    }
}

// Remet une sauvegarde en place dans le dossier de données ; APslicer doit redémarrer ensuite.
inline void restore_dialog(wxWindow* parent)
{
    wxFileDialog dlg(parent, _L("Choose a backup of your settings"), wxGetHomeDir(), "", "APslicer (*.zip)|*.zip",
                     wxFD_OPEN | wxFD_FILE_MUST_EXIST);
    if (dlg.ShowModal() != wxID_OK)
        return;
    if (wxMessageBox(_L("Your current printers, filaments, profiles and settings will be replaced by the backup. Continue?"),
                     _L("Restore my settings"), wxYES_NO | wxICON_WARNING, parent) != wxYES)
        return;
    const fs::path data(Slic3r::data_dir());
    wxFFileInputStream in(dlg.GetPath());
    wxZipInputStream   zip(in);
    bool ok = in.IsOk() && zip.IsOk();
    for (std::unique_ptr<wxZipEntry> entry(zip.GetNextEntry()); ok && entry; entry.reset(zip.GetNextEntry())) {
        const fs::path rel(entry->GetName(wxPATH_UNIX).ToUTF8().data());
        // Seulement le dossier « user » et un fichier .conf à la racine, jamais en dehors du dossier de données.
        const std::string first = rel.begin() == rel.end() ? std::string() : rel.begin()->string();
        const bool allowed = !entry->IsDir() && rel.is_relative() && rel.generic_string().find("..") == std::string::npos &&
                             (first == "user" || (rel.parent_path().empty() && rel.extension() == ".conf"));
        if (!allowed)
            continue;
        const fs::path target = rel.parent_path().empty() ? fs::path(wxGetApp().app_config->config_path()) : data / rel;
        boost::system::error_code ec;
        fs::create_directories(target.parent_path(), ec);
        wxFFileOutputStream out(wxString::FromUTF8(target.string()));
        ok = out.IsOk() && out.Write(zip).IsOk() && out.Close();
    }
    if (!ok) {
        wxMessageBox(_L("The backup could not be restored."), _L("Restore my settings"), wxOK | wxICON_ERROR, parent);
        return;
    }
    wxMessageBox(_L("Your settings are restored. APslicer will now close: start it again to use them."), _L("Restore my settings"),
                 wxOK | wxICON_INFORMATION, parent);
    // Sans enregistrer la configuration actuelle par-dessus celle qui vient d'être restaurée.
    std::_Exit(0);
}

} // namespace Slic3r::GUI::apslicer
