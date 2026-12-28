#pragma once

// APslicer : envoyer la même plaque à plusieurs imprimantes d'un coup.
// La fenêtre ne s'ouvre que si au moins 2 imprimantes du modèle choisi sont connues. Le G-code est fait pour un modèle et une
// buse : les imprimantes avec une autre buse sont montrées, mais pas cochables (il faut redécouper pour elles).
// Chaque ligne dit si l'imprimante est libre, et quelle bobine est montée (choisie dans l'onglet Appareil).
#include "APslicerCreality.hpp"
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/LabeledCheckBox.hpp"
#include "Widgets/StateColor.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/CrealityPrint.hpp"
#include "slic3r/Utils/Http.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <atomic>
#include <functional>
#include <memory>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#include <wx/bitmap.h>
#include <wx/filefn.h>
#include <wx/filename.h>
#include <wx/image.h>
#include <wx/scrolwin.h>
#include <wx/sizer.h>
#include <wx/statbmp.h>
#include <wx/stattext.h>

namespace Slic3r::GUI {

struct ApsConnexion { std::string nom, adresse; DynamicPrintConfig config; };

// Premier hôte d'une adresse « Wi-Fi;câble », sans http:// ni port
inline std::string aps_hote(std::string adresse)
{
    if (const auto pos = adresse.find(';'); pos != std::string::npos) adresse.resize(pos);
    boost::trim(adresse);
    return Http::get_host_from_url(adresse.find("://") == std::string::npos ? "http://" + adresse : adresse);
}

enum class ApsEtat { Inconnu, Libre, Occupee, Absente };

// Appelé hors du fil principal : seulement du réseau, rien de l'interface.
inline ApsEtat aps_lire_etat(PrintHostType type, std::string adresse)
{
    if (const auto pos = adresse.find(';'); pos != std::string::npos) adresse.resize(pos);
    boost::trim(adresse);
    if (adresse.find("://") == std::string::npos) adresse = "http://" + adresse;
    boost::trim_right_if(adresse, boost::is_any_of("/"));
    if (type == htCrealityPrint) {
        const int e = apslicer_creality_etat(adresse); // 1 impression, 5 pause
        return e == -1 ? ApsEtat::Absente : e == 1 || e == 5 ? ApsEtat::Occupee : e == -2 ? ApsEtat::Inconnu : ApsEtat::Libre;
    }
    ApsEtat etat = ApsEtat::Absente;
    Http::get(adresse + "/printer/objects/query?print_stats") // Klipper (Moonraker)
        .timeout_connect(3)
        .timeout_max(5)
        .on_complete([&](std::string corps, unsigned) {
            etat = ApsEtat::Inconnu;
            const nlohmann::json j = nlohmann::json::parse(corps, nullptr, false);
            const nlohmann::json::json_pointer chemin("/result/status/print_stats/state");
            if (j.is_discarded() || !j.contains(chemin) || !j[chemin].is_string()) return;
            const std::string s = j[chemin].get<std::string>();
            etat = s == "printing" || s == "paused" ? ApsEtat::Occupee : ApsEtat::Libre;
        })
        .on_error([&](std::string, std::string, unsigned statut) { if (statut != 0) etat = ApsEtat::Inconnu; }) // OctoPrint… : elle répond
        .perform_sync();
    return etat;
}

class ApsChoixImprimantes : public DPIDialog
{
public:
    // chercher : cherche d'autres imprimantes sur le réseau, rend la liste complète (vide = pas de recherche pour ce type)
    ApsChoixImprimantes(wxWindow* parent, std::vector<ApsConnexion> liste, const DynamicPrintConfig& plaque,
                        std::function<std::vector<ApsConnexion>()> chercher)
        : DPIDialog(parent, wxID_ANY, _L("Choose the printers"), wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
        , m_plaque(plaque)
        , m_chercher(std::move(chercher))
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* texte = new wxStaticText(this, wxID_ANY, _L("Check one or more printers: the same plate is sent to all of them. Make sure every bed is empty and clean."));
        texte->Wrap(FromDIP(520));
        sizer->Add(texte, 0, wxALL, FromDIP(16));

        m_zone = new wxScrolledWindow(this, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxVSCROLL);
        m_zone->SetBackgroundColour(*wxWHITE);
        m_zone->SetScrollRate(0, FromDIP(16));
        m_zone->SetSizer(new wxBoxSizer(wxVERTICAL));
        sizer->Add(m_zone, 1, wxEXPAND | wxLEFT | wxRIGHT, FromDIP(16));

        auto* outils = new wxBoxSizer(wxHORIZONTAL);
        m_tout = new Button(this, _L("Check all the free printers"));
        m_tout->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
        m_tout->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {
            for (Ligne& l : m_lignes) if (l.coche->IsEnabled() && l.etat != ApsEtat::Absente) l.coche->SetValue(true);
            maj();
        });
        outils->Add(m_tout, 0, wxRIGHT, FromDIP(8));
        if (m_chercher) {
            auto* b = new Button(this, _L("Look for other printers"));
            b->SetStyle(ButtonStyle::Regular, ButtonType::Parameter);
            b->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { remplir(m_chercher()); });
            outils->Add(b, 0);
        }
        sizer->Add(outils, 0, wxALL, FromDIP(16));

        auto* btns = new DialogButtons(this, {"OK", "Cancel"});
        m_ok = btns->GetOK();
        m_ok->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { if (!choisies().empty()) EndModal(wxID_OK); });
        btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(btns, 0, wxEXPAND);

        SetSizer(sizer);
        remplir(std::move(liste));
        CenterOnParent();
    }
    ~ApsChoixImprimantes() override { *m_vivant = false; }

    std::vector<ApsConnexion> choisies() const
    {
        std::vector<ApsConnexion> r;
        for (size_t i = 0; i < m_lignes.size(); ++i)
            if (m_lignes[i].coche->IsEnabled() && m_lignes[i].coche->GetValue()) r.push_back(m_liste[i]);
        return r;
    }

protected:
    void on_dpi_changed(const wxRect&) override { GetSizer()->SetSizeHints(this); Refresh(); }

private:
    struct Ligne { LabeledCheckBox* coche; wxStaticText* infos; std::string bobine; ApsEtat etat; bool bonne_buse; };

    bool meme_buse(const DynamicPrintConfig& c) const
    {
        const auto *a = m_plaque.option<ConfigOptionFloats>("nozzle_diameter"), *b = c.option<ConfigOptionFloats>("nozzle_diameter");
        return a == nullptr || b == nullptr || a->values == b->values;
    }

    void remplir(std::vector<ApsConnexion> liste)
    {
        if (liste.empty() || (!m_liste.empty() && liste.size() <= m_liste.size())) return; // rien de nouveau
        std::vector<std::string> cochees;
        if (m_lignes.empty()) boost::split(cochees, aps_carnet("cochees"), boost::is_any_of(",")); // celles de la dernière fois
        else for (const ApsConnexion& c : choisies()) cochees.push_back(aps_hote(c.adresse));
        *m_vivant = false; // les réponses des anciennes lignes ne servent plus
        m_vivant  = std::make_shared<std::atomic<bool>>(true);
        m_liste   = std::move(liste);
        m_lignes.clear();
        m_zone->GetSizer()->Clear(true);

        wxImage image;
        const std::string url = apslicer_image_modele(m_plaque.has("printer_model") ? m_plaque.opt_string("printer_model") : std::string());
        if (!url.empty()) {
            const wxString chemin = wxFileName::URLToFileName(from_u8(url)).GetFullPath();
            if (wxFileExists(chemin)) image.LoadFile(chemin);
        }
        const int cote = FromDIP(48);
        for (size_t i = 0; i < m_liste.size(); ++i) {
            const std::string hote = aps_hote(m_liste[i].adresse);
            auto* rang = new wxBoxSizer(wxHORIZONTAL);
            Ligne l;
            l.bonne_buse = meme_buse(m_liste[i].config);
            l.etat       = ApsEtat::Inconnu;
            l.bobine     = aps_carnet("bobine:" + hote);
            l.coche      = new LabeledCheckBox(m_zone);
            l.coche->SetValue(l.bonne_buse && std::find(cochees.begin(), cochees.end(), hote) != cochees.end());
            l.coche->Enable(l.bonne_buse);
            l.coche->Bind(wxEVT_CHECKBOX, [this](wxCommandEvent& e) { e.Skip(); CallAfter([this] { maj(); }); });
            rang->Add(l.coche, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP(8));
            if (image.IsOk()) {
                const double r = double(cote) / std::max(image.GetWidth(), image.GetHeight());
                rang->Add(new wxStaticBitmap(m_zone, wxID_ANY, wxBitmap(image.Scale(std::max(1, int(image.GetWidth() * r)), std::max(1, int(image.GetHeight() * r)), wxIMAGE_QUALITY_HIGH))),
                          0, wxALIGN_CENTER_VERTICAL | wxRIGHT, FromDIP(12));
            }
            auto* textes = new wxBoxSizer(wxVERTICAL);
            auto* nom    = new wxStaticText(m_zone, wxID_ANY, from_u8(m_liste[i].nom), wxDefaultPosition, wxSize(FromDIP(400), -1), wxST_ELLIPSIZE_END);
            nom->SetFont(Label::Head_14);
            textes->Add(nom, 0);
            l.infos = new wxStaticText(m_zone, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(400), -1), wxST_ELLIPSIZE_END);
            l.infos->SetFont(Label::Body_12);
            textes->Add(l.infos, 0, wxTOP, FromDIP(2));
            rang->Add(textes, 1, wxALIGN_CENTER_VERTICAL);
            m_zone->GetSizer()->Add(rang, 0, wxEXPAND | wxTOP | wxBOTTOM, FromDIP(6));
            m_lignes.push_back(l);
        }
        if (choisies().empty()) // rien de retenu : la première, comme avant
            for (Ligne& l : m_lignes) if (l.bonne_buse) { l.coche->SetValue(true); break; }
        for (size_t i = 0; i < m_lignes.size(); ++i) { ecrire(i, true); lire(i); }

        m_zone->FitInside();
        const int h = std::min(m_zone->GetSizer()->GetMinSize().y, FromDIP(420));
        m_zone->SetMinSize(wxSize(FromDIP(520), h));
        maj();
        GetSizer()->SetSizeHints(this);
        Fit();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    void ecrire(size_t i, bool lecture)
    {
        Ligne& l = m_lignes[i];
        wxString t = !l.bonne_buse                 ? _L("Another nozzle size: slice again for this printer") :
                     lecture                       ? _L("Checking...") :
                     l.etat == ApsEtat::Libre      ? _L_CONTEXT("Free", "Printer state") :
                     l.etat == ApsEtat::Occupee    ? _L("Printing") :
                     l.etat == ApsEtat::Absente    ? _L("Does not answer (switched off?)") : _L("Connected");
        t += wxString::FromUTF8(" · ") + from_u8(m_liste[i].adresse);
        if (!l.bobine.empty()) t += wxString::FromUTF8(" · ") + from_u8(l.bobine);
        l.infos->SetLabel(t);
        l.infos->SetToolTip(t);
    }

    void lire(size_t i)
    {
        const auto*         h    = m_liste[i].config.option<ConfigOptionEnum<PrintHostType>>("host_type");
        const PrintHostType type = h != nullptr ? h->value : htOctoPrint;
        std::thread([this, i, type, adresse = m_liste[i].adresse, vivant = m_vivant] {
            const ApsEtat e = aps_lire_etat(type, adresse);
            wxGetApp().CallAfter([this, i, e, vivant] {
                if (!*vivant) return;
                Ligne& l = m_lignes[i];
                l.etat = e;
                if (e == ApsEtat::Occupee) { l.coche->SetValue(false); l.coche->Enable(false); } // jamais par-dessus une impression
                ecrire(i, false);
                maj();
            });
        }).detach();
    }

    void maj() { if (m_ok != nullptr) m_ok->Enable(!choisies().empty()); }

    DynamicPrintConfig                         m_plaque;
    std::function<std::vector<ApsConnexion>()> m_chercher;
    std::vector<ApsConnexion>                  m_liste;
    std::vector<Ligne>                         m_lignes;
    std::shared_ptr<std::atomic<bool>>         m_vivant{std::make_shared<std::atomic<bool>>(true)};
    wxScrolledWindow*                          m_zone{nullptr};
    Button *                                   m_tout{nullptr}, *m_ok{nullptr};
};

} // namespace Slic3r::GUI
