#pragma once

// APslicer : poignée de redimensionnement (les trois petits traits en bas à droite d'une fenêtre).
// Les fenêtres à bord redimensionnable le sont déjà par leurs bords ; la poignée le montre et donne une
// prise plus grande. Glisser la poignée agrandit ou réduit la fenêtre qui la contient (jamais sous sa taille
// minimale). La taille change pendant le geste ; si la souris est perdue (Alt+Tab…), la fenêtre garde la
// taille atteinte.

#include "GUI_App.hpp"
#include "I18N.hpp"

#include <wx/dcbuffer.h>
#include <wx/scrolwin.h>
#include <wx/sizer.h>
#include <wx/toplevel.h>
#include <wx/weakref.h>
#include <wx/window.h>

#include "libslic3r/AppConfig.hpp"

#include <algorithm>
#include <cstdlib>
#include <string>
#include <vector>

namespace Slic3r::GUI {

class ApsPoignee : public wxWindow
{
public:
    explicit ApsPoignee(wxWindow* parent)
        : wxWindow(parent, wxID_ANY, wxDefaultPosition, parent->FromDIP(wxSize(16, 16)), wxBORDER_NONE)
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetCursor(wxCursor(wxCURSOR_SIZENWSE));
        SetToolTip(_L("Drag to resize the window"));
        Bind(wxEVT_PAINT, &ApsPoignee::on_paint, this);
        Bind(wxEVT_LEFT_DOWN, &ApsPoignee::on_down, this);
        Bind(wxEVT_LEFT_UP, &ApsPoignee::on_up, this);
        Bind(wxEVT_MOTION, &ApsPoignee::on_move, this);
        Bind(wxEVT_MOUSE_CAPTURE_LOST, &ApsPoignee::on_lost, this);
    }

private:
    wxTopLevelWindow* fenetre() const { return dynamic_cast<wxTopLevelWindow*>(wxGetTopLevelParent(const_cast<ApsPoignee*>(this))); }

    void on_paint(wxPaintEvent&)
    {
        wxAutoBufferedPaintDC dc(this);
        dc.SetBackground(wxBrush(GetParent()->GetBackgroundColour()));
        dc.Clear();
        const wxSize   s = GetClientSize();
        const wxColour c = wxGetApp().dark_mode() ? wxColour(150, 150, 150) : wxColour(120, 120, 120);
        dc.SetPen(wxPen(c, std::max(1, FromDIP(1))));
        for (int k = 1; k <= 3; ++k) {
            const int d = k * FromDIP(4);
            dc.DrawLine(s.x - 2 - d, s.y - 2, s.x - 2, s.y - 2 - d);
        }
    }
    void on_down(wxMouseEvent& e)
    {
        wxTopLevelWindow* f = fenetre();
        if (f == nullptr || f->IsMaximized()) return;
        m_depart        = ClientToScreen(e.GetPosition());
        m_taille_depart = f->GetSize();
        m_actif         = true;
        if (!HasCapture()) CaptureMouse();
    }
    void on_move(wxMouseEvent& e)
    {
        if (m_actif && !e.LeftIsDown()) on_up(e); // bouton relâché ailleurs (veille, autre fenêtre) : la souris est rendue
        if (!m_actif) return;
        wxTopLevelWindow* f = fenetre();
        if (f == nullptr) return;
        const wxPoint ici = ClientToScreen(e.GetPosition());
        wxSize        n   = m_taille_depart + wxSize(ici.x - m_depart.x, ici.y - m_depart.y);
        const wxSize  mini = f->GetMinSize();
        n.x = std::max(n.x, mini.x > 0 ? mini.x : FromDIP(200));
        n.y = std::max(n.y, mini.y > 0 ? mini.y : FromDIP(150));
        // la poignée se déplace avec la fenêtre : on repart de la nouvelle position
        m_depart += wxPoint(n.x - m_taille_depart.x, n.y - m_taille_depart.y);
        m_taille_depart = n;
        f->SetSize(n);
        f->Layout();
    }
    void on_up(wxMouseEvent&)
    {
        m_actif = false;
        if (HasCapture()) ReleaseMouse();
    }
    void on_lost(wxMouseCaptureLostEvent&)
    {
        m_actif = false; // le geste est annulé : la fenêtre garde la taille atteinte (elle a été appliquée au fur et à mesure)
    }

    wxPoint m_depart;
    wxSize  m_taille_depart;
    bool    m_actif{false};
};

// APslicer : poignée sous un champ de texte (G-code, notes) : glisser vers le bas ou le haut change la hauteur
// de ce champ seulement. La page qui le contient se remet en place et sa barre de défilement suit.
class ApsPoigneeHauteur : public wxWindow
{
public:
    ApsPoigneeHauteur(wxWindow* parent, wxWindow* cible)
        : wxWindow(parent, wxID_ANY, wxDefaultPosition, parent->FromDIP(wxSize(16, 10)), wxBORDER_NONE), m_cible(cible)
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetCursor(wxCursor(wxCURSOR_SIZENS)); // flèche haut/bas sur toute la largeur, sous le champ
        // la poignée suit le champ : cachée quand le champ est caché (réglage masqué, autre mode…)
        if (m_cible != nullptr) {
            Show(m_cible->IsShown());
            m_cible->Bind(wxEVT_SHOW, &ApsPoigneeHauteur::suivre, this);
            m_min = m_cible->GetMinSize();
        }
        SetToolTip(_L("Drag to change the height of this field"));
        Bind(wxEVT_PAINT, [this](wxPaintEvent&) {
            wxAutoBufferedPaintDC dc(this);
            dc.SetBackground(wxBrush(GetParent()->GetBackgroundColour()));
            dc.Clear();
            const wxSize s = GetClientSize();
            dc.SetPen(wxPen(wxGetApp().dark_mode() ? wxColour(150, 150, 150) : wxColour(120, 120, 120), std::max(1, FromDIP(1))));
            const int cx = s.x / 2;
            for (int k = 0; k < 2; ++k) {
                const int y = s.y / 2 - FromDIP(2) + k * FromDIP(3);
                dc.DrawLine(cx - FromDIP(10), y, cx + FromDIP(10), y);
            }
        });
        Bind(wxEVT_LEFT_DOWN, [this](wxMouseEvent& e) {
            if (m_cible == nullptr) return;
            m_depart = ClientToScreen(e.GetPosition()).y;
            m_h0     = m_cible->GetSize().GetHeight();
            m_actif  = true;
            if (!HasCapture()) CaptureMouse();
        });
        Bind(wxEVT_MOTION, [this](wxMouseEvent& e) {
            if (m_actif && !e.LeftIsDown()) { m_actif = false; if (HasCapture()) ReleaseMouse(); } // bouton relâché ailleurs
            if (!m_actif || m_cible == nullptr) return;
            const int h = std::max(FromDIP(60), m_h0 + ClientToScreen(e.GetPosition()).y - m_depart);
            m_cible->SetMinSize(wxSize(m_cible->GetMinSize().GetWidth(), h));
            m_cible->SetSize(wxSize(m_cible->GetSize().GetWidth(), h));
            for (wxWindow* w = GetParent(); w != nullptr; w = w->GetParent()) {
                w->Layout();
                if (auto* sc = dynamic_cast<wxScrolledWindow*>(w)) { sc->FitInside(); break; }
                if (w->IsTopLevel()) break;
            }
        });
        Bind(wxEVT_LEFT_UP, [this](wxMouseEvent&) { m_actif = false; if (HasCapture()) ReleaseMouse(); });
        Bind(wxEVT_MOUSE_CAPTURE_LOST, [this](wxMouseCaptureLostEvent&) { m_actif = false; });
    }

    // le champ reprend sa taille normale avant de servir sur une autre page
    ~ApsPoigneeHauteur() override { if (m_cible != nullptr) m_cible->SetMinSize(m_min); }

private:
    // Le logiciel garde les champs en réserve et les réutilise sur d'autres pages, alors que la poignée est effacée avec la sienne.
    // Lié ainsi (méthode, pas fonction anonyme), wxWidgets coupe le lien tout seul ; sinon le champ réutilisé appelle une poignée morte : plantage
    void suivre(wxShowEvent& e) { Show(e.IsShown()); e.Skip(); }

    wxWeakRef<wxWindow> m_cible;
    wxSize    m_min;
    int       m_depart{0};
    int       m_h0{0};
    bool      m_actif{false};
};

// APslicer : bord droit d'un champ de texte (G-code, notes) : glisser à gauche ou à droite change sa largeur.
// Au premier geste, le champ cesse de prendre toute la largeur disponible et garde celle choisie.
class ApsPoigneeLargeur : public wxWindow
{
public:
    ApsPoigneeLargeur(wxWindow* parent, wxWindow* cible, wxSizer* rangee, wxSizer* colonne)
        : wxWindow(parent, wxID_ANY, wxDefaultPosition, parent->FromDIP(wxSize(8, 16)), wxBORDER_NONE)
        , m_cible(cible), m_rangee(rangee), m_colonne(colonne)
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetCursor(wxCursor(wxCURSOR_SIZEWE)); // flèche gauche/droite sur toute la hauteur, à droite du champ
        if (m_cible != nullptr) {
            Show(m_cible->IsShown());
            m_cible->Bind(wxEVT_SHOW, &ApsPoigneeLargeur::suivre, this);
            m_min = m_cible->GetMinSize();
        }
        SetToolTip(_L("Drag to change the width of this field"));
        Bind(wxEVT_PAINT, [this](wxPaintEvent&) {
            wxAutoBufferedPaintDC dc(this);
            dc.SetBackground(wxBrush(GetParent()->GetBackgroundColour()));
            dc.Clear();
            const wxSize s = GetClientSize();
            dc.SetPen(wxPen(wxGetApp().dark_mode() ? wxColour(150, 150, 150) : wxColour(120, 120, 120), std::max(1, FromDIP(1))));
            const int cy = s.y / 2;
            for (int k = 0; k < 2; ++k) {
                const int x = s.x / 2 - FromDIP(2) + k * FromDIP(3);
                dc.DrawLine(x, cy - FromDIP(10), x, cy + FromDIP(10));
            }
        });
        Bind(wxEVT_LEFT_DOWN, [this](wxMouseEvent& e) {
            if (m_cible == nullptr) return;
            m_depart = ClientToScreen(e.GetPosition()).x;
            m_l0     = m_cible->GetSize().GetWidth();
            m_actif  = true;
            if (!HasCapture()) CaptureMouse();
        });
        Bind(wxEVT_MOTION, [this](wxMouseEvent& e) {
            if (m_actif && !e.LeftIsDown()) { m_actif = false; if (HasCapture()) ReleaseMouse(); } // bouton relâché ailleurs
            if (!m_actif || m_cible == nullptr) return;
            const int l = std::max(FromDIP(120), m_l0 + ClientToScreen(e.GetPosition()).x - m_depart);
            if (m_rangee != nullptr && m_colonne != nullptr)
                if (wxSizerItem* it = m_rangee->GetItem(m_colonne)) it->SetProportion(0); // largeur libre, plus forcée
            m_cible->SetMinSize(wxSize(l, m_cible->GetMinSize().GetHeight()));
            m_cible->SetSize(wxSize(l, m_cible->GetSize().GetHeight()));
            for (wxWindow* w = GetParent(); w != nullptr; w = w->GetParent()) {
                w->Layout();
                if (auto* sc = dynamic_cast<wxScrolledWindow*>(w)) { sc->FitInside(); break; }
                if (w->IsTopLevel()) break;
            }
        });
        Bind(wxEVT_LEFT_UP, [this](wxMouseEvent&) { m_actif = false; if (HasCapture()) ReleaseMouse(); });
        Bind(wxEVT_MOUSE_CAPTURE_LOST, [this](wxMouseCaptureLostEvent&) { m_actif = false; });
    }

    // le champ reprend sa taille normale avant de servir sur une autre page
    ~ApsPoigneeLargeur() override { if (m_cible != nullptr) m_cible->SetMinSize(m_min); }

private:
    // Le logiciel garde les champs en réserve et les réutilise sur d'autres pages, alors que la poignée est effacée avec la sienne.
    // Lié ainsi (méthode, pas fonction anonyme), wxWidgets coupe le lien tout seul ; sinon le champ réutilisé appelle une poignée morte : plantage
    void suivre(wxShowEvent& e) { Show(e.IsShown()); e.Skip(); }

    wxWeakRef<wxWindow> m_cible;
    wxSize    m_min;
    wxSizer*  m_rangee{nullptr};
    wxSizer*  m_colonne{nullptr};
    int       m_depart{0};
    int       m_l0{0};
    bool      m_actif{false};
};

// APslicer : range un champ de texte avec sa poignée de hauteur (dessous) et de largeur (à droite).
// Le champ a sa propre case : en quittant la page, le logiciel vide la case du champ sans rien effacer (free_window, Field.cpp).
// Une poignée dans la même case resterait donc orpheline et réapparaîtrait sur les pages suivantes.
inline void aps_ajouter_champ_reglable(wxSizer* rangee, wxWindow* champ, int flags, int marge)
{
    auto* colonne = new wxBoxSizer(wxVERTICAL);
    auto* place   = new wxBoxSizer(wxVERTICAL);
    place->Add(champ, 1, wxEXPAND);
    colonne->Add(place, 1, wxEXPAND);
    colonne->Add(new ApsPoigneeHauteur(champ->GetParent(), champ), 0, wxEXPAND | wxTOP, 1);
    rangee->Add(colonne, 1, flags, marge);
    rangee->Add(new ApsPoigneeLargeur(champ->GetParent(), champ, rangee, colonne), 0, wxEXPAND | wxLEFT, 1);
}

// APslicer : barre du haut des onglets Impression, Imprimantes et Filaments. Le menu du préréglage n'occupe plus toute la
// fenêtre : une largeur raisonnable, avec « Enregistrer » juste à côté. Glisser la poignée l'allonge ou le raccourcit (double
// clic : largeur d'origine). La largeur est la même dans les trois onglets et elle est retenue. Quand la fenêtre est étroite,
// le menu et la recherche rétrécissent, sans changer la largeur choisie.
class ApsPoigneeProfil : public wxWindow
{
public:
    ApsPoigneeProfil(wxWindow* barre, wxWindow* menu, wxWindow* recherche)
        : wxWindow(barre, wxID_ANY, wxDefaultPosition, barre->FromDIP(wxSize(8, 24)), wxBORDER_NONE), m_menu(menu), m_recherche(recherche)
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetCursor(wxCursor(wxCURSOR_SIZEWE));
        SetToolTip(_L("Drag to change the width of this field"));
        toutes().push_back(this);
        Bind(wxEVT_PAINT, [this](wxPaintEvent&) {
            wxAutoBufferedPaintDC dc(this);
            dc.SetBackground(wxBrush(GetParent()->GetBackgroundColour()));
            dc.Clear();
            const wxSize s = GetClientSize();
            dc.SetPen(wxPen(wxGetApp().dark_mode() ? wxColour(150, 150, 150) : wxColour(120, 120, 120), std::max(1, FromDIP(1))));
            for (int k = 0; k < 2; ++k) {
                const int x = s.x / 2 - FromDIP(2) + k * FromDIP(3);
                dc.DrawLine(x, s.y / 2 - FromDIP(7), x, s.y / 2 + FromDIP(7));
            }
        });
        Bind(wxEVT_LEFT_DOWN, [this](wxMouseEvent& e) {
            m_depart = ClientToScreen(e.GetPosition()).x;
            m_l0     = m_menu->GetSize().GetWidth();
            m_actif  = true;
            if (!HasCapture()) CaptureMouse();
        });
        Bind(wxEVT_MOTION, [this](wxMouseEvent& e) {
            if (m_actif && !e.LeftIsDown()) fin(); // bouton relâché ailleurs
            if (!m_actif) return;
            choisie() = std::clamp(ToDIP(m_l0 + ClientToScreen(e.GetPosition()).x - m_depart), MINI, 2000);
            placer();
            GetParent()->Layout();
        });
        Bind(wxEVT_LEFT_UP, [this](wxMouseEvent&) { fin(); });
        Bind(wxEVT_LEFT_DCLICK, [this](wxMouseEvent&) { choisie() = ORIGINE; m_actif = true; fin(); });
        Bind(wxEVT_MOUSE_CAPTURE_LOST, [this](wxMouseCaptureLostEvent&) { m_actif = false; });
        barre->Bind(wxEVT_SIZE, &ApsPoigneeProfil::taille, this); // la mise en page normale suit
    }

    ~ApsPoigneeProfil() override { toutes().erase(std::remove(toutes().begin(), toutes().end(), this), toutes().end()); }

private:
    static std::vector<ApsPoigneeProfil*>& toutes() // une par onglet : elles gardent la même largeur
    {
        static std::vector<ApsPoigneeProfil*> v;
        return v;
    }
    void taille(wxSizeEvent& e) { placer(); e.Skip(); }
    static constexpr int ORIGINE = 400, MINI = 140; // sans l'agrandissement de Windows

    static int& choisie()
    {
        static int l = 0;
        if (l == 0) {
            const std::string s = wxGetApp().app_config != nullptr ? wxGetApp().app_config->get("apslicer_largeur_profil") : std::string();
            l = s.empty() ? ORIGINE : std::clamp(std::atoi(s.c_str()), MINI, 2000);
        }
        return l;
    }
    // Largeurs du menu et de la recherche selon la place qui reste
    void placer()
    {
        wxSizer* rangee = GetParent()->GetSizer();
        if (rangee == nullptr) return;
        int autres = 0;
        for (wxSizerItem* it : rangee->GetChildren()) {
            if (!it->IsShown()) continue;
            const wxSize mini = it->CalcMin(); // avec les marges
            const wxWindow* w = it->GetWindow();
            autres += w == m_menu || w == m_recherche ? mini.x - w->GetMinSize().x : mini.x;
        }
        const int libre = GetParent()->GetClientSize().x - autres, menu = FromDIP(choisie()), r_mini = FromDIP(160), r_max = FromDIP(300);
        const int r = std::clamp(libre - menu, r_mini, r_max);
        // la hauteur est donnée : ce menu prend sinon sa hauteur du moment, et elle vaut zéro à l'ouverture de la fenêtre
        const int h = m_menu->GetMinSize().y > FromDIP(16) ? m_menu->GetMinSize().y : 3 * wxGetApp().em_unit();
        m_menu->SetMinSize(wxSize(std::clamp(menu, FromDIP(80), std::max(FromDIP(80), libre - r)), h));
        m_recherche->SetMinSize(wxSize(r, -1));
    }
    void fin()
    {
        const bool geste = m_actif;
        m_actif = false;
        if (HasCapture()) ReleaseMouse();
        if (!geste) return;
        if (wxGetApp().app_config != nullptr) wxGetApp().app_config->set("apslicer_largeur_profil", std::to_string(choisie()));
        for (ApsPoigneeProfil* p : toutes()) { p->placer(); p->GetParent()->Layout(); }
    }

    wxWindow *m_menu, *m_recherche;
    int       m_depart{0}, m_l0{0};
    bool      m_actif{false};
};

} // namespace Slic3r::GUI
