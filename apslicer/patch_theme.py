"""APslicer : couleur du plateau choisie dans les Paramètres (Apparence). Appelé par rebrand.py."""
import re

PLATEAU = r'''\1        // APslicer : couleur du plateau choisie dans les Paramètres
        if (const std::string plate = app_config->get("apslicer_plate_color"); plate.size() == 7 && plate[0] == '#') {
            const wxColour c(plate);
            if (c.IsOk()) {
                const ColorRGBA rgba(c.Red() / 255.f, c.Green() / 255.f, c.Blue() / 255.f, 1.f);
                Bed3D::DEFAULT_MODEL_COLOR = rgba;
                Bed3D::DEFAULT_MODEL_COLOR_DARK = rgba;
                PartPlate::SELECT_COLOR = rgba;
            }
        }
'''


def appliquer(patch):
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(            ImGuiWrapper::COL_ORCA_HOVER_DARK = iv\(::aptheme::shade\(2\)\);\n        \}\n)(?!        // APslicer : couleur du plateau)'), PLATEAU),
        (re.compile(r'\A(?![\s\S]*#include "3DBed\.hpp"\n#include "PartPlate\.hpp"\n)([\s\S]*?#include "APslicerUpdate\.hpp"\n)'), r'\1#include "3DBed.hpp"\n#include "PartPlate.hpp"\n')])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(    accent\.restart_needed = true;\n)(?!    // APslicer plateau)'),
         r'\1    // APslicer plateau : couleur du plateau d impression\n'
         r'    Preference& plate = t.text("apslicer_plate_color", L("Plate colour (#RRGGBB)"),\n'
         r'        {L("Colour of the print plate in the 3D view, for example #3A3A3A. Leave empty for the default colour.")});\n'
         r'    plate.own_row = true;\n'
         r'    plate.note = L("(Requires restart)");\n'
         r'    plate.restart_needed = true;\n')])
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_plate_color)([\s\S]*?\n)(    if \(p\.key == "apslicer_accent"\) // APslicer couleur\n)'),
         r'\1    if (p.key == "apslicer_plate_color") // APslicer plateau\n'
         r'        return create_item_input(label, "", tooltip, p.key, [](wxString) {});\n\2')])
    patch('tests/slic3rutils/test_operations.cpp', [
        ('SETTING_USE_ENCRYPTED_TOKEN_FILE, "apslicer_accent"};', 'SETTING_USE_ENCRYPTED_TOKEN_FILE, "apslicer_accent", "apslicer_plate_color"};')])
