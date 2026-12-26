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
#include "wxExtensions.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/Utils.hpp"
#include "APslicerSupprimer.hpp"
#include "APslicerTheme.hpp"

#include <wx/menu.h>
#include <wx/panel.h>
#include <wx/scrolwin.h>
#include <wx/sizer.h>
#include <wx/statbmp.h>
#include <wx/stattext.h>

#include <boost/algorithm/string/classification.hpp>
#include <boost/algorithm/string/predicate.hpp>
#include <boost/algorithm/string/split.hpp>
#include <boost/filesystem.hpp>

#include <algorithm>
#include <functional>
#include <string>
#include <utility>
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
        // quand la liste est affichée, l'imprimante choisie au-dessus ne s'ouvre plus en menu déroulant
        if (m_combo != nullptr) {
            std::vector<wxWindow*> zones{m_combo};
            for (wxWindow* w : m_combo->GetChildren()) zones.push_back(w);
            for (wxWindow* w : zones)
                for (auto type : {wxEVT_LEFT_DOWN, wxEVT_LEFT_DCLICK})
                    w->Bind(type, [this](wxMouseEvent& e) { if (!IsShown()) e.Skip(); });
        }
        rafraichir();
    }

private:
    static constexpr int VISIBLES = 5;

    // image d'un modèle, ou vide
    static std::string image_du_modele(const PresetBundle& pb, const std::string& modele)
    {
        if (modele.empty()) return {};
        for (const auto& [id, vendeur] : pb.vendors)
            for (const auto& m : vendeur.models)
                if (m.name == modele) {
                    const boost::filesystem::path f = boost::filesystem::path(resources_dir()) / "profiles" / id / (modele + "_cover.png");
                    boost::system::error_code ec;
                    if (boost::filesystem::exists(f, ec)) return f.string();
                }
        return {};
    }

    // Image de l'imprimante. Le menu montre le nom du modèle pour une imprimante d'origine, le nom du réglage pour une
    // imprimante à soi ; celle-ci peut avoir perdu son modèle : on remonte alors à l'imprimante dont elle vient, puis au
    // modèle dont le nom commence le sien (« Creality CR-X Pro v2 » → « Creality CR-X Pro »).
public:
    static std::string image_de(wxString libelle)
    {
        PresetBundle* pb = wxGetApp().preset_bundle;
        if (pb == nullptr) return "printer_placeholder";
        const wxString modifie = from_u8(Preset::suffix_modified()); // devant ou derrière le nom d'un réglage changé
        if (libelle.StartsWith(modifie)) libelle = libelle.Mid(modifie.length());
        if (libelle.EndsWith(modifie)) libelle = libelle.Left(libelle.length() - modifie.length());
        libelle.Trim(true).Trim(false);
        const std::string nom = into_u8(libelle);
        if (const std::string f = image_du_modele(*pb, nom); !f.empty()) return f;
        const Preset* pr = pb->printers.find_preset(nom, false);
        if (pr == nullptr)
            for (const Preset& p : pb->printers)
                if (from_u8(p.label(false)) == libelle || p.alias == nom) { pr = &p; break; }
        for (int n = 0; pr != nullptr && n < 8; ++n) {
            if (const auto* o = pr->config.option<ConfigOptionString>("printer_model"))
                if (const std::string f = image_du_modele(*pb, o->value); !f.empty()) return f;
            const Preset* parent = pb->printers.get_preset_parent(*pr);
            if (parent == pr) break;
            pr = parent;
        }
        // Toutes les images fournies, même celles des marques qui ne sont pas installées
        static const std::vector<std::pair<std::string, std::string>> images = [] {
            std::vector<std::pair<std::string, std::string>> r;
            const std::string                               fin = "_cover.png";
            boost::system::error_code                       ec;
            for (boost::filesystem::directory_iterator marque(boost::filesystem::path(resources_dir()) / "profiles", ec), bout; !ec && marque != bout; marque.increment(ec)) {
                boost::system::error_code e;
                if (!boost::filesystem::is_directory(marque->path(), e)) continue;
                for (boost::filesystem::directory_iterator f(marque->path(), e), bout_f; !e && f != bout_f; f.increment(e))
                    if (const std::string n = f->path().filename().string(); boost::ends_with(n, fin))
                        r.emplace_back(n.substr(0, n.size() - fin.size()), f->path().string());
            }
            return r;
        }();
        const std::pair<std::string, std::string>* meilleure = nullptr;
        for (const auto& image : images)
            if (const std::string& m = image.first; m.size() >= 6 && (meilleure == nullptr || m.size() > meilleure->first.size()) &&
                                                    boost::istarts_with(nom, m) && (nom.size() == m.size() || nom[m.size()] == ' '))
                meilleure = &image;
        if (meilleure != nullptr) return meilleure->second;
        return "printer_placeholder";
    }

    // Ordre choisi dans « Éditer » ; les imprimantes ajoutées depuis viennent après
    template<class T, class Nom> static void ranger(std::vector<T>& v, Nom nom)
    {
        std::vector<std::string> ordre;
        const std::string        texte = wxGetApp().app_config->get("apslicer_ordre_imprimantes");
        if (texte.empty()) return;
        boost::split(ordre, texte, boost::is_any_of("|"));
        const auto rang = [&](const T& t) { return std::find(ordre.begin(), ordre.end(), nom(t)) - ordre.begin(); };
        std::stable_sort(v.begin(), v.end(), [&](const T& a, const T& b) { return rang(a) < rang(b); });
    }

    // Noms affichés, dans leur ordre d'origine
    static const std::vector<std::string>& noms() { return s_noms; }

private:
    // Sans l'étoile d'un réglage modifié
    static std::string nom_simple(const wxString& libelle)
    {
        wxString n = libelle;
        n.Replace("*", "");
        return into_u8(n.Trim(true).Trim(false));
    }

    static inline std::vector<std::string> s_noms;

    bool est_imprimante(int i) const
    {
        const auto marker = reinterpret_cast<size_t>(m_combo->GetClientData(i));
        return !(marker >= PresetComboBox::LABEL_ITEM_DISABLED && marker < PresetComboBox::LABEL_ITEM_MAX);
    }

    void rafraichir()
    {
        if (m_combo == nullptr) return;
        std::vector<int> index;
        std::string      sig = std::to_string(m_combo->GetSelection()) + "|" + into_u8(m_filtre) + "|" + (wxGetApp().dark_mode() ? "d" : "c") + ::aptheme::accent_cstr() +
                                 wxGetApp().app_config->get("apslicer_ordre_imprimantes");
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
        s_noms.clear();
        for (int i = 0; i < int(m_combo->GetCount()); ++i)
            if (est_imprimante(i)) s_noms.push_back(nom_simple(m_combo->GetString(i)));
        ranger(index, [this](int i) { return nom_simple(m_combo->GetString(i)); });

        Freeze();
        m_liste->DestroyChildren();
        m_lignes->Clear(false);
        const bool    sombre  = wxGetApp().dark_mode();
        const wxColour fond   = GetBackgroundColour();
        const wxColour choisi = sombre ? wxColour(::aptheme::shade(1)) : wxColour(::aptheme::shade(7));
        const wxColour texte  = StateColor::darkModeColorFor(wxColour("#262E30"));
        const int      haut   = FromDIP(44);
        for (int i : index) {
            const bool sel   = i == m_combo->GetSelection();
            auto*      ligne = new wxPanel(m_liste, wxID_ANY, wxDefaultPosition, wxSize(-1, haut));
            ligne->SetBackgroundColour(sel ? choisi : fond);
            // Un nom long ne doit pas élargir le panneau ni déborder : il est coupé au milieu (« … »),
            // ce qui garde la fin du nom (la buse), et le nom complet reste dans l'info-bulle.
            auto* nom = new wxStaticText(ligne, wxID_ANY, (sel ? wxString::FromUTF8("\xE2\x9C\x93 ") : wxString("   ")) + m_combo->GetString(i),
                                         wxDefaultPosition, wxDefaultSize, wxST_ELLIPSIZE_MIDDLE | wxST_NO_AUTORESIZE);
            nom->SetMinSize(wxSize(FromDIP(40), -1));
            nom->SetToolTip(m_combo->GetString(i));
            nom->SetFont(sel ? Label::Head_13 : Label::Body_13);
            nom->SetForegroundColour(sel && !sombre ? wxColour("#1E1E1E") : (sel ? *wxWHITE : texte));
            auto* hs = new wxBoxSizer(wxHORIZONTAL);
            wxStaticBitmap* image = nullptr;
            try {
                image = new wxStaticBitmap(ligne, wxID_ANY, create_scaled_bitmap(image_de(m_combo->GetString(i)), this, 36));
            } catch (...) { image = nullptr; }
            if (image != nullptr) hs->Add(image, 0, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(6));
            hs->Add(nom, 1, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(8));
            ligne->SetSizer(hs);
            ligne->SetCursor(wxCursor(wxCURSOR_HAND));
            nom->SetCursor(wxCursor(wxCURSOR_HAND));
            auto clic   = [this, i](wxMouseEvent&) { CallAfter([this, i] { choisir(i); }); };
            auto droit  = [this, i](wxMouseEvent&) { CallAfter([this, i] { choisir(i); menu(); }); };
            std::vector<wxWindow*> cibles{ligne, nom};
            if (image != nullptr) { image->SetCursor(wxCursor(wxCURSOR_HAND)); cibles.push_back(image); }
            for (wxWindow* w : cibles) {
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
