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
    'Supports:': 'Supports :',
    'Support on build plate only': 'Sur le plateau uniquement',
    'Everywhere': 'Partout',
    'Infill:': 'Remplissage :',
    'Brim': 'Bordure',
    'Print settings': "Réglages d'impression",
    'Filaments': 'Filaments',
    'Printers': 'Imprimantes',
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
    # cases à cocher : l'état « coché + survolé » suit aussi la couleur principale (au lieu du turquoise d'origine)
    for svg in ('resources/images/check_on_focused.svg', 'resources/images/check_half_focused.svg'):
        patch(svg, [('fill:#4db6ac', 'fill:#E8590C'), ('#4db6ac', '#E8590C'), ('#4DB6AC', '#E8590C')])

    # ---- Réglages en pages entières, façon PrusaSlicer ; le panneau du plateau passe à droite ----
    # Préparer : plateau en grand, un seul panneau à droite (imprimante, filament, profil, objets)
    patch('src/slic3r/GUI/AuiMgr.cpp', [
        ('        .Name("sidebar")\n        .Left()\n', '        .Name("sidebar")\n        .Right() // APslicer : panneau à droite, comme PrusaSlicer\n'),
        ('BestSize(wxSize(50 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit())); // APslicer : plus large',
         'BestSize(wxSize(42 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit())); // APslicer : réglages détaillés en pages entières'),
    ])
    # les réglages d'impression ne sont plus dans le panneau : ils ont leur page
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(#else\n)(    if \(params_panel\) \{\n        params_panel->Reparent\(p->scrolled\);\n        scrolled_sizer->Add\(params_panel, 3, wxEXPAND\);\n    \}\n)'),
         r'\1    // APslicer : réglages d impression dans leur propre page (onglet « Réglages d impression »)\n'),
    ])
    PAGES = (r'\1'
             r'        // APslicer : réglages d impression, filaments et imprimantes en pages entières, façon PrusaSlicer\n'
             r'        if (m_param_panel != nullptr && m_tabpanel->FindPageByName("apslicer_print_settings") == wxNOT_FOUND)\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 2, "apslicer_print_settings", m_param_panel, _L("Print settings"), "tab_auxiliary_active");\n'
             r'        if (m_param_dialog != nullptr && m_tabpanel->FindPageByName("apslicer_filament") == wxNOT_FOUND) {\n'
             r'            m_param_dialog->panel()->Reparent(m_tabpanel);\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 3, "apslicer_filament", m_param_dialog->panel(), _L("Filaments"), "tab_auxiliary_active");\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 4, "apslicer_printer", m_param_dialog->panel(), _L("Printers"), "tab_auxiliary_active");\n'
             r'        }\n')
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(        m_tabpanel->InsertPage\(prepare_pos \+ 1, TAB_ID_PREVIEW, m_plater, _L\("Preview"\), "tab_preview_active"\);\n)(?!        // APslicer : réglages d impression)'), PAGES),
        # ouvrir les réglages = aller sur leur page (plus de fenêtre par-dessus)
        ('    if (panel == m_param_panel) {\n        panel = m_plater;\n    } else if (dynamic_cast<ParamsPanel*>(panel)) {\n        wxGetApp().params_dialog()->Popup();\n        return;\n    }',
         '    if (dynamic_cast<ParamsPanel*>(panel) && panel != m_param_panel) { // APslicer : pages « Filaments » et « Imprimantes »\n        wxGetApp().params_dialog()->Popup();\n        return;\n    }'),
        # en quittant la page filament / imprimante : même suite que la fermeture de l ancienne fenêtre
        (re.compile(r'\A(?![\s\S]*APslicer : fin d édition)([\s\S]*?)(        m_last_selected_tab = m_tabpanel->GetSelectedPageName\(\);\n)'),
         r'\1        // APslicer : fin d édition du filament ou de l imprimante quand on quitte leur page\n'
         r'        if (const int old_sel = e.GetOldSelection(); old_sel != wxNOT_FOUND && m_param_dialog != nullptr &&\n'
         r'            (m_tabpanel->GetPageName(size_t(old_sel)) == "apslicer_filament" || m_tabpanel->GetPageName(size_t(old_sel)) == "apslicer_printer"))\n'
         r'            m_param_dialog->Close();\n'
         r'        if (m_param_dialog != nullptr && (m_tabpanel->GetSelectedPageName() == "apslicer_filament" || m_tabpanel->GetSelectedPageName() == "apslicer_printer"))\n'
         r'            if (Tab* t = wxGetApp().get_tab(m_tabpanel->GetSelectedPageName() == "apslicer_filament" ? Preset::TYPE_FILAMENT : Preset::TYPE_PRINTER))\n'
         r'                m_param_dialog->panel()->set_active_tab(t);\n'
         r'\2'),
    ])
    patch('src/slic3r/GUI/ParamsDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : la page)([\s\S]*?)    Show\(\);\n\}\n\nvoid ParamsDialog::on_dpi_changed'),
         lambda m: m.group(1) +
         '    // APslicer : la page « Filament et imprimante » remplace la fenêtre\n'
         '    if (wxGetApp().mainframe != nullptr && m_panel != nullptr && m_panel->GetParent() != this) {\n'
         '        const Tab* cur = dynamic_cast<Tab*>(m_panel->get_current_tab());\n'
         '        wxGetApp().mainframe->select_tab(wxString(cur != nullptr && cur->type() == Preset::TYPE_PRINTER ? "apslicer_printer" : "apslicer_filament"));\n'
         '        return;\n'
         '    }\n'
         '    Show();\n}\n\nvoid ParamsDialog::on_dpi_changed'),
    ])

    # ---- Pages de réglages façon PrusaSlicer : catégories en liste à gauche, réglages à droite ----
    patch('src/slic3r/GUI/Widgets/TabCtrl.hpp', [
        (re.compile(r'(    bool m_dropdown = false;  // APslicer : catégories en menu déroulant\n)(?!    bool m_vertical)'),
         r'\1    bool m_vertical = false;  // APslicer : catégories en liste verticale (pages de réglages)\n'),
        (re.compile(r'(    void SetDropdownMode\(bool on\);\n)(?!    void SetVerticalMode)'), r'\1    void SetVerticalMode(bool on);\n'),
    ])
    patch('src/slic3r/GUI/Widgets/TabCtrl.cpp', [
        (re.compile(r'\A(?![\s\S]*void TabCtrl::SetVerticalMode)([\s\S]*?)(void TabCtrl::Rescale\(\)\n)'),
         lambda m: m.group(1) +
         'void TabCtrl::SetVerticalMode(bool on)\n'
         '{\n'
         '    m_vertical = on;\n'
         '    sizer->SetOrientation(on ? wxVERTICAL : wxHORIZONTAL);\n'
         '    relayout();\n'
         '}\n\n' + m.group(2)),
        (re.compile(r'\A(?![\s\S]*toutes les catégories l une sous l autre)([\s\S]*?void TabCtrl::relayout\(\)\n\{\n)'),
         r'\1    if (m_vertical) { // APslicer : toutes les catégories l une sous l autre\n'
         r'        for (size_t i = 0; i < sizer->GetItemCount(); ++i) {\n'
         r'            wxSizerItem* it = sizer->GetItem(i);\n'
         r'            it->Show(true);\n'
         r'            if (it->IsSpacer()) { it->SetProportion(0); it->SetMinSize({0, FromDIP(2)}); }\n'
         r'            else { it->SetFlag(wxALIGN_LEFT | wxLEFT); it->SetBorder(FromDIP(12)); } // alignées à gauche, comme PrusaSlicer\n'
         r'        }\n'
         r'        Layout();\n'
         r'        return;\n'
         r'    }\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('    m_tabctrl->SetDropdownMode(true); // APslicer : catégories en menu déroulant\n',
         '    m_tabctrl->SetVerticalMode(true); // APslicer : catégories en liste à gauche, comme PrusaSlicer\n'),
    ])
    # ParamsPanel : colonne de gauche (profil + catégories) et page des réglages à droite
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('    m_left_sizer->SetMinSize( wxSize(40 * em_unit(this), -1 ) );\n\n    if (m_top_panel) {',
         '    m_left_sizer->SetMinSize( wxSize(26 * em_unit(this), -1 ) ); // APslicer : colonne des catégories\n\n    if (m_top_panel) {'),
        (re.compile(r'(    m_top_sizer->Add\(m_left_sizer, 1, wxEXPAND\);\n)(?!    // APslicer : rangée)'),
         r'    // APslicer : rangée « catégories à gauche | réglages à droite », façon PrusaSlicer\n'
         r'    auto* apsl_row = new wxBoxSizer(wxHORIZONTAL);\n'
         r'    apsl_row->Add(m_left_sizer, 0, wxEXPAND);\n'
         r'    m_top_sizer->Add(apsl_row, 1, wxEXPAND);\n'),
        ('    m_left_sizer->Add(m_tmp_panel, 1, wxEXPAND | wxALL, 0);\n    m_tmp_panel->GetSizer()->Add( m_page_view, 1, wxEXPAND );\n#else\n    m_left_sizer->Add( m_page_view, 1, wxEXPAND );\n#endif',
         '    apsl_row->Add(m_tmp_panel, 1, wxEXPAND | wxALL, 0);\n    m_tmp_panel->GetSizer()->Add( m_page_view, 1, wxEXPAND );\n#else\n    apsl_row->Add( m_page_view, 1, wxEXPAND );\n#endif'),
        ('    m_left_sizer->SetMinSize(wxSize(40 * em_unit(this), -1));', '    m_left_sizer->SetMinSize(wxSize(26 * em_unit(this), -1));'),
    ])

    # réglages rapides dans le panneau Préparer (supports, remplissage, bordure), comme PrusaSlicer
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerQuick\.hpp")([\s\S]*?#include "ParamsDialog\.hpp"\n)'), r'\1#include "APslicerQuick.hpp"\n'),
        (re.compile(r'(        scrolled_sizer->Add\(spliter_2, 0, wxEXPAND\);\n)(?!        // APslicer : réglages rapides)'),
         r'\1        // APslicer : réglages rapides (supports, remplissage, bordure)\n'
         r'        scrolled_sizer->Add(new ApslicerQuickSettings(p->scrolled), 0, wxEXPAND);\n'),
    ])

    # liste des objets toujours visible dans le panneau de droite, comme PrusaSlicer
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(bool Sidebar::show_object_list\(bool show\) const\n\{\n)(?!    show = true;)'),
         r'\1    show = true; // APslicer : la liste des objets reste toujours affichée (comme PrusaSlicer)\n'),
        (re.compile(r'    p->m_object_list->Hide\(\);\n    p->m_search_bar->Hide\(\);\n'), ''),
    ])

    # pages Filaments / Imprimantes : afficher tout de suite la première catégorie (sinon la page reste vide)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'                m_param_dialog->panel\(\)->set_active_tab\(t\);\n(?!                t->restore)'),
         '            { m_param_dialog->panel()->set_active_tab(t);\n                t->restore_last_select_item(); } // APslicer : première catégorie affichée\n'),
    ])

    # une page de réglages affichée dans son propre onglet compte comme affichée (sinon ses réglages ne sont jamais construits)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(bool MainFrame::is_active_and_shown_tab\(wxPanel\* panel\)\n\{\n)(?!    // APslicer)'),
         r'\1    // APslicer : pages « Réglages d impression », « Filaments » et « Imprimantes »\n'
         r'    if (m_tabpanel != nullptr && panel != nullptr && m_tabpanel->GetCurrentPage() == panel)\n'
         r'        return true;\n'),
        (re.compile(r'                t->restore_last_select_item\(\); \}(?= // APslicer : premi)'),
         '                t->restore_last_select_item(); m_param_dialog->panel()->OnActivate(); }'),
        (re.compile(r'(        m_last_selected_tab = m_tabpanel->GetSelectedPageName\(\);\n)(?!        if \(m_last_selected_tab == "apslicer_print_settings")'),
         r'\1        if (m_last_selected_tab == "apslicer_print_settings" && m_param_panel != nullptr)\n'
         r'            m_param_panel->OnActivate(); // APslicer\n'),
    ])

    # nom affiché de l agent d impression : APslicer (l identifiant interne ne change pas)
    patch('src/slic3r/Utils/OrcaPrinterAgent.cpp', [
        ('AgentInfo{ORCA_PRINTER_AGENT_ID, "Orca", OrcaPrinterAgent_VERSION, "Orca Printer Communication Protocol Agent"}',
         'AgentInfo{ORCA_PRINTER_AGENT_ID, "APslicer", OrcaPrinterAgent_VERSION, "APslicer Printer Communication Protocol Agent"}'),
    ])

    # catégories verticales : petite barre de couleur à gauche de la catégorie choisie (au lieu du soulignement)
    patch('src/slic3r/GUI/Widgets/TabCtrl.cpp', [
        (re.compile(r'\A(?![\s\S]*barre à gauche de la catégorie)([\s\S]*?        return;\n    \}\n)(    if \(sel < 0\) \{\n        return;\n    \}\n\n    auto x1       = btns\[sel\])'),
         lambda m: m.group(1) +
         '    if (m_vertical) { // APslicer : barre à gauche de la catégorie choisie\n'
         '        if (sel >= 0 && sel < int(btns.size())) {\n'
         '            wxColour c(::aptheme::accent_cstr());\n'
         '            dc.SetPen(wxPen(c, 1));\n'
         '            dc.SetBrush(c);\n'
         '            const wxRect r = btns[sel]->GetRect();\n'
         '            dc.DrawRoundedRectangle(FromDIP(2), r.y + FromDIP(2), FromDIP(4), r.height - FromDIP(4), FromDIP(2));\n'
         '        }\n'
         '        return;\n'
         '    }\n' + m.group(2)),
    ])
