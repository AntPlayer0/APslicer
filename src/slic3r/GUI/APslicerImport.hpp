#pragma once


#include "libslic3r/Config.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/miniz_extension.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <algorithm>
#include <cctype>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

// APslicer : import des réglages d'autres slicers (PrusaSlicer, SuperSlicer, Cura). Les noms de réglages sont
// traduits vers ceux d'APslicer ; une valeur sans équivalent ou refusée est laissée de côté et comptée, jamais inventée.
namespace Slic3r::GUI {


// APslicer : réglages venant d'autres slicers (PrusaSlicer / SuperSlicer .ini, Cura .curaprofile).
struct ForeignImportReport
{
    int converted = 0; // réglages repris
    int skipped   = 0; // réglages sans équivalent, laissés de côté
    std::vector<std::string> presets; // noms des préréglages créés
};



namespace apimport {

using Settings = std::map<std::string, std::string>;

// PrusaSlicer / SuperSlicer -> APslicer (les noms identiques passent tels quels)
inline const std::map<std::string, std::string>& prusa_keys()
{
    static const std::map<std::string, std::string> m{
        {"first_layer_height", "initial_layer_print_height"},
        {"perimeters", "wall_loops"},
        {"top_solid_layers", "top_shell_layers"},
        {"bottom_solid_layers", "bottom_shell_layers"},
        {"top_solid_min_thickness", "top_shell_thickness"},
        {"bottom_solid_min_thickness", "bottom_shell_thickness"},
        {"fill_density", "sparse_infill_density"},
        {"fill_pattern", "sparse_infill_pattern"},
        {"top_fill_pattern", "top_surface_pattern"},
        {"bottom_fill_pattern", "bottom_surface_pattern"},
        {"fill_angle", "infill_direction"},
        {"perimeter_speed", "inner_wall_speed"},
        {"external_perimeter_speed", "outer_wall_speed"},
        {"infill_speed", "sparse_infill_speed"},
        {"solid_infill_speed", "internal_solid_infill_speed"},
        {"top_solid_infill_speed", "top_surface_speed"},
        {"support_material_speed", "support_speed"},
        {"support_material_interface_speed", "support_interface_speed"},
        {"first_layer_speed", "initial_layer_speed"},
        {"perimeter_acceleration", "inner_wall_acceleration"},
        {"external_perimeter_acceleration", "outer_wall_acceleration"},
        {"first_layer_acceleration", "initial_layer_acceleration"},
        {"infill_acceleration", "sparse_infill_acceleration"},
        {"top_solid_infill_acceleration", "top_surface_acceleration"},
        {"skirts", "skirt_loops"},
        {"support_material", "enable_support"},
        {"support_material_threshold", "support_threshold_angle"},
        {"support_material_contact_distance", "support_top_z_distance"},
        {"support_material_bottom_contact_distance", "support_bottom_z_distance"},
        {"support_material_spacing", "support_base_pattern_spacing"},
        {"support_material_interface_layers", "support_interface_top_layers"},
        {"support_material_bottom_interface_layers", "support_interface_bottom_layers"},
        {"support_material_xy_spacing", "support_object_xy_distance"},
        {"support_material_buildplate_only", "support_on_build_plate_only"},
        {"extrusion_width", "line_width"},
        {"external_perimeter_extrusion_width", "outer_wall_line_width"},
        {"perimeter_extrusion_width", "inner_wall_line_width"},
        {"infill_extrusion_width", "sparse_infill_line_width"},
        {"solid_infill_extrusion_width", "internal_solid_infill_line_width"},
        {"top_infill_extrusion_width", "top_surface_line_width"},
        {"first_layer_extrusion_width", "initial_layer_line_width"},
        {"support_material_extrusion_width", "support_line_width"},
        {"wipe_tower", "enable_prime_tower"},
        {"avoid_crossing_perimeters", "reduce_crossing_wall"},
        {"thin_walls", "detect_thin_wall"},
        {"overhangs", "detect_overhang_wall"},
        {"only_retract_when_crossing_perimeters", "reduce_infill_retraction"},
        {"xy_size_compensation", "xy_contour_compensation"},
        {"infill_overlap", "infill_wall_overlap"},
        {"temperature", "nozzle_temperature"},
        {"first_layer_temperature", "nozzle_temperature_initial_layer"},
        {"extrusion_multiplier", "filament_flow_ratio"},
        {"min_fan_speed", "fan_min_speed"},
        {"max_fan_speed", "fan_max_speed"},
        {"disable_fan_first_layers", "close_fan_the_first_x_layers"},
        {"fan_below_layer_time", "fan_cooling_layer_time"},
        {"slowdown_below_layer_time", "slow_down_layer_time"},
        {"min_print_speed", "slow_down_min_speed"},
        {"start_filament_gcode", "filament_start_gcode"},
        {"end_filament_gcode", "filament_end_gcode"},
        {"filament_retract_length", "filament_retraction_length"},
        {"filament_retract_speed", "filament_retraction_speed"},
        {"filament_retract_lift", "filament_z_hop"},
        {"bed_shape", "printable_area"},
        {"max_print_height", "printable_height"},
        {"start_gcode", "machine_start_gcode"},
        {"end_gcode", "machine_end_gcode"},
        {"before_layer_gcode", "before_layer_change_gcode"},
        {"layer_gcode", "layer_change_gcode"},
        {"toolchange_gcode", "change_filament_gcode"},
        {"retract_length", "retraction_length"},
        {"retract_speed", "retraction_speed"},
        {"retract_lift", "z_hop"},
        {"retract_before_travel", "retraction_minimum_travel"},
        {"retract_layer_change", "retract_when_changing_layer"},
        {"retract_length_toolchange", "retract_length_toolchange"},
        {"arc_fitting", "enable_arc_fitting"},
        {"spiral_vase", "spiral_mode"},
        {"brim_separation", "brim_object_gap"},
        {"deretract_speed", "deretraction_speed"},
        {"dont_support_bridges", "bridge_no_support"},
        {"external_fill_pattern", "top_surface_pattern"},
        {"first_layer_infill_speed", "initial_layer_infill_speed"},
        {"max_volumetric_extrusion_rate_slope_positive", "max_volumetric_extrusion_rate_slope"},
        {"perimeter_generator", "wall_generator"},
        {"solid_infill_below_area", "minimum_sparse_infill_area"},
        {"support_material_angle", "support_angle"},
        {"support_material_enforce_layers", "enforce_support_layers"},
        {"support_material_interface_spacing", "support_interface_spacing"},
        {"support_material_style", "support_style"},
        {"support_tree_angle", "tree_support_branch_angle"},
        {"support_tree_branch_diameter", "tree_support_branch_diameter"},
        {"support_tree_branch_distance", "tree_support_branch_distance"},
        {"support_tree_tip_diameter", "tree_support_tip_diameter"},
        {"support_tree_branch_diameter_angle", "tree_support_branch_diameter_angle"},
        {"wipe_tower_width", "prime_tower_width"},
        {"wipe_tower_brim_width", "prime_tower_brim_width"},
        {"extruder_clearance_height", "extruder_clearance_height_to_lid"},
        {"avoid_crossing_perimeters_max_detour", "max_travel_detour_distance"},
        {"travel_slope", "travel_slope"},
        {"infill_every_layers", "infill_combination"},
        {"ironing", "ironing_type"},
        {"complete_objects", "print_sequence"},
        {"infill_first", "is_infill_first"},
        {"gap_fill_speed", "gap_infill_speed"},
        {"bridge_flow_ratio", "bridge_flow"},
        {"bed_temperature", "hot_plate_temp"},
        {"first_layer_bed_temperature", "hot_plate_temp_initial_layer"},
        {"max_volumetric_speed", "filament_max_volumetric_speed"},
        {"full_fan_speed_layers", "full_fan_speed_layer"},
        {"gcode_resolution", "resolution"},
        {"output_filename_format", "filename_format"},
        {"pause_print_gcode", "machine_pause_gcode"},
        {"support_material_pattern", "support_base_pattern"},
        {"support_material_interface_pattern", "support_interface_pattern"},
        {"only_one_perimeter_top", "only_one_wall_top"},
        {"only_one_perimeter_first_layer", "only_one_wall_first_layer"},
        {"extra_perimeters_overhangs", "extra_perimeters_on_overhangs"},
        {"overhangs_reverse", "overhang_reverse"},
        {"solid_infill_acceleration", "internal_solid_infill_acceleration"},
        {"seam_gap_distance", "seam_gap"},
        {"external_perimeters_first", "wall_sequence"},
        {"detect_thin_walls", "detect_thin_wall"},
        {"machine_max_feedrate_x", "machine_max_speed_x"},
        {"machine_max_feedrate_y", "machine_max_speed_y"},
        {"machine_max_feedrate_z", "machine_max_speed_z"},
        {"machine_max_feedrate_e", "machine_max_speed_e"},
    };
    return m;
}

// Cura -> APslicer
inline const std::map<std::string, std::string>& cura_keys()
{
    static const std::map<std::string, std::string> m{
        {"layer_height", "layer_height"},
        {"layer_height_0", "initial_layer_print_height"},
        {"line_width", "line_width"},
        {"wall_line_width_0", "outer_wall_line_width"},
        {"wall_line_width_x", "inner_wall_line_width"},
        {"wall_line_count", "wall_loops"},
        {"top_layers", "top_shell_layers"},
        {"bottom_layers", "bottom_shell_layers"},
        {"top_thickness", "top_shell_thickness"},
        {"bottom_thickness", "bottom_shell_thickness"},
        {"infill_sparse_density", "sparse_infill_density"},
        {"infill_pattern", "sparse_infill_pattern"},
        {"speed_wall_0", "outer_wall_speed"},
        {"speed_wall_x", "inner_wall_speed"},
        {"speed_infill", "sparse_infill_speed"},
        {"speed_topbottom", "top_surface_speed"},
        {"speed_support", "support_speed"},
        {"speed_travel", "travel_speed"},
        {"speed_layer_0", "initial_layer_speed"},
        {"support_enable", "enable_support"},
        {"support_angle", "support_threshold_angle"},
        {"support_z_distance", "support_top_z_distance"},
        {"support_xy_distance", "support_object_xy_distance"},
        {"skirt_line_count", "skirt_loops"},
        {"skirt_gap", "skirt_distance"},
        {"brim_width", "brim_width"},
        {"raft_base_thickness", ""},
        {"retraction_amount", "retraction_length"},
        {"retraction_speed", "retraction_speed"},
        {"retraction_hop", "z_hop"},
        {"retraction_min_travel", "retraction_minimum_travel"},
        {"material_print_temperature", "nozzle_temperature"},
        {"material_print_temperature_layer_0", "nozzle_temperature_initial_layer"},
        {"material_bed_temperature", "hot_plate_temp"},
        {"material_bed_temperature_layer_0", "hot_plate_temp_initial_layer"},
        {"cool_fan_speed_max", "fan_max_speed"},
        {"cool_fan_speed_min", "fan_min_speed"},
        {"cool_min_layer_time", "slow_down_layer_time"},
        {"cool_min_speed", "slow_down_min_speed"},
        {"material_diameter", "filament_diameter"},
        {"material_flow", "filament_flow_ratio"},
        {"magic_spiralize", "spiral_mode"},
        {"z_seam_type", "seam_position"},
        {"ironing_enabled", "ironing_type"},
    };
    return m;
}

// valeurs à traduire (clé APslicer -> (valeur étrangère -> valeur APslicer))
inline std::string translate_value(const std::string& key, std::string v, bool cura)
{
    boost::trim(v);
    if (key == "sparse_infill_pattern" || key == "top_surface_pattern" || key == "bottom_surface_pattern") {
        static const std::map<std::string, std::string> p{{"stars", "tri-hexagon"}, {"lines", "line"}, {"zigzag", "zig-zag"},
                                                           {"triangles", "triangles"}, {"cubicsubdiv", "adaptivecubic"},
                                                           {"cross", "crosshatch"}, {"cross_3d", "crosshatch"}, {"trihexagon", "tri-hexagon"},
                                                           {"quarter_cubic", "quartercubic"}, {"lightning", "lightning"},
                                                           {"tetrahedral", "cubic"}}; // Cura « tétraèdres » : motif 3D le plus proche
        if (auto it = p.find(v); it != p.end()) return it->second;
    }
    if (key == "seam_position" && cura) {
        if (v == "back") return "back";
        if (v == "shortest") return "nearest";
        if (v == "random") return "random";
        if (v == "sharpest_corner") return "aligned";
    }
    if (key == "gcode_flavor") {
        if (v == "reprap" || v == "smoothie" || v == "teacup" || v == "sprinter") return "marlin";
    }
    if (key == "enable_arc_fitting") return (v == "disabled" || v == "0") ? "0" : "1";
    if (key == "print_sequence") return (v == "1") ? "by object" : "by layer";
    if (key == "wall_sequence") return (v == "1") ? "outer wall/inner wall" : "inner wall/outer wall";
    if (key == "support_base_pattern" && v == "rectilinear-grid") return "rectilinear-grid";
    if (key == "support_style" && v == "organic") return "tree_organic";
    if (key == "infill_combination") return (v == "1" || v == "0") ? "0" : "1"; // Prusa : toutes les N couches
    if (key == "ironing_type") return (v == "True" || v == "true" || v == "1") ? "top" : "no ironing";
    if (cura && (v == "True" || v == "False")) return v == "True" ? "1" : "0";
    if (key == "filament_flow_ratio" && cura) {
        try { return std::to_string(std::stod(v) / 100.); } catch (...) { return {}; }
    }
    if (key == "sparse_infill_density" && v.find('%') == std::string::npos) return v + "%";
    return v;
}

enum class Kind { Print, Filament, Printer, None };

inline Kind kind_of(const std::string& key)
{
    static const std::set<std::string> print(Preset::print_options().begin(), Preset::print_options().end());
    static const std::set<std::string> filament(Preset::filament_options().begin(), Preset::filament_options().end());
    static const std::set<std::string> printer(Preset::printer_options().begin(), Preset::printer_options().end());
    if (print.count(key)) return Kind::Print;
    if (filament.count(key)) return Kind::Filament;
    if (printer.count(key)) return Kind::Printer;
    return Kind::None;
}

// une valeur que le slicer accepte, sous la forme du JSON des préréglages (texte, ou liste pour les réglages par extrudeur)
inline bool to_json(const std::string& key, const std::string& value, nlohmann::json& out)
{
    const ConfigOptionDef* def = print_config_def.get(key);
    if (def == nullptr || value.empty()) return false;
    std::vector<std::string> parts;
    if (def->is_scalar()) parts.push_back(value);
    else if (key == "printable_area" || key == "bed_exclude_area" || key == "extruder_offset") boost::split(parts, value, boost::is_any_of(","));
    else if (def->type == coStrings) parts.push_back(value);
    else boost::split(parts, value, boost::is_any_of(","));
    for (std::string& p : parts) {
        boost::trim(p);
        if (def->enum_keys_map != nullptr && def->enum_keys_map->count(p) == 0) return false;
        if (key.find("speed") != std::string::npos && p.find('%') != std::string::npos) return false; // vitesse en % : pas d'équivalent sûr
    }
    if (def->is_scalar()) out[key] = parts.front();
    else out[key] = parts;
    return true;
}

inline void add_setting(const std::string& key, const std::string& value, bool cura, std::map<Kind, nlohmann::json>& presets, ForeignImportReport& rep)
{
    const auto& table = cura ? cura_keys() : prusa_keys();
    std::string k = key;
    if (auto it = table.find(key); it != table.end()) k = it->second;
    else if (cura) { ++rep.skipped; return; } // Cura : seulement les réglages connus
    if (k.empty()) { ++rep.skipped; return; }
    const std::string v = translate_value(k, value, cura);
    const Kind kind = kind_of(k);
    if (kind == Kind::None || v.empty()) { ++rep.skipped; return; }
    nlohmann::json one;
    if (!to_json(k, v, one)) { ++rep.skipped; return; }
    presets[kind].update(one);
    ++rep.converted;
    // les températures de plateau valent pour tous les types de plaque
    if (k == "hot_plate_temp" || k == "hot_plate_temp_initial_layer")
        for (const char* other : {"textured_plate_temp", "eng_plate_temp", "cool_plate_temp"}) {
            const std::string ok = std::string(other) + (k == "hot_plate_temp" ? "" : "_initial_layer");
            if (nlohmann::json o; to_json(ok, v, o)) presets[kind].update(o);
        }
}

// fichier « clé = valeur », avec des sections [print:Nom] / [filament:Nom] / [printer:Nom] ou [values] (Cura)
inline std::vector<std::pair<std::string, Settings>> parse_ini(const std::string& text)
{
    std::vector<std::pair<std::string, Settings>> sections{{"", {}}};
    std::istringstream in(text);
    std::string line;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        std::string t = boost::trim_copy(line);
        if (t.empty() || t[0] == '#' || t[0] == ';') continue;
        if (t.front() == '[' && t.back() == ']') { sections.push_back({t.substr(1, t.size() - 2), {}}); continue; }
        const auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        std::string k = boost::trim_copy(line.substr(0, eq)), v = line.substr(eq + 1);
        if (!v.empty() && v.front() == ' ') v.erase(0, 1);
        boost::replace_all(v, "\\n", "\n");
        sections.back().second[k] = v;
    }
    return sections;
}

inline std::string safe(std::string s)
{
    for (char& c : s)
        if (std::string("\\/:*?\"<>|").find(c) != std::string::npos) c = '_';
    return s;
}

inline void write_presets(std::map<Kind, nlohmann::json>& presets, const std::string& base_name, const std::string& out_dir,
                   const std::string& print_parent, const std::string& filament_parent, const std::string& printer_parent,
                   std::vector<std::string>& out, ForeignImportReport& rep)
{
    for (auto& [kind, j] : presets) {
        if (j.empty()) continue;
        const char* type = kind == Kind::Print ? "process" : kind == Kind::Filament ? "filament" : "machine";
        const std::string& parent = kind == Kind::Print ? print_parent : kind == Kind::Filament ? filament_parent : printer_parent;
        const std::string name = base_name + (kind == Kind::Print ? "" : kind == Kind::Filament ? " (filament)" : " (imprimante)");
        j["type"] = type;
        j["name"] = name;
        j["from"] = "User";
        j["inherits"] = parent;
        j["version"] = "2.0.0.0";
        const std::string path = (boost::filesystem::path(out_dir) / (safe(name) + "." + type + ".json")).string();
        boost::nowide::ofstream f(path);
        f << j.dump(4);
        out.push_back(path);
        rep.presets.push_back(name);
    }
}

inline std::string read_text(const std::string& path)
{
    boost::nowide::ifstream f(path, std::ios::binary);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

} // namespace apimport

using namespace apimport;

// Convertit les fichiers .ini et .curaprofile de `files` en préréglages utilisateur au format JSON
// (écrits dans `out_dir`) posés sur les préréglages choisis (`print_parent`, `filament_parent`,
// `printer_parent`). Les autres fichiers sont rendus tels quels. Les originaux ne sont jamais modifiés.
inline std::vector<std::string> convert_foreign_configs(const std::vector<std::string>& files, const std::string& out_dir,
                                                 const std::string& print_parent, const std::string& filament_parent,
                                                 const std::string& printer_parent, ForeignImportReport& report)
{
    std::vector<std::string> out;
    boost::system::error_code ec;
    boost::filesystem::create_directories(out_dir, ec);
    for (const std::string& file : files) {
        const std::string stem = boost::filesystem::path(file).stem().string();
        if (boost::iends_with(file, ".ini")) {
            // PrusaSlicer / SuperSlicer : un fichier de réglages, ou un paquet avec plusieurs sections nommées
            for (auto& [section, values] : parse_ini(read_text(file))) {
                if (values.empty()) continue;
                std::string name = stem;
                if (const auto c = section.find(':'); c != std::string::npos) name = section.substr(c + 1);
                if (!name.empty() && name[0] == '*') continue; // préréglage abstrait du paquet
                std::map<Kind, nlohmann::json> presets;
                for (const auto& [k, v] : values) add_setting(k, v, false, presets, report);
                // une section typée ne garde que son type
                if (boost::starts_with(section, "print:")) presets = {{Kind::Print, presets[Kind::Print]}};
                else if (boost::starts_with(section, "filament:")) presets = {{Kind::Filament, presets[Kind::Filament]}};
                else if (boost::starts_with(section, "printer:")) presets = {{Kind::Printer, presets[Kind::Printer]}};
                write_presets(presets, name + " (PrusaSlicer)", out_dir, print_parent, filament_parent, printer_parent, out, report);
            }
        } else if (boost::iends_with(file, ".curaprofile")) {
            // Cura : une archive ZIP de petits fichiers « [general] name=… » puis « [values] clé=valeur »
            mz_zip_archive zip;
            mz_zip_zero_struct(&zip);
            if (!open_zip_reader(&zip, file)) continue;
            std::map<Kind, nlohmann::json> presets;
            std::string name = stem;
            for (mz_uint i = 0; i < mz_zip_reader_get_num_files(&zip); ++i) {
                size_t size = 0;
                void*  data = mz_zip_reader_extract_to_heap(&zip, i, &size, 0);
                if (data == nullptr) continue;
                const std::string text(static_cast<const char*>(data), size);
                mz_free(data);
                for (auto& [section, values] : parse_ini(text)) {
                    if (section == "general" && values.count("name")) name = values["name"];
                    if (section != "values") continue;
                    for (const auto& [k, v] : values)
                        if (!v.empty() && v[0] != '=') add_setting(k, v, true, presets, report); // « =formule » : calculée par Cura
                        else ++report.skipped;
                }
            }
            close_zip_reader(&zip);
            write_presets(presets, name + " (Cura)", out_dir, print_parent, filament_parent, printer_parent, out, report);
        } else {
            out.push_back(file);
        }
    }
    return out;
}

} // namespace Slic3r::GUI
