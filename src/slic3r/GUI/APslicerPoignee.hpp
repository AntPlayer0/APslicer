#pragma once

// APslicer : poignée de redimensionnement (les trois petits traits en bas à droite d'une fenêtre).
// Les fenêtres à bord redimensionnable le sont déjà par leurs bords ; la poignée le montre et donne une
// prise plus grande. Glisser la poignée agrandit ou réduit la fenêtre qui la contient (jamais sous sa taille
// minimale). La taille change pendant le geste ; si la souris est perdue (Alt+Tab…), la fenêtre garde la
// taille atteinte.

#include "GUI_App.hpp"
#include "I18N.hpp"

#include <wx/dcbuffer.h>
#include <wx/toplevel.h>
#include <wx/window.h>

#include <algorithm>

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

} // namespace Slic3r::GUI
