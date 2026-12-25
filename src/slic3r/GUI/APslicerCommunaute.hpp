#pragma once

// APslicer : onglet « Communauté », à côté de « Modèles ». Pour l'instant une page « À venir » qui dit à quoi il
// servira ; en attendant, un bouton mène au Discord. Rien n'est envoyé ni reçu depuis cette page.
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"

#include <wx/panel.h>
#include <wx/sizer.h>
#include <wx/stattext.h>
#include <wx/utils.h>

namespace Slic3r::GUI {

class CommunautePanel : public wxPanel
{
public:
    explicit CommunautePanel(wxWindow* parent) : wxPanel(parent, wxID_ANY)
    {
        SetBackgroundColour(StateColor::darkModeColorFor(*wxWHITE));
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        sizer->AddStretchSpacer(1);
        auto ajouter = [&](const wxString& t, const wxFont& police, int haut) {
            auto* l = new wxStaticText(this, wxID_ANY, t, wxDefaultPosition, wxDefaultSize, wxALIGN_CENTRE_HORIZONTAL);
            l->SetFont(police);
            l->SetForegroundColour(StateColor::darkModeColorFor(wxColour("#262E30")));
            l->Wrap(FromDIP(560));
            sizer->Add(l, 0, wxALIGN_CENTER_HORIZONTAL | wxTOP, FromDIP(haut));
        };
        ajouter(_L_CONTEXT("Community", "Main tab"), Label::Head_24, 0);
        ajouter(_L("Coming soon"), Label::Head_16, 8);
        ajouter(_L("Here you will be able to share printer and filament settings, files and tips, ask questions and help each other. "
                   "Only about APslicer and 3D printing, with moderation and checked files."), Label::Body_14, 20);
        auto* b = new Button(this, _L("Meanwhile, join us on Discord"));
        b->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
        b->Bind(wxEVT_BUTTON, [](wxCommandEvent&) { wxLaunchDefaultBrowser("https://discord.gg/GpDeFfbHCJ", wxBROWSER_NEW_WINDOW); });
        sizer->Add(b, 0, wxALIGN_CENTER_HORIZONTAL | wxTOP, FromDIP(24));
        sizer->AddStretchSpacer(2);
        SetSizer(sizer);
    }
};

} // namespace Slic3r::GUI
