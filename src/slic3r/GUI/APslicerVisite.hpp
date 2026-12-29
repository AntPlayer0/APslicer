#pragma once

// APslicer : la petite visite pour débuter. Quelques pages courtes, qu'on peut passer, ouvertes au premier démarrage puis
// par le bouton « Aide ». La fenêtre ne bloque pas le logiciel : on peut essayer tout en lisant.

#include <algorithm>
#include <utility>
#include <vector>

#include <wx/sizer.h>
#include <wx/weakref.h>

#include "GUI.hpp"
#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "format.hpp"
#include "libslic3r/AppConfig.hpp"

namespace Slic3r::GUI {

class ApsVisiteDialog : public DPIDialog
{
public:
    explicit ApsVisiteDialog(MainFrame* parent) : DPIDialog(parent, wxID_ANY, _L("Discover APslicer"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        const wxString ctrl = from_u8(shortkey_ctrl_prefix());
        m_pages = {
            {_L("Printer"), _L("Choose your printer and your filament in the settings panel. The right settings are applied for you.")},
            {_L("Model"), _L("Drag a file onto the plate, or pick one in the Models tab. APslicer places it for you.")},
            {_L("View"), _L("Hold the left button and move the mouse to turn the view. Hold the right button to move it. Use the wheel to zoom.")},
            // TRN %1% is the keyboard prefix, such as "Ctrl+"
            {_L("Selection"), format_wxstr(_L("Click a part to select it.\n%1%click: add other parts, one by one.\nDouble-click the plate, or %1%A: select everything.\nThe Delete key removes the selection, and %1%Z brings it back."), ctrl)},
            {_L("Slice"), _L("Slicing prepares the print, then shows the time and the filament it needs.")},
            {_L_CONTEXT("Print", "Verb"), _L("Send the print to your printer, or save the file to a memory card.\nTo read this guide again, use the Help button at the top.")}};

        const int m = FromDIP(18), largeur = FromDIP(420);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        m_numero = new Label(this, Label::Body_12, "");
        m_numero->SetForegroundColour(StateColor::darkModeColorFor(wxColour("#6B6B6A")));
        m_titre = new Label(this, Label::Head_16, "");
        m_texte = new Label(this, Label::Body_14, "");
        sizer->Add(m_numero, 0, wxLEFT | wxRIGHT | wxTOP, m);
        sizer->Add(m_titre, 0, wxEXPAND | wxLEFT | wxRIGHT | wxTOP, m);
        sizer->Add(m_texte, 1, wxEXPAND | wxALL, m);

        auto* bas = new wxBoxSizer(wxHORIZONTAL);
        m_passer  = bouton(_L("Skip"), ButtonStyle::Regular, [this] { Close(); });
        m_avant   = bouton(_L_CONTEXT("Back", "Navigation"), ButtonStyle::Regular, [this] { aller(m_page - 1); });
        m_suivant = bouton(_L("Next"), ButtonStyle::Confirm, [this] {
            if (m_page + 1 < int(m_pages.size())) aller(m_page + 1);
            else Close();
        });
        bas->Add(m_passer, 0, wxALIGN_CENTER_VERTICAL);
        bas->AddStretchSpacer(1);
        bas->Add(m_avant, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP(10));
        bas->Add(m_suivant, 0, wxALIGN_CENTER_VERTICAL);
        sizer->Add(bas, 0, wxEXPAND | wxLEFT | wxRIGHT | wxBOTTOM, m);

        // La fenêtre prend la taille de la page la plus longue : les boutons ne bougent pas d'une page à l'autre
        int haut = 0;
        for (const auto& [titre, texte] : m_pages) {
            m_texte->SetLabel(texte);
            m_texte->Wrap(largeur);
            haut = std::max(haut, m_texte->GetBestSize().y);
        }
        m_texte->SetMinSize(wxSize(largeur, haut));
        m_largeur = largeur;
        SetSizerAndFit(sizer);
        CenterOnParent();
        Bind(wxEVT_CLOSE_WINDOW, [this](wxCloseEvent&) { Destroy(); });
        // Échap ferme aussi la visite
        Bind(wxEVT_CHAR_HOOK, [this](wxKeyEvent& e) {
            if (e.GetKeyCode() == WXK_ESCAPE) Close();
            else e.Skip();
        });
        wxGetApp().UpdateDlgDarkUI(this);
        aller(0);
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        for (Button* b : {m_passer, m_avant, m_suivant}) b->Rescale();
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    template<class F> Button* bouton(const wxString& texte, ButtonStyle style, F action)
    {
        auto* b = new Button(this, texte);
        b->SetStyle(style, ButtonType::Choice);
        b->Bind(wxEVT_BUTTON, [action](wxCommandEvent&) { action(); });
        return b;
    }

    void aller(int page)
    {
        m_page = page;
        m_numero->SetLabel(wxString::Format("%d / %d", page + 1, int(m_pages.size())));
        m_titre->SetLabel(m_pages[page].first);
        m_texte->SetLabel(m_pages[page].second);
        m_texte->Wrap(m_largeur);
        m_avant->Enable(page > 0);
        m_suivant->SetLabel(page + 1 < int(m_pages.size()) ? _L("Next") : _L("Finish"));
        Layout();
        Refresh();
    }

    std::vector<std::pair<wxString, wxString>> m_pages;
    Label *m_numero{nullptr}, *m_titre{nullptr}, *m_texte{nullptr};
    Button *m_passer{nullptr}, *m_avant{nullptr}, *m_suivant{nullptr};
    int m_page{0}, m_largeur{0};
};

inline void aps_visite()
{
    static wxWeakRef<ApsVisiteDialog> ouverte;
    MainFrame* fenetre = wxGetApp().mainframe;
    if (fenetre == nullptr) return;
    wxGetApp().app_config->set_bool("apslicer_visite_vue", true);
    fenetre->select_tab(TAB_ID_PREPARE);
    if (!ouverte) ouverte = new ApsVisiteDialog(fenetre);
    ouverte->Show();
    ouverte->Raise();
}

// Au tout premier démarrage seulement
inline void aps_visite_premiere_fois()
{
    if (!wxGetApp().app_config->get_bool("apslicer_visite_vue")) aps_visite();
}

} // namespace Slic3r::GUI
