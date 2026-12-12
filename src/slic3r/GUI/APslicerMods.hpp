#pragma once

// APslicer : « Mon imprimante est modifiée ». L'utilisateur dit ce qu'il a changé sur sa machine
// (extrudeur, firmware, palpeur, buse) et APslicer adapte les réglages de l'imprimante, puis les
// enregistre comme une nouvelle imprimante « … (modifiée) ». Les valeurs viennent des profils
// d'origine des slicers pour des machines équivalentes (direct drive ≈ 0,8 mm de rétraction,
// bowden ≈ 5 mm), et la hauteur de couche suit la buse (25 % à 75 % de son diamètre).
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "format.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "Tab.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <wx/sizer.h>
#include <wx/stattext.h>

#include <algorithm>
#include <cmath>
#include <regex>
#include <string>
#include <vector>

namespace Slic3r::GUI {

class ApslicerModsDialog : public DPIDialog
{
public:
    explicit ApslicerModsDialog(wxWindow* parent)
        : DPIDialog(parent ? parent : static_cast<wxWindow*>(wxGetApp().mainframe), wxID_ANY, _L("My printer is modified"),
                    wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        auto* sizer = new wxBoxSizer(wxVERTICAL);

        auto* intro = new wxStaticText(this, wxID_ANY,
            _L("Tell APslicer what you changed on your printer. The settings adapt and are saved as a new printer, the original one is kept."));
        intro->Wrap(FromDIP(460));
        sizer->Add(intro, 0, wxALL, FromDIP(14));

        auto* grid = new wxFlexGridSizer(2, FromDIP(8), FromDIP(12));
        grid->AddGrowableCol(1, 1);
        auto ligne = [&](const wxString& titre, const std::vector<wxString>& choix) {
            grid->Add(new wxStaticText(this, wxID_ANY, titre), 0, wxALIGN_CENTER_VERTICAL);
            auto* c = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(260), -1), 0, nullptr, wxCB_READONLY);
            for (const wxString& s : choix) c->Append(s);
            c->SetSelection(0);
            grid->Add(c, 1, wxEXPAND);
            return c;
        };
        m_extruder = ligne(_L("Extruder:"), {_L("Original (unchanged)"), _L("Direct Drive"), _L("Bowden")});
        m_firmware = ligne(_L("Firmware:"), {_L("Original (unchanged)"), "Klipper", "Marlin 2", "RepRapFirmware"});
        m_probe    = ligne(_L("Automatic bed levelling probe (BLTouch, CR Touch…):"), {_L("Original (unchanged)"), _L("Added")});
        m_nozzle   = ligne(_L("Nozzle diameter:"), {_L("Original (unchanged)"), "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"});
        sizer->Add(grid, 0, wxEXPAND | wxLEFT | wxRIGHT, FromDIP(14));

        auto* btns = new DialogButtons(this, {"OK", "Cancel"});
        btns->GetOK()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { appliquer(); EndModal(wxID_OK); });
        btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(btns, 0, wxEXPAND | wxTOP, FromDIP(12));

        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    static void tout(DynamicPrintConfig& cfg, const char* cle, double v)
    {
        if (auto* o = cfg.option<ConfigOptionFloats>(cle))
            for (auto& x : o->values) x = v;
    }

    void appliquer()
    {
        PresetBundle&       bundle  = *wxGetApp().preset_bundle;
        Preset&             edited  = bundle.printers.get_edited_preset();
        DynamicPrintConfig& cfg     = edited.config;
        wxString            resume;

        if (const int e = m_extruder->GetSelection(); e > 0) {
            const bool dd = e == 1;
            if (auto* o = cfg.option<ConfigOptionEnumsGeneric>("extruder_type"))
                for (auto& x : o->values) x = dd ? etDirectDrive : etBowden;
            tout(cfg, "retraction_length", dd ? 0.8 : 5.0);
            tout(cfg, "retraction_speed", dd ? 40.0 : 45.0);
            resume += dd ? _L("Direct drive: retraction 0.8 mm at 40 mm/s.") : _L("Bowden: retraction 5 mm at 45 mm/s.");
            resume += "\n";
        }
        if (const int f = m_firmware->GetSelection(); f > 0) {
            const GCodeFlavor fl = f == 1 ? gcfKlipper : f == 2 ? gcfMarlinFirmware : gcfRepRapFirmware;
            cfg.set_key_value("gcode_flavor", new ConfigOptionEnum<GCodeFlavor>(fl));
            resume += _L("Firmware changed.") + "\n";
        }
        if (m_probe->GetSelection() == 1) {
            if (auto* sg = cfg.option<ConfigOptionString>("machine_start_gcode"); sg != nullptr &&
                !std::regex_search(sg->value, std::regex(R"((^|\n)\s*(G29|M420|BED_MESH_CALIBRATE|G80))")) &&
                std::regex_search(sg->value, std::regex(R"((^|\n)\s*G28)"))) {
                const bool klipper = cfg.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor") &&
                                     cfg.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor")->value == gcfKlipper;
                const std::string niveau = klipper ? "BED_MESH_CALIBRATE ; APslicer : palpeur ajouté" : "G29 ; APslicer : palpeur ajouté";
                sg->value = std::regex_replace(sg->value, std::regex(R"(((^|\n)\s*G28[^\n]*))"), "$1\n" + niveau,
                                               std::regex_constants::format_first_only);
                resume += _L("Automatic levelling added after homing.") + "\n";
            }
        }
        if (const int n = m_nozzle->GetSelection(); n > 0) {
            const double d = std::stod(into_u8(m_nozzle->GetString(n)));
            tout(cfg, "nozzle_diameter", d);
            tout(cfg, "max_layer_height", std::round(d * 0.75 * 100.) / 100.);
            tout(cfg, "min_layer_height", std::max(0.04, std::round(d * 0.2 * 100.) / 100.));
            resume += format_wxstr(_L("Nozzle %1% mm: layer heights from %2% to %3% mm."), m_nozzle->GetString(n),
                                   std::max(0.04, std::round(d * 0.2 * 100.) / 100.), std::round(d * 0.75 * 100.) / 100.) + "\n";
        }
        if (resume.empty()) return;

        Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER);
        if (tab == nullptr) return;
        tab->update_dirty();
        tab->reload_config();
        const std::string suffixe = " (modifi" "\xc3\xa9" "e)"; // « (modifiée) » en UTF-8
        const std::string nom     = edited.name.find(suffixe) == std::string::npos ? edited.name + suffixe : edited.name;
        tab->save_preset(nom);
        MessageDialog(this, resume + "\n" + format_wxstr(_L("Saved as \"%1%\"."), from_u8(nom)), _L("My printer is modified"),
                      wxOK | wxICON_INFORMATION).ShowModal();
    }

    ::ComboBox* m_extruder = nullptr;
    ::ComboBox* m_firmware = nullptr;
    ::ComboBox* m_probe    = nullptr;
    ::ComboBox* m_nozzle   = nullptr;
};

} // namespace Slic3r::GUI
