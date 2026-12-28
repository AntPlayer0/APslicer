#pragma once

// APslicer : en bas du panneau de gauche, les mêmes boutons qu'en haut (comme Creality Print) :
//   [ Découper la plaque        ][▲]   (« Découper », sans flèche, quand il n'y a qu'une plaque)
//   [ Exporter le fichier G-code ][▲]
// Le grand bouton fait exactement ce que fait celui du haut ; la flèche ▲ ouvre la liste des actions
// (découper la plaque / tout, imprimer, envoyer, exporter…) et le choix vaut aussi pour le bouton du haut.
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/StateColor.hpp"

#include <wx/panel.h>
#include <wx/sizer.h>

namespace Slic3r::GUI {

class ApsBoutonsBas : public wxPanel
{
public:
    explicit ApsBoutonsBas(wxWindow* parent) : wxPanel(parent, wxID_ANY)
    {
        SetBackgroundColour(parent->GetBackgroundColour());
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        for (int k = 0; k < 2; ++k) {
            const bool imprimer = k == 1;
            auto*      ligne    = new wxBoxSizer(wxHORIZONTAL);
            auto*      grand    = new Button(this, wxEmptyString);
            grand->SetStyle(imprimer ? ButtonStyle::Regular : ButtonStyle::Confirm, ButtonType::Expanded);
            grand->Bind(wxEVT_BUTTON, [imprimer](wxCommandEvent&) {
                wxGetApp().CallAfter([imprimer] { if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->apslicer_bouton_haut(imprimer); });
            });
            auto* fleche = new Button(this, wxString::FromUTF8("\xE2\x96\xB2")); // ▲
            fleche->SetStyle(imprimer ? ButtonStyle::Regular : ButtonStyle::Confirm, ButtonType::Parameter);
            fleche->SetToolTip(imprimer ? _L("Choose what this button does: print, send or export") : _L("Choose what to slice: this plate or all plates"));
            fleche->Bind(wxEVT_BUTTON, [imprimer, fleche](wxCommandEvent&) {
                if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->apslicer_menu_bouton(imprimer, fleche);
            });
            ligne->Add(grand, 1, wxEXPAND);
            ligne->Add(fleche, 0, wxEXPAND | wxLEFT, FromDIP(4));
            sizer->Add(ligne, 0, wxEXPAND | (k == 0 ? 0 : wxTOP), FromDIP(6));
            m_boutons[k] = grand;
            m_fleches[k] = fleche;
        }
        SetSizer(sizer);
        // libellé et état suivent ceux du haut (changés par le choix d'action, la découpe, etc.)
        Bind(wxEVT_IDLE, [this](wxIdleEvent& e) {
            e.Skip();
            if (const int sombre = wxGetApp().dark_mode() ? 1 : 0; sombre != m_sombre) { // sinon des traits noirs restent en mode clair
                m_sombre = sombre;
                const wxColour fond = StateColor::darkModeColorFor(*wxWHITE);
                SetBackgroundColour(fond);
                for (wxWindow* w : GetChildren()) { w->SetBackgroundColour(fond); w->Refresh(); }
                Refresh();
            }
            MainFrame* mf = wxGetApp().mainframe;
            if (mf == nullptr) return;
            // « plaque ou tout » : ce choix n'a de sens qu'à partir de 2 plaques
            if (const bool choix = mf->apslicer_plusieurs_plaques(); m_fleches[0]->IsShown() != choix) {
                m_fleches[0]->Show(choix);
                Layout();
            }
            for (int k = 0; k < 2; ++k) {
                const wxString libelle = mf->apslicer_libelle_bouton(k == 1);
                const bool     actif   = mf->apslicer_bouton_actif(k == 1);
                if (m_boutons[k]->GetLabel() != libelle) {
                    m_boutons[k]->SetLabel(libelle);
                    // Un libellé long (certaines langues) ne doit pas élargir le panneau : le bouton
                    // peut rétrécir, le texte est alors coupé (« … ») et l'info-bulle le montre en entier.
                    m_boutons[k]->wxWindow::SetMinSize(wxSize(FromDIP(60), m_boutons[k]->GetMinSize().GetHeight()));
                    m_boutons[k]->SetToolTip(libelle);
                    Layout();
                }
                if (m_boutons[k]->IsEnabled() != actif) m_boutons[k]->Enable(actif);
            }
        });
    }

private:
    Button* m_boutons[2]{nullptr, nullptr};
    Button* m_fleches[2]{nullptr, nullptr};
    int     m_sombre{-1};
};

} // namespace Slic3r::GUI
