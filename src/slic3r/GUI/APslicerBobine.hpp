#pragma once

// APslicer : « Peser ma bobine ». Pour savoir combien de filament il reste sans capteur ni puce :
//  - bobine neuve : on garde le poids écrit sur la boîte ;
//  - bobine entamée : on pose la bobine sur une balance, on choisit la marque (ou on tape le poids de la bobine
//    vide), et APslicer enlève le poids du carton ou du plastique.
// Les poids des bobines vides viennent de SpoolmanDB (base libre, licence MIT), rangés dans
// resources/data/apslicer_bobines.json par apslicer/bobines_vides.py. Rien n'est inventé : une marque absente
// de la base se remplit à la main.
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "Tab.hpp"
#include "format.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/RadioGroup.hpp"
#include "Widgets/TextInput.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Utils.hpp"

#include <boost/algorithm/string/predicate.hpp>
#include <boost/filesystem.hpp>
#include <boost/log/trivial.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <wx/sizer.h>
#include <wx/stattext.h>
#include <wx/textctrl.h>

#include <algorithm>
#include <cmath>
#include <exception>
#include <string>
#include <vector>

namespace Slic3r::GUI {

class ApslicerBobineDialog : public DPIDialog
{
public:
    // marque : fabricant du filament ouvert, présélectionné s'il est dans la base
    ApslicerBobineDialog(wxWindow* parent, const std::string& marque)
        : DPIDialog(parent ? parent : static_cast<wxWindow*>(wxGetApp().mainframe), wxID_ANY, _L("Weigh my spool"),
                    wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        charger();

        auto* sizer = new wxBoxSizer(wxVERTICAL);
        m_etat = new RadioGroup(this, {_L("My spool is new"), _L("My spool is already started: I weigh it")}, wxVERTICAL);
        sizer->Add(m_etat, 0, wxLEFT | wxRIGHT | wxTOP, FromDIP(16));

        m_grille = new wxFlexGridSizer(2, FromDIP(10), FromDIP(16));
        m_grille->AddGrowableCol(1);
        ajouter(_L("Filament weight written on the box"), m_net = saisie("1000"));
        ajouter(_L("Weight on the scale (filament + spool)"), m_total = saisie(wxEmptyString));
        ajouter(_L("Brand"), m_marques = liste());
        ajouter(_L("Empty spool"), m_modeles = liste());
        ajouter(_L("Weight of the empty spool"), m_vide = saisie(wxEmptyString));
        sizer->Add(m_grille, 0, wxEXPAND | wxALL, FromDIP(16));

        m_resultat = new wxStaticText(this, wxID_ANY, wxEmptyString);
        m_resultat->SetFont(Label::Head_16);
        sizer->Add(m_resultat, 0, wxLEFT | wxRIGHT, FromDIP(16));
        auto* source = new wxStaticText(this, wxID_ANY, _L("The empty spool weights come from the free SpoolmanDB database. Two spools of the same model can differ by a few grams."));
        source->SetFont(Label::Body_12);
        source->Wrap(FromDIP(460));
        sizer->Add(source, 0, wxLEFT | wxRIGHT | wxTOP, FromDIP(16));

        auto* btns = new DialogButtons(this, {"OK", "Cancel"});
        m_ok = btns->GetOK();
        m_ok->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { if (m_reste > 0.) EndModal(wxID_OK); });
        btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(btns, 0, wxEXPAND | wxTOP, FromDIP(8));

        m_marques->Append(_L("Other brand"));
        int choix = 0;
        for (const auto& m : m_base) {
            m_marques->Append(from_u8(m.nom));
            if (boost::iequals(m.nom, marque)) choix = int(m_marques->GetCount()) - 1;
        }
        m_marques->SetSelection(choix);
        changer_marque();

        m_etat->Bind(wxEVT_COMMAND_RADIOBOX_SELECTED, [this](wxCommandEvent&) { afficher(); });
        m_marques->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) { changer_marque(); afficher(); });
        m_modeles->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) { changer_modele(); calculer(); });
        for (::TextInput* t : {m_net, m_total, m_vide})
            t->GetTextCtrl()->Bind(wxEVT_TEXT, [this](wxCommandEvent& e) { calculer(); e.Skip(); });

        SetSizerAndFit(sizer);
        afficher();
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    double reste() const { return m_reste; }

protected:
    void on_dpi_changed(const wxRect&) override { GetSizer()->SetSizeHints(this); Refresh(); }

private:
    struct Modele { double net, vide; std::string matiere; };
    struct Marque { std::string nom; std::vector<Modele> modeles; };

    void charger()
    {
        try {
            boost::nowide::ifstream f((boost::filesystem::path(resources_dir()) / "data" / "apslicer_bobines.json").string());
            const nlohmann::json    j = nlohmann::json::parse(f);
            for (const auto& [nom, liste] : j.at("marques").items()) {
                Marque m{nom, {}};
                for (const auto& b : liste) m.modeles.push_back({b.at(0).get<double>(), b.at(1).get<double>(), b.at(2).get<std::string>()});
                m_base.push_back(std::move(m));
            }
        } catch (const std::exception& e) {
            BOOST_LOG_TRIVIAL(warning) << "APslicer : poids des bobines vides illisibles : " << e.what();
        }
    }

    ::TextInput* saisie(const wxString& valeur)
    {
        auto* t = new ::TextInput(this, valeur, "g", wxEmptyString, wxDefaultPosition, wxSize(FromDIP(240), -1));
        t->GetTextCtrl()->SetValidator(wxTextValidator(wxFILTER_NUMERIC));
        return t;
    }
    ::ComboBox* liste() { return new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(240), -1), 0, nullptr, wxCB_READONLY); }

    void ajouter(const wxString& libelle, wxWindow* champ)
    {
        auto* l = new wxStaticText(this, wxID_ANY, libelle);
        m_grille->Add(l, 0, wxALIGN_CENTER_VERTICAL);
        m_grille->Add(champ, 0, wxEXPAND);
        m_lignes.push_back({l, champ});
    }

    static double nombre(::TextInput* t)
    {
        wxString s = t->GetTextCtrl()->GetValue();
        s.Replace(",", ".");
        double v = 0.;
        return s.ToCDouble(&v) && std::isfinite(v) ? v : 0.;
    }

    void changer_marque()
    {
        m_modeles->Clear();
        const int i = m_marques->GetSelection() - 1;
        if (i >= 0 && i < int(m_base.size())) {
            for (const Modele& b : m_base[i].modeles) {
                wxString t = wxString::Format("%g g", b.net);
                if (b.matiere == "cardboard") t += ", " + _L("cardboard");
                else if (b.matiere == "plastic") t += ", " + _L("plastic");
                m_modeles->Append(t + wxString::Format(" (%g g)", b.vide));
            }
            m_modeles->SetSelection(0);
        }
        changer_modele();
    }

    void changer_modele()
    {
        const int i = m_marques->GetSelection() - 1, k = m_modeles->GetSelection();
        if (i >= 0 && i < int(m_base.size()) && k >= 0 && k < int(m_base[i].modeles.size()))
            m_vide->GetTextCtrl()->ChangeValue(wxString::Format("%g", m_base[i].modeles[k].vide));
        else
            m_vide->GetTextCtrl()->ChangeValue(wxEmptyString);
    }

    void afficher()
    {
        const bool entamee = m_etat->GetSelection() == 1;
        for (size_t i = 0; i < m_lignes.size(); ++i) {
            bool vu = i == 0 ? !entamee : entamee;
            if (i == 3) vu = vu && m_marques->GetSelection() > 0; // modèle de bobine : seulement pour une marque connue
            m_lignes[i].first->Show(vu);
            m_lignes[i].second->Show(vu);
        }
        calculer();
        GetSizer()->SetSizeHints(this);
        Fit();
    }

    void calculer()
    {
        const bool entamee = m_etat->GetSelection() == 1;
        const double total = nombre(m_total), vide = nombre(m_vide);
        m_reste = entamee ? (total > 0. && vide > 0. ? total - vide : 0.) : nombre(m_net);
        if (entamee && total > 0. && vide > 0. && total <= vide)
            m_resultat->SetLabel(_L("The scale shows less than the empty spool: check both weights."));
        else
            m_resultat->SetLabel(m_reste > 0. ? format_wxstr(_L("Filament left: %1% g"), int(std::lround(m_reste))) : wxString(" "));
        m_resultat->Wrap(FromDIP(460));
        m_ok->Enable(m_reste > 0.);
        Layout();
    }

    std::vector<Marque>                             m_base;
    std::vector<std::pair<wxWindow*, wxWindow*>>    m_lignes;
    wxFlexGridSizer*                                m_grille{nullptr};
    RadioGroup*                                     m_etat{nullptr};
    ::TextInput *                                   m_net{nullptr}, *m_total{nullptr}, *m_vide{nullptr};
    ::ComboBox *                                    m_marques{nullptr}, *m_modeles{nullptr};
    wxStaticText*                                   m_resultat{nullptr};
    Button*                                         m_ok{nullptr};
    double                                          m_reste{0.};
};

// Bouton à côté de « Filament restant sur la bobine »
inline wxSizer* apslicer_bouton_bobine(wxWindow* parent)
{
    auto* b = new Button(parent, _L("Weigh my spool"));
    b->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
    // Ce style a une largeur fixe : on l'élargit au texte, plus long en allemand ou en russe
    int largeur = 0, hauteur = 0;
    b->GetTextExtent(b->GetLabel(), &largeur, &hauteur, nullptr, nullptr, &Label::Body_14);
    const wxSize taille(std::max(b->GetMinSize().GetWidth(), largeur + parent->FromDIP(24)), b->GetMinSize().GetHeight());
    b->SetMinSize(taille);
    b->SetMaxSize(taille);
    b->Bind(wxEVT_BUTTON, [](wxCommandEvent&) {
        wxGetApp().CallAfter([] {
            Tab* tab = wxGetApp().get_tab(Preset::TYPE_FILAMENT);
            if (tab == nullptr || tab->get_config() == nullptr) return;
            const auto* marque = tab->get_config()->option<ConfigOptionStrings>("filament_vendor");
            ApslicerBobineDialog dlg(wxGetApp().mainframe, marque != nullptr && !marque->values.empty() ? marque->values.front() : std::string());
            if (dlg.ShowModal() != wxID_OK) return;
            DynamicPrintConfig conf = *tab->get_config();
            conf.set_key_value("filament_remaining_weight", new ConfigOptionFloats{std::round(dlg.reste())});
            tab->load_config(conf);
        });
    });
    auto* s = new wxBoxSizer(wxHORIZONTAL);
    s->Add(b, 0, wxALIGN_CENTER_VERTICAL);
    return s;
}

} // namespace Slic3r::GUI
