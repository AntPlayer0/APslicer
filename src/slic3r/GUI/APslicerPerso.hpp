#pragma once

// APslicer : bouton « Éditer » à côté de Paramètres. Chacun range APslicer à sa façon : ordre des onglets et des
// imprimantes (glisser la ligne, ou Alt + flèches), œil pour cacher un onglet, outils et position des barres.
// La fenêtre ne bloque pas le logiciel et chaque changement se voit tout de suite.

#include <algorithm>
#include <functional>
#include <string>
#include <utility>
#include <vector>

#include <wx/dcbuffer.h>
#include <wx/scrolwin.h>
#include <wx/sizer.h>
#include <wx/weakref.h>

#include "APslicerListeImprimantes.hpp"
#include "APslicerOutils.hpp"
#include "APslicerPoignee.hpp"
#include "APslicerTheme.hpp"
#include "GLCanvas3D.hpp"
#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "Notebook.hpp"
#include "PartPlate.hpp"
#include "Plater.hpp"
#include "ToolbarCustomizeDialog.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/AppConfig.hpp"
#include "wxExtensions.hpp"

namespace Slic3r::GUI {

// Une liste dont on déplace les lignes à la souris ou au clavier, avec un œil pour cacher une ligne.
class ApsListeOrdre : public wxScrolledCanvas
{
public:
    struct Ligne
    {
        std::string id;
        wxString    nom;
        bool        visible{true};
        bool        cachable{false};
    };

    ApsListeOrdre(wxWindow* parent, std::vector<Ligne> lignes, std::function<void()> change)
        : wxScrolledCanvas(parent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxVSCROLL | wxBORDER_NONE | wxWANTS_CHARS)
        , m_lignes(std::move(lignes))
        , m_change(std::move(change))
    {
        SetBackgroundStyle(wxBG_STYLE_PAINT);
        SetFont(Label::Body_14);
        rescale();
        Bind(wxEVT_PAINT, &ApsListeOrdre::peindre, this);
        Bind(wxEVT_SIZE, [this](wxSizeEvent& e) { Refresh(); e.Skip(); });
        Bind(wxEVT_LEFT_DOWN, [this](wxMouseEvent& e) {
            SetFocus();
            const int i = ligne_a(e.GetPosition());
            if (i < 0) return;
            m_choisie = i;
            if (m_lignes[i].cachable && e.GetX() > GetClientSize().GetWidth() - m_haut)
                basculer(i);
            else {
                m_glisse = true;
                if (!HasCapture()) CaptureMouse();
            }
            Refresh();
        });
        Bind(wxEVT_MOTION, [this](wxMouseEvent& e) {
            if (m_glisse && !e.LeftIsDown()) lacher(); // bouton relâché ailleurs
            if (!m_glisse) return;
            const int y = CalcUnscrolledPosition(e.GetPosition()).y;
            deplacer(std::clamp(y / m_haut, 0, int(m_lignes.size()) - 1));
        });
        Bind(wxEVT_LEFT_UP, [this](wxMouseEvent&) { lacher(); });
        Bind(wxEVT_MOUSE_CAPTURE_LOST, [this](wxMouseCaptureLostEvent&) { m_glisse = false; if (m_bouge) { m_bouge = false; m_change(); } Refresh(); });
        Bind(wxEVT_KEY_DOWN, [this](wxKeyEvent& e) {
            const int code = e.GetKeyCode(), pas = code == WXK_UP ? -1 : code == WXK_DOWN ? 1 : 0, n = int(m_lignes.size());
            if (pas != 0 && n > 0) {
                const int cible = std::clamp(m_choisie + pas, 0, n - 1);
                if (e.AltDown()) { deplacer(cible); if (m_bouge) { m_bouge = false; m_change(); } }
                else m_choisie = cible;
                montrer(m_choisie);
                Refresh();
            } else if (code == WXK_SPACE && m_choisie >= 0 && m_choisie < n)
                basculer(m_choisie);
            else
                e.Skip();
        });
        Bind(wxEVT_SET_FOCUS, [this](wxFocusEvent& e) { Refresh(); e.Skip(); });
        Bind(wxEVT_KILL_FOCUS, [this](wxFocusEvent& e) { Refresh(); e.Skip(); });
    }

    const std::vector<Ligne>& lignes() const { return m_lignes; }
    void set_lignes(std::vector<Ligne> l) { m_lignes = std::move(l); m_choisie = 0; rescale(); Refresh(); }

    void rescale()
    {
        m_haut   = std::max(FromDIP(32), GetCharHeight() + FromDIP(12));
        m_oeil   = create_scaled_bitmap("aps_oeil", this, 16);
        m_barre  = create_scaled_bitmap("aps_oeil_barre", this, 16);
        SetScrollRate(0, m_haut);
        SetVirtualSize(-1, m_haut * int(m_lignes.size()));
        SetMinSize(wxSize(FromDIP(260), m_haut * std::clamp(int(m_lignes.size()), 3, 12) + FromDIP(2)));
    }

private:
    int ligne_a(const wxPoint& p) const
    {
        const int i = CalcUnscrolledPosition(p).y / m_haut;
        return i >= 0 && i < int(m_lignes.size()) ? i : -1;
    }

    void deplacer(int cible)
    {
        if (m_choisie < 0 || cible == m_choisie) return;
        const auto d = m_lignes.begin();
        if (cible > m_choisie) std::rotate(d + m_choisie, d + m_choisie + 1, d + cible + 1);
        else                   std::rotate(d + cible, d + m_choisie, d + m_choisie + 1);
        m_choisie = cible;
        m_bouge   = true;
        montrer(cible);
        Refresh();
    }

    void lacher()
    {
        m_glisse = false;
        if (HasCapture()) ReleaseMouse();
        if (m_bouge) { m_bouge = false; m_change(); }
        Refresh();
    }

    void basculer(int i)
    {
        if (!m_lignes[i].cachable) return;
        m_lignes[i].visible = !m_lignes[i].visible;
        m_change();
        Refresh();
    }

    void montrer(int i)
    {
        int x = 0, y = 0;
        GetViewStart(&x, &y);
        const int visibles = std::max(1, GetClientSize().GetHeight() / m_haut);
        if (i < y) Scroll(-1, i);
        else if (i >= y + visibles) Scroll(-1, i - visibles + 1);
    }

    void peindre(wxPaintEvent&)
    {
        wxAutoBufferedPaintDC dc(this);
        dc.SetBackground(wxBrush(StateColor::darkModeColorFor(*wxWHITE)));
        dc.Clear();
        DoPrepareDC(dc);
        dc.SetFont(GetFont());
        const int      largeur = GetClientSize().GetWidth(), marge = FromDIP(8);
        const wxColour texte = StateColor::darkModeColorFor("#262E30"), pale = StateColor::darkModeColorFor("#6B6B6A");
        for (int i = 0; i < int(m_lignes.size()); ++i) {
            const Ligne& l = m_lignes[i];
            const int    y = i * m_haut;
            if (i == m_choisie) {
                dc.SetPen(HasFocus() ? wxPen(::aptheme::accent()) : *wxTRANSPARENT_PEN);
                dc.SetBrush(wxBrush(StateColor::darkModeColorFor("#F0F0F1")));
                dc.DrawRoundedRectangle(1, y + 1, largeur - 2, m_haut - 2, FromDIP(4));
            }
            // Poignée : trois petits traits
            dc.SetPen(wxPen(pale, FromDIP(1)));
            for (int t = -1; t <= 1; ++t)
                dc.DrawLine(marge, y + m_haut / 2 + t * FromDIP(4), marge + FromDIP(12), y + m_haut / 2 + t * FromDIP(4));
            dc.SetTextForeground(l.visible ? texte : pale);
            const int x = marge + FromDIP(22), place = largeur - x - (l.cachable ? m_haut : marge);
            const wxString nom = wxControl::Ellipsize(l.nom, dc, wxELLIPSIZE_MIDDLE, std::max(1, place));
            dc.DrawText(nom, x, y + (m_haut - dc.GetCharHeight()) / 2);
            if (const wxBitmap& b = l.visible ? m_oeil : m_barre; l.cachable && b.IsOk())
                dc.DrawBitmap(b, largeur - m_haut + (m_haut - b.GetWidth()) / 2, y + (m_haut - b.GetHeight()) / 2, true);
        }
    }

    std::vector<Ligne>    m_lignes;
    std::function<void()> m_change;
    wxBitmap              m_oeil, m_barre;
    int                   m_haut{32}, m_choisie{0};
    bool                  m_glisse{false}, m_bouge{false};
};

class ApsPersoDialog : public DPIDialog
{
public:
    explicit ApsPersoDialog(wxWindow* parent)
        : DPIDialog(parent, wxID_ANY, _L("Customize APslicer"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX | wxRESIZE_BORDER)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        const int m = FromDIP(12);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* aide  = new Label(this, _L("Drag a line to move it. Click the eye to hide or show it. Changes apply right away."), LB_AUTO_WRAP);
        aide->SetMinSize(wxSize(FromDIP(560), -1));
        sizer->Add(aide, 0, wxEXPAND | wxALL, m);

        auto* listes = new wxBoxSizer(wxHORIZONTAL);
        m_onglets     = new ApsListeOrdre(this, lignes_onglets(), [this] { enregistrer_onglets(); });
        m_imprimantes = new ApsListeOrdre(this, lignes_imprimantes(), [this] { enregistrer_imprimantes(); });
        listes->Add(colonne(_L("Tabs"), m_onglets), 1, wxEXPAND | wxRIGHT, m);
        listes->Add(colonne(_L("My printers"), m_imprimantes), 1, wxEXPAND);
        sizer->Add(listes, 1, wxEXPAND | wxLEFT | wxRIGHT, m);

        auto* grille = new wxFlexGridSizer(2, FromDIP(8), m);
        grille->AddGrowableCol(1);
        auto* outils = new Button(this, _L("Choose the tools..."));
        outils->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
        outils->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { CallAfter([this] { show_toolbar_customize_dialog(this); }); });
        // Le plus simple d'abord : glisser les icônes ; l'autre fenêtre garde les groupes et les noms
        auto* deplacer = new Button(this, _L("Move the tools..."));
        deplacer->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
        deplacer->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { CallAfter([this] { aps_deplacer_outils(this); }); });
        auto* deux = new wxBoxSizer(wxHORIZONTAL);
        deux->Add(deplacer, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP(8));
        deux->Add(outils, 0, wxALIGN_CENTER_VERTICAL);
        grille->Add(new Label(this, _L("Plate toolbar")), 0, wxALIGN_CENTER_VERTICAL);
        grille->Add(deux, 0, wxALIGN_CENTER_VERTICAL);
        m_colonne = choix(grille, _L("Plate toolbar position"), {_L("At the top"), _L("Left side"), _L("Right side")}, place("apslicer_place_outils", {"haut", "gauche", "droite"}));
        m_colonne->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            const int i = m_colonne->GetSelection();
            wxGetApp().app_config->set("apslicer_place_outils", i == 1 ? "gauche" : i == 2 ? "droite" : "haut");
            icones_plateau();
        });
        m_icones = choix(grille, _L("Icons next to the plate"), {_L("Right side"), _L("Left side"), _L("At the top"), _L("At the bottom"), _L("Hidden")}, place("apslicer_icones_plateau", icones()));
        m_icones->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            wxGetApp().app_config->set("apslicer_icones_plateau", icones()[size_t(std::max(0, m_icones->GetSelection()))]);
            icones_plateau();
        });
        m_panneau = choix(grille, _L("Settings panel side"), {_L("Right side"), _L("Left side")}, config("aps_panneau") == "gauche");
        m_panneau->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            wxGetApp().app_config->set("aps_panneau", m_panneau->GetSelection() == 1 ? "gauche" : "droite");
            if (Plater* plater = wxGetApp().plater()) plater->apslicer_panneau_cote();
        });
        m_barre = choix(grille, _L("Tab bar position"), {_L("At the top"), _L("At the bottom"), _L("Left side"), _L("Right side")}, place("aps_onglets", barres()));
        m_barre->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            const std::string valeur = barres()[size_t(std::max(0, m_barre->GetSelection()))];
            if (valeur == config("aps_onglets") || (valeur == "haut" && config("aps_onglets").empty())) return;
            wxGetApp().app_config->set("aps_onglets", valeur);
            wxGetApp().CallAfter([] { wxGetApp().recreate_GUI(_L("Applying the changes")); }); // la barre se place à la création
        });
        sizer->Add(grille, 0, wxEXPAND | wxALL, m);

        auto* bas    = new wxBoxSizer(wxHORIZONTAL);
        auto* defaut = new Button(this, _L("Reset to default"));
        defaut->SetStyle(ButtonStyle::Regular, ButtonType::Choice);
        defaut->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {
            for (const char* cle : {"apslicer_ordre_onglets", "apslicer_onglets_caches", "apslicer_ordre_imprimantes"})
                wxGetApp().app_config->set(cle, "");
            appliquer_onglets();
            m_onglets->set_lignes(lignes_onglets());
            m_imprimantes->set_lignes(lignes_imprimantes(true));
            if (config("aps_panneau") == "gauche") {
                wxGetApp().app_config->set("aps_panneau", "droite");
                m_panneau->SetSelection(0);
                if (Plater* plater = wxGetApp().plater()) plater->apslicer_panneau_cote();
            }
            if (m_colonne->GetSelection() > 0) {
                wxGetApp().app_config->set("apslicer_place_outils", "haut");
                m_colonne->SetSelection(0);
                icones_plateau();
            }
            if (!config("apslicer_icones_plateau").empty()) {
                wxGetApp().app_config->set("apslicer_icones_plateau", "");
                m_icones->SetSelection(0);
                icones_plateau();
            }
            if (place("aps_onglets", barres()) != 0) {
                wxGetApp().app_config->set("aps_onglets", "haut");
                wxGetApp().CallAfter([] { wxGetApp().recreate_GUI(_L("Applying the changes")); });
            }
        });
        auto* fermer = new Button(this, _L("Close"));
        fermer->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
        fermer->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { Close(); });
        bas->Add(defaut, 0, wxALIGN_CENTER_VERTICAL);
        bas->AddStretchSpacer();
        bas->Add(fermer, 0, wxALIGN_CENTER_VERTICAL);
        sizer->Add(bas, 0, wxEXPAND | wxALL, m);

        Bind(wxEVT_CLOSE_WINDOW, [this](wxCloseEvent&) { Destroy(); });
        Bind(wxEVT_CHAR_HOOK, [this](wxKeyEvent& e) { if (e.GetKeyCode() == WXK_ESCAPE) Close(); else e.Skip(); });
        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        m_onglets->rescale();
        m_imprimantes->rescale();
        m_panneau->Rescale();
        m_barre->Rescale();
        m_icones->Rescale();
        m_colonne->Rescale();
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    static std::string config(const char* cle) { return wxGetApp().app_config->get(cle); }

    wxSizer* colonne(const wxString& titre, wxWindow* liste)
    {
        auto* s = new wxBoxSizer(wxVERTICAL);
        auto* t = new Label(this, Label::Head_14, titre);
        s->Add(t, 0, wxBOTTOM, FromDIP(6));
        s->Add(liste, 1, wxEXPAND);
        return s;
    }

    void ligne(wxFlexGridSizer* grille, const wxString& nom, wxWindow* w)
    {
        grille->Add(new Label(this, nom), 0, wxALIGN_CENTER_VERTICAL);
        grille->Add(w, 0, wxALIGN_CENTER_VERTICAL);
    }

    ::ComboBox* choix(wxFlexGridSizer* grille, const wxString& nom, const std::vector<wxString>& valeurs, int choisi)
    {
        auto* c = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(200), -1), 0, nullptr, wxCB_READONLY);
        for (const wxString& v : valeurs) c->Append(v);
        c->SetSelection(choisi);
        ligne(grille, nom, c);
        return c;
    }

    static const std::vector<std::string>& barres() { static const std::vector<std::string> v{"haut", "bas", "gauche", "droite"}; return v; }
    static const std::vector<std::string>& icones() { static const std::vector<std::string> v{"droite", "gauche", "haut", "bas", "cache"}; return v; }

    static int place(const char* cle, const std::vector<std::string>& valeurs)
    {
        const auto it = std::find(valeurs.begin(), valeurs.end(), config(cle));
        return it == valeurs.end() ? 0 : int(it - valeurs.begin());
    }

    static void icones_plateau()
    {
        Plater* plater = wxGetApp().plater();
        if (plater == nullptr) return;
        plater->get_partplate_list().aps_ranger_icones();
        if (GLCanvas3D* vue = plater->get_view3D_canvas3D()) { vue->set_as_dirty(); vue->request_extra_frame(); }
    }

    static std::vector<ApsListeOrdre::Ligne> lignes_onglets()
    {
        std::vector<ApsListeOrdre::Ligne> r;
        Notebook* onglets = wxGetApp().mainframe->m_tabpanel;
        const std::vector<std::string> caches = Notebook::aps_liste("apslicer_onglets_caches");
        for (const size_t i : onglets->aps_ordre()) {
            ApsListeOrdre::Ligne l;
            l.id  = into_u8(onglets->GetPageName(i));
            l.nom = l.id == TAB_ID_HOME ? _L("Home") : onglets->GetPageLabel(i);
            if (l.id.empty() || l.nom.empty()) continue;
            l.cachable = l.id != TAB_ID_PREPARE; // toujours un endroit où revenir
            l.visible  = !l.cachable || std::find(caches.begin(), caches.end(), l.id) == caches.end();
            r.push_back(std::move(l));
        }
        return r;
    }

    static std::vector<ApsListeOrdre::Ligne> lignes_imprimantes(bool d_origine = false)
    {
        std::vector<std::string> noms = ApsListeImprimantes::noms();
        if (!d_origine) ApsListeImprimantes::ranger(noms, [](const std::string& n) { return n; });
        std::vector<ApsListeOrdre::Ligne> r;
        for (const std::string& n : noms) r.push_back({n, from_u8(n), true, false});
        return r;
    }

    static void appliquer_onglets()
    {
        MainFrame* fenetre = wxGetApp().mainframe;
        fenetre->m_tabpanel->aps_ranger_onglets();
        fenetre->fit_tab_labels();
        const std::vector<std::string> caches = Notebook::aps_liste("apslicer_onglets_caches");
        if (std::find(caches.begin(), caches.end(), into_u8(fenetre->m_tabpanel->GetSelectedPageName())) != caches.end())
            fenetre->m_tabpanel->SelectPageByName(TAB_ID_PREPARE);
    }

    void enregistrer_onglets()
    {
        std::string ordre, caches;
        for (const auto& l : m_onglets->lignes()) {
            ordre += (ordre.empty() ? "" : "|") + l.id;
            if (!l.visible) caches += (caches.empty() ? "" : "|") + l.id;
        }
        wxGetApp().app_config->set("apslicer_ordre_onglets", ordre);
        wxGetApp().app_config->set("apslicer_onglets_caches", caches);
        appliquer_onglets();
    }

    void enregistrer_imprimantes()
    {
        std::string ordre;
        for (const auto& l : m_imprimantes->lignes()) ordre += (ordre.empty() ? "" : "|") + l.id;
        wxGetApp().app_config->set("apslicer_ordre_imprimantes", ordre); // la liste du panneau se redessine toute seule
        wxWakeUpIdle();
    }

    ApsListeOrdre *m_onglets{nullptr}, *m_imprimantes{nullptr};
    ::ComboBox    *m_panneau{nullptr}, *m_barre{nullptr}, *m_icones{nullptr}, *m_colonne{nullptr};
};

inline void apslicer_personnaliser()
{
    static wxWeakRef<ApsPersoDialog> ouverte;
    if (ouverte) { ouverte->Raise(); return; }
    ouverte = new ApsPersoDialog(wxGetApp().mainframe);
    ouverte->Show();
}

} // namespace Slic3r::GUI
