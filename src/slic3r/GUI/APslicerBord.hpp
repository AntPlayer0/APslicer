#pragma once

// APslicer : « Bord réservé ». Beaucoup d'imprimantes tracent elles-mêmes une ligne de purge au bord du plateau. La personne
// donne la largeur à garder libre de chaque côté, en mm ; la zone exclue du plateau (bed_exclude_area) est calculée à sa
// place. À 0 partout, la zone exclue du fabricant revient.

#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MainFrame.hpp"
#include "MsgDialog.hpp"
#include "Tab.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/SpinInput.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/BoundingBox.hpp"
#include "libslic3r/ClipperUtils.hpp"
#include "libslic3r/ExPolygon.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <wx/dcbuffer.h>
#include <wx/panel.h>
#include <wx/sizer.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

namespace Slic3r::GUI {

using ApsBords = std::array<int, 4>; // gauche, droite, avant, arrière

inline Polygon aps_rectangle(double x0, double y0, double x1, double y1)
{
    return Polygon::new_scale(Pointfs{{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}});
}

// Largeur déjà réservée de chaque côté, lue dans la zone exclue actuelle.
inline ApsBords aps_bords_lire(const BoundingBoxf& plateau, const Pointfs& exclue)
{
    if (!is_valid_bed_exclude_area(exclue)) return {0, 0, 0, 0};
    const ExPolygons libre = diff_ex(Polygons{aps_rectangle(plateau.min.x(), plateau.min.y(), plateau.max.x(), plateau.max.y())},
                                     Polygons{Polygon::new_scale(exclue)});
    if (libre.empty()) return {0, 0, 0, 0};
    const BoundingBox b = get_extents(libre);
    auto mm = [](double v) { return std::max(0, int(std::lround(v))); };
    return {mm(unscale<double>(b.min.x()) - plateau.min.x()), mm(plateau.max.x() - unscale<double>(b.max.x())),
            mm(unscale<double>(b.min.y()) - plateau.min.y()), mm(plateau.max.y() - unscale<double>(b.max.y()))};
}

// Un seul contour sans trou (ce que le logiciel sait lire) : les bandes sont reliées par un fil de 0,05 mm s'il le faut, et le
// cadre complet est ouvert par une fente de 0,05 mm. Vide si la zone du fabricant ne touche aucune bande.
inline Pointfs aps_bords_zone(const BoundingBoxf& plateau, const ApsBords& bords, const Pointfs& fabricant)
{
    const bool avec_fabricant = is_valid_bed_exclude_area(fabricant);
    if (std::all_of(bords.begin(), bords.end(), [](int v) { return v <= 0; }))
        return avec_fabricant ? fabricant : Pointfs{Vec2d(0, 0)};
    constexpr double fil = 0.05;
    double g = bords[0], d = bords[1], av = bords[2], ar = bords[3];
    if (g > 0 && d > 0 && av <= 0 && ar <= 0) ar = fil;
    if (av > 0 && ar > 0 && g <= 0 && d <= 0) g = fil;
    const double x0 = plateau.min.x(), y0 = plateau.min.y(), x1 = plateau.max.x(), y1 = plateau.max.y();
    Polygons bandes;
    if (g > 0) bandes.emplace_back(aps_rectangle(x0, y0, x0 + g, y1));
    if (d > 0) bandes.emplace_back(aps_rectangle(x1 - d, y0, x1, y1));
    if (av > 0) bandes.emplace_back(aps_rectangle(x0, y0, x1, y0 + av));
    if (ar > 0) bandes.emplace_back(aps_rectangle(x0, y1 - ar, x1, y1));
    if (avec_fabricant) bandes.emplace_back(Polygon::new_scale(fabricant));
    ExPolygons zone = union_ex(bandes);
    if (zone.size() == 1 && !zone.front().holes.empty()) {
        const double m = (x0 + x1) / 2.;
        zone = diff_ex(to_polygons(zone), Polygons{aps_rectangle(m, y1 - ar - fil, m + fil, y1 + fil)});
    }
    if (zone.size() != 1 || !zone.front().holes.empty()) return {};
    Pointfs points;
    for (const Point& p : zone.front().contour.points)
        points.emplace_back(std::round(unscale<double>(p.x()) * 1000.) / 1000., std::round(unscale<double>(p.y()) * 1000.) / 1000.);
    return is_valid_bed_exclude_area(points) ? points : Pointfs{};
}

class ApsBordDialog : public DPIDialog
{
public:
    ApsBordDialog(wxWindow* parent, const BoundingBoxf& plateau, const ApsBords& bords)
        : DPIDialog(parent, wxID_ANY, _L("Reserved edge"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX), m_plateau(plateau)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* aide  = new Label(this, _L("Does your printer draw its own purge line on an edge of the bed? Measure how far it goes from the edge, add 3 mm, "
                                         "and enter the width to keep free. Models will not be placed there."));
        aide->Wrap(FromDIP(440));
        sizer->Add(aide, 0, wxALL, FromDIP(16));

        auto* ligne  = new wxBoxSizer(wxHORIZONTAL);
        auto* grille = new wxFlexGridSizer(2, FromDIP(10), FromDIP(12));
        const std::array<wxString, 4> noms{_L_CONTEXT("Left", "Reserved edge"), _L_CONTEXT("Right", "Reserved edge"),
                                           _L_CONTEXT("Front", "Reserved edge"), _L_CONTEXT("Back", "Reserved edge")};
        for (size_t i = 0; i < 4; ++i) {
            const double cote = i < 2 ? plateau.size().x() : plateau.size().y();
            grille->Add(new Label(this, noms[i]), 0, wxALIGN_CENTER_VERTICAL);
            m_champs[i] = new SpinInput(this, wxString::Format("%d", bords[i]), _L("mm"), wxDefaultPosition, wxSize(FromDIP(110), -1), wxSP_ARROW_KEYS, 0,
                                        std::max(0, int(cote / 3.)), bords[i]);
            m_champs[i]->Bind(wxEVT_SPINCTRL, [this](wxCommandEvent& e) { e.Skip(); m_dessin->Refresh(); });
            grille->Add(m_champs[i], 0);
        }
        ligne->Add(grille, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP(28));
        m_dessin = new wxPanel(this, wxID_ANY, wxDefaultPosition, wxSize(FromDIP(200), FromDIP(200)));
        m_dessin->SetMinSize(wxSize(FromDIP(200), FromDIP(200)));
        m_dessin->SetBackgroundStyle(wxBG_STYLE_PAINT);
        m_dessin->Bind(wxEVT_PAINT, [this](wxPaintEvent&) { dessiner(); });
        ligne->Add(m_dessin, 0, wxALIGN_CENTER_VERTICAL);
        sizer->Add(ligne, 0, wxLEFT | wxRIGHT | wxBOTTOM | wxALIGN_CENTER_HORIZONTAL, FromDIP(16));

        auto* btns = new DialogButtons(this, {"OK", "Cancel"});
        btns->GetOK()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_OK); });
        btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(btns, 0, wxEXPAND);
        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    ApsBords bords() const
    {
        ApsBords b{};
        for (size_t i = 0; i < 4; ++i) b[i] = m_champs[i]->GetValue();
        return b;
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        for (SpinInput* c : m_champs) c->Rescale();
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    // Le plateau vu de dessus : l'avant est en bas, la zone réservée à la couleur principale
    void dessiner()
    {
        wxAutoBufferedPaintDC dc(m_dessin);
        const bool sombre = wxGetApp().dark_mode();
        dc.SetBackground(wxBrush(GetBackgroundColour()));
        dc.Clear();
        const wxSize taille = m_dessin->GetClientSize();
        const double e = std::min((taille.x - 2.) / m_plateau.size().x(), (taille.y - 2.) / m_plateau.size().y());
        const int l = int(m_plateau.size().x() * e), h = int(m_plateau.size().y() * e), x = (taille.x - l) / 2, y = (taille.y - h) / 2;
        const ApsBords b = bords();
        const int g = int(b[0] * e), d = int(b[1] * e), av = int(b[2] * e), ar = int(b[3] * e);
        dc.SetPen(*wxTRANSPARENT_PEN);
        dc.SetBrush(wxBrush(::aptheme::accent_bord(sombre)));
        dc.DrawRectangle(x, y, l, h);
        dc.SetBrush(wxBrush(StateColor::darkModeColorFor(wxColour("#F8F8F8"))));
        dc.DrawRectangle(x + g, y + ar, std::max(0, l - g - d), std::max(0, h - av - ar));
        dc.SetPen(wxPen(StateColor::darkModeColorFor(wxColour("#6B6B6B")), FromDIP(1)));
        dc.SetBrush(*wxTRANSPARENT_BRUSH);
        dc.DrawRectangle(x, y, l, h);
    }

    BoundingBoxf              m_plateau;
    std::array<SpinInput*, 4> m_champs{};
    wxPanel*                  m_dessin{nullptr};
};

// Bouton de la ligne « Bord réservé » (page de l'imprimante)
inline wxSizer* apslicer_bouton_bord(wxWindow* parent)
{
    auto* b = new Button(parent, _L("Set") + " " + dots);
    b->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
    b->Bind(wxEVT_BUTTON, [](wxCommandEvent&) {
        wxGetApp().CallAfter([] {
            Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER);
            if (tab == nullptr || tab->get_config() == nullptr) return;
            const auto* zone = tab->get_config()->option<ConfigOptionPoints>("printable_area");
            const auto* excl = tab->get_config()->option<ConfigOptionPoints>("bed_exclude_area");
            if (zone == nullptr || zone->values.size() < 3 || excl == nullptr) return;
            const BoundingBoxf plateau(zone->values);
            ApsBordDialog dlg(wxGetApp().mainframe, plateau, aps_bords_lire(plateau, excl->values));
            if (dlg.ShowModal() != wxID_OK) return;
            Pointfs fabricant;
            if (const Preset* origine = wxGetApp().preset_bundle->printers.get_selected_preset_parent(); origine != nullptr)
                if (const auto* o = origine->config.option<ConfigOptionPoints>("bed_exclude_area")) fabricant = o->values;
            const Pointfs points = aps_bords_zone(plateau, dlg.bords(), fabricant);
            if (points.empty()) {
                show_error(wxGetApp().mainframe, _L("This printer already has an excluded area in the middle of the bed. Change it in \"Excluded bed area\"."));
                return;
            }
            DynamicPrintConfig conf = *tab->get_config();
            conf.set_key_value("bed_exclude_area", new ConfigOptionPoints(points));
            tab->load_config(conf);
        });
    });
    auto* s = new wxBoxSizer(wxHORIZONTAL);
    s->Add(b, 0, wxALIGN_CENTER_VERTICAL);
    return s;
}

} // namespace Slic3r::GUI
