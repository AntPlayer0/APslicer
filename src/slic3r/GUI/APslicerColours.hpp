#pragma once

// APslicer : choix d'une couleur dans les Paramètres, par des pastilles cliquables (plus une couleur au choix),
// au lieu de taper un code « #RRGGBB ». La couleur choisie est gardée dans la configuration sous la même clé.
#include "GUI.hpp"
#include "slic3r/GUI/APslicerTheme.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/AppConfig.hpp"

#include <wx/colordlg.h>
#include <wx/sizer.h>
#include <wx/stattext.h>
#include <wx/window.h>

#include <algorithm>
#include <cmath>
#include <functional>
#include <memory>
#include <string>
#include <utility>
#include <vector>

namespace Slic3r::GUI {

// pastilles proposées pour chaque réglage (couleur, nom affiché en bulle)
inline std::vector<std::pair<std::string, wxString>> apslicer_palette(const std::string& key)
{
    if (key == "apslicer_bg_color")
        return {{"#FFFFFF", _L("White")}, {"#FAF7F2", _L("Cream")}, {"#F1F3F5", _L("Light grey")}, {"#2B2B2B", _L("Dark grey")}, {"#121212", _L("Black")}};
    if (key == "apslicer_text_color")
        return {{"#1E1E1E", _L("Black")}, {"#3A3A3A", _L("Dark grey")}, {"#E5E5E5", _L("Light grey")}, {"#FFFFFF", _L("White")}};
    if (key == "apslicer_scene_color") // APslicer : fond autour du plateau
        return {{"#E6E8EB", _L("Light grey")}, {"#D9DDE3", _L("Grey")}, {"#DCE6F2", _L("Blue")}, {"#4A4F57", _L("Dark grey")}, {"#2A2D33", _L("Black")}};
    if (key == "apslicer_plate_color")
        return {{"#3A3A3A", _L("Grey")}, {"#1E1E1E", _L("Black")}, {"#C8C8C8", _L("Light grey")}, {"#2B3A55", _L("Blue")}, {"#3B2F2F", _L("Brown")}};
    return {{::aptheme::accent_cstr(), _L("Orange")}, {"#7C3AED", _L("Purple")}, {"#2563EB", _L("Blue")}, {"#16A34A", _L("Green")},
            {"#DC2626", _L("Red")},    {"#DB2777", _L("Pink")},   {"#0D9488", _L("Teal")}, {"#4B5563", _L("Grey")}};
}

// Contraste entre deux couleurs (règle WCAG : 1 = identiques, 21 = noir sur blanc).
inline double apslicer_contraste(const wxColour& a, const wxColour& b)
{
    auto lin = [](unsigned char v) { const double c = v / 255.; return c <= 0.03928 ? c / 12.92 : std::pow((c + 0.055) / 1.055, 2.4); };
    auto lum = [&](const wxColour& c) { return 0.2126 * lin(c.Red()) + 0.7152 * lin(c.Green()) + 0.0722 * lin(c.Blue()); };
    const double l1 = lum(a), l2 = lum(b);
    return (std::max(l1, l2) + 0.05) / (std::min(l1, l2) + 0.05);
}

// Texte et fond trop proches : on prévient et on laisse choisir (appliquer quand même ou non).
inline bool apslicer_couleur_acceptee(wxWindow* parent, const std::string& key, const std::string& v)
{
    if (v.empty() || (key != "apslicer_text_color" && key != "apslicer_bg_color")) return true;
    AppConfig*        cfg   = wxGetApp().app_config;
    const bool        dark  = wxGetApp().dark_mode();
    const std::string texte = key == "apslicer_text_color" ? v : cfg->get("apslicer_text_color");
    const std::string fond  = key == "apslicer_bg_color" ? v : cfg->get("apslicer_bg_color");
    if (texte.empty()) return true; // texte automatique : il s'accorde tout seul au fond
    const wxColour t(wxString::FromUTF8(texte));
    const wxColour f = fond.empty() ? (dark ? wxColour(0x2B, 0x2B, 0x2B) : wxColour(0xFF, 0xFF, 0xFF)) : wxColour(wxString::FromUTF8(fond));
    if (!t.IsOk() || !f.IsOk() || apslicer_contraste(t, f) >= 3.) return true;
    MessageDialog dlg(parent,
                      _L("The text colour and the background colour are too close: the text will be hard or impossible to read.\n\nApply anyway?"),
                      _L("Colours hard to read"), wxYES_NO | wxNO_DEFAULT | wxICON_WARNING);
    return dlg.ShowModal() == wxID_YES;
}

// Ajoute les pastilles à la ligne `row` du réglage `key`. `on_change` est appelé après chaque choix.
inline void apslicer_colour_picker(wxWindow* parent, wxBoxSizer* row, const std::string& key, std::function<void()> on_change = {})
{
    AppConfig* cfg = wxGetApp().app_config;
    auto*      valeur = new wxStaticText(parent, wxID_ANY, wxEmptyString);
    valeur->SetFont(::Label::Body_13);

    struct Pastille { Button* btn; wxColour col; };
    auto pastilles = std::make_shared<std::vector<Pastille>>();

    auto afficher = [parent, valeur, pastilles, key, cfg]() {
        const std::string v = cfg->get(key);
        valeur->SetLabel(v.empty() ? _L("Default") : wxString::FromUTF8(v));
        for (Pastille& p : *pastilles) {
            const bool choisi = !v.empty() && wxColour(wxString::FromUTF8(v)) == p.col;
            p.btn->SetBorderWidth(parent->FromDIP(choisi ? 3 : 1));
            p.btn->SetBorderColor(StateColor(std::make_pair(choisi ? wxColour("#1E1E1E") : wxColour("#BDBDBD"), (int) StateColor::Normal)));
            p.btn->Refresh();
        }
    };
    auto choisir = [parent, cfg, key, afficher, on_change](const std::string& v) {
        if (!apslicer_couleur_acceptee(parent, key, v)) return;
        cfg->set(key, v);
        cfg->save();
        afficher();
        if (on_change) on_change();
    };

    for (const auto& [hex, nom] : apslicer_palette(key)) {
        auto* b = new Button(parent, wxEmptyString);
        const wxColour c(wxString::FromUTF8(hex));
        b->SetBackgroundColor(StateColor(std::make_pair(c, (int) StateColor::Normal)));
        b->SetCornerRadius(parent->FromDIP(4));
        b->SetMinSize(wxSize(parent->FromDIP(24), parent->FromDIP(24)));
        b->SetSize(wxSize(parent->FromDIP(24), parent->FromDIP(24)));
        b->SetToolTip(nom + " (" + wxString::FromUTF8(hex) + ")");
        b->Bind(wxEVT_BUTTON, [choisir, h = hex](wxCommandEvent&) { choisir(h); });
        pastilles->push_back({b, c});
        row->Add(b, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, parent->FromDIP(4));
    }
    auto* autre = new Button(parent, _L("Other…"));
    autre->SetStyle(ButtonStyle::Regular, ButtonType::Compact);
    autre->Bind(wxEVT_BUTTON, [parent, cfg, key, choisir](wxCommandEvent&) {
        wxColourData data;
        const std::string v = cfg->get(key);
        if (!v.empty()) data.SetColour(wxColour(wxString::FromUTF8(v)));
        wxColourDialog dlg(parent, &data);
        if (dlg.ShowModal() == wxID_OK)
            choisir(into_u8(dlg.GetColourData().GetColour().GetAsString(wxC2S_HTML_SYNTAX)));
    });
    row->Add(autre, 0, wxALIGN_CENTER_VERTICAL | wxLEFT, parent->FromDIP(4));
    auto* defaut = new Button(parent, _L("Default"));
    defaut->SetStyle(ButtonStyle::Regular, ButtonType::Compact);
    defaut->Bind(wxEVT_BUTTON, [choisir](wxCommandEvent&) { choisir(""); });
    row->Add(defaut, 0, wxALIGN_CENTER_VERTICAL | wxLEFT, parent->FromDIP(4));
    row->Add(valeur, 0, wxALIGN_CENTER_VERTICAL | wxLEFT, parent->FromDIP(8));
    afficher();
}

} // namespace Slic3r::GUI
