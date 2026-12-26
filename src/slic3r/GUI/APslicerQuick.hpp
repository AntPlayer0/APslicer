#pragma once

// APslicer : réglages rapides du panneau Préparer, comme dans PrusaSlicer (supports, remplissage, bordure).
// Ils modifient le profil d'impression en cours, exactement comme la page « Réglages d'impression ».
#include "APslicerTheme.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "Plater.hpp"
#include "Tab.hpp"
#include "Widgets/CheckBox.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <wx/panel.h>
#include <wx/sizer.h>
#include <wx/stattext.h>
#include <wx/timer.h>

#include <string>

namespace Slic3r::GUI {

class ApslicerQuickSettings : public wxPanel
{
public:
    explicit ApslicerQuickSettings(wxWindow* parent) : wxPanel(parent, wxID_ANY)
    {
        SetBackgroundColour(parent->GetBackgroundColour());
        auto* grid = new wxFlexGridSizer(2, FromDIP(4), FromDIP(8));
        grid->AddGrowableCol(1, 1);

        grid->Add(new wxStaticText(this, wxID_ANY, _L("Supports:")), 0, wxALIGN_CENTER_VERTICAL);
        m_supports = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(-1, FromDIP(26)), 0, nullptr, wxCB_READONLY);
        m_supports->Append(_L("None"));
        m_supports->Append(_L("Support on build plate only"));
        m_supports->Append(_L("Everywhere"));
        // le texte le plus long varie selon la langue : la liste suit la largeur du panneau sans l'élargir
        m_supports->SetMinSize(wxSize(FromDIP(60), FromDIP(26)));
        grid->Add(m_supports, 1, wxEXPAND);

        grid->Add(new wxStaticText(this, wxID_ANY, _L("Infill:")), 0, wxALIGN_CENTER_VERTICAL);
        auto* row = new wxBoxSizer(wxHORIZONTAL);
        m_infill = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(90), FromDIP(26)), 0, nullptr, wxCB_READONLY);
        for (const char* v : {"0%", "5%", "10%", "15%", "20%", "25%", "30%", "40%", "50%", "70%", "100%"}) m_infill->Append(v);
        row->Add(m_infill, 0, wxALIGN_CENTER_VERTICAL);
        row->AddSpacer(FromDIP(16));
        m_brim = new ::CheckBox(this);
        row->Add(m_brim, 0, wxALIGN_CENTER_VERTICAL);
        row->Add(new wxStaticText(this, wxID_ANY, _L("Brim")), 0, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(4));
        grid->Add(row, 1, wxEXPAND);

        auto* outer = new wxBoxSizer(wxVERTICAL);
        outer->Add(grid, 0, wxEXPAND | wxALL, FromDIP(8));
        SetSizer(outer);

        m_supports->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            const int s = m_supports->GetSelection();
            change([s](DynamicPrintConfig& c) {
                c.set_key_value("enable_support", new ConfigOptionBool(s > 0));
                c.set_key_value("support_on_build_plate_only", new ConfigOptionBool(s == 1));
            });
        });
        m_infill->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            double v = 0.;
            m_infill->GetValue().BeforeFirst('%').ToDouble(&v);
            change([v](DynamicPrintConfig& c) { c.set_key_value("sparse_infill_density", new ConfigOptionPercent(v)); });
        });
        m_brim->Bind(wxEVT_TOGGLEBUTTON, [this](wxCommandEvent& e) {
            const bool on = m_brim->GetValue();
            change([on](DynamicPrintConfig& c) { c.set_key_value("brim_type", new ConfigOptionEnum<BrimType>(on ? btAutoBrim : btNoBrim)); });
            e.Skip();
        });
        // passage du mode sombre au mode clair : textes et fond suivent tout de suite
        Bind(wxEVT_IDLE, [this](wxIdleEvent& e) { e.Skip(); couleurs(); });
        couleurs();
        // le profil peut changer ailleurs (page des réglages, autre préréglage) : on suit
        m_timer.SetOwner(this);
        Bind(wxEVT_TIMER, [this](wxTimerEvent&) { if (IsShownOnScreen()) refresh(); });
        m_timer.Start(1000);
        refresh();
    }

    ~ApslicerQuickSettings() override { m_timer.Stop(); }

private:
    template<class F> void change(F&& f)
    {
        DynamicPrintConfig& cfg = wxGetApp().preset_bundle->prints.get_edited_preset().config;
        f(cfg);
        if (Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINT)) {
            tab->update_dirty();
            tab->reload_config();
        }
        if (wxGetApp().plater() != nullptr) wxGetApp().plater()->update();
    }

    void couleurs()
    {
        const int g = ::aptheme::generation() * 2 + (wxGetApp().dark_mode() ? 1 : 0);
        if (g == m_couleurs) return;
        m_couleurs = g;
        const wxColour fond = StateColor::darkModeColorFor(*wxWHITE), texte = StateColor::darkModeColorFor("#262E30");
        SetBackgroundColour(fond);
        for (wxWindow* w : GetChildren())
            if (auto* t = dynamic_cast<wxStaticText*>(w)) {
                t->SetBackgroundColour(fond);
                t->SetForegroundColour(texte);
            }
        Refresh();
    }

    void refresh()
    {
        if (wxGetApp().preset_bundle == nullptr) return;
        const DynamicPrintConfig& cfg = wxGetApp().preset_bundle->prints.get_edited_preset().config;
        const auto* es = cfg.option<ConfigOptionBool>("enable_support");
        const auto* bp = cfg.option<ConfigOptionBool>("support_on_build_plate_only");
        const int   s  = (es && es->value) ? ((bp && bp->value) ? 1 : 2) : 0;
        if (m_supports->GetSelection() != s) m_supports->SetSelection(s);
        if (const auto* d = cfg.option<ConfigOptionPercent>("sparse_infill_density")) {
            const wxString v = wxString::Format("%g%%", d->value);
            if (m_infill->GetValue() != v) m_infill->SetValue(v);
        }
        if (const auto* b = cfg.option<ConfigOptionEnum<BrimType>>("brim_type")) {
            const bool on = b->value != btNoBrim;
            if (m_brim->GetValue() != on) m_brim->SetValue(on);
        }
    }

    ::ComboBox* m_supports = nullptr;
    ::ComboBox* m_infill   = nullptr;
    ::CheckBox* m_brim     = nullptr;
    int         m_couleurs = -1;
    wxTimer     m_timer;
};

} // namespace Slic3r::GUI
