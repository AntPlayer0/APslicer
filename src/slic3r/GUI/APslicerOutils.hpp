#pragma once

// APslicer : « Déplacer les outils ». Les outils de la barre du plateau apparaissent comme de vraies icônes : on les
// glisse pour changer leur ordre, un clic les cache ou les montre. La fenêtre « Choisir les outils » reste pour le détail.

#include <algorithm>
#include <map>
#include <string>
#include <utility>
#include <vector>

#include <boost/filesystem/operations.hpp>
#include <wx/dcbuffer.h>
#include <wx/sizer.h>
#include <wx/window.h>

#include "APslicerTheme.hpp"
#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "ToolbarCustomizeDialog.hpp"
#include "ToolbarLayout.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/Utils.hpp"
#include "wxExtensions.hpp"

namespace Slic3r::GUI {

inline std::string aps_icone_outil(const std::string& id)
{
    static const std::map<std::string, std::string> noms{
        {"add", "toolbar_open"}, {"addplate", "toolbar_add_plate"}, {"orient", "toolbar_orient"}, {"arrange", "toolbar_arrange"},
        {"more", "instance_add"}, {"fewer", "instance_remove"}, {"splitobjects", "split_objects"}, {"splitvolumes", "split_parts"},
        {"layersediting", "toolbar_variable_layer_height"}, {"deleteall", "aps_delete_all"}, {"mesh_boolean", "toolbar_meshboolean"},
        {"fdm_supports", "toolbar_support"}, {"fuzzy_skin", "toolbar_fuzzy_skin_paint"}, {"mmu_segmentation", "mmu_segmentation"},
        {"emboss", "toolbar_text"}, {"brim_ears", "toolbar_brimears"}};
    const auto it = noms.find(id);
    std::string nom = it != noms.end() ? it->second : std::string();
    auto existe = [](const std::string& n) { return boost::filesystem::exists(Slic3r::var(n + ".svg")); };
    if (nom.empty()) nom = existe("aps_" + id) ? "aps_" + id : "toolbar_" + id;
    if (wxGetApp().dark_mode() && existe(nom + "_dark")) nom += "_dark";
    return existe(nom) ? nom : std::string();
}

class ApsGrilleOutils : public wxWindow
{
public:
    ApsGrilleOutils(wxWindow* parent, ToolbarGroupLayout& liste) : wxWindow(parent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxBORDER_NONE | wxWANTS_CHARS), m_liste(liste)
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetFont(Label::Body_12);
        rescale();
        Bind(wxEVT_PAINT, &ApsGrilleOutils::peindre, this);
        Bind(wxEVT_SIZE, [this](wxSizeEvent& e) { Refresh(); e.Skip(); });
        Bind(wxEVT_LEFT_DOWN, [this](wxMouseEvent& e) {
            SetFocus();
            m_tenu = case_a(e.GetPosition());
            m_depart = m_souris = e.GetPosition();
            m_bouge = false;
            if (m_tenu >= 0) { m_choisi = m_tenu; if (!HasCapture()) CaptureMouse(); }
            Refresh();
        });
        Bind(wxEVT_MOTION, [this](wxMouseEvent& e) {
            m_souris = e.GetPosition();
            if (m_tenu >= 0 && !e.LeftIsDown()) { m_tenu = -1; if (HasCapture()) ReleaseMouse(); Refresh(); } // bouton relâché ailleurs
            if (m_tenu < 0) { bulle(case_a(m_souris)); return; }
            const wxPoint d = m_souris - m_depart;
            if (!m_bouge && std::abs(d.x) + std::abs(d.y) < FromDIP(6)) return;
            m_bouge = true;
            if (const int cible = case_a(m_souris); cible >= 0) deplacer(cible);
            Refresh();
        });
        Bind(wxEVT_LEFT_UP, [this](wxMouseEvent&) {
            if (HasCapture()) ReleaseMouse();
            if (m_tenu >= 0 && !m_bouge) basculer(m_tenu);
            m_tenu = -1;
            Refresh();
        });
        Bind(wxEVT_MOUSE_CAPTURE_LOST, [this](wxMouseCaptureLostEvent&) { m_tenu = -1; Refresh(); });
        Bind(wxEVT_KEY_DOWN, [this](wxKeyEvent& e) {
            const int code = e.GetKeyCode(), n = int(m_liste.order.size());
            const int pas  = code == WXK_LEFT ? -1 : code == WXK_RIGHT ? 1 : code == WXK_UP ? -colonnes() : code == WXK_DOWN ? colonnes() : 0;
            if (pas != 0 && n > 0) {
                const int cible = std::clamp(m_choisi + pas, 0, n - 1);
                if (e.AltDown()) { m_tenu = m_choisi; deplacer(cible); m_tenu = -1; } else m_choisi = cible;
                bulle(m_choisi);
                Refresh();
            } else if (code == WXK_SPACE && m_choisi >= 0 && m_choisi < n) { basculer(m_choisi); Refresh(); }
            else e.Skip();
        });
        Bind(wxEVT_SET_FOCUS, [this](wxFocusEvent& e) { Refresh(); e.Skip(); });
        Bind(wxEVT_KILL_FOCUS, [this](wxFocusEvent& e) { Refresh(); e.Skip(); });
    }

    void rescale()
    {
        m_cote = FromDIP(48);
        m_images.clear();
        m_barre = create_scaled_bitmap("aps_oeil_barre", this, 16);
        for (const std::string& id : m_liste.order)
            if (const std::string icone = aps_icone_outil(id); !icone.empty()) m_images[id] = create_scaled_bitmap(icone, this, 28);
        const int n = int(m_liste.order.size());
        SetMinSize(wxSize(m_cote * 10, m_cote * std::max(1, (n + 9) / 10)));
    }

    bool AcceptsFocus() const override { return true; }

private:
    int colonnes() const { return std::max(1, GetClientSize().GetWidth() / m_cote); }

    int case_a(const wxPoint& p) const
    {
        const int c = p.x / m_cote, i = p.y / m_cote * colonnes() + c;
        return p.x >= 0 && p.y >= 0 && c < colonnes() && i < int(m_liste.order.size()) ? i : -1;
    }

    void deplacer(int cible)
    {
        if (m_tenu < 0 || cible == m_tenu) return;
        const auto d = m_liste.order.begin();
        if (cible > m_tenu) std::rotate(d + m_tenu, d + m_tenu + 1, d + cible + 1);
        else                std::rotate(d + cible, d + m_tenu, d + m_tenu + 1);
        m_tenu = m_choisi = cible;
    }

    void basculer(int i)
    {
        const std::string& id = m_liste.order[size_t(i)];
        if (m_liste.hidden.erase(id) == 0) m_liste.hidden.insert(id);
    }

    void bulle(int i)
    {
        const wxString nom = i >= 0 ? toolbar_tool_name(m_liste.order[size_t(i)]) : wxString();
        if (nom != m_bulle) { m_bulle = nom; SetToolTip(nom); }
    }

    void dessiner(wxDC& dc, int i, const wxPoint& p, bool leve)
    {
        const std::string& id    = m_liste.order[size_t(i)];
        const bool         cache = m_liste.hidden.count(id) != 0, choisi = i == m_choisi && HasFocus();
        const int          m     = FromDIP(3);
        dc.SetPen(leve || choisi ? wxPen(::aptheme::accent(), FromDIP(leve ? 2 : 1)) : wxPen(StateColor::darkModeColorFor("#DBDBDB")));
        dc.SetBrush(wxBrush(StateColor::darkModeColorFor(leve ? "#F0F0F1" : "#FFFFFF")));
        dc.DrawRoundedRectangle(p.x + m, p.y + m, m_cote - 2 * m, m_cote - 2 * m, FromDIP(4));
        if (const auto it = m_images.find(id); it != m_images.end() && it->second.IsOk()) {
            const wxBitmap b = cache ? it->second.ConvertToDisabled(wxGetApp().dark_mode() ? 60 : 220) : it->second;
            dc.DrawBitmap(b, p.x + (m_cote - b.GetWidth()) / 2, p.y + (m_cote - b.GetHeight()) / 2, true);
        } else { // séparateur
            dc.SetPen(wxPen(StateColor::darkModeColorFor("#6B6B6A"), FromDIP(1)));
            dc.DrawLine(p.x + m_cote / 2, p.y + m_cote / 4, p.x + m_cote / 2, p.y + 3 * m_cote / 4);
        }
        if (cache && m_barre.IsOk()) dc.DrawBitmap(m_barre, p.x + m_cote - m - m_barre.GetWidth(), p.y + m_cote - m - m_barre.GetHeight(), true);
    }

    void peindre(wxPaintEvent&)
    {
        wxAutoBufferedPaintDC dc(this);
        dc.SetBackground(wxBrush(StateColor::darkModeColorFor(*wxWHITE)));
        dc.Clear();
        const int col = colonnes();
        for (int i = 0; i < int(m_liste.order.size()); ++i)
            if (i != m_tenu || !m_bouge) dessiner(dc, i, wxPoint(i % col * m_cote, i / col * m_cote), false);
        // l'outil tenu suit la souris, les autres lui laissent la place
        if (m_tenu >= 0 && m_bouge) dessiner(dc, m_tenu, m_souris - wxPoint(m_cote / 2, m_cote / 2), true);
    }

    ToolbarGroupLayout&             m_liste;
    std::map<std::string, wxBitmap> m_images;
    wxBitmap                        m_barre;
    wxString                        m_bulle;
    wxPoint                         m_depart, m_souris;
    int                             m_cote{48}, m_tenu{-1}, m_choisi{0};
    bool                            m_bouge{false};
};

class ApsOutilsDialog : public DPIDialog
{
public:
    explicit ApsOutilsDialog(wxWindow* parent)
        : DPIDialog(parent, wxID_ANY, _L("Move the tools"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX), m_depart(load_toolbar_layout()), m_travail(m_depart)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        const int m     = FromDIP(12);
        auto*     sizer = new wxBoxSizer(wxVERTICAL);
        auto*     aide  = new Label(this, _L("Drag a tool to move it. Click a tool to hide or show it."));
        aide->Wrap(FromDIP(480)); // coupé avant de mesurer la fenêtre, sinon les boutons du bas sont écrasés
        sizer->Add(aide, 0, wxEXPAND | wxALL, m);
        m_grilles[0] = new ApsGrilleOutils(this, m_travail.main);
        m_grilles[1] = new ApsGrilleOutils(this, m_travail.gizmos);
        const wxString titres[2] = {_L("Object tools"), _L("Gizmos")};
        for (int i = 0; i < 2; ++i) {
            sizer->Add(new Label(this, Label::Head_14, titres[i]), 0, wxLEFT | wxRIGHT, m);
            sizer->Add(m_grilles[i], 0, wxEXPAND | wxALL, m);
        }
        auto* btns = new DialogButtons(this, {L("Reset to default"), L("Apply"), "Cancel"}, "", 1);
        btns->GetButtonFromIndex(0)->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {
            m_travail = stock_toolbar_layout();
            for (ApsGrilleOutils* g : m_grilles) { g->rescale(); g->Refresh(); }
        });
        btns->GetButtonFromIndex(1)->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_OK); });
        btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(btns, 0, wxEXPAND);
        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    bool           change() const { return !(m_travail == m_depart); }
    ToolbarLayout  resultat() const
    {
        ToolbarLayout r = m_travail;
        normalize_toolbar_groups(r); // les outils d'un groupe restent ensemble
        return r;
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        for (ApsGrilleOutils* g : m_grilles) g->rescale();
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    ToolbarLayout    m_depart, m_travail;
    ApsGrilleOutils* m_grilles[2]{nullptr, nullptr};
};

inline void aps_deplacer_outils(wxWindow* parent)
{
    ApsOutilsDialog dlg(parent);
    if (dlg.ShowModal() == wxID_OK && dlg.change()) save_toolbar_layout(dlg.resultat());
}

} // namespace Slic3r::GUI
