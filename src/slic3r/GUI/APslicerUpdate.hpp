#pragma once
// APslicer : mise à jour du logiciel en un clic.
// Quand une nouvelle version est publiée sur GitHub, le bouton « Télécharger » de la fenêtre
// « Nouvelle version » télécharge le bon fichier pour cet ordinateur, ferme APslicer,
// remplace les fichiers et relance le logiciel. Aucun passage par le site n'est nécessaire.
// - Windows : on prend le zip « portable » (le dossier complet du logiciel) et on le copie
//   par-dessus le dossier actuel ; si ce dossier est protégé (Program Files), Windows demande
//   l'autorisation administrateur.
// - Linux : on remplace le fichier AppImage en cours d'utilisation.
// - Mac, MSIX, ou si rien ne correspond : on ouvre la page de la version comme avant.

#include <cstdlib>
#include <fstream>
#include <string>

#include <boost/filesystem.hpp>
#include <boost/property_tree/ptree.hpp>

#include <wx/process.h>
#include <wx/string.h>
#include <wx/stdpaths.h>
#include <wx/utils.h>

namespace Slic3r::GUI::apslicer {

// Lien du fichier de la dernière version trouvée (rempli par la vérification de version).
inline std::string& asset_url()
{
    static std::string url;
    return url;
}

// Le fichier de la version qui convient à cet ordinateur, ou une chaîne vide.
inline std::string pick_asset(const boost::property_tree::ptree& release)
{
    auto assets = release.get_child_optional("assets");
    if (!assets) return {};
    for (const auto& a : *assets) {
        const std::string name = a.second.get<std::string>("name", "");
        const std::string url  = a.second.get<std::string>("browser_download_url", "");
        if (name.empty() || url.empty()) continue;
#if defined(_WIN32)
#if defined(_M_ARM64) || defined(__aarch64__)
        const bool arch_ok = name.find("arm64") != std::string::npos;
#else
        const bool arch_ok = name.find("x64") != std::string::npos;
#endif
        if (name.find("Windows") != std::string::npos && name.find("MSIX") == std::string::npos &&
            name.find("portable") != std::string::npos && arch_ok)
            return url;
#elif defined(__linux__)
#if defined(__aarch64__)
        const bool arch_ok = name.find("aarch64") != std::string::npos;
#else
        const bool arch_ok = name.find("aarch64") == std::string::npos;
#endif
        if (name.find("Linux") != std::string::npos && arch_ok && std::getenv("APPIMAGE") != nullptr)
            return url;
#else
        (void) name;
#endif
    }
    return {};
}

// Lance la mise à jour. Renvoie true si elle a démarré : il faut alors fermer APslicer.
inline bool start_update(const std::string& url)
{
    if (url.empty()) return false;
    namespace fs = boost::filesystem;
    const fs::path tmp   = fs::temp_directory_path();
    const long     pid   = static_cast<long>(wxGetProcessId());
#if defined(_WIN32)
    const fs::path exe    = wxStandardPaths::Get().GetExecutablePath().ToStdWstring();
    const fs::path script = tmp / "APslicer_mise_a_jour.ps1";
    std::ofstream f(script.string(), std::ios::binary);
    f << "\xEF\xBB\xBF" // UTF-8 avec BOM pour PowerShell 5
      << "param([string]$Url, [string]$Dir, [int]$AppPid, [string]$Exe)\n"
         "$ErrorActionPreference = 'Stop'\n"
         "$Host.UI.RawUI.WindowTitle = 'APslicer - mise a jour'\n"
         "try {\n"
         "  $test = Join-Path $Dir '.apslicer_test'\n"
         "  try { Set-Content $test 'ok'; Remove-Item $test } catch {\n"
         "    $a = '-NoProfile -ExecutionPolicy Bypass -File \"{0}\" -Url \"{1}\" -Dir \"{2}\" -AppPid {3} -Exe \"{4}\"' -f $PSCommandPath, $Url, $Dir, $AppPid, $Exe\n"
         "    Start-Process powershell -Verb RunAs -ArgumentList $a; exit }\n"
         "  Write-Host 'Telechargement de la nouvelle version d''APslicer...'\n"
         "  $zip = Join-Path $env:TEMP 'APslicer_maj.zip'; $out = Join-Path $env:TEMP 'APslicer_maj'\n"
         "  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12\n"
         "  Invoke-WebRequest -Uri $Url -OutFile $zip -UseBasicParsing\n"
         "  if (Test-Path $out) { Remove-Item $out -Recurse -Force }\n"
         "  Expand-Archive $zip $out -Force\n"
         "  $src = (Get-ChildItem $out -Recurse -Filter (Split-Path $Exe -Leaf) | Select-Object -First 1).DirectoryName\n"
         "  if (-not $src) { throw 'fichier du logiciel introuvable dans le telechargement' }\n"
         "  Remove-Item (Join-Path $src 'data_dir') -Recurse -Force -ErrorAction SilentlyContinue # garder les reglages\n"
         "  Write-Host 'Fermeture d''APslicer...'\n"
         "  Wait-Process -Id $AppPid -Timeout 120 -ErrorAction SilentlyContinue\n"
         "  Write-Host 'Installation...'\n"
         "  Copy-Item (Join-Path $src '*') $Dir -Recurse -Force\n"
         "  Remove-Item $zip, $out -Recurse -Force -ErrorAction SilentlyContinue\n"
         "  Start-Process $Exe\n"
         "} catch {\n"
         "  Write-Host \"La mise a jour n'a pas pu se faire : $_\"\n"
         "  Write-Host 'Vous pouvez la telecharger sur https://github.com/AntPlayer0/APslicer/releases'\n"
         "  Read-Host 'Appuyez sur Entree pour fermer'\n"
         "}\n";
    f.close();
    if (!f) return false;
    const wxString cmd = wxString::Format(
        "powershell -NoProfile -ExecutionPolicy Bypass -File \"%s\" -Url \"%s\" -Dir \"%s\" -AppPid %ld -Exe \"%s\"",
        wxString(script.wstring()), wxString::FromUTF8(url), wxString(exe.parent_path().wstring()), pid,
        wxString(exe.wstring()));
    return wxExecute(cmd, wxEXEC_ASYNC | wxEXEC_SHOW_CONSOLE) != 0;
#elif defined(__linux__)
    const char* appimage = std::getenv("APPIMAGE");
    if (appimage == nullptr) return false;
    const fs::path script = tmp / "apslicer_mise_a_jour.sh";
    std::ofstream f(script.string());
    f << "#!/bin/sh\n"
         "# APslicer : mise a jour de l'AppImage\n"
         "URL=\"$1\"; CIBLE=\"$2\"; PID=\"$3\"; T=$(mktemp -d)\n"
         "fail() { command -v xdg-open >/dev/null && xdg-open https://github.com/AntPlayer0/APslicer/releases; exit 1; }\n"
         "command -v curl >/dev/null && command -v unzip >/dev/null || fail\n"
         "curl -fsSL \"$URL\" -o \"$T/maj.zip\" && unzip -q \"$T/maj.zip\" -d \"$T\" || fail\n"
         "NEW=$(find \"$T\" -name '*.AppImage' | head -n 1); [ -n \"$NEW\" ] || fail\n"
         "while kill -0 \"$PID\" 2>/dev/null; do sleep 1; done\n"
         "mv -f \"$NEW\" \"$CIBLE\" && chmod +x \"$CIBLE\" || fail\n"
         "rm -rf \"$T\"; nohup \"$CIBLE\" >/dev/null 2>&1 &\n";
    f.close();
    if (!f) return false;
    const wxString cmd = wxString::Format("/bin/sh \"%s\" \"%s\" \"%s\" %ld", wxString::FromUTF8(script.string()),
                                          wxString::FromUTF8(url), wxString::FromUTF8(appimage), pid);
    return wxExecute(cmd, wxEXEC_ASYNC) != 0;
#else
    (void) tmp; (void) pid;
    return false;
#endif
}

} // namespace Slic3r::GUI::apslicer
