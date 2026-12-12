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
        ('SETTING_USE_ENCRYPTED_TOKEN_FILE, "apslicer_accent"};', 'SETTING_USE_ENCRYPTED_TOKEN_FILE, "apslicer_accent", "apslicer_plate_color"};'),
        ('"apslicer_accent", "apslicer_plate_color"};', '"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color"};')])
    texte_fond(patch)


TEXTE_FOND_PREF = r'''\1    // APslicer texte et fond : couleurs du texte et du fond de l interface
    Preference& text_colour = t.text("apslicer_text_color", L("Text colour (#RRGGBB)"),
        {L("Colour of the text in the windows and panels, for example #1E1E1E. Leave empty for the default colour.")});
    text_colour.own_row = true;
    text_colour.note = L("(Requires restart)");
    text_colour.restart_needed = true;
    Preference& bg_colour = t.text("apslicer_bg_color", L("Background colour (#RRGGBB)"),
        {L("Colour of the background of the windows and panels, for example #FAF7F2. Leave empty for the default colour.")});
    bg_colour.own_row = true;
    bg_colour.note = L("(Requires restart)");
    bg_colour.restart_needed = true;
'''


def texte_fond(patch):
    """Couleurs du texte et du fond choisies dans les Paramètres (Apparence), voir APslicerTheme.hpp."""
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(    plate\.restart_needed = true;\n)(?!    // APslicer texte et fond)'), TEXTE_FOND_PREF)])
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_text_color)([\s\S]*?\n)(    if \(p\.key == "apslicer_plate_color"\) // APslicer plateau\n)'),
         r'\1    if (p.key == "apslicer_text_color" || p.key == "apslicer_bg_color") // APslicer texte et fond\n'
         r'        return create_item_input(label, "", tooltip, p.key, [](wxString) {});\n\2')])
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('''inline wxColour darkModeColorFor2(wxColour const &color)
{
    if (!gDarkMode)
        return color;
    auto iter = gDarkColors.find(color);
    if (iter != gDarkColors.end()) return iter->second;
    return color;
}''', '''inline wxColour darkModeColorFor2(wxColour const &color)
{
    // APslicer texte et fond : la couleur choisie par l'utilisateur remplace celle d'origine
    if (!gDarkMode)
        return ::aptheme::user_colour_for(color);
    auto iter = gDarkColors.find(color);
    if (iter != gDarkColors.end()) return ::aptheme::user_colour_for(iter->second);
    return ::aptheme::user_colour_for(color);
}''')])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(    m_color_window_default          = is_dark_mode \? wxColour\(43, 43, 43\)   : wxSystemSettings::GetColour\(wxSYS_COLOUR_WINDOW\);\n)(?!    // APslicer texte et fond)'),
         r'\1    // APslicer texte et fond : couleurs choisies dans les Paramètres (Apparence)\n'
         r'    if (app_config != nullptr) {\n'
         r'        ::aptheme::set_user_colours(app_config->get("apslicer_text_color"), app_config->get("apslicer_bg_color"));\n'
         r'        if (::aptheme::user_colours().has_text) m_color_label_default = ::aptheme::user_colours().text;\n'
         r'        if (::aptheme::user_colours().has_bg) m_color_window_default = ::aptheme::user_colours().bg;\n'
         r'    }\n'),
        (re.compile(r'(    mainframe->Show\(true\);\n)(?!    ::aptheme::recolour_tree)'),
         r'\1    ::aptheme::recolour_tree(mainframe); // APslicer texte et fond\n')])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(        //BBS\n        wxWindow\* panel = m_tabpanel->GetCurrentPage\(\);\n)(?!        ::aptheme::recolour_tree)'),
         r'\1        ::aptheme::recolour_tree(panel); // APslicer texte et fond : pages construites à l affichage\n')])

