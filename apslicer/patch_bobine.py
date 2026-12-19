"""APslicer : « Filament restant sur la bobine » (réglage du filament, en grammes).
On note ce qu'il reste sur la bobine ; après le découpage, si l'impression demande plus de filament que ce
qu'il reste, APslicer prévient (avant de lancer une impression qui s'arrêterait en plein milieu).
0 = inconnu : aucun avertissement. Le réglage ne change rien au G-code."""
import re

FR = {
    "Filament left on spool": "Filament restant sur la bobine",
    "Weight of filament still on the spool. After slicing, APslicer warns you if the print needs more. 0 = unknown.":
        "Poids de filament qui reste sur la bobine. Après le découpage, APslicer te prévient si l'impression en demande plus. 0 = inconnu.",
    "Filament %1%: this print needs %2% g, but only %3% g are left on the spool.":
        "Filament %1% : cette impression demande %2% g, mais il ne reste que %3% g sur la bobine.",
}


def appliquer(patch):
    patch('src/libslic3r/PrintConfig.cpp', [
        (re.compile(r'\A(?![\s\S]*"filament_remaining_weight")([\s\S]*?)(    def = this->add\("filament_settings_id", coStrings\);\n)'),
         r'''\1    // APslicer : filament restant sur la bobine (avertissement après le découpage)
    def = this->add("filament_remaining_weight", coFloats);
    def->label = L("Filament left on spool");
    def->tooltip = L("Weight of filament still on the spool. After slicing, APslicer warns you if the print needs more. 0 = unknown.");
    def->sidetext = "g";
    def->min = 0;
    def->mode = comSimple;
    def->set_default_value(new ConfigOptionFloats { 0. });

\2'''),
    ])
    patch('src/libslic3r/PrintConfig.hpp', [
        (re.compile(r'\A(?![\s\S]*filament_remaining_weight\)\))([\s\S]*?    \(\(ConfigOptionFloats,              filament_cost\)\)\n)'),
         r'\1    ((ConfigOptionFloats,              filament_remaining_weight))\n'),
    ])
    patch('src/libslic3r/Preset.cpp', [
        (re.compile(r'\A(?![\s\S]*"filament_remaining_weight")([\s\S]*?"filament_cost", )'),
         r'\1"filament_remaining_weight", '),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*"filament_remaining_weight")([\s\S]*?        optgroup->append_single_option_line\("filament_cost", "material_basic_information#price"\);\n)'),
         r'\1        optgroup->append_single_option_line("filament_remaining_weight"); // APslicer\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : filament restant)([\s\S]*?        this->background_process\.get_current_plate\(\)->update_slice_result_valid_state\(slice_valid\);\n    \}\n)'),
         r'''\1
    // APslicer : filament restant sur la bobine → avertir si l'impression en demande plus
    if (evt.success() && printer_technology == ptFFF && !this->background_process.empty()) {
        const GCodeProcessorResult* res = this->background_process.get_current_plate()->get_slice_result();
        if (res != nullptr) {
            const DynamicPrintConfig plein = wxGetApp().preset_bundle->full_config();
            const auto* restes = plein.option<ConfigOptionFloats>("filament_remaining_weight");
            for (const auto& [id, volume] : res->print_statistics.total_volumes_per_extruder) {
                if (restes == nullptr || id >= restes->values.size() || id >= res->filament_densities.size()) continue;
                const double r = restes->values[id];
                const double g = volume * res->filament_densities[id] * 0.001;
                if (r > 0. && g > r)
                    this->notification_manager->push_plater_warning_notification(
                        format(_u8L("Filament %1%: this print needs %2% g, but only %3% g are left on the spool."),
                               id + 1, int(std::ceil(g)), int(std::floor(r))));
            }
        }
    }
'''),
    ])
