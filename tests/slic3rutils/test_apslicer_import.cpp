// APslicer : import des profils d'autres slicers (PrusaSlicer). On convertit un vrai paquet PrusaSlicer
// (impression, filament et imprimante d'une Prusa MK3) et on vérifie que chaque réglage produit est un
// vrai réglage APslicer, que sa valeur se relit, et que les réglages importants sont bien repris.
#include <catch2/catch_message.hpp>
#include <catch2/catch_test_macros.hpp>

#include "slic3r/GUI/APslicerImport.hpp"
#include "libslic3r/Config.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <set>
#include <string>
#include <vector>

using namespace Slic3r;
using namespace Slic3r::GUI;

TEST_CASE("a PrusaSlicer bundle converts to valid APslicer presets", "[APslicer][Import]")
{
    const std::string src = std::string(TEST_DATA_DIR) + "/apslicer/prusa_bundle.ini";
    const boost::filesystem::path out = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("apslicer_import_%%%%%%");
    ForeignImportReport report;
    const std::vector<std::string> files = convert_foreign_configs({src}, out.string(), "0.20mm Standard @MyKlipper", "Generic PLA @System",
                                                                   "MyKlipper 0.4 nozzle", report);
    INFO("converted " << report.converted << ", skipped " << report.skipped);
    REQUIRE(files.size() == 3);
    CHECK(report.converted >= 100);

    std::set<std::string> keys;
    for (const std::string& f : files) {
        boost::nowide::ifstream in(f);
        const nlohmann::json j = nlohmann::json::parse(in);
        for (auto it = j.begin(); it != j.end(); ++it) {
            const std::string k = it.key();
            if (k == "type" || k == "name" || k == "from" || k == "inherits" || k == "version") continue;
            INFO(f << " : " << k);
            const ConfigOptionDef* def = print_config_def.get(k);
            REQUIRE(def != nullptr);
            keys.insert(k);
            if (def->type == coString || def->type == coStrings)
                continue; // texte libre (G-code, notes) : toujours lisible
            // la valeur se relit comme le ferait APslicer en chargeant le préréglage
            DynamicPrintConfig cfg;
            ConfigSubstitutionContext ctx(ForwardCompatibilitySubstitutionRule::Disable);
            const std::string v = it.value().is_array() ? [&] {
                std::string s;
                for (const auto& x : it.value()) s += (s.empty() ? "" : ",") + (x.is_string() ? x.get<std::string>() : x.dump());
                return s;
            }() : (it.value().is_string() ? it.value().get<std::string>() : it.value().dump());
            CHECK_NOTHROW(cfg.set_deserialize(k, v, ctx));
        }
    }
    // les réglages qui comptent le plus pour une impression réussie
    for (const char* k : {"layer_height", "sparse_infill_density", "wall_loops", "nozzle_temperature", "hot_plate_temp",
                          "retraction_length", "nozzle_diameter", "printable_area", "printable_height", "filament_diameter"}) {
        INFO(k);
        CHECK(keys.count(k) == 1);
    }
    boost::filesystem::remove_all(out);
}

TEST_CASE("a Cura profile converts to valid APslicer presets", "[APslicer][Import]")
{
    // .curaprofile : archive ZIP avec la partie machine et la partie extrudeur, comme l'exporte Cura
    const std::string src = std::string(TEST_DATA_DIR) + "/apslicer/cura_profile.curaprofile";
    const boost::filesystem::path out = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("apslicer_cura_%%%%%%");
    ForeignImportReport report;
    const std::vector<std::string> files = convert_foreign_configs({src}, out.string(), "0.20mm Standard @MyKlipper", "Generic PLA @System",
                                                                   "MyKlipper 0.4 nozzle", report);
    INFO("converted " << report.converted << ", skipped " << report.skipped);
    REQUIRE(files.size() >= 2);
    CHECK(report.converted >= 40);

    std::set<std::string> keys;
    for (const std::string& f : files) {
        boost::nowide::ifstream in(f);
        const nlohmann::json j = nlohmann::json::parse(in);
        for (auto it = j.begin(); it != j.end(); ++it) {
            const std::string k = it.key();
            if (k == "type" || k == "name" || k == "from" || k == "inherits" || k == "version") continue;
            INFO(f << " : " << k << " = " << it.value().dump());
            const ConfigOptionDef* def = print_config_def.get(k);
            REQUIRE(def != nullptr);
            keys.insert(k);
            if (def->type == coString || def->type == coStrings) continue;
            DynamicPrintConfig cfg;
            ConfigSubstitutionContext ctx(ForwardCompatibilitySubstitutionRule::Disable);
            const std::string v = it.value().is_array() ? [&] {
                std::string s;
                for (const auto& x : it.value()) s += (s.empty() ? "" : ",") + (x.is_string() ? x.get<std::string>() : x.dump());
                return s;
            }() : (it.value().is_string() ? it.value().get<std::string>() : it.value().dump());
            CHECK_NOTHROW(cfg.set_deserialize(k, v, ctx));
        }
    }
    for (const char* k : {"layer_height", "sparse_infill_density", "wall_loops", "nozzle_temperature", "hot_plate_temp",
                          "retraction_length", "filament_diameter", "enable_support", "seam_position"}) {
        INFO(k);
        CHECK(keys.count(k) == 1);
    }
    boost::filesystem::remove_all(out);
}
