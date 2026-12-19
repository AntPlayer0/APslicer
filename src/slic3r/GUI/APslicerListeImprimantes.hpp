#pragma once

// APslicer : liste des imprimantes dans le panneau de gauche, au lieu d'un menu déroulant.
// Jusqu'à 5 imprimantes, la liste s'allonge ; au-delà, elle garde la hauteur de 5 lignes, se fait défiler à
// la molette et une case de recherche apparaît au-dessus. Un clic choisit l'imprimante (comme le menu
// déroulant, mêmes réglages et même plateau). Clic droit : la ligne est d'abord choisie, puis le menu
// (Modifier, Supprimer) agit toujours sur l'imprimante choisie.
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "Plater.hpp"
#include "PresetComboBoxes.hpp"
#include "Tab.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "Widgets/TextInput.hpp"
#include "APslicerSupprimer.hpp"
#include "APslicerTheme.hpp"

#include <wx/menu.h>
#include <wx/panel.h>
#include <wx/scrolwin.h>
#include <wx/sizer.h>
#include <wx/stattext.h>

#include <functional>
#include <string>
#include <vector>

namespace Slic3r::GUI {

class ApsListeImprimantes : public wxPanel
{
public:
    ApsListeImprimantes(wxWindow* parent, PlaterPresetComboBox* combo) : wxPanel(parent, wxID_ANY), m_combo(combo)
    {
        SetBackgroundColour(parent->GetBackgroundColour());
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        m_recherche = new ::TextInput(this, wxEmptyString, wxEmptyString, "search", wxDefaultPosition, wxDefaultSize, wxTE_PROCESS_ENTER);
        m_recherche->GetTextCtrl()->SetHint(_L("Search a printer"));
        m_recherche->GetTextCtrl()->Bind(wxEVT_TEXT, [this](wxCommandEvent& e) {
            m_filtre = m_recherche->GetTextCtrl()->GetValue().Lower();
            m_signature.clear();
            rafraichir();
            e.Skip();
        });
        sizer->Add(m_recherche, 0, wxEXPAND | wxBOTTOM, FromDIP(4));
        m_liste = new wxScrolledWindow(this, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxVSCROLL | wxBORDER_NONE);
        m_liste->SetBackgroundColour(GetBackgroundColour());
        m_liste->SetScrollRate(0, FromDIP(8));
        m_lignes = new wxBoxSizer(wxVERTICAL);
        m_liste->SetSizer(m_lignes);
        sizer->Add(m_liste, 0, wxEXPAND);
        SetSizer(sizer);
        // la liste suit le menu déroulant (ajout, suppression, autre choix) sans rien brancher ailleurs
        Bind(wxEVT_IDLE, [this](wxIdleEvent& e) { rafraichir(); e.Skip(); });
        rafraichir();
    }

private:
    static constexpr int VISIBLES = 5;

    bool est_imprimante(int i) const
    {
        const auto marker = reinterpret_cast<size_t>(m_combo->GetClientData(i));
        return !(marker >= PresetComboBox::LABEL_ITEM_DISABLED && marker < PresetComboBox::LABEL_ITEM_MAX);
    }

    void rafraichir()
    {
        if (m_combo == nullptr) return;
        std::vector<int> index;
        std::string      sig = std::to_string(m_combo->GetSelection()) + "|" + into_u8(m_filtre) + "|" + (wxGetApp().dark_mode() ? "d" : "c") + ::aptheme::accent_cstr();
        int              total = 0;
        for (int i = 0; i < int(m_combo->GetCount()); ++i) {
            if (!est_imprimante(i)) continue;
            ++total;
            const wxString nom = m_combo->GetString(i);
            sig += "|" + into_u8(nom);
            if (m_filtre.empty() || nom.Lower().Find(m_filtre) != wxNOT_FOUND) index.push_back(i);
        }
        if (sig == m_signature) return;
        m_signature = sig;

        Freeze();
        m_liste->DestroyChildren();
        m_lignes->Clear(false);
        const bool    sombre  = wxGetApp().dark_mode();
        const wxColour fond   = GetBackgroundColour();
        const wxColour choisi = sombre ? wxColour(::aptheme::shade(1)) : wxColour(::aptheme::shade(7));
        const wxColour texte  = StateColor::darkModeColorFor(wxColour("#262E30"));
        const int      haut   = FromDIP(28);
        for (int i : index) {
            const bool sel   = i == m_combo->GetSelection();
            auto*      ligne = new wxPanel(m_liste, wxID_ANY, wxDefaultPosition, wxSize(-1, haut));
            ligne->SetBackgroundColour(sel ? choisi : fond);
            auto* nom = new wxStaticText(ligne, wxID_ANY, (sel ? wxString::FromUTF8("\xE2\x9C\x93 ") : wxString("   ")) + m_combo->GetString(i));
            nom->SetFont(sel ? Label::Head_13 : Label::Body_13);
            nom->SetForegroundColour(sel && !sombre ? wxColour("#1E1E1E") : (sel ? *wxWHITE : texte));
            auto* hs = new wxBoxSizer(wxHORIZONTAL);
            hs->Add(nom, 1, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(8));
            ligne->SetSizer(hs);
            ligne->SetCursor(wxCursor(wxCURSOR_HAND));
            nom->SetCursor(wxCursor(wxCURSOR_HAND));
            auto clic   = [this, i](wxMouseEvent&) { CallAfter([this, i] { choisir(i); }); };
            auto droit  = [this, i](wxMouseEvent&) { CallAfter([this, i] { choisir(i); menu(); }); };
            for (wxWindow* w : {static_cast<wxWindow*>(ligne), static_cast<wxWindow*>(nom)}) {
                w->Bind(wxEVT_LEFT_DOWN, clic);
                w->Bind(wxEVT_RIGHT_DOWN, droit);
                w->Bind(wxEVT_MOUSEWHEEL, [this](wxMouseEvent& e) { // la molette fait défiler la liste
                    int x = 0, y = 0;
                    m_liste->GetViewStart(&x, &y);
                    m_liste->Scroll(x, std::max(0, y - e.GetWheelRotation() / std::max(1, e.GetWheelDelta()) * 3));
                });
            }
            m_lignes->Add(ligne, 0, wxEXPAND | wxBOTTOM, FromDIP(1));
        }
        const int n = std::min<int>(int(index.size()), VISIBLES);
        m_liste->SetMinSize(wxSize(-1, std::max(1, n) * (haut + FromDIP(1))));
        m_liste->SetMaxSize(wxSize(-1, std::max(1, n) * (haut + FromDIP(1))));
        m_recherche->Show(total > VISIBLES);
        Show(total >= 2); // une seule imprimante : le menu au-dessus suffit
        m_liste->FitInside();
        Layout();
        Thaw();
        for (wxWindow* w = GetParent(); w != nullptr; w = w->GetParent()) {
            w->Layout();
            if (auto* sc = dynamic_cast<wxScrolledWindow*>(w)) { sc->FitInside(); break; }
            if (w->IsTopLevel()) break;
        }
    }

    // même chemin que le menu déroulant : mêmes réglages, même plateau, mêmes vérifications
    void choisir(int i)
    {
        if (m_combo == nullptr || i < 0 || i >= int(m_combo->GetCount()) || i == m_combo->GetSelection()) return;
        m_combo->SetSelection(i);
        wxCommandEvent ev(wxEVT_COMBOBOX, m_combo->GetId());
        ev.SetEventObject(m_combo);
        ev.SetInt(i);
        m_combo->GetEventHandler()->ProcessEvent(ev);
        m_signature.clear();
    }

    void menu()
    {
        wxMenu m;
        const int id_modifier = wxWindow::NewControlId(), id_supprimer = wxWindow::NewControlId();
        m.Append(id_modifier, _L("Edit printer settings"));
        m.AppendSeparator();
        m.Append(id_supprimer, _L("Delete this printer"));
        m.Bind(wxEVT_MENU, [](wxCommandEvent&) {
            if (Tab* t = wxGetApp().get_tab(Preset::TYPE_PRINTER)) wxGetApp().mainframe->select_tab(static_cast<wxPanel*>(t));
        }, id_modifier);
        m.Bind(wxEVT_MENU, [](wxCommandEvent&) { wxGetApp().CallAfter([] { apslicer_supprimer_imprimante(); }); }, id_supprimer);
        PopupMenu(&m);
    }

    PlaterPresetComboBox* m_combo{nullptr};
    ::TextInput*          m_recherche{nullptr};
    wxScrolledWindow*     m_liste{nullptr};
    wxBoxSizer*           m_lignes{nullptr};
    wxString              m_filtre;
    std::string           m_signature;
};

} // namespace Slic3r::GUI
