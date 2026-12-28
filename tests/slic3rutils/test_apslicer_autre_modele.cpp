// APslicer : la même plaque pour une imprimante d'un autre modèle. Un cube posé pour la K1 Max est redécoupé pour une Ender-3 V3 :
// centré sur son plateau, avec ses propres réglages de machine, la même matière et les choix de la pièce ; le projet ouvert ne change pas.
#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include "slic3r/GUI/APslicerAutreModele.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/TriangleMesh.hpp"
#include "libslic3r/Utils.hpp"

#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>

#include <iterator>
#include <string>

using namespace Slic3r;
using namespace Slic3r::GUI;

TEST_CASE("a plate is sliced again for another printer model", "[APslicer][AutreModele]")
{
    const std::string donnees = data_dir(), ressources = resources_dir();
    set_data_dir(PROFILES_DIR);
    set_resources_dir(boost::filesystem::path(PROFILES_DIR).parent_path().string());
    const boost::filesystem::path perso = boost::filesystem::path(PROFILES_DIR) / PRESET_USER_DIR; // attendu par le chargement
    const bool                    cree  = boost::filesystem::create_directory(perso);
    PresetBundle bundle;
    bundle.set_is_validation_mode(true);
    bundle.set_vendor_to_validate("Creality");
    AppConfig reglages;
    reglages.set("preset_folder", "default");
    bundle.load_presets(reglages, ForwardCompatibilitySubstitutionRule::EnableSilent);
    for (const Preset& p : bundle.printers.get_presets())
        if (p.vendor != nullptr && !p.config.opt_string("printer_model").empty() && !p.config.opt_string("printer_variant").empty())
            reglages.set_variant(p.vendor->id, p.config.opt_string("printer_model"), p.config.opt_string("printer_variant"), true);
    bundle.load_installed_printers(reglages);

    const std::string k1 = "Creality K1 Max (0.4 nozzle)", ender = "Creality Ender-3 V3 0.4 nozzle";
    REQUIRE(bundle.printers.find_preset(k1, false) != nullptr);
    REQUIRE(bundle.printers.find_preset(ender, false) != nullptr);
    REQUIRE(bundle.printers.select_preset_by_name(k1, true));
    bundle.update_compatible(PresetSelectCompatibleType::Always);
    bundle.prints.get_edited_preset().config.set_key_value("wall_loops", new ConfigOptionInt(5));

    const DynamicPrintConfig c = aps_config_autre_modele(bundle, ender, 0);
    CHECK(bundle.printers.get_selected_preset_name() == k1);
    CHECK(c.opt_string("printer_model") == "Creality Ender-3 V3");
    CHECK(c.opt_int("wall_loops") == 5);
    const Preset* avant = bundle.filaments.find_preset(bundle.filament_presets.front(), false);
    REQUIRE(avant != nullptr);
    CHECK(c.opt_string("filament_type", 0u) == avant->config.opt_string("filament_type", 0u));

    Model        projet;
    ModelObject* o = projet.add_object("cube", "", make_cube(20., 20., 20.));
    o->add_instance()->set_offset(Vec3d(280., 280., 0.)); // hors du plateau de l'Ender : il doit être recentré
    o->add_instance()->set_offset(Vec3d(900., 0., 0.));   // sur une autre plaque
    const Model m = aps_modele_autre_plateau(projet, [](size_t, size_t i) { return i == 0; }, c);
    REQUIRE(m.objects.size() == 1);
    REQUIRE(m.objects.front()->instances.size() == 1);
    const BoundingBoxf lit(c.option<ConfigOptionPoints>("printable_area")->values);
    CHECK_THAT(m.objects.front()->instance_bounding_box(0).center().x(), Catch::Matchers::WithinAbs(lit.center().x(), 0.01));
    CHECK(projet.objects.front()->instances.size() == 2);

    const boost::filesystem::path f = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("aps_%%%%%%.gcode");
    REQUIRE(aps_decouper_autre_modele(m, c, f.string(), [](int) { return true; }));
    boost::nowide::ifstream flux(f.string());
    const std::string       g((std::istreambuf_iterator<char>(flux)), std::istreambuf_iterator<char>());
    CHECK(g.find("Ender-3 V3") != std::string::npos);
    CHECK(g.find(";LAYER_CHANGE") != std::string::npos);
    flux.close();
    boost::filesystem::remove(f);

    Model geant;
    geant.add_object("geant", "", make_cube(290., 290., 20.))->add_instance();
    CHECK_THROWS(aps_modele_autre_plateau(geant, [](size_t, size_t) { return true; }, c));

    if (cree) boost::filesystem::remove_all(perso);
    set_data_dir(donnees);
    set_resources_dir(ressources);
}
