#pragma once

// APslicer : « Améliorer mes impressions ». La personne choisit ce qu'elle voit sur sa pièce ; on lui dit quoi faire en
// une phrase et un bouton lance le bon test de calibration. Remplace un lien vers une documentation en anglais.

#include <vector>

#include <wx/sizer.h>

#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "Widgets/StaticLine.hpp"

namespace Slic3r::GUI {

class ApsGuideDialog : public DPIDialog
{
public:
    explicit ApsGuideDialog(MainFrame* parent) : DPIDialog(parent, wxID_ANY, _L("Improve my prints"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        struct Cas { wxString vu, conseil; int test; };
        const std::vector<Cas> cas{
            {_L("Weak part, or melted details"), _L("Print the temperature tower. Keep the cleanest floor that you cannot break by hand."), int(CalibKind::Temperature)},
            {_L("Gaps between the lines, or a rough top"), _L("Print the flow test. Keep the smoothest square."), int(CalibKind::FlowRatio)},
            {_L("Swollen or rounded corners"), _L("Print the Pressure advance test. Keep the value that gives the sharpest corners."), int(CalibKind::PressureAdvance)},
            {_L("Thin strings between two parts"), _L("Dry the filament first. If strings remain, print the retraction test and keep the shortest length without strings."), int(CalibKind::Retraction)},
            {_L("Waves next to the corners"), _L("Tighten the belts first. Then print the vibration test, if your printer can correct vibrations."), int(CalibKind::InputShapingFreq)},
            {_L("Bottom edge that sticks out"), _L("Raise the elephant foot compensation in the print settings, 0.05 mm at a time."), -1}};
        const int m = FromDIP(14), largeur = FromDIP(400);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* intro = new Label(this, _L("What do you see on your print? Do one test at a time, from top to bottom."));
        intro->Wrap(FromDIP(540));
        sizer->Add(intro, 0, wxEXPAND | wxALL, m);
        for (const Cas& c : cas) {
            sizer->Add(new StaticLine(this), 0, wxEXPAND | wxLEFT | wxRIGHT, m);
            auto* ligne = new wxBoxSizer(wxHORIZONTAL);
            auto* texte = new wxBoxSizer(wxVERTICAL);
            auto* vu    = new Label(this, Label::Head_14, c.vu);
            vu->Wrap(largeur);
            auto* conseil = new Label(this, Label::Body_13, c.conseil);
            conseil->SetForegroundColour(StateColor::darkModeColorFor(wxColour("#6B6B6A")));
            conseil->Wrap(largeur);
            texte->Add(vu, 0, wxBOTTOM, FromDIP(4));
            texte->Add(conseil, 0);
            texte->SetMinSize(wxSize(largeur, -1));
            ligne->Add(texte, 1, wxALIGN_CENTER_VERTICAL | wxRIGHT, m);
            if (c.test >= 0) {
                auto* bouton = new Button(this, _L("Start the test"));
                bouton->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
                bouton->Bind(wxEVT_BUTTON, [this, test = c.test](wxCommandEvent&) { m_test = test; EndModal(wxID_OK); });
                m_boutons.push_back(bouton);
                ligne->Add(bouton, 0, wxALIGN_CENTER_VERTICAL);
            }
            sizer->Add(ligne, 0, wxEXPAND | wxALL, m);
        }
        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    int test() const { return m_test; }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        for (Button* b : m_boutons) b->Rescale();
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    std::vector<Button*> m_boutons;
    int                  m_test{-1};
};

inline void aps_guide(MainFrame* fenetre)
{
    int test = -1;
    {
        ApsGuideDialog dlg(fenetre);
        if (dlg.ShowModal() == wxID_OK) test = dlg.test();
    }
    if (test >= 0) fenetre->run_calibration(CalibKind(test));
}

} // namespace Slic3r::GUI
