"""APslicer 2 : fonctions ajoutées par-dessus la base (appelé par rebrand.py). Chaque patch est idempotent."""
import re

DEPOT = 'https://github.com/AntPlayer0/APslicer'

AIDE = r'''\1    // APslicer : faire évoluer le logiciel avec la communauté (page GitHub des propositions)
    append_menu_item(helpMenu, wxID_ANY, _L("Suggest an improvement to APslicer"),
        _L("Open the APslicer page where everyone can propose an idea, a change or a fix"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=idee", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Ask for a missing printer"),
        _L("Open the APslicer page to ask for a printer that is not in the list"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=imprimante&title=Imprimante%20manquante%20:%20", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Report a problem"),
        _L("Open the APslicer page to report a problem"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=probleme", wxBROWSER_NEW_WINDOW); });
    helpMenu->AppendSeparator();
'''

FR = {
    'Hostname, IP or URL (Wi-Fi ; cable: both addresses, separated by ;)': "Nom d'hôte, IP ou URL (Wi-Fi ; câble : les deux adresses, séparées par ;)",
    'Models': 'Modèles',
    'Settings converted from the other slicer: %d. Settings without an equivalent in APslicer, left out: %d. The original file is not changed.':
        "Réglages convertis depuis l'autre slicer : %d. Réglages sans équivalent dans APslicer, laissés de côté : %d. Le fichier d'origine n'est pas modifié.",
    'Import from another slicer': "Import depuis un autre slicer",
    'Suggest an improvement to APslicer': 'Faire évoluer APslicer',
    'Open the APslicer page where everyone can propose an idea, a change or a fix':
        "Ouvre la page d'APslicer où chacun peut proposer une idée, un changement ou une correction",
    'Ask for a missing printer': 'Demander une imprimante manquante',
    'Open the APslicer page to ask for a printer that is not in the list':
        "Ouvre la page d'APslicer pour demander une imprimante qui n'est pas dans la liste",
    'Report a problem': 'Signaler un problème',
    'Open the APslicer page to report a problem': "Ouvre la page d'APslicer pour signaler un problème",
}


IMPORT_CONV = r'''\1    // APslicer : réglages d'autres slicers (PrusaSlicer, SuperSlicer, Cura) convertis avant l'import
    {
        auto& pb = *wxGetApp().preset_bundle;
        auto parent = [](const Preset& p) { return p.is_system || p.inherits().empty() ? p.name : p.inherits(); };
        ForeignImportReport foreign;
        const std::string conv_dir = (boost::filesystem::path(data_dir()) / "apslicer_import").string();
        cfiles = convert_foreign_configs(cfiles, conv_dir, parent(pb.prints.get_selected_preset()),
                                         parent(pb.filaments.get_selected_preset()), parent(pb.printers.get_selected_preset()), foreign);
        if (foreign.converted + foreign.skipped > 0)
            MessageDialog(this, wxString::Format(_L("Settings converted from the other slicer: %d. Settings without an equivalent in APslicer, left out: %d. The original file is not changed."),
                                                 foreign.converted, foreign.skipped), _L("Import from another slicer"), wxOK).ShowModal();
    }
'''

def appliquer(patch):
    # menu Aide : insertion juste avant « Show Tip of the Day », une seule fois
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*Suggest an improvement to APslicer)([\s\S]*?\n)(    append_menu_item\(helpMenu, wxID_ANY, _L\("Show Tip of the Day"\))'),
         lambda m: m.group(1) + AIDE.replace('\\1', '') + m.group(2)),
    ])
    # import des réglages d'autres slicers (src/slic3r/GUI/APslicerImport.hpp)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(#include "APslicerBackup\.hpp"\n)(?!#include "APslicerImport\.hpp")'), r'\1#include "APslicerImport.hpp"\n'),
        ('Config files (*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament)|*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament',
         'Config files (*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament;*.ini;*.curaprofile)|*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament;*.ini;*.curaprofile'),
        (re.compile(r'(        m_last_config = file;\n    \}\n)(?!    // APslicer : réglages d)'), IMPORT_CONV),
    ])
    # onglet Modèles (src/slic3r/GUI/APslicerModels.hpp), construit seulement à la première ouverture
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(#include "APslicerImport\.hpp"\n)(?!#include "APslicerModels\.hpp")'), r'\1#include "APslicerModels.hpp"\n#include "LazyPage.hpp"\n'),
        (re.compile(r'(    m_tabpanel->AddPage\(TAB_ID_PROJECT, m_project_page, _L\("Project"\), "tab_auxiliary_active"\);\n)(?!    // APslicer : onglet Modèles)'),
         r'\1    // APslicer : onglet Modèles (sites de modèles 3D, téléchargement direct sur le plateau)\n'
         r'    {\n'
         r'        auto* models_page = new LazyPage<ModelsPanel>(m_tabpanel, "apslicer_models", 61);\n'
         r'        m_lazy_pages.push_back(models_page);\n'
         r'        m_tabpanel->AddPage("apslicer_models", models_page, _L("Models"), "tab_auxiliary_active");\n'
         r'    }\n'),
    ])
    # Wi-Fi + câble : plusieurs adresses pour une imprimante, la première qui répond est utilisée
    patch('src/slic3r/Utils/PrintHost.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerNetwork\.hpp")([\s\S]*?#include "PrintHost\.hpp"\n)'), r'\1#include "APslicerNetwork.hpp"\n'),
        (re.compile(r'(PrintHost\* PrintHost::get_print_host\(DynamicPrintConfig \*config\)\n\{\n)(?!    // APslicer : Wi-Fi \+ câble)'),
         r'\1    // APslicer : Wi-Fi + câble (adresses séparées par « ; ») : on garde celle qui répond\n'
         r'    DynamicPrintConfig apslicer_resolved;\n'
         r'    if (const auto* h = config ? config->option<ConfigOptionString>("print_host") : nullptr; h && h->value.find(";") != std::string::npos) {\n'
         r'        apslicer_resolved = *config;\n'
         r'        apslicer_resolved.opt_string("print_host") = apslicer_pick_address(h->value);\n'
         r'        config = &apslicer_resolved;\n'
         r'    }\n'),
    ])
    patch('src/libslic3r/PrintConfig.cpp', [
        ('    def = this->add("print_host", coString);\n    def->label = L("Hostname, IP or URL");',
         '    def = this->add("print_host", coString);\n    def->label = L("Hostname, IP or URL (Wi-Fi ; cable: both addresses, separated by ;)");'),
    ])
