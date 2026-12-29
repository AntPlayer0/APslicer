#pragma once

// APslicer : un modèle qui arrive s'adapte à l'imprimante choisie, jamais l'inverse.
//  - couleurs : une imprimante qui ne change pas de filament toute seule reçoit le modèle en une seule couleur, donc sans deuxième
//    filament ni tour de purge. Rien dans les réglages ne dit si une imprimante à une buse a un boîtier (AMS, CFS, MMU…) : APslicer le
//    demande une fois par imprimante, la première fois qu'un modèle en plusieurs couleurs arrive ;
//  - taille : une pièce plus grande que l'imprimante est signalée avant, avec trois choix : redimensionner, importer quand même, annuler ;
//  - place : les pièces d'un projet étranger sont rangées sur le plateau choisi, un autre plateau seulement s'il manque de la place.
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "NotificationManager.hpp"
#include "PartPlate.hpp"
#include "Plater.hpp"
#include "format.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/ClipperUtils.hpp"
#include "libslic3r/Geometry.hpp"
#include "libslic3r/Model.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <algorithm>
#include <cmath>
#include <set>
#include <string>
#include <vector>

#include <wx/string.h>

namespace Slic3r::GUI {

/* ---------- couleurs ---------- */

// Filaments utilisés par le modèle (0 = pas précisé = le premier)
inline std::set<int> aps_filaments_du_modele(const Model& model)
{
    std::set<int> ids;
    for (const ModelObject* o : model.objects) {
        const int base = o->config.has("extruder") ? std::max(1, o->config.extruder()) : 1;
        for (const ModelVolume* v : o->volumes) {
            if (!v->is_model_part()) continue;
            const int propre = v->config.has("extruder") ? v->config.extruder() : 0;
            ids.insert(propre > 0 ? propre : base);
            if (!v->mmu_segmentation_facets.empty())
                for (const int e : v->get_extruders()) ids.insert(std::max(1, e));
        }
    }
    return ids;
}

// Tout le modèle sur le premier filament
inline void aps_une_seule_couleur(Model& model)
{
    static const char* cles[] = {"extruder", "wall_filament_id", "sparse_infill_filament_id", "solid_infill_filament_id", "support_filament",
                                 "support_interface_filament", "wall_filament", "sparse_infill_filament", "solid_infill_filament"};
    for (ModelObject* o : model.objects) {
        for (const char* cle : cles) o->config.erase(cle);
        o->config.set("extruder", 1);
        for (ModelVolume* v : o->volumes) {
            for (const char* cle : cles) v->config.erase(cle);
            v->mmu_segmentation_facets.reset();
        }
        for (auto& couche : o->layer_config_ranges)
            for (const char* cle : cles) couche.second.erase(cle);
    }
}

constexpr const char* APS_MULTICOULEUR = "apslicer_multicouleur"; // modèle d'imprimante -> « oui » ou « non »

inline void aps_adapter_couleurs(wxWindow* parent, Model& model)
{
    const std::set<int> ids = aps_filaments_du_modele(model);
    PresetBundle*       pb  = wxGetApp().preset_bundle;
    if (pb == nullptr || ids.empty()) return;
    if (ids.size() == 1) { // une seule couleur, même si le fichier la prenait sur sa 3e bobine
        if (*ids.begin() != 1) aps_une_seule_couleur(model);
        return;
    }
    const DynamicPrintConfig& imp   = pb->printers.get_edited_preset().config;
    const auto*               buses = imp.option<ConfigOptionFloats>("nozzle_diameter");
    if (buses != nullptr && buses->values.size() > 1) return; // plusieurs têtes : elle sait faire
    std::string cle = imp.has("printer_model") ? imp.opt_string("printer_model") : std::string();
    if (cle.empty()) cle = pb->printers.get_selected_preset_name();
    AppConfig*  ac      = wxGetApp().app_config;
    std::string reponse = ac->get(APS_MULTICOULEUR, cle);
    if (reponse.empty()) {
        MessageDialog dlg(parent, format_wxstr(_L("This model uses several colors: %1%.\n\nCan your printer \"%2%\" change filament by itself (AMS, CFS, MMU box...)?"), ids.size(), from_u8(cle)),
                          _L("Several colors"), wxYES_NO | wxICON_QUESTION);
        dlg.SetButtonLabel(wxID_YES, _L("Yes, keep the colors"));
        dlg.SetButtonLabel(wxID_NO, _L("No, a single color"));
        reponse = dlg.ShowModal() == wxID_YES ? "oui" : "non";
        ac->set(APS_MULTICOULEUR, cle, reponse);
    }
    if (reponse == "oui") return;
    aps_une_seule_couleur(model);
    wxGetApp().plater()->get_notification_manager()->push_notification(
        NotificationType::CustomNotification, NotificationManager::NotificationLevel::RegularNotificationLevel,
        _u8L("Model loaded in a single color, because your printer does not change filament by itself."), _u8L("Ask me again next time"),
        [cle](wxEvtHandler*) { wxGetApp().app_config->set(APS_MULTICOULEUR, cle, ""); return true; });
}

/* ---------- taille ---------- */

// Combien de fois la pièce est trop grande pour l'imprimante (1 ou moins : elle passe). Elle peut être tournée à plat : angle la meilleure
// position trouvée, en radians (0 si elle passe déjà telle quelle).
inline double aps_rapport_taille(const Polygon& contour, double hauteur, const Vec3d& volume, double& angle)
{
    angle = 0.;
    const auto a_plat = [&](double a) {
        Polygon p = contour;
        if (a != 0.) p.rotate(a);
        const Vec2d t = unscaled(p.bounding_box().size());
        return std::max(t.x() / volume.x(), t.y() / volume.y());
    };
    double mieux = a_plat(0.);
    if (mieux > 1.0001)
        for (int d = 5; d < 180; d += 5)
            if (const double r = a_plat(Geometry::deg2rad(double(d))); r < mieux - 1e-6) {
                mieux = r;
                angle = Geometry::deg2rad(double(d));
            }
    return std::max(mieux, hauteur / volume.z());
}

// Faux : la personne a annulé l'import. volume : taille imprimable, en mm.
inline bool aps_verifier_taille(wxWindow* parent, Model& model, const Vec3d& volume)
{
    if (volume.x() <= 0. || volume.y() <= 0. || volume.z() <= 0.) return true;
    double pire = 1.0001;
    int    trop = 0;
    std::string nom;
    Vec3d       taille = Vec3d::Zero();
    for (ModelObject* o : model.objects) {
        const bool          posee = !o->instances.empty();
        const Transform3d   t     = posee ? o->instances.front()->get_matrix() : Transform3d::Identity();
        const Vec3d         dim   = posee ? o->instance_bounding_box(0).size() : o->raw_mesh_bounding_box().size();
        double              angle = 0.;
        const double        r     = aps_rapport_taille(o->convex_hull_2d(t), dim.z(), volume, angle);
        if (r <= 1.0001) { // elle passe, au besoin tournée à plat
            if (angle != 0. && posee)
                for (ModelInstance* i : o->instances) i->set_rotation(Z, i->get_rotation(Z) + angle);
            continue;
        }
        ++trop;
        if (r > pire) { pire = r; nom = o->name; taille = dim; }
    }
    if (trop == 0) return true;
    const auto mm = [](const Vec3d& v) { return wxString::Format("%.0f x %.0f x %.0f mm", v.x(), v.y(), v.z()); };
    wxString   depasse;
    const auto ajouter = [&](const wxString& t, double de) { if (de > 0.05) depasse += "\n- " + t + wxString::Format(" : +%.1f mm", de); };
    ajouter(_L("Width"), taille.x() - volume.x());
    ajouter(_L("Depth"), taille.y() - volume.y());
    ajouter(_L("Height"), taille.z() - volume.z());
    const double reduction = 0.995 / pire;
    MessageDialog dlg(parent, format_wxstr(_L("\"%1%\" is too big for your printer.\n\nPart: %2%\nPrinter: %3%"), from_u8(nom), mm(taille), mm(volume)) + depasse +
                                  "\n\n" + _L("What do you want to do?"),
                      _L("Object too large"), wxYES_NO | wxCANCEL | wxICON_WARNING);
    dlg.SetButtonLabel(wxID_YES, format_wxstr(_L("Resize to %1%%%"), int(std::floor(reduction * 100.))));
    dlg.SetButtonLabel(wxID_NO, _L("Import anyway"));
    const int rep = dlg.ShowModal();
    if (rep == wxID_YES) {
        const double f = std::floor(reduction * 100.) / 100.;
        if (f > 0.)
            for (ModelObject* o : model.objects) { // toutes les pièces du fichier : elles doivent rester assorties
                if (o->instances.empty()) { o->scale_mesh_after_creation(f); continue; }
                for (ModelInstance* i : o->instances) i->set_scaling_factor(i->get_scaling_factor() * f);
                o->invalidate_bounding_box();
                o->ensure_on_bed();
            }
        return true;
    }
    return rep == wxID_NO;
}

/* ---------- place ---------- */

// Les pièces venues d'un projet étranger gardent leur disposition si elle tient sur un plateau ; sinon tout est rangé.
inline void aps_ranger_si_besoin(const std::vector<size_t>& nouveaux)
{
    std::set<ObjectID> ids;
    for (const size_t i : nouveaux)
        if (i < wxGetApp().plater()->model().objects.size()) ids.insert(wxGetApp().plater()->model().objects[i]->id());
    wxGetApp().CallAfter([ids] {
        Plater* plater = wxGetApp().plater();
        if (plater == nullptr) return;
        PartPlateList& plateaux = plater->get_partplate_list();
        std::vector<std::pair<bool, Polygon>> formes;
        bool ranger = false;
        for (const ModelObject* o : plater->model().objects)
            for (size_t n = 0; n < o->instances.size(); ++n) {
                const bool nouveau = ids.count(o->id()) > 0;
                formes.emplace_back(nouveau, o->convex_hull_2d(o->instances[n]->get_matrix()));
                if (!nouveau) continue;
                const BoundingBoxf3 b = o->instance_bounding_box(n);
                bool dedans = false;
                for (int p = 0; p < plateaux.get_plate_count() && !dedans; ++p) {
                    const BoundingBoxf3 pb = plateaux.get_plate(p)->get_plate_box();
                    dedans = b.min.x() >= pb.min.x() - 0.1 && b.min.y() >= pb.min.y() - 0.1 && b.max.x() <= pb.max.x() + 0.1 && b.max.y() <= pb.max.y() + 0.1;
                }
                ranger = ranger || !dedans;
            }
        for (size_t a = 0; a < formes.size() && !ranger; ++a)
            for (size_t b = a + 1; b < formes.size() && !ranger; ++b)
                ranger = (formes[a].first || formes[b].first) && !intersection(Polygons{formes[a].second}, Polygons{formes[b].second}).empty();
        if (ranger) plater->arrange();
    });
}

} // namespace Slic3r::GUI
