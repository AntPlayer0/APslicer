#pragma once

// APslicer : envoyer la même plaque à une imprimante d'un AUTRE modèle (ou avec une autre buse). Un G-code ne vaut que pour sa machine :
// on refait donc la découpe pour elle, en arrière-plan, sans toucher au projet ouvert.
//   - réglages : ceux de l'autre imprimante, choisis comme quand on la sélectionne (même hauteur de couche, même matière) ;
//   - pièce : les choix qui concernent la pièce (parois, remplissage, supports, bordure…) suivent ;
//   - place : la plaque est centrée sur l'autre plateau ; trop grande ou plusieurs couleurs = refus expliqué.
#include "I18N.hpp"
#include "format.hpp"
#include "libslic3r/BoundingBox.hpp"
#include "libslic3r/GCode/GCodeProcessor.hpp"
#include "libslic3r/GCode/ThumbnailData.hpp"
#include "libslic3r/GCode/Thumbnails.hpp"
#include "libslic3r/Model.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/Print.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <algorithm>
#include <cmath>
#include <functional>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace Slic3r::GUI {

// Réglages complets pour l'imprimante « imprimante » avec le filament numéro « filament » (à partir de 0) du projet.
// « bundle » est une copie : le projet ouvert ne change pas.
inline DynamicPrintConfig aps_config_autre_modele(PresetBundle bundle, const std::string& imprimante, size_t filament)
{
    const DynamicPrintConfig piece = bundle.prints.get_edited_preset().config;
    if (filament >= bundle.filament_presets.size()) filament = 0;
    const std::string nom_filament = bundle.filament_presets[filament];
    const Preset*     f            = bundle.filaments.find_preset(nom_filament, false);
    const std::string matiere      = f != nullptr ? f->config.opt_string("filament_type", 0u) : std::string("PLA");
    std::string       couleur;
    if (const auto* c = bundle.project_config.option<ConfigOptionStrings>("filament_colour"); c != nullptr && filament < c->values.size()) couleur = c->values[filament];

    bundle.filament_presets.assign(1, nom_filament);
    bundle.filaments.select_preset_by_name(nom_filament, true);
    bundle.set_num_filaments(1);
    if (!bundle.printers.select_preset_by_name(imprimante, true) || bundle.printers.get_selected_preset_name() != imprimante)
        throw std::runtime_error(format(_u8L("The profile of the printer \"%1%\" was not found."), imprimante));
    bundle.update_multi_material_filament_presets();
    bundle.update_compatible(PresetSelectCompatibleType::Always); // comme quand on choisit cette imprimante dans la liste

    // Même matière, sinon rien : du PLA ne part jamais avec les températures de l'ABS
    auto convient = [&](const Preset* p) { return p != nullptr && p->is_compatible && !p->is_default && p->config.opt_string("filament_type", 0u) == matiere; };
    if (!convient(bundle.filaments.find_preset(bundle.filament_presets.front(), false))) {
        const Preset* choix = nullptr;
        for (const Preset& p : bundle.filaments)
            if (convient(&p) && (choix == nullptr || (choix->name.rfind("Generic", 0) != 0 && p.name.rfind("Generic", 0) == 0))) choix = &p;
        if (choix == nullptr) throw std::runtime_error(format(_u8L("There is no %1% filament profile for the printer \"%2%\"."), matiere, imprimante));
        bundle.filament_presets.assign(1, choix->name);
    }
    bundle.filaments.select_preset_by_name(bundle.filament_presets.front(), true);
    if (!couleur.empty()) bundle.project_config.option<ConfigOptionStrings>("filament_colour", true)->values.assign(1, couleur);

    // Ce qui concerne la pièce suit ; ce qui concerne la machine (vitesses, largeurs, températures) reste celui de l'autre imprimante
    DynamicPrintConfig& p = bundle.prints.get_edited_preset().config;
    for (const char* cle : {"wall_loops", "top_shell_layers", "bottom_shell_layers", "sparse_infill_density", "sparse_infill_pattern", "enable_support", "support_type",
                            "support_style", "support_threshold_angle", "support_on_build_plate_only", "brim_type", "brim_width", "seam_position", "spiral_mode",
                            "ironing_type", "fuzzy_skin", "raft_layers"})
        if (const ConfigOption* o = piece.option(cle); o != nullptr && p.has(cle)) p.set_key_value(cle, o->clone());
    return bundle.full_config();
}

// Les objets de la plaque, seuls, centrés sur l'autre plateau. « sur_la_plaque(objet, copie) » dit lesquels garder.
inline Model aps_modele_autre_plateau(const Model& projet, const std::function<bool(size_t, size_t)>& sur_la_plaque, const DynamicPrintConfig& config)
{
    Model m(projet);
    for (size_t o = m.objects.size(); o-- > 0;) {
        ModelObject* objet = m.objects[o];
        for (size_t i = objet->instances.size(); i-- > 0;)
            if (!sur_la_plaque(o, i) || !objet->instances[i]->printable) objet->delete_instance(i);
        if (objet->instances.empty() || !objet->printable) { m.delete_object(o); continue; }
        // une seule couleur : tout passe sur le filament 1
        objet->config.set_key_value("extruder", new ConfigOptionInt(1));
        for (ModelVolume* v : objet->volumes) {
            if (v->config.has("extruder")) v->config.set_key_value("extruder", new ConfigOptionInt(1));
            v->mmu_segmentation_facets.reset();
        }
    }
    BoundingBoxf3 boite;
    for (const ModelObject* objet : m.objects)
        for (size_t i = 0; i < objet->instances.size(); ++i) boite.merge(objet->instance_bounding_box(i));
    if (!boite.defined) throw std::runtime_error(_u8L("The plate is empty."));

    const Pointfs&     plateau = config.option<ConfigOptionPoints>("printable_area")->values;
    const BoundingBoxf lit(plateau);
    const Vec3d        taille = boite.size();
    const double       marge  = 5.; // la jupe ou la bordure
    const double       x = taille.x() + 2 * marge, y = taille.y() + 2 * marge;
    const bool         rond = plateau.size() > 8;
    const bool         tient = (rond ? std::hypot(x, y) <= std::min(lit.size().x(), lit.size().y()) : x <= lit.size().x() && y <= lit.size().y()) &&
                               taille.z() <= config.opt_float("printable_height");
    if (!tient)
        throw std::runtime_error(format(_u8L("The plate is too big for this printer: %1% x %2% x %3% mm, and it can print %4% x %5% x %6% mm."), int(std::ceil(taille.x())),
                                        int(std::ceil(taille.y())), int(std::ceil(taille.z())), int(lit.size().x()), int(lit.size().y()), int(config.opt_float("printable_height"))));
    const Vec2d centre = lit.center();
    const Vec3d decalage(centre.x() - boite.center().x(), centre.y() - boite.center().y(), 0.);
    for (ModelObject* objet : m.objects) {
        for (ModelInstance* i : objet->instances) i->set_offset(i->get_offset() + decalage);
        objet->invalidate_bounding_box();
    }
    return m;
}

// La découpe. avancement(pour cent) rend false pour annuler. Rend false si annulée ; une erreur est expliquée par une exception.
inline bool aps_decouper_autre_modele(const Model& modele, const DynamicPrintConfig& config, const std::string& fichier, const std::function<bool(int)>& avancement,
                                      ThumbnailsGeneratorCallback images = nullptr)
{
    Print print;
    print.set_status_callback([&](const PrintBase::SlicingStatus& s) { if (s.percent >= 0 && !avancement(s.percent)) print.cancel(); });
    print.apply(modele, config);
    if (const StringObjectException e = print.validate(); !e.string.empty()) throw std::runtime_error(e.string);
    try {
        print.process();
        GCodeProcessorResult resultat;
        print.export_gcode(fichier, &resultat, images);
    } catch (const CanceledException&) {
        return false;
    }
    return true;
}

} // namespace Slic3r::GUI
