"""APslicer 2 : confort des fenêtres et de la recherche.
- toutes les fenêtres à barre de titre peuvent être agrandies et redimensionnées (assistant, Paramètres,
  réglages du filament ou de l'imprimante, créer une imprimante…) ;
- la case de recherche des réglages est toujours affichée : on clique dedans, la liste s'ouvre,
  sans passer par la loupe (la case ne disparaît plus, donc rien ne bouge ni ne se recalcule) ;
- la liste de recherche se détache de la case quand elle se ferme (avant, chaque ouverture en ajoutait une)."""
import glob, os, re

FR = {
    "Drag to resize the window": "Glisser pour redimensionner la fenêtre",
    "Iso": "Iso",
    "+ Add": "+ Ajouter",
    "Settings panel side": "Côté du panneau des réglages",
    "Add plate": "Ajouter une plaque",
    "Add Primitive": "Ajouter une forme",
    "Add primitive": "Ajouter une forme",
    "Show options when adding a primitive": "Afficher les options lors de l'ajout d'une forme",
    "If enabled, a dialog asks for the dimensions of a primitive shape before it is added.": "Si activé, une fenêtre demande les dimensions d'une forme (cube, cylindre…) avant de l'ajouter.",
    "Touch mode": "Mode tactile",
    "Automatic (tablet mode)": "Automatique (mode tablette)",
    "Always": "Toujours",
    "Never": "Jamais",
    "Bigger toolbar icons on the plate, for fingers. Automatic: on when a hybrid PC switches to tablet mode.": "Icônes plus grandes sur le plateau, pour les doigts. Automatique : s'active quand un PC hybride passe en mode tablette.",
    "Rarely used setting: switch to Expert mode to see it.": "Réglage rarement utilisé : passe en mode Expert pour le voir.",
    "Tab bar position": "Position de la barre des onglets",
    "At the top": "En haut",
    "At the bottom": "En bas",
    "Where the bar with Prepare, Preview, Device… is shown.": "Où s'affiche la barre avec Préparer, Aperçu, Appareil…",
    "Add a new empty plate": "Ajouter une nouvelle plaque vide",
    "Slice the current plate": "Découper la plaque actuelle",
    "Drag to change the height of this field": "Glisser pour changer la hauteur de ce champ",
    "Drag to change the width of this field": "Glisser pour changer la largeur de ce champ",
    "Search a printer": "Rechercher une imprimante",
    "Edit printer settings": "Modifier les réglages de l'imprimante",
    "+ Create": "+ Créer",
    "My printers": "Mes imprimantes",
    "Start and end G-code": "G-code de démarrage et de fin",
    "The commands sent before and after each print. If you changed them on your printer, or if the print does not start, choose the universal start: it works on every firmware, without macros.": "Les commandes envoyées avant et après chaque impression. Si vous les avez changées sur votre imprimante, ou si l'impression ne démarre pas, choisissez le démarrage universel : il marche sur tous les firmwares, sans macro.",
    "Universal start and end (no macro needed)": "Démarrage et fin universels (sans macro)",
    "My own: I will paste them in Printer settings > Machine G-code": "Les miens : je les colle dans Réglages imprimante > G-code machine",
    "Universal start and end G-code (no macro needed).": "G-code de démarrage et de fin universels (sans macro).",
    "Universal start and end G-code": "G-code de démarrage et de fin universels",
    "Paste your own start and end G-code in Printer settings > Machine G-code.": "Collez votre G-code de démarrage et de fin dans Réglages imprimante > G-code machine.",
    "Own start and end G-code (to paste in Printer settings)": "G-code de démarrage et de fin personnels (à coller dans les réglages de l'imprimante)",
    "Delete the printer \"%1%\" from your list?": "Enlever l'imprimante « %1% » de votre liste ?",
    "Choose what this button does: print, send or export": "Choisir ce que fait ce bouton : imprimer, envoyer ou exporter",
    "Choose what to slice: this plate or all plates": "Choisir quoi découper : cette plaque ou toutes les plaques",
    "Create a custom printer (your own settings)": "Créer une imprimante personnalisée (vos propres réglages)",
    "Right side": "À droite",
    "Left side": "À gauche",
    "Side of the plater where the printer, filament and print settings panel is shown.": "Côté du plateau où s'affiche le panneau des réglages d'imprimante, de filament et d'impression.",
    "+ More filaments": "+ Filaments",
    "Add another printer (brand and model)": "Ajouter une autre imprimante (marque et modèle)",
    "Add other filaments (brands and types)": "Ajouter d'autres filaments (marques et types)",
    "Follow APslicer and its creator AntPlayer:": "Suivre APslicer et son créateur AntPlayer :",
    "Model downloaded": "Modèle téléchargé",
    "\"%1%\" is ready. What do you want to do?": "« %1% » est prêt. Que voulez-vous faire ?",
    "Open in APslicer": "Ouvrir dans APslicer",
    "Save on my PC": "Enregistrer sur mon PC",
    "Both": "Les deux",
    "Remember my choice (can be changed at the top of the Models tab)": "Retenir mon choix (modifiable en haut de l'onglet Modèles)",
    "After a download:": "Après un téléchargement :",
    "Ask me": "Me demander",
    "Save the model": "Enregistrer le modèle",
    "Could not save the file: %1%": "Impossible d'enregistrer le fichier : %1%",
    "More options": "Plus d'options",
    "Background around the plate": "Fond autour du plateau",
    "Colour of the 3D view around the plate. Leave empty to follow the background colour.": "Couleur de la vue 3D autour du plateau. Laissez vide pour suivre la couleur de fond.",
    "Add or remove printers": "Ajouter ou enlever des imprimantes",
    "This is your only printer. Add the new one first, then you can delete this one.": "C'est votre seule imprimante. Ajoutez d'abord la nouvelle, ensuite vous pourrez supprimer celle-ci.",
    "Delete the printer \"%1%\" from your list?\nYou can add it back at any time with the \"+ Add\" button.": "Supprimer l'imprimante « %1% » de votre liste ?\nTu pourras la remettre quand tu veux avec le bouton « + Ajouter ».",
    "APslicer is based on %1%, a free and open-source slicer. Thanks to its authors and contributors.": "APslicer est basé sur %1%, un slicer libre et gratuit. Merci à ses auteurs et contributeurs.",
    "Delete this printer": "Supprimer cette imprimante",
    "In the Prepare tab, click the Wi-Fi icon next to your printer.": "Dans l'onglet Préparer, cliquez sur l'icône Wi-Fi à côté de votre imprimante.",
    "Enter the printer's IP address: Wi-Fi, cable (RJ45), or both. APslicer uses whichever answers.": "Entrez l'adresse IP de l'imprimante : Wi-Fi, câble (RJ45), ou les deux. APslicer utilise celle qui répond.",
    "The IP address is shown on the printer's screen, in its network or Wi-Fi settings.": "L'adresse IP s'affiche sur l'écran de l'imprimante, dans ses réglages réseau ou Wi-Fi.",
    "Click OK: this Device tab then shows your printer.": "Cliquez sur OK : cet onglet Appareil affiche alors votre imprimante.",
}


def appliquer(patch):
    appliquer_numero(patch)
    appliquer_preferences(patch)
    appliquer_suppression(patch)
    appliquer_apropos(patch)
    appliquer_suppression_liste(patch)
    appliquer_scene(patch)
    appliquer_couleurs_partout(patch)
    appliquer_identite(patch)
    appliquer_poignee(patch)
    appliquer_colonnes(patch)
    appliquer_liens(patch)
    appliquer_ajout_visible(patch)
    appliquer_libelles_larges(patch)
    appliquer_panneau_cote(patch)
    appliquer_poignee_champs(patch)
    appliquer_couleurs_preferences(patch)
    appliquer_bouton_tester(patch)
    appliquer_clic_droit_plateau(patch)
    appliquer_onglets_bas(patch)
    appliquer_reglages_rares(patch)
    appliquer_champs_larges(patch)
    appliquer_mode_tactile(patch)
    appliquer_retours_3_2(patch)
    appliquer_libelles_couleurs(patch)
    appliquer_contraste_texte(patch)
    appliquer_retours_sombre(patch)
    appliquer_plateau_devine(patch)
    appliquer_menu_mode_visible(patch)
    appliquer_sombre_filet(patch)
    appliquer_defilement_reglages(patch)
    appliquer_installateur_icones(patch)
    appliquer_panneau_cote_direct(patch)
    appliquer_liste_imprimantes(patch)
    appliquer_onglet_mes_imprimantes(patch)
    appliquer_recherche_reglages_large(patch)
    appliquer_boutons_bas(patch)
    appliquer_icone_fenetre(patch)
    appliquer_question_gcode(patch)
    appliquer_reglages_sous_barre(patch)
    appliquer_demarrage_adaptatif(patch)
    appliquer_textes_entiers(patch)
    appliquer_haut_degage(patch)
    appliquer_barre_outils_fleches(patch)
    appliquer_clic_droit_objet(patch)
    appliquer_retours_3_3_5(patch)
    appliquer_retours_3_3_6(patch)
    appliquer_securite_fichiers(patch)
    appliquer_securite_archives(patch)
    appliquer_confiance(patch)
    appliquer_sans_plateau(patch)
    appliquer_accessibilite(patch)
    appliquer_partage(patch)
    appliquer_pages_reglages(patch)
    appliquer_marge_noms(patch)
    appliquer_grand_texte(patch)
    appliquer_places_outils(patch)
    appliquer_boutons_reglages(patch)
    appliquer_editer(patch)
    appliquer_lisible(patch)
    appliquer_tailles(patch)
    appliquer_340(patch)
    appliquer_341(patch)
    patch('src/slic3r/GUI/GUI_Utils.hpp', [
        (": P(parent, id, title, pos, size, style, name)\n    {\n        int dpi = get_dpi_for_window(this);",
         ": P(parent, id, title, pos, size,\n"
         "            // APslicer : toute fenêtre à barre de titre se redimensionne et s'agrandit\n"
         "            (style & wxCAPTION) ? (style | wxRESIZE_BORDER | wxMAXIMIZE_BOX | wxSYSTEM_MENU) : style, name)\n"
         "    {\n        int dpi = get_dpi_for_window(this);"),
    ])

    patch('src/slic3r/GUI/Tab.hpp', [
        (re.compile(r'(    TextInput \*\t\t\t\tm_search_input \{nullptr\};\n)(?!    bool                    m_search_open)'),
         r'\1    bool                    m_search_open {false}; // APslicer : la liste de recherche est ouverte\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('        m_btn_search->Show(); // APslicer : rien d autre n a été caché\n        m_search_item->Hide();\n',
         '        // APslicer : la case de recherche reste affichée, on la vide\n'
         '        m_search_open = false;\n        m_search_input->GetTextCtrl()->ChangeValue(wxEmptyString);\n'),
        ('    m_search_item->Hide();\n    //m_btn_search->SetId(wxID_FIND_PROCESS);\n',
         '    m_btn_search->Hide(); // APslicer : la case de recherche est toujours affichée, la loupe ne sert plus\n'
         '    {\n'
         '        auto ouvrir = [this]() {\n'
         '            if (m_search_open || wxGetApp().plater() == nullptr || !m_search_item->IsShownOnScreen()) return;\n'
         '            m_search_open = true;\n'
         '            wxGetApp().plater()->search(false, m_type, m_top_panel->GetParent(), m_search_input, m_search_item);\n'
         '        };\n'
         '        m_search_input->GetTextCtrl()->Bind(wxEVT_LEFT_DOWN, [this, ouvrir](wxMouseEvent& e) { e.Skip(); CallAfter(ouvrir); });\n'
         '    }\n'
         '    //m_btn_search->SetId(wxID_FIND_PROCESS);\n'),
        ('         m_btn_search->Hide();\n         m_search_item->Show();\n',
         '         m_search_input->SetFocus(); // APslicer : la case ouvre la liste elle-même\n'),
        ('         wxGetApp().plater()->search(false, m_type, m_top_panel->GetParent(), m_search_input, m_btn_search);\n         Thaw();',
         '         Thaw();'),
        ('    m_top_sizer->Add(m_search_item      , 1, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(SidebarProps::ContentMargin()));',
         '    m_top_sizer->Add(m_search_item      , 2, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(SidebarProps::ContentMargin())); // APslicer : toujours affichée'),
        ('        m_top_sizer->Add(m_presets_choice, 1, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing()));',
         '        m_top_sizer->Add(m_presets_choice, 3, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing())); // APslicer : plus large que la recherche'),
    ])

    patch('src/slic3r/GUI/Search.hpp', [
        ('    OptionsSearcher *searcher{nullptr};\n\n    void OnInputText(wxCommandEvent &event);',
         '    OptionsSearcher *searcher{nullptr};\n    bool             m_mort{false}; // APslicer : déjà fermée\n\n    void OnInputText(wxCommandEvent &event);'),
    ])
    patch('src/slic3r/GUI/Search.cpp', [
        ('void SearchDialog::Die() \n{\n    PopupWindow::Dismiss();\n    wxCommandEvent event(wxCUSTOMEVT_EXIT_SEARCH);\n    wxPostEvent(search_line, event);\n}',
         'void SearchDialog::Die() \n{\n'
         '    if (m_mort) return; // APslicer : une seule fermeture\n    m_mort = true;\n'
         '    PopupWindow::Dismiss();\n'
         '    // APslicer : la case de recherche appartient à l\'onglet et reste affichée ; on la détache de cette liste\n'
         '    search_line->Unbind(wxEVT_TEXT, &SearchDialog::OnInputText, this);\n'
         '    search_line->Unbind(wxEVT_LEFT_UP, &SearchDialog::OnLeftUpInTextCtrl, this);\n'
         '    wxCommandEvent event(wxCUSTOMEVT_EXIT_SEARCH);\n    wxPostEvent(search_line, event);\n'
         '    CallAfter([this]() { Destroy(); });\n}'),
        ('        CallAfter([this] { m_search_item_tag->SetFocus(); });',
         '        // APslicer : la case de recherche reste affichée, le focus va au panneau\n'
         '        if (wxWindow* panneau = m_event_tag) panneau->SetFocus();'),
    ])


# ---- numéro du plateau (« 01 ») à la couleur du premier filament ----
NUMERO = '''
// APslicer : le numéro du plateau (« 01 ») prend la couleur du premier filament ; un filament très sombre
// est éclairci pour rester lisible sur le plateau.
static std::string ap_couleur_numero_texte()
{
    if (wxGetApp().preset_bundle != nullptr)
        if (auto* c = wxGetApp().preset_bundle->project_config.option<ConfigOptionStrings>("filament_colour"); c != nullptr && !c->values.empty())
            return c->values.front();
    return std::string();
}

static wxColour ap_couleur_numero(const std::string& texte)
{
    wxColour c(from_u8(texte));
    if (!c.IsOk()) return ::aptheme::accent();
    if (0.299 * c.Red() + 0.587 * c.Green() + 0.114 * c.Blue() < 70.)
        c = c.ChangeLightness(170);
    return c;
}

static std::string g_ap_numero_couleur;

static void ap_generer_numeros(GLTexture* textures)
{
    g_ap_numero_couleur = ap_couleur_numero_texte();
    const wxColour couleur = ap_couleur_numero(g_ap_numero_couleur);
    auto l = Label::sysFont(int(wxGetApp().em_unit() * PARTPLATE_ICON_SIZE), true);
    for (int i = 0; i < MAX_PLATE_COUNT; i++) {
        textures[i].reset();
        const std::string texte = i < 9 ? std::string("0") + std::to_string(i + 1) : std::to_string(i + 1);
        textures[i].generate_from_text_string(texte, l, *wxBLACK, couleur);
    }
}

static void ap_numeros_a_jour(GLTexture* textures)
{
    if (ap_couleur_numero_texte() != g_ap_numero_couleur)
        ap_generer_numeros(textures);
}
'''


def appliquer_numero(patch):
    patch('src/slic3r/GUI/PartPlate.cpp', [
        (re.compile(r'\A(?![\s\S]*ap_couleur_numero_texte)([\s\S]*?namespace Slic3r \{\nnamespace GUI \{\n)'),
         lambda m: m.group(1) + NUMERO),
        ('\t\t\twxColour foreground = ::aptheme::accent(); // APslicer couleur\n\t\t\tif (!m_idx_textures[i].generate_from_text_string(file_name, *font, *wxBLACK, foreground)) {',
         '\t\t\twxColour foreground = ap_couleur_numero(ap_couleur_numero_texte()); // APslicer : couleur du premier filament\n'
         '\t\t\tg_ap_numero_couleur = ap_couleur_numero_texte();\n'
         '\t\t\tif (!m_idx_textures[i].generate_from_text_string(file_name, *font, *wxBLACK, foreground)) {'),
        (re.compile(r'(?<!suit la couleur du filament)(\n[ \t]*)(render_icon_texture\(m_plate_idx_icon, m_partplate_list->m_idx_textures\[m_plate_index\]\);)'),
         r'\1ap_numeros_a_jour(m_partplate_list->m_idx_textures); // APslicer : suit la couleur du filament\1\2'),
    ])


def appliquer_preferences(patch):
    # Paramètres : un bouton « Appliquer » en bas ; il ferme la fenêtre et applique tout de suite (couleurs comprises)
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('    m_sizer_body->Add(m_parent, 1, wxEXPAND);\n\n    SetSizer(m_sizer_body);',
         '    m_sizer_body->Add(m_parent, 1, wxEXPAND);\n'
         '    { // APslicer : bouton Appliquer\n'
         '        auto* boutons = new DialogButtons(this, {"Apply"});\n'
         '        boutons->GetAPPLY()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_OK); });\n'
         '        m_sizer_body->Add(boutons, 0, wxEXPAND);\n'
         '    }\n\n    SetSizer(m_sizer_body);'),
        (re.compile(r'\A(?![\s\S]*#include "Widgets/DialogButtons\.hpp")([\s\S]*?#include "Preferences\.hpp"\n)'),
         lambda m: m.group(1) + '#include "Widgets/DialogButtons.hpp"\n'),
    ])


def appliquer_suppression(patch):
    # Panneau Imprimante : une corbeille pour supprimer l'imprimante choisie. Une imprimante à toi (copie, modifiée…)
    # est supprimée après confirmation ; une imprimante du catalogue s'enlève depuis la liste des imprimantes.
    import os
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/slic3r/GUI/Plater.cpp')
    if 'apsl_suppr' in open(chemin, encoding='utf-8', errors='surrogateescape').read():
        return
    patch('src/slic3r/GUI/Plater.cpp', [
        ('        // ORCA use sync button on titlebar\n        p->m_printer_bbl_sync = new ScalableButton',
         '        // APslicer : supprimer l\'imprimante choisie\n'
         '        auto* apsl_suppr = new ScalableButton(p->m_panel_printer_title, wxID_ANY, "aps_trash");\n'
         '        apsl_suppr->SetToolTip(_L("Delete this printer"));\n'
         '        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) { wxGetApp().CallAfter([] { apslicer_supprimer_imprimante(); }); });\n\n'
         '        // ORCA use sync button on titlebar\n        p->m_printer_bbl_sync = new ScalableButton'),
        ('        h_sizer_title->Add(apsl_mods, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n',
         '        h_sizer_title->Add(apsl_mods, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n'
         '        h_sizer_title->Add(apsl_suppr, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n'),
    ])


RESEAUX = """    { // APslicer : reseaux du createur
        auto* titre = new wxStaticText(this, wxID_ANY, _L("Follow APslicer and its creator AntPlayer:"));
        titre->SetFont(Label::Body_12);
        titre->SetForegroundColour(wxColour(107, 107, 107));
        text_sizer->Add(titre, 0, wxTOP, FromDIP(10));
        auto* liens = new wxHtmlWindow(this, wxID_ANY, wxDefaultPosition, wxSize(FromDIP(520), FromDIP(44)), wxHW_SCROLLBAR_NEVER);
        wxFont font = get_default_font(this);
        const int fs = font.GetPointSize() - 1;
        int tailles[] = {fs, fs, fs, fs, fs, fs, fs};
        liens->SetFonts(font.GetFaceName(), font.GetFaceName(), tailles);
        liens->SetBorders(2);
        const wxColour fond = GetBackgroundColour();
        const std::string fond_txt = encode_color(ColorRGB(fond.Red(), fond.Green(), fond.Blue()));
        liens->SetPage(from_u8("<html><body bgcolor=\\"" + fond_txt + "\\"><p>"
            "<a href=\\"https://discord.gg/GpDeFfbHCJ\\">Discord</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.youtube.com/@AntPlayer\\">YouTube</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.twitch.tv/antplayer0\\">Twitch</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.tiktok.com/@antplayer46\\">TikTok</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.instagram.com/_antplayer1_/\\">Instagram</a> &nbsp;·&nbsp; "
            "<a href=\\"https://github.com/AntPlayer0/APslicer\\">GitHub</a>"
            "</p></body></html>"));
        liens->Bind(wxEVT_HTML_LINK_CLICKED, &AboutDialog::onLinkClicked, this);
        text_sizer->Add(liens, 0, wxTOP, FromDIP(2));
    }
"""


def appliquer_apropos(patch):
    # « À propos » : APslicer dit d'où il vient (le nom est passé en paramètre pour échapper au remplacement d'« Orca »)
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : origine)([\s\S]*?)(    text_list\.push_back\(_L\("Open-source slicing stands)'),
         lambda m: m.group(1) + '    // APslicer : origine\n    text_list.push_back(format_wxstr(_L("APslicer is based on %1%, a free and open-source slicer. Thanks to its authors and contributors."), "OrcaSlicer"));\n' + m.group(2)),
        # les réseaux d'AntPlayer (créateur d'APslicer), cliquables, sous le texte
        (re.compile(r'\A(?![\s\S]*APslicer : reseaux)([\s\S]*?)(    text_sizer_horiz->Add\(text_sizer, 1, wxALL,0\);\n)'),
         lambda m: m.group(1) + RESEAUX + m.group(2)),
    ])


def appliquer_suppression_liste(patch):
    # la corbeille et la ligne de la liste font la même chose (APslicerSupprimer.hpp)
    patch('src/slic3r/GUI/Plater.cpp', [
        ("""        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) {
            const Preset& pr = wxGetApp().preset_bundle->printers.get_selected_preset();
            if (!pr.is_system && !pr.is_default) {
                if (Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER)) tab->delete_preset();
            } else
                wxGetApp().run_wizard(RunReason::RR_USER, StartPage::SP_PRINTERS);
        });
""", """        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) { wxGetApp().CallAfter([] { apslicer_supprimer_imprimante(); }); });
"""),
        (re.compile(r'\A(?![\s\S]*#include "APslicerSupprimer\.hpp")([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerSupprimer.hpp"\n'),
    ])
    patch('src/slic3r/GUI/PresetComboBoxes.hpp', [
        (re.compile(r'(        LABEL_ITEM_WIZARD_ADD_PRINTERS,\n)(?!        LABEL_ITEM_APSLICER_DELETE_PRINTER)'),
         r'\1        LABEL_ITEM_APSLICER_DELETE_PRINTER, // APslicer\n'),
    ])
    patch('src/slic3r/GUI/PresetComboBoxes.cpp', [
        ('            set_label_marker(Append(separator(L("Select/Remove printers (system presets)")), *bmp), LABEL_ITEM_WIZARD_PRINTERS);\n'
         '            set_label_marker(Append(separator(L("Create printer")), *bmp), LABEL_ITEM_WIZARD_ADD_PRINTERS);\n',
         '            set_label_marker(Append(separator(L("Add or remove printers")), *bmp), LABEL_ITEM_WIZARD_PRINTERS); // APslicer\n'
         '            set_label_marker(Append(separator(L("Create printer")), *bmp), LABEL_ITEM_WIZARD_ADD_PRINTERS);\n'
         '            set_label_marker(Append(separator(L("Delete this printer")), *bmp), LABEL_ITEM_APSLICER_DELETE_PRINTER); // APslicer\n'),
        ('        if (marker == LABEL_ITEM_MARKER || marker == LABEL_ITEM_DISABLED)\n            return;\n        //if (marker == LABEL_ITEM_WIZARD_PRINTERS)\n',
         '        if (marker == LABEL_ITEM_MARKER || marker == LABEL_ITEM_DISABLED)\n            return;\n'
         '        if (marker == LABEL_ITEM_APSLICER_DELETE_PRINTER) { // APslicer\n'
         '            wxTheApp->CallAfter([]() { apslicer_supprimer_imprimante(); });\n            return;\n        }\n'
         '        //if (marker == LABEL_ITEM_WIZARD_PRINTERS)\n'),
        (re.compile(r'\A(?![\s\S]*#include "APslicerSupprimer\.hpp")([\s\S]*?#include "PresetComboBoxes\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerSupprimer.hpp"\n'),
    ])


def appliquer_scene(patch):
    # Couleurs : « Fond autour du plateau » (la zone grise de la vue 3D). Sans choix, elle suit la couleur de fond
    # de l'interface, adoucie vers le gris pour que le plateau et les pièces restent bien visibles.
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(    bg_colour\.own_row = true;\n)(?!    // APslicer : fond de la vue 3D)'),
         r'\1    // APslicer : fond de la vue 3D\n'
         r'    Preference& scene_colour = t.text("apslicer_scene_color", L("Background around the plate"),\n'
         r'        {L("Colour of the 3D view around the plate. Leave empty to follow the background colour.")});\n'
         r'    scene_colour.own_row = true;\n'),
    ])
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('p.key == "apslicer_plate_color" || p.key == "apslicer_accent") {',
         'p.key == "apslicer_plate_color" || p.key == "apslicer_accent" || p.key == "apslicer_scene_color") {'),
    ])
    patch('src/slic3r/GUI/APslicerColours.hpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_scene_color)([\s\S]*?)(    if \(key == "apslicer_plate_color"\)\n)'),
         r'\1    if (key == "apslicer_scene_color") // APslicer : fond autour du plateau\n'
         r'        return {{"#E6E8EB", _L("Light grey")}, {"#D9DDE3", _L("Grey")}, {"#DCE6F2", _L("Blue")}, {"#4A4F57", _L("Dark grey")}, {"#2A2D33", _L("Black")}};\n'
         r'\2'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('const std::vector<std::string> apsl_cles = {"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color"};',
         'const std::vector<std::string> apsl_cles = {"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color", "apslicer_scene_color"};'),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'(    ColorRGBA background_color = m_is_dark \? DEFAULT_BG_LIGHT_COLOR_DARK : DEFAULT_BG_LIGHT_COLOR;\n)(?!    // APslicer : fond)'),
         lambda m: m.group(1) +
         '    // APslicer : fond autour du plateau choisi dans les Paramètres, sinon la couleur de fond adoucie\n'
         '    if (const AppConfig* ac = wxGetApp().app_config; ac != nullptr) {\n'
         '        const std::string scene = ac->get("apslicer_scene_color"), fond = ac->get("apslicer_bg_color");\n'
         '        const wxColour    c(wxString::FromUTF8(!scene.empty() ? scene : fond));\n'
         '        if (c.IsOk() && (!scene.empty() || !fond.empty())) {\n'
         '            ColorRGBA choisi(c.Red() / 255.f, c.Green() / 255.f, c.Blue() / 255.f, 1.f);\n'
         '            if (scene.empty()) // fond de l interface : mélangé au gris pour garder le contraste avec le plateau\n'
         '                for (int i = 0; i < 3; ++i) choisi[i] = 0.6f * choisi[i] + 0.4f * background_color[i];\n'
         '            background_color = choisi;\n'
         '        }\n'
         '    }\n'),
    ])


BARRE_BAS = r'''        m_main_sizer->Add(m_tabpanel, 1, wxEXPAND | wxTOP, 0);
        { // APslicer : barre du bas. Dans Préparer : « Découper » (avec son menu) ; dans Aperçu : « Imprimer » (avec
          // son menu : exporter le G-code, envoyer…). Ce sont les mêmes boutons que ceux du haut, placés sous la vue.
            auto* bas     = new wxPanel(this);
            bas->SetBackgroundColour(StateColor::darkModeColorFor(wxColour("#F4F4F4")));
            auto* sz      = new wxBoxSizer(wxHORIZONTAL);
            auto* action  = new Button(bas, _L("Slice plate"));
            action->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
            auto* menu    = new Button(bas, wxString::FromUTF8("\xE2\x96\xBE")); // ▾
            menu->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
            menu->SetToolTip(_L("More options"));
            sz->AddStretchSpacer();
            sz->Add(action, 0, wxALIGN_CENTER_VERTICAL | wxTOP | wxBOTTOM, FromDIP(6));
            sz->Add(menu, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(4));
            sz->AddSpacer(FromDIP(12));
            bas->SetSizer(sz);
            m_main_sizer->Add(bas, 0, wxEXPAND);
            auto dans_apercu = [this]() { return m_tabpanel->GetSelectedPageName() == TAB_ID_PREVIEW; };
            auto montrer = [this, bas]() {
                const wxString page = m_tabpanel->GetSelectedPageName();
                const bool     voir = page == TAB_ID_PREPARE || page == TAB_ID_PREVIEW;
                if (bas->IsShown() != voir) { bas->Show(voir); Layout(); }
            };
            action->Bind(wxEVT_BUTTON, [this, dans_apercu](wxCommandEvent&) {
                wxWindow* cible = dans_apercu() ? static_cast<wxWindow*>(m_print_btn) : static_cast<wxWindow*>(m_slice_btn);
                if (cible == nullptr || !cible->IsEnabled()) return;
                wxCommandEvent clic(wxEVT_BUTTON, cible->GetId());
                clic.SetEventObject(cible);
                cible->GetEventHandler()->ProcessEvent(clic);
            });
            menu->Bind(wxEVT_BUTTON, [this, dans_apercu](wxCommandEvent&) {
                wxWindow* cible = dans_apercu() ? static_cast<wxWindow*>(m_print_option_btn) : static_cast<wxWindow*>(m_slice_option_btn);
                if (cible == nullptr || !cible->IsEnabled()) return;
                wxCommandEvent clic(wxEVT_BUTTON, cible->GetId());
                clic.SetEventObject(cible);
                cible->GetEventHandler()->ProcessEvent(clic);
            });
            // même texte et même état que le bouton du haut
            bas->Bind(wxEVT_UPDATE_UI, [this, action, menu, dans_apercu, montrer](wxUpdateUIEvent&) {
                montrer();
                wxWindow* haut = dans_apercu() ? static_cast<wxWindow*>(m_print_btn) : static_cast<wxWindow*>(m_slice_btn);
                if (haut == nullptr) return;
                if (action->GetLabel() != haut->GetLabel()) { action->SetLabel(haut->GetLabel()); action->GetParent()->Layout(); }
                if (action->IsEnabled() != haut->IsEnabled()) { action->Enable(haut->IsEnabled()); menu->Enable(haut->IsEnabled()); }
            });
            m_tabpanel->Bind(wxEVT_NOTEBOOK_PAGE_CHANGED, [montrer](wxBookCtrlEvent& e) { e.Skip(); montrer(); });
            bas->Show(false);
        }
'''


def appliquer_barre_bas(patch):
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'        m_main_sizer->Add\(m_tabpanel, 1, wxEXPAND \| wxTOP, 0\);\n(?!        \{ // APslicer : barre du bas)'),
         lambda m: BARRE_BAS),
    ])


def appliquer_couleurs_partout(patch):
    # couleurs de texte et de fond appliquées tout de suite partout (pas seulement au prochain lancement)
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(?<!APslicer : texte et fond tout de suite\n)(        init_label_colours\(\);\n        recreate_GUI\(_L\("Applying the colours"\)\);)'),
         lambda m: '        ::aptheme::set_user_colours(app_config->get("apslicer_text_color"), app_config->get("apslicer_bg_color"));\n'
                   '        // APslicer : texte et fond tout de suite\n' + m.group(1)),
    ])


ACCUEIL_JS = r'''
    // APslicer : la page d'accueil prend la couleur de fond et de texte choisies dans les Paramètres
    if (const auto& u = ::aptheme::user_colours(); u.has_bg || u.has_text) {
        const wxString bg = u.has_bg ? u.bg.GetAsString(wxC2S_HTML_SYNTAX) : wxString(), tx = u.has_text ? u.text.GetAsString(wxC2S_HTML_SYNTAX) : wxString();
        RunScript(wxString::Format(
            "(function(){var bg='%s',tx='%s';function f(){var s=document.getElementById('apsl-couleurs');"
            "if(!s){s=document.createElement('style');s.id='apsl-couleurs';document.head.appendChild(s);}"
            "s.textContent='html,body{'+(bg?'background:'+bg+' !important;':'')+(tx?'color:'+tx+' !important;':'')+'}';"
            "document.querySelectorAll('body *').forEach(function(e){var c=getComputedStyle(e);"
            "if(bg&&(c.backgroundColor==='rgb(255, 255, 255)'||c.backgroundColor==='rgb(45, 45, 49)'))e.style.backgroundColor=bg;"
            "if(tx&&(c.color==='rgb(0, 0, 0)'||c.color==='rgb(51, 51, 51)'||c.color==='rgb(54, 54, 54)'||c.color==='rgb(38, 46, 48)'||c.color==='rgb(239, 239, 240)'))e.style.color=tx;});}"
            "f();setTimeout(f,800);setTimeout(f,2500);})()", bg, tx));
    }
'''


def appliquer_identite(patch):
    # numéro de version affiché : celui d'APslicer (apslicer/VERSION), pas celui d'OrcaSlicer
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        ('auto          version_string = std::string(SoftFever_VERSION);', 'auto          version_string = std::string(ANTSLICER_VERSION); // APslicer'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('    version_display = SoftFever_VERSION;\n', '    version_display = ANTSLICER_VERSION; // APslicer\n'),
    ])
    patch('src/slic3r/GUI/TroubleshootDialog.cpp', [
        ('new Label(this, wxString(SoftFever_VERSION), wxALIGN_CENTRE_HORIZONTAL);', 'new Label(this, wxString(ANTSLICER_VERSION), wxALIGN_CENTRE_HORIZONTAL); // APslicer'),
    ])
    # pas de liens vers le wiki d'Orca sur les noms des réglages (le nom reste, sans lien ni soulignement)
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        ('    bool suppress_hyperlinks = false;\n', '    bool suppress_hyperlinks = true; // APslicer : pas de lien vers le wiki d Orca\n'),
        (re.compile(r'    if \(!is_focused \|\| og_line\.label_path\.empty\(\)\)'),
         '    if (true || !is_focused || og_line.label_path.empty()) // APslicer : pas de lien'),
    ])
    patch('src/slic3r/GUI/WebViewDialog.cpp', [
        (re.compile(r'(        RunScript\("SetCloudMode\(true\)"\);\n    UpdateState\(\);\n)(?!\n    // APslicer : la page d.accueil)'),
         lambda m: m.group(1) + ACCUEIL_JS),
        (re.compile(r'\A(?![\s\S]*#include "APslicerTheme\.hpp")([\s\S]*?#include "WebViewDialog\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerTheme.hpp"\n'),
    ])


def appliquer_poignee(patch):
    # Fenêtre « Modifier le G-code » : poignée de redimensionnement en bas à droite (APslicerPoignee.hpp)
    patch('src/slic3r/GUI/EditGCodeDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerPoignee\.hpp")([\s\S]*?#include "EditGCodeDialog\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerPoignee.hpp"\n'),
        ('    topSizer->Add(dlg_btns            , 0, wxEXPAND);\n',
         '    auto* bas = new wxBoxSizer(wxHORIZONTAL); // APslicer : boutons + poignée de redimensionnement\n'
         '    bas->Add(dlg_btns, 1, wxEXPAND);\n'
         '    bas->Add(new ApsPoignee(this), 0, wxALIGN_BOTTOM | wxRIGHT | wxBOTTOM, 2);\n'
         '    topSizer->Add(bas                 , 0, wxEXPAND);\n'),
    ])


def appliquer_colonnes(patch):
    # Pages de réglages (impression, filament, imprimante) : sur un écran assez large, les groupes de réglages
    # se rangent sur 2 ou 3 colonnes au lieu d'une seule longue colonne ; les groupes pleine largeur
    # (G-code, notes…) gardent toute la largeur. La largeur des colonnes suit la fenêtre.
    patch('src/slic3r/GUI/Tab.hpp', [
        (re.compile(r'\A(?![\s\S]*#include <wx/wrapsizer\.h>)([\s\S]*?)(#include <wx/panel\.h>\n)'),
         lambda m: m.group(1) + m.group(2) + '#include <wx/wrapsizer.h>\n'),
        (re.compile(r'(    bool            m_visibility_applied = false;\n)(?!    // APslicer : colonnes)'),
         r'\1    // APslicer : colonnes de réglages sur les écrans larges\n'
         r'    wxWrapSizer*    m_aps_rangee {nullptr};\n'
         r'    std::vector<wxSizer*> m_aps_colonnes;\n'
         r'    bool            m_aps_suivi_taille {false};\n'
         r'    int             aps_largeur_colonne() const;\n'
         r'    void            aps_ajuster_colonnes();\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*#include <wx/wrapsizer\.h>)([\s\S]*?#include "Tab\.hpp"\n)'),
         lambda m: m.group(1) + '#include <wx/wrapsizer.h>\n'),
        ('    m_vsizer->Add(group->sizer, 0, wxEXPAND | (group->is_legend_line() ? (wxLEFT|wxTOP) : wxALL), m_parent->FromDIP(5)); // ORCA use less margin on parameters section\n',
         '    // APslicer : sur un écran large, les groupes se rangent en colonnes (sauf ceux qui prennent toute la largeur)\n'
         '    bool pleine_largeur = group->is_legend_line();\n'
         '    for (const Line& l : group->get_lines())\n'
         '        if (l.full_width || l.widget) pleine_largeur = true;\n'
         '    const int largeur = pleine_largeur ? 0 : aps_largeur_colonne();\n'
         '    if (largeur <= 0) {\n'
         '        m_aps_rangee = nullptr;\n'
         '        m_vsizer->Add(group->sizer, 0, wxEXPAND | (group->is_legend_line() ? (wxLEFT|wxTOP) : wxALL), m_parent->FromDIP(5)); // une seule colonne\n'
         '    } else {\n'
         '        if (m_aps_rangee == nullptr) {\n'
         '            m_aps_rangee = new wxWrapSizer(wxHORIZONTAL);\n'
         '            m_vsizer->Add(m_aps_rangee, 0, wxEXPAND);\n'
         '        }\n'
         '        group->sizer->SetMinSize(wxSize(largeur, -1));\n'
         '        m_aps_colonnes.push_back(group->sizer);\n'
         '        m_aps_rangee->Add(group->sizer, 0, wxALL, m_parent->FromDIP(5));\n'
         '    }\n'
         '    if (!m_aps_suivi_taille) {\n'
         '        m_aps_suivi_taille = true;\n'
         '        m_parent->Bind(wxEVT_SIZE, [wp = std::weak_ptr<Page>(shared_from_this())](wxSizeEvent& e) {\n'
         '            e.Skip();\n'
         '            if (auto page = wp.lock()) page->aps_ajuster_colonnes();\n'
         '        });\n'
         '    }\n'),
        ('void Page::clear()\n{\n    for (auto group : m_optgroups)\n        group->clear();\n',
         'void Page::clear()\n{\n    m_aps_rangee = nullptr; // APslicer : la zone est vidée avec les groupes\n    m_aps_colonnes.clear();\n'
         '    for (auto group : m_optgroups)\n        group->clear();\n'),
        (re.compile(r'\A(?![\s\S]*int Page::aps_largeur_colonne)([\s\S]*?)(void Page::msw_rescale\(\)\n)'),
         r'\1// APslicer : largeur d une colonne de réglages (0 = une seule colonne, comme avant)\n'
         r'int Page::aps_largeur_colonne() const\n'
         r'{\n'
         r'    return 0; // APslicer : une seule colonne (les colonnes mélangeaient les groupes de pages différentes)\n'
         r'    const int w = m_parent->GetClientSize().GetWidth() - m_parent->FromDIP(24);\n'
         r'    const int colonnes = w >= m_parent->FromDIP(1560) ? 3 : (w >= m_parent->FromDIP(1000) ? 2 : 1);\n'
         r'    if (colonnes < 2) return 0;\n'
         r'    return w / colonnes - m_parent->FromDIP(10);\n'
         r'}\n'
         r'\n'
         r'// APslicer : la fenêtre change de taille : les colonnes suivent (seulement pour la page affichée)\n'
         r'void Page::aps_ajuster_colonnes()\n'
         r'{\n'
         r'    if (m_aps_rangee == nullptr || m_aps_colonnes.empty()) return;\n'
         r'    const int largeur = aps_largeur_colonne();\n'
         r'    const int voulue  = largeur > 0 ? largeur : m_parent->GetClientSize().GetWidth() - m_parent->FromDIP(24);\n'
         r'    if (voulue <= 0 || m_aps_colonnes.front()->GetMinSize().GetWidth() == voulue) return;\n'
         r'    for (wxSizer* s : m_aps_colonnes) s->SetMinSize(wxSize(voulue, -1));\n'
         r'    m_parent->CallAfter([w = m_parent]() { w->Layout(); w->FitInside(); });\n'
         r'}\n'
         r'\n\2'),
    ])


def appliquer_liens(patch):
    # « Ouvrir dans OrcaSlicer » depuis Brave/Chrome doit ouvrir OrcaSlicer : APslicer s'inscrit pour apslicer://
    # et rend orcaslicer:// s'il l'avait pris (APslicerUrl.hpp).
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerUrl\.hpp")([\s\S]*?#include "GUI_App\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerUrl.hpp"\n'),
        (re.compile(r'( +)associate_url\(L"orcaslicer"\);\n'),
         r'\1associate_url(L"apslicer"); // APslicer : ses propres liens seulement\n\1apslicer_liberer_url(L"orcaslicer");\n'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'( +)(apslicer_liberer_url\(L"orcaslicer"\);\n)(?! *apslicer_prendre)'),
         r'\1\2\1apslicer_prendre_liens_libres([this](const std::wstring& lien) { associate_url(lien); });\n'),
    ])
    for f in ('src/slic3r/GUI/Downloader.cpp', 'src/slic3r/GUI/InstanceCheck.cpp'):
        patch(f, [(re.compile(r'\(\^\((?:apslicer\|)?orcaslicer\|'), '(^(apslicer|orcaslicer|'),
                  (re.compile(r'(?<!crealityprintlink\|)(orcaslicer\|prusaslicer)'), r'crealityprintlink|\1')])
    patch('src/libslic3r/Utils.hpp', [
        ('return is_orca_open(url) || is_prusaslicer_open(url)',
         'return boost::starts_with(url, "apslicer://open") || boost::starts_with(url, "crealityprintlink://open") || is_orca_open(url) || is_prusaslicer_open(url)'),
    ])


def appliquer_vues_plateau(patch):
    # Plateau : en bas à gauche, comme PrusaSlicer, « Préparer » (modèle) / « Aperçu » (découpé) et les vues
    # Iso, Dessus, Face, Gauche, Droite, sans chercher dans les menus ni connaître les touches 0 à 6.
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*static void aps_rendre_vues)([\s\S]*?)(void GLCanvas3D::_render_overlays\(\)\n\{\n)'),
         r'''\1// APslicer : boutons Préparer / Aperçu et vues rapides, en bas à gauche du plateau
static void aps_rendre_vues(GLCanvas3D& canvas, bool apercu)
{
    ImGuiWrapper& imgui = *wxGetApp().imgui();
    const Size    taille = canvas.get_canvas_size();
    const float   e      = imgui.get_style_scaling();
    imgui.set_next_window_pos(10.f * e, float(taille.get_height()) - (apercu ? 64.f : 10.f) * e, ImGuiCond_Always, 0.f, 1.f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, 8.f * e);
    ImGui::PushStyleVar(ImGuiStyleVar_FrameRounding, 6.f * e);
    ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(4.f * e, 4.f * e));
    imgui.begin(std::string("##aps_vues"), ImGuiWindowFlags_AlwaysAutoResize | ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoMove |
                                         ImGuiWindowFlags_NoCollapse | ImGuiWindowFlags_NoScrollbar | ImGuiWindowFlags_NoFocusOnAppearing);
    const ImVec4 orange(0.91f, 0.35f, 0.05f, 1.f);
    auto onglet = [&](const std::string& texte, bool actif, const char* id) {
        if (actif) ImGui::PushStyleColor(ImGuiCol_Button, orange);
        const bool clic = ImGui::Button((texte + "##" + id).c_str());
        if (actif) ImGui::PopStyleColor();
        if (clic && !actif)
            wxGetApp().CallAfter([id]() {
                if (wxGetApp().is_closing() || wxGetApp().mainframe == nullptr) return;
                wxGetApp().mainframe->select_tab(wxString(id));
            });
    };
    onglet(_u8L("Prepare"), !apercu, TAB_ID_PREPARE);
    ImGui::SameLine();
    onglet(_u8L("Preview"), apercu, TAB_ID_PREVIEW);
    ImGui::SameLine();
    ImGui::TextUnformatted("|");
    // TRN Quick camera views at the bottom left of the plate (Iso = perspective view)
    for (const auto& v : std::vector<std::pair<std::string, const char*>>{{_u8L("Iso"), "iso"}, {_u8L("Top"), "top"}, {_u8L("Front"), "front"}, {_u8L("Left"), "left"}, {_u8L("Right"), "right"}}) {
        ImGui::SameLine();
        if (ImGui::Button((v.first + "##aps_" + v.second).c_str())) {
            canvas.select_view(v.second);
            canvas.set_as_dirty();
        }
    }
    imgui.end();
    ImGui::PopStyleVar(3);
}

\2'''),
        ('    _render_paint_toolbar();\n\n    // The options window of a pressed toolbar item',
         '    _render_paint_toolbar();\n    if (m_canvas_type == ECanvasType::CanvasView3D || m_canvas_type == ECanvasType::CanvasPreview)\n        aps_rendre_vues(*this, m_canvas_type == ECanvasType::CanvasPreview); // APslicer\n\n    // The options window of a pressed toolbar item'),
    ])


def appliquer_ajout_visible(patch):
    # Barre de gauche : un vrai bouton « + Ajouter » avec du texte, à côté de « Imprimante » et de « Filament »,
    # pour ajouter une autre imprimante ou d'autres filaments sans chercher la petite roue dentée.
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_ajout_imprimante)([\s\S]*?)(        wxBoxSizer\* h_sizer_title = new wxBoxSizer\(wxHORIZONTAL\);\n        h_sizer_title->Add\(p->m_printer_icon)'),
         r"""\1        // APslicer : bouton visible pour ajouter une autre imprimante
        auto* aps_ajout_imprimante = new Button(p->m_panel_printer_title, _L("+ Add"));
        aps_ajout_imprimante->SetStyle(ButtonStyle::Confirm, ButtonType::Compact);
        aps_ajout_imprimante->SetToolTip(_L("Add another printer (brand and model)"));
        aps_ajout_imprimante->Bind(wxEVT_BUTTON, [](wxCommandEvent&) {
            wxGetApp().CallAfter([] { wxGetApp().run_wizard(RunReason::RR_USER, StartPage::SP_PRINTERS); });
        });
\2"""),
        (re.compile(r'\A(?![\s\S]*h_sizer_title->Add\(aps_ajout_imprimante)([\s\S]*?        h_sizer_title->Add\(p->m_printer_bbl_sync, 0, wxALIGN_CENTER \| wxRIGHT, FromDIP\(SidebarProps::WideSpacing\(\)\)\);[^\n]*\n)'),
         r"""\1        h_sizer_title->Add(aps_ajout_imprimante, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer
"""),
        (re.compile(r'\A(?![\s\S]*aps_ajout_filaments)([\s\S]*?)(    ScalableButton\* set_btn = new ScalableButton\(p->m_panel_filament_title, wxID_ANY, "settings"\);\n)'),
         r"""\1    // APslicer : bouton visible pour ajouter d'autres filaments (marques, types)
    auto* aps_ajout_filaments = new Button(p->m_panel_filament_title, _L("+ More filaments"));
    aps_ajout_filaments->SetStyle(ButtonStyle::Confirm, ButtonType::Compact);
    aps_ajout_filaments->SetToolTip(_L("Add other filaments (brands and types)"));
    aps_ajout_filaments->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {
        p->editing_filament = -1;
        wxGetApp().CallAfter([] { wxGetApp().run_wizard(RunReason::RR_USER, StartPage::SP_FILAMENTS); });
    });
    bSizer39->Add(aps_ajout_filaments, 0, wxALIGN_CENTER | wxLEFT, FromDIP(SidebarProps::WideSpacing()));
\2"""),
    ])


def appliquer_libelles_larges(patch):
    # Pages de réglages : colonne des libellés plus large, pour que chaque libellé tienne sur une seule ligne
    # (« Volumes de collision de la tête d'outil » sur une ligne au lieu de deux) : les pages sont moins hautes.
    patch('src/slic3r/GUI/OptionsGroup.hpp', [
        ('    size_t\t\t\tlabel_width = 20 ;// {200};', '    size_t\t\t\tlabel_width = 52 ;// APslicer : libellés sur une seule ligne (avant : 20)'),
    ])


def appliquer_panneau_cote(patch):
    # Préférences : le panneau de réglages du plateau à droite (par défaut) ou à gauche.
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(    t\.checkbox\("show_splash_screen", L\("Show splash screen"\), \{L\("Show the splash screen during startup\."\)\}\);\n)(?!    // APslicer : côté du panneau)'),
         r'''\1    // APslicer : côté du panneau des réglages, à côté du plateau
    t.choice("aps_panneau", L("Settings panel side"), {{"droite", L("Right side")}, {"gauche", L("Left side")}},
             {L("Side of the plater where the printer, filament and print settings panel is shown.")});
'''),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(            sidebar_layout\.is_collapsed = !sidebar\.IsShown\(\);\n        \}\n)(?!        // APslicer : côté du panneau)'),
         r'''\1        // APslicer : côté du panneau choisi dans les préférences (à droite par défaut)
        if (wxGetApp().app_config->get("aps_panneau") == "gauche") sidebar.Left(); else sidebar.Right();
'''),
    ])


def appliquer_poignee_champs(patch):
    # Champs de texte en pleine largeur (G-code de la machine, notes…) : une poignée sous chaque champ pour
    # changer sa hauteur à la souris, champ par champ.
    patch('src/slic3r/GUI/OptionsGroup.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerPoignee\.hpp")([\s\S]*?#include "OptionsGroup\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerPoignee.hpp"\n'),
        ('''        if (is_window_field(field)) {
            int flags = wxEXPAND;
            if (left_padding > 0)
                flags |= wxLEFT;
            h_sizer->Add(field->getWindow(), 1, flags, left_padding);
        }''', '''        if (is_window_field(field)) {
            int flags = wxEXPAND;
            if (left_padding > 0)
                flags |= wxLEFT;
            if (option.opt.multiline) {
                // APslicer : poignées pour changer la hauteur et la largeur du champ
                aps_ajouter_champ_reglable(h_sizer, field->getWindow(), flags, left_padding);
            } else
                h_sizer->Add(field->getWindow(), 1, flags, left_padding);
        }'''),
    ])


def appliquer_couleurs_preferences(patch):
    # Fenêtre des préférences : elle prend aussi la couleur de fond et de texte choisies (sinon un texte clair
    # se retrouvait sur le fond blanc d'origine et devenait illisible).
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'(    SetMinSize\(DESIGN_WINDOW_SIZE\);\n    create\(\);\n    wxGetApp\(\)\.UpdateDlgDarkUI\(this\);\n)(?!    ::aptheme::recolour_tree\(this\);)'),
         r'\1    ::aptheme::recolour_tree(this); // APslicer : couleurs de texte et de fond choisies, lisibles\n'),
    ])


def appliquer_bouton_tester(patch):
    # Connexion d'une imprimante : le bouton « Tester » est cliquable tout de suite, sans devoir d'abord cliquer
    # ailleurs (l'adresse tapée est prise en compte au moment du clic).
    patch('src/slic3r/GUI/PhysicalPrinterDialog.cpp', [
        ('        m_printhost_test_btn->Enable(!m_config->opt_string("print_host").empty() && host->can_test());',
         '        m_printhost_test_btn->Enable(host->can_test()); // APslicer : cliquable tout de suite'),
    ])


def appliquer_clic_droit_plateau(patch):
    # Clic droit dans le vide (sur le plateau) : en plus des options d'Orca, coller, ajouter une plaque,
    # découper, et ouvrir directement les réglages d'impression, de filament et d'imprimante.
    patch('src/slic3r/GUI/GUI_Factories.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "MainFrame\.hpp")([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "MainFrame.hpp"\n#include "Tab.hpp"\n'),
        (re.compile(r'(    menu->AppendSeparator\(\);\n    append_menu_item_replace_all_with_stl\(menu\);\n)(?!    // APslicer : plus d options)'),
         r'''\1    // APslicer : plus d options au clic droit dans le vide
    menu->AppendSeparator();
    append_menu_item(menu, wxID_ANY, _L("Paste"), _L("Paste clipboard"),
        [](wxCommandEvent&) { plater()->paste_from_clipboard(); }, "", nullptr,
        []() { return plater()->can_paste_from_clipboard(); }, m_parent);
    append_menu_item(menu, wxID_ANY, _L("Add plate"), _L("Add a new empty plate"),
        [](wxCommandEvent&) { plater()->add_plate(); }, "", nullptr, []() { return true; }, m_parent);
    append_menu_item(menu, wxID_ANY, _L("Slice plate"), _L("Slice the current plate"),
        [](wxCommandEvent&) { plater()->reslice(); }, "", nullptr,
        []() { return !plater()->get_partplate_list().get_selected_plate()->empty(); }, m_parent);
    menu->AppendSeparator();
    const std::vector<std::pair<Preset::Type, wxString>> reglages = {
        {Preset::TYPE_PRINT, _L("Print settings")}, {Preset::TYPE_FILAMENT, _L("Filament settings")}, {Preset::TYPE_PRINTER, _L("Printer settings")}};
    for (const auto& r : reglages) {
        const Preset::Type type = r.first;
        append_menu_item(menu, wxID_ANY, r.second + dots, "",
            [type](wxCommandEvent&) {
                if (Tab* tab = wxGetApp().get_tab(type); tab != nullptr && wxGetApp().mainframe != nullptr)
                    wxGetApp().mainframe->select_tab(static_cast<wxPanel*>(tab));
            }, "", nullptr, []() { return true; }, m_parent);
    }
'''),
    ])


def appliquer_onglets_bas(patch):
    # Préférences : la barre des onglets (Préparer, Aperçu, Appareil…) en haut (par défaut) ou en bas.
    patch('src/slic3r/GUI/Notebook.hpp', [
        ('        if (!wxBookCtrlBase::Create(parent, winid, pos, size, style | wxBK_TOP))',
         '        if (!wxBookCtrlBase::Create(parent, winid, pos, size, (style & wxBK_BOTTOM) ? style : (style | wxBK_TOP))) // APslicer : onglets en bas possibles'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('''    m_tabpanel = new Notebook(this, wxID_ANY, wxDefaultPosition, wxDefaultSize, side_tools,
                              wxNB_TOP | wxTAB_TRAVERSAL | wxNB_NOPAGETHEME);''',
         '''    m_tabpanel = new Notebook(this, wxID_ANY, wxDefaultPosition, wxDefaultSize, side_tools,
                              (wxGetApp().app_config->get("aps_onglets") == "bas" ? wxNB_BOTTOM : wxNB_TOP) | wxTAB_TRAVERSAL | wxNB_NOPAGETHEME); // APslicer'''),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'\A(?![\s\S]*"aps_onglets")([\s\S]*?    table\.back\(\)\.restart_needed = true;\n)(?=#ifdef __linux__\n    t\.checkbox\("window_buttons_on_left")'),
         r'''\1    // APslicer : barre des onglets en haut ou en bas de la fenêtre
    t.choice("aps_onglets", L("Tab bar position"), {{"haut", L("At the top")}, {"bas", L("At the bottom")}},
             {L("Where the bar with Prepare, Preview, Device… is shown.")});
    table.back().restart_needed = true;
'''),
    ])


def appliquer_reglages_rares(patch):
    # Imprimante → Informations de base : les réglages qui ne servent qu'à quelques imprimantes (imprimante à
    # pellets, impression sur tapis, 3MF au lieu du G-code, bloc de configuration omis) ne s'affichent qu'en mode
    # Expert, ou quand ils sont déjà activés pour cette imprimante. Rien ne change dans les profils.
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : réglages rares)([\s\S]*?)(        bool gcf_is_marlin_firmware = m_config->option<ConfigOptionEnum<GCodeFlavor>>\("gcode_flavor"\)->value == GCodeFlavor::gcfMarlinFirmware;\n)'),
         r'''\1        // APslicer : réglages rares, visibles en mode Expert ou s'ils sont déjà activés
        {
            const bool     aps_expert = m_mode >= comExpert;
            const wxString aps_raison = _L("Rarely used setting: switch to Expert mode to see it.");
            toggle_line("pellet_modded_printer", !is_BBL_printer && (aps_expert || m_config->opt_bool("pellet_modded_printer")), -1, aps_raison);
            toggle_line("belt_printer", aps_expert || m_config->opt_bool("belt_printer"), -1, aps_raison);
            toggle_line("use_3mf", aps_expert || m_config->opt_bool("use_3mf"), -1, aps_raison);
            toggle_line("gcode_skip_config_block", aps_expert || m_config->opt_bool("gcode_skip_config_block"), -1, aps_raison);
        }
\2'''),
    ])


def appliquer_champs_larges(patch):
    # Pages de réglages : champs plus larges (il y a de la place à droite) pour que les listes ne soient plus
    # coupées (« Ligne mon… », « Vers l'intéri… ») et que les valeurs se lisent en entier.
    patch('src/slic3r/GUI/Field.cpp', [
        ('int Field::def_width()\t\t\t{ return 8; }', 'int Field::def_width()\t\t\t{ return 11; } // APslicer : avant 8'),
        ('int Field::def_width_wider()\t{ return 12; }', 'int Field::def_width_wider()\t{ return 18; } // APslicer : avant 12'),
    ])


def appliquer_mode_tactile(patch):
    # C : mode tactile (PC hybrides Windows). Voir src/slic3r/GUI/APslicerTactile.hpp.
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerTactile\.hpp")([\s\S]*?#include "GUI_App\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerTactile.hpp"\n'),
        (re.compile(r'(float GUI_App::toolbar_icon_scale\(const bool is_limited/\* = false\*/\) const\n\{\n)(?!    // APslicer : mode tactile)'),
         r'''\1    // APslicer : mode tactile → icônes 1,5 fois plus grandes (calculé à chaque affichage : suit le passage PC ↔ tablette)
    const float aps_tactile = apslicer_mode_tactile(app_config) ? 1.5f : 1.f;
'''),
        ('''    if (auto_val.empty())
        return icon_sc;

    int int_val =  100;''', '''    if (auto_val.empty())
        return icon_sc * aps_tactile;

    int int_val =  100;'''),
        ('''    return 0.01f * int_val * icon_sc;
}

void GUI_App::set_auto_toolbar_icon_scale''', '''    return 0.01f * int_val * icon_sc * aps_tactile;
}

void GUI_App::set_auto_toolbar_icon_scale'''),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'\A(?![\s\S]*"aps_tactile")([\s\S]*?    t\.choice\("aps_panneau"[^\n]*\n[^\n]*\n    table\.back\(\)\.restart_needed = true;\n)'),
         r'''\1    // APslicer : mode tactile (PC hybrides)
    t.choice("aps_tactile", L("Touch mode"), {{"auto", L("Automatic (tablet mode)")}, {"oui", L("Always")}, {"non", L("Never")}},
             {L("Bigger toolbar icons on the plate, for fingers. Automatic: on when a hybrid PC switches to tablet mode.")});
'''),
    ])


def appliquer_retours_3_2(patch):
    # Après essai de la 3.2.0
    patch('src/slic3r/GUI/Tab.cpp', [
        # 1) menu Simple / Avancé / Expert aussi dans « Réglages d'impression »
        ('    if (dynamic_cast<TabPrint*>(this) == nullptr) {\n        m_mode_icon = new ScalableButton(m_top_panel, wxID_ANY, "advanced"); // ORCA',
         '    { // APslicer : menu Simple / Avancé / Expert dans les trois onglets de réglages\n        m_mode_icon = new ScalableButton(m_top_panel, wxID_ANY, "advanced"); // ORCA'),
        # 2) molette sur la liste des catégories (à gauche) : fait défiler la page de réglages
        (re.compile(r'(    m_tabctrl->Bind\(wxEVT_RIGHT_DOWN, \[\]\(auto &e\) \{\}\); // disable right select\n)(?!    // APslicer : molette)'),
         r'''\1    // APslicer : molette sur la liste des catégories → la page de réglages défile
    m_tabctrl->Bind(wxEVT_MOUSEWHEEL, [this](wxMouseEvent& e) {
        if (m_page_view == nullptr || e.GetWheelAxis() != wxMOUSE_WHEEL_VERTICAL) { e.Skip(); return; }
        int x = 0, y = 0;
        m_page_view->GetViewStart(&x, &y);
        const int lignes = -e.GetWheelRotation() / std::max(1, e.GetWheelDelta()) * std::max(1, e.GetLinesPerAction());
        m_page_view->Scroll(x, std::max(0, y + lignes));
    });
'''),
    ])
    # 3) un peu d'espace en haut des pages de réglages (le premier groupe en face de la première catégorie)
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('    apsl_row->Add( m_page_view, 1, wxEXPAND );', '    apsl_row->Add( m_page_view, 1, wxEXPAND | wxTOP, FromDIP(12) ); // APslicer : moins collé en haut'),
    ])


def appliquer_libelles_couleurs(patch):
    # Couleurs choisies : tous les noms de réglages (y compris ceux « valeur d'origine », écrits en gris) prennent
    # la couleur du texte ; si seul le fond est choisi, le texte devient clair ou foncé pour rester lisible.
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(        if \(::aptheme::user_colours\(\)\.has_bg\) m_color_window_default = ::aptheme::user_colours\(\)\.bg;\n)(?!        // APslicer : libellés lisibles)'),
         r'''\1        // APslicer : libellés lisibles sur le fond choisi
        {
            const auto& uc = ::aptheme::user_colours();
            wxColour texte;
            if (uc.has_text)
                texte = uc.text;
            else if (uc.has_bg)
                texte = (0.299 * uc.bg.Red() + 0.587 * uc.bg.Green() + 0.114 * uc.bg.Blue()) < 128. ? wxColour(0xE5, 0xE5, 0xE5) : wxColour(0x26, 0x2E, 0x30);
            if (texte.IsOk()) {
                m_color_label_default           = texte;
                m_color_label_sys               = texte;
                m_color_highlight_label_default = texte;
            }
        }
'''),
    ])


def appliquer_contraste_texte(patch):
    # La couleur du texte est vérifiée contre le fond réel (clair ou sombre d'origine si aucun fond n'est choisi).
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('''        ::aptheme::set_user_colours(app_config->get("apslicer_text_color"), app_config->get("apslicer_bg_color"));
        if (::aptheme::user_colours().has_text) m_color_label_default = ::aptheme::user_colours().text;''',
         '''        ::aptheme::set_user_colours(app_config->get("apslicer_text_color"), app_config->get("apslicer_bg_color"), is_dark_mode);
        if (::aptheme::user_colours().has_text) m_color_label_default = ::aptheme::user_colours().text;'''),
    ])


def appliquer_retours_sombre(patch):
    # Mode sombre : élément choisi et champ actif lisibles avec n'importe quelle couleur principale.
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('''    if (!gDarkMode)
        return ::aptheme::user_colour_for(color);
    auto iter = gDarkColors.find(color);''',
         '''    if (!gDarkMode)
        return ::aptheme::user_colour_for(color);
    if (wxColour teinte; ::aptheme::dark_accent_shade(color, teinte)) return ::aptheme::user_colour_for(teinte); // APslicer
    auto iter = gDarkColors.find(color);'''),
    ])
    # Boutons : la couleur principale choisie (et pas celle du lancement) à chaque mise en forme.
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        (re.compile(r'(void Button::SetStyle\(const ButtonStyle style, const ButtonType type\)\n\{\n)(?!    // APslicer : couleur principale)'),
         r'''\1    // APslicer : couleur principale actuelle (les tableaux ci-dessus gardent celle du lancement)
    btn_confirm[1] = btn_confirm[3] = btn_confirm[4] = ::aptheme::accent_cstr();
    btn_confirm[2] = ::aptheme::shade(3);
    btn_regular[8] = btn_regular[9] = btn_alert[8] = btn_alert[9] = ::aptheme::accent_cstr();
'''),
    ])
    # Barre de gauche : l'icône à deux traits fait la même chose que « + Ajouter » / « + Filaments » : cachée.
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(        h_sizer_title->Add\(p->m_printer_setting, 0, wxALIGN_CENTER\);\n)(?!        p->m_printer_setting->Hide)'),
         r'\1        p->m_printer_setting->Hide(); // APslicer : remplacée par « + Ajouter »\n'
         r'        p->m_printer_setting->SetMinSize(wxSize(0, 0)); // reste invisible même si quelque chose la réaffiche\n'
         r'        p->m_printer_setting->Bind(wxEVT_SHOW, [b = p->m_printer_setting](wxShowEvent& e) { e.Skip(); if (e.IsShown()) b->CallAfter([b] { b->Hide(); }); });\n'),
        (re.compile(r'(    bSizer39->Add\(set_btn, 0, wxALIGN_CENTER \| wxLEFT, FromDIP\(SidebarProps::WideSpacing\(\)\)\);\n)(?!    set_btn->Hide)'),
         r'\1    set_btn->Hide(); // APslicer : remplacée par « + Filaments »\n'
         r'    set_btn->SetMinSize(wxSize(0, 0)); // reste invisible même si quelque chose la réaffiche\n'
         r'    set_btn->Bind(wxEVT_SHOW, [set_btn](wxShowEvent& e) { e.Skip(); if (e.IsShown()) set_btn->CallAfter([set_btn] { set_btn->Hide(); }); });\n'),
    ])


def appliquer_plateau_devine(patch):
    # Imprimante perso importée ou venue du cloud : plateau d'origine retrouvé d'après le nom (affichage seulement).
    patch('src/slic3r/GUI/3DBed.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerModeleDevine\.hpp)([\s\S]*?#include "3DBed\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerModeleDevine.hpp"\n'),
        ('''                            model_filename = bundle->get_stl_model_for_printer_model(printer_model->value);
                        }
                    }
''', '''                            model_filename = bundle->get_stl_model_for_printer_model(printer_model->value);
                        }
                        // APslicer : imprimante perso (importée, cloud) : plateau d'origine retrouvé d'après son nom
                        if (model_filename.empty()) {
                            const ApsModeleDevine devine = apslicer_modele_devine(*curr, shape);
                            model_filename   = devine.bed_model;
                            texture_filename = devine.bed_texture;
                        }
                    }
'''),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerModeleDevine\.hpp)([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerModeleDevine.hpp"\n'),
        ('''                texture_filename = bundle->get_texture_for_printer_model(printer_model->value);
            }
        }
    }''', '''                texture_filename = bundle->get_texture_for_printer_model(printer_model->value);
            }
            if (texture_filename.empty()) texture_filename = apslicer_modele_devine(*curr).bed_texture; // APslicer
        }
    }'''),
    ])


def appliquer_menu_mode_visible(patch):
    # Le menu Simple / Avancé / Expert passe AVANT la recherche : dans la colonne étroite des réglages
    # d'impression, la recherche se rétrécit au lieu de pousser le menu hors de la fenêtre.
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'(    m_top_sizer->Add\(m_btn_search       ,[^\n]*\n    m_top_sizer->Add\(m_search_item      ,[^\n]*\n)\n'
                    r'(    \{ // APslicer : menu Simple / Avancé / Expert dans les trois onglets de réglages\n[\s\S]*?\n    \}\n)'),
         lambda m: m.group(2) + '    // APslicer : recherche après le menu (elle se rétrécit si la place manque)\n'
                   + m.group(1).replace('m_search_item      , 2,', 'm_search_item      , 1,')),
    ])
    # Réglages : le premier groupe commence à la hauteur de la première catégorie de gauche
    # (sous la ligne « profil / enregistrer / recherche »).
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('apsl_row->Add( m_page_view, 1, wxEXPAND | wxTOP, FromDIP(12) ); // APslicer : moins collé en haut',
         'apsl_row->Add( m_page_view, 1, wxEXPAND | wxTOP, 3 * em_unit(this) + 2 * FromDIP(SidebarProps::ContentMarginV()) + FromDIP(4) ); // APslicer : aligné sur la 1re catégorie'),
    ])


def appliquer_sombre_filet(patch):
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('''    if (iter != gDarkColors.end()) return ::aptheme::user_colour_for(iter->second);
    return ::aptheme::user_colour_for(color);
}''', '''    if (iter != gDarkColors.end()) return ::aptheme::user_colour_for(iter->second);
    if (wxColour teinte; ::aptheme::dark_light_tint(color, teinte)) return ::aptheme::user_colour_for(teinte); // APslicer : filet de sécurité
    return ::aptheme::user_colour_for(color);
}'''),
    ])


def appliquer_defilement_reglages(patch):
    # Molette n'importe où dans la colonne de gauche (liste des catégories ET l'espace vide dessous) :
    # la page des réglages défile.
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*// APslicer : molette aussi sur le reste)([\s\S]*?        m_page_view->Scroll\(x, std::max\(0, y \+ lignes\)\);\n    \}\);\n)'),
         r'''\1    // APslicer : molette aussi sur le reste de la colonne de gauche (sous la liste des catégories)
    Bind(wxEVT_MOUSEWHEEL, [this](wxMouseEvent& e) {
        if (m_page_view == nullptr || e.GetWheelAxis() != wxMOUSE_WHEEL_VERTICAL) { e.Skip(); return; }
        int x = 0, y = 0;
        m_page_view->GetViewStart(&x, &y);
        const int lignes = -e.GetWheelRotation() / std::max(1, e.GetWheelDelta()) * std::max(1, e.GetLinesPerAction());
        m_page_view->Scroll(x, std::max(0, y + lignes));
    });
'''),
    ])
    # Page des réglages plus large que la fenêtre (noms longs sur une ligne) : barre de défilement horizontale.
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('                               wxVSCROLL            // hide hori-bar will cause hidden field mis-position\n',
         '                               wxVSCROLL | wxHSCROLL // APslicer : défilement horizontal si la page est plus large que la fenêtre\n'),
    ])


def appliquer_installateur_icones(patch):
    # Installateur Windows : raccourci sur le bureau + rafraîchissement du cache d'icônes de Windows
    # (sinon la barre des tâches et le menu Démarrer peuvent garder l'ancien logo après une mise à jour).
    bloc = ('# APslicer : raccourci bureau et icônes à jour après installation\n'
            'set (CPACK_NSIS_CREATE_ICONS_EXTRA "CreateShortCut \'$DESKTOP\\\\\\\\APslicer.lnk\' \'$INSTDIR\\\\\\\\APslicer.exe\'")\n'
            'set (CPACK_NSIS_DELETE_ICONS_EXTRA "Delete \'$DESKTOP\\\\\\\\APslicer.lnk\'")\n'
            'set (CPACK_NSIS_EXTRA_INSTALL_COMMANDS "ExecWait \'$SYSDIR\\\\\\\\ie4uinit.exe -show\'")\n')
    patch('CMakeLists.txt', [
        (re.compile(r'(set \(CPACK_NSIS_DISPLAY_NAME "APslicer"\)\n)(?!# APslicer : raccourci bureau)'),
         lambda m: m.group(1) + bloc),
    ])


def appliquer_panneau_cote_direct(patch):
    # Côté du panneau des réglages : changé tout de suite, sans redémarrer le logiciel.
    patch('src/slic3r/GUI/Plater.hpp', [
        (re.compile(r'(    bool is_sidebar_floating\(\) const;\n)(?!    void apslicer_panneau_cote\(\);)'),
         r'\1    void apslicer_panneau_cote(); // APslicer : applique tout de suite le côté choisi (droite / gauche)\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(bool Plater::is_sidebar_floating\(\) const \{[^\n]*\}\n)(?!void Plater::apslicer_panneau_cote)'),
         r'''\1void Plater::apslicer_panneau_cote()
{
    wxAuiPaneInfo& pane = p->m_aui_mgr.GetPane(p->sidebar);
    if (!pane.IsOk() || pane.IsFloating()) return;
    if (wxGetApp().app_config->get("aps_panneau") == "gauche") pane.Left(); else pane.Right();
    p->m_aui_mgr.Update();
}
'''),
    ])
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'\A(?![\s\S]*if \(param == "aps_panneau")([\s\S]*?        app_config->set\(param, config_name_index\[e\.GetSelection\(\)\]\);\n)'),
         r'''\1        if (param == "aps_panneau" && wxGetApp().plater() != nullptr) // APslicer : sans redémarrer
            wxGetApp().CallAfter([] { if (wxGetApp().plater() != nullptr) wxGetApp().plater()->apslicer_panneau_cote(); });
'''),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        ('''             {L("Side of the plater where the printer, filament and print settings panel is shown.")});
    table.back().restart_needed = true;
''', '''             {L("Side of the plater where the printer, filament and print settings panel is shown.")});
'''),
    ])


def appliquer_liste_imprimantes(patch):
    # Panneau de gauche : liste des imprimantes (5 visibles, puis défilement + recherche) au lieu du menu déroulant ;
    # les lignes « Ajouter ou enlever / Créer / Supprimer » du menu disparaissent (boutons dédiés à la place).
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerListeImprimantes\.hpp")([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerListeImprimantes.hpp"\n'),
        (re.compile(r'(    StaticBox \* panel_printer_preset = nullptr;\n)(?!    ApsListeImprimantes\*)'),
         r'\1    ApsListeImprimantes* aps_liste_imprimantes = nullptr; // APslicer\n'),
        (re.compile(r'(        vsizer_printer->Add\(hsizer_printer, 0, wxEXPAND \| wxLEFT \| wxRIGHT, FromDIP\(SidebarProps::ContentMargin\(\)\)\);\n)(?!        // APslicer : liste des imprimantes)'),
         r'''\1        // APslicer : liste des imprimantes sous l'imprimante choisie
        aps_liste_imprimantes = new ApsListeImprimantes(m_panel_printer_content, combo_printer);
        vsizer_printer->Add(aps_liste_imprimantes, 0, wxEXPAND | wxLEFT | wxRIGHT | wxTOP, FromDIP(SidebarProps::ContentMargin()));
'''),
        # bouton « + Créer » à côté de « + Ajouter »
        (re.compile(r'\A(?![\s\S]*// APslicer : créer une imprimante)([\s\S]*?)(        h_sizer_title->Add\(aps_ajout_imprimante, 0, wxALIGN_CENTER \| wxRIGHT, FromDIP\(SidebarProps::WideSpacing\(\)\)\); // APslicer\n)'),
         r'''\1        // APslicer : créer une imprimante (réglages entièrement personnalisés)
        auto* aps_creer_imprimante = new Button(p->m_panel_printer_title, _L("+ Create"));
        aps_creer_imprimante->SetStyle(ButtonStyle::Regular, ButtonType::Compact);
        aps_creer_imprimante->SetToolTip(_L("Create a custom printer (your own settings)"));
        aps_creer_imprimante->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { wxGetApp().CallAfter([this] { create_printer_preset(); }); });
        h_sizer_title->Add(aps_creer_imprimante, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::ElementSpacing()));
\2'''),
    ])
    patch('src/slic3r/GUI/PresetComboBoxes.cpp', [
        ('''            set_label_marker(Append(separator(L("Add or remove printers")), *bmp), LABEL_ITEM_WIZARD_PRINTERS); // APslicer
            set_label_marker(Append(separator(L("Create printer")), *bmp), LABEL_ITEM_WIZARD_ADD_PRINTERS);
            set_label_marker(Append(separator(L("Delete this printer")), *bmp), LABEL_ITEM_APSLICER_DELETE_PRINTER); // APslicer
''', '''            // APslicer : « Ajouter », « Créer » et la corbeille sont des boutons à côté de « Imprimante »
'''),
    ])


def appliquer_onglet_mes_imprimantes(patch):
    # L'onglet « Appareil » s'appelle « Mes imprimantes » dès qu'au moins 2 imprimantes sont connectées.
    patch('src/slic3r/GUI/MainFrame.hpp', [
        (re.compile(r'(    void        load_printer_url\(\);\n)(?!    void        apslicer_nom_onglet_appareil)'),
         r'\1    void        apslicer_nom_onglet_appareil(); // APslicer : « Appareil » ou « Mes imprimantes »\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*void MainFrame::apslicer_nom_onglet_appareil)([\s\S]*?)(void MainFrame::set_printer_url\(wxString url, wxString apikey\)\n)'),
         lambda m: m.group(1) + '''void MainFrame::apslicer_nom_onglet_appareil()
{
    if (m_tabpanel == nullptr) return;
    const wxString nom = apslicer_mur_actif() ? _L("My printers") : _L("Device");
    for (wxWindow* page : {static_cast<wxWindow*>(m_printer_view_page), static_cast<wxWindow*>(m_monitor_page)}) {
        if (page == nullptr) continue;
        const int idx = m_tabpanel->FindPage(page);
        if (idx != wxNOT_FOUND) m_tabpanel->SetPageText(idx, nom);
    }
}

''' + m.group(2)),
    ])


def appliquer_recherche_reglages_large(patch):
    # Case de recherche des réglages plus large (au moins 16 caractères) ; le nom du profil se raccourcit à la place.
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'(    m_top_sizer->Add\(m_search_item      , 1, wxALIGN_CENTER_VERTICAL \| wxLEFT \| wxRIGHT, FromDIP\(SidebarProps::ContentMargin\(\)\)\); // APslicer : toujours affichée\n)(?!    m_search_item->SetMinSize)'),
         r'''\1    m_search_item->SetMinSize(wxSize(16 * m_em_unit, -1)); // APslicer : recherche assez large pour lire ce qu'on tape
    if (m_presets_choice != nullptr) m_presets_choice->SetMinSize(wxSize(8 * m_em_unit, -1));
'''),
    ])


def appliquer_boutons_bas(patch):
    # Boutons « Découper » et « Exporter / Envoyer » aussi en bas du panneau de gauche (comme Creality Print),
    # en plus de ceux du haut : mêmes actions, même choix (flèche ▲ pour changer d'action).
    patch('src/slic3r/GUI/MainFrame.hpp', [
        (re.compile(r'(    void        apslicer_nom_onglet_appareil\(\);[^\n]*\n)(?!    // APslicer : boutons du bas)'),
         r'''\1    // APslicer : boutons du bas du panneau, reliés à ceux du haut
    void        apslicer_bouton_haut(bool imprimer);
    void        apslicer_menu_bouton(bool imprimer, wxWindow* ancre);
    wxString    apslicer_libelle_bouton(bool imprimer) const;
    bool        apslicer_bouton_actif(bool imprimer) const;
'''),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*void MainFrame::apslicer_bouton_haut)([\s\S]*?)(void MainFrame::select_print_action\(PrintSelectType select_type\)\n)'),
         lambda m: m.group(1) + '''void MainFrame::apslicer_bouton_haut(bool imprimer)
{
    SideButton* b = imprimer ? m_print_btn : m_slice_btn;
    if (b == nullptr || !b->IsEnabled()) return;
    wxCommandEvent ev(wxEVT_BUTTON, b->GetId());
    ev.SetEventObject(b);
    b->GetEventHandler()->ProcessEvent(ev);
}

void MainFrame::apslicer_menu_bouton(bool imprimer, wxWindow* ancre)
{
    if (ancre == nullptr) return;
    wxMenu menu;
    if (imprimer) {
        for (PrintSelectType type : available_print_actions()) {
            const int id = wxWindow::NewControlId();
            menu.Append(id, print_select_type_label(type));
            menu.Bind(wxEVT_MENU, [this, type](wxCommandEvent&) { select_print_action(type); }, id);
        }
    } else {
        const int id_tout = wxWindow::NewControlId(), id_plaque = wxWindow::NewControlId();
        menu.Append(id_plaque, _L("Slice plate"));
        menu.Append(id_tout, _L("Slice all"));
        auto choisir = [this](SliceSelectType type, const wxString& libelle) {
            m_slice_btn->SetLabel(libelle);
            m_slice_select = type;
            m_slice_enable = get_enable_slice_status();
            m_slice_btn->Enable(m_slice_enable);
            Layout();
            fit_tab_labels();
        };
        menu.Bind(wxEVT_MENU, [choisir](wxCommandEvent&) { choisir(eSlicePlate, _L("Slice plate")); }, id_plaque);
        menu.Bind(wxEVT_MENU, [choisir](wxCommandEvent&) { choisir(eSliceAll, _L("Slice all")); }, id_tout);
    }
    ancre->PopupMenu(&menu, wxPoint(0, 0));
}

wxString MainFrame::apslicer_libelle_bouton(bool imprimer) const
{
    const SideButton* b = imprimer ? m_print_btn : m_slice_btn;
    return b != nullptr ? b->GetLabel() : wxString();
}

bool MainFrame::apslicer_bouton_actif(bool imprimer) const
{
    const SideButton* b = imprimer ? m_print_btn : m_slice_btn;
    return b != nullptr && b->IsEnabled();
}

''' + m.group(2)),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerBoutonsBas\.hpp")([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerBoutonsBas.hpp"\n'),
        (re.compile(r'(    auto \*sizer = new wxBoxSizer\(wxVERTICAL\);\n    sizer->Add\(p->scrolled, 1, wxEXPAND\);\n)(?!    // APslicer : boutons du bas)'),
         r'''\1    // APslicer : boutons du bas (Découper / Exporter-Envoyer), comme Creality Print
    sizer->Add(new ApsBoutonsBas(this), 0, wxEXPAND | wxLEFT | wxRIGHT | wxTOP | wxBOTTOM, FromDIP(8));
'''),
    ])


def appliquer_icone_fenetre(patch):
    # Windows : l'icône de la fenêtre (barre des tâches, Alt+Tab) est prise directement dans le fichier .ico
    # du logo, en toutes tailles, au lieu d'être extraite de l'exécutable : Windows garde parfois en mémoire
    # l'icône de l'ancien exécutable installé au même endroit (ancien logo dans la barre des tâches).
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(    SetIcon\(main_frame_icon\(wxGetApp\(\)\.get_app_mode\(\)\)\);\n)(?!#ifdef _WIN32 // APslicer : icônes de la fenêtre)'),
         r'''\1#ifdef _WIN32 // APslicer : icônes de la fenêtre depuis le logo, toutes tailles
    {
        const wxString ico = from_u8((boost::filesystem::path(resources_dir()) / "images" / "OrcaSlicer.ico").string());
        wxIconBundle icones(ico, wxBITMAP_TYPE_ICO);
        if (!icones.IsEmpty()) SetIcons(icones);
    }
#endif
'''),
    ])


def appliquer_question_gcode(patch):
    # « Mon imprimante est modifiée » et l'assistant d'ajout : nouvelle question « G-code de démarrage et de fin »
    # (d'origine / universel sans macro / le mien). Le démarrage universel trace sa ligne de purge à partir du coin
    # du plateau ({print_bed_min}), donc il marche quelle que soit la taille du plateau.
    patch('src/slic3r/GUI/APslicerMods.hpp', [
        ('    int         extruder = 0, hotend = 0, firmware = 0, macros = 0, motion = 0, probe = 0, nozzle = 0;\n',
         '    int         extruder = 0, hotend = 0, firmware = 0, macros = 0, motion = 0, probe = 0, nozzle = 0, gcode = 0;\n'),
        (re.compile(r'(         \{_L\("Original \(unchanged\)"\), "0\.2", "0\.25", "0\.3", "0\.4", "0\.5", "0\.6", "0\.8", "1\.0"\}, &ApslicerMods::nozzle, nullptr\},\n)(?!        \{_L\("Start and end G-code"\))'),
         r'''\1        {_L("Start and end G-code"),
         _L("The commands sent before and after each print. If you changed them on your printer, or if the print does not start, choose the universal start: it works on every firmware, without macros."),
         {_L("Original (unchanged)"), _L("Universal start and end (no macro needed)"), _L("My own: I will paste them in Printer settings > Machine G-code")}, &ApslicerMods::gcode, nullptr},
'''),
        # purge de l'ancien démarrage universel Klipper : depuis le coin du plateau
        ('"G1 Z5 F600\\nG1 X10 Y10 F6000\\nG1 Z0.3 F600\\n"\n                    "G1 X70 E9 F1200 ; ligne de purge\\n"\n                    "G1 X100 F6000\\nG92 E0\\n"));',
         '"G1 Z5 F600\\nG1 X{print_bed_min[0]+5} Y{print_bed_min[1]+5} F6000\\nG1 Z0.3 F600\\n"\n                    "G1 X{print_bed_min[0]+55} E7.5 F1200 ; ligne de purge (depuis le coin du plateau)\\n"\n                    "G1 X{print_bed_min[0]+75} F6000\\nG92 E0\\n"));'),
        (re.compile(r'\A(?![\s\S]*// G-code de démarrage et de fin\n)([\s\S]*?)(        if \(!m\.notes\.empty\(\)\) \{\n            r \+= puce\(_L\("Your notes are saved with the printer\."\)\);)'),
         lambda m: m.group(1) + '''        // G-code de démarrage et de fin
        if (m.gcode == 1 && m.macros != 2) {
            r += puce(_L("Universal start and end G-code (no macro needed)."));
            if (cfg) {
                cfg->set_key_value("machine_start_gcode", new ConfigOptionString(
                    "; APslicer : demarrage universel (sans macro)\\n"
                    "M140 S[bed_temperature_initial_layer_single]\\n"
                    "M104 S150\\n"
                    "G28\\n"
                    "M190 S[bed_temperature_initial_layer_single]\\n"
                    "M109 S[nozzle_temperature_initial_layer]\\n"
                    "G90\\nM83\\nG92 E0\\n"
                    "G1 Z5 F600\\nG1 X{print_bed_min[0]+5} Y{print_bed_min[1]+5} F6000\\nG1 Z0.3 F600\\n"
                    "G1 X{print_bed_min[0]+55} E7.5 F1200 ; ligne de purge (depuis le coin du plateau)\\n"
                    "G1 X{print_bed_min[0]+75} F6000\\nG92 E0\\n"));
                cfg->set_key_value("machine_end_gcode", new ConfigOptionString(
                    "; APslicer : fin universelle (sans macro)\\n"
                    "M400\\nG91\\nG1 E-2 F2700\\nG1 Z10 F600\\nG90\\n"
                    "M104 S0\\nM140 S0\\nM106 S0\\nM84\\n"));
            }
            note(_u8L("Universal start and end G-code"));
        } else if (m.gcode == 2) {
            r += puce(_L("Paste your own start and end G-code in Printer settings > Machine G-code."));
            note(_u8L("Own start and end G-code (to paste in Printer settings)"));
        }
''' + m.group(2)),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(m\.macros = c\.value\("macros", 0\); m\.motion = c\.value\("motion", 0\); m\.probe = c\.value\("probe", 0\); m\.nozzle = c\.value\("nozzle", 0\);\n)(?!                        m\.gcode = )'),
         r'\1                        m.gcode = c.value("gcode", 0); // APslicer : G-code d\'origine, universel ou le mien\n'),
    ])
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'(        \{"aps_nozzle_help2", _u8L\("Layer heights follow the nozzle: from 20 to 75 percent of its diameter\."\)\},\n)(?!        \{"aps_gcode")'),
         r'''\1        {"aps_gcode", _u8L("Start and end G-code")},
        {"aps_gcode_help", _u8L("The commands sent before and after each print. If you changed them on your printer, or if the print does not start, choose the universal start: it works on every firmware, without macros.")},
        {"aps_gcode_universal", _u8L("Universal start and end (no macro needed)")},
        {"aps_gcode_own", _u8L("My own: I will paste them in Printer settings > Machine G-code")},
'''),
    ])
    patch('resources/web/guide/aps/aps.js', [
        ('var choix = { modifiee: 0, extruder: 0, hotend: 0, firmware: 0, macros: 0, motion: 0, probe: 0, nozzle: 0,\n',
         'var choix = { modifiee: 0, extruder: 0, hotend: 0, firmware: 0, macros: 0, motion: 0, probe: 0, nozzle: 0, gcode: 0,\n'),
        (re.compile(r'(\t\t  options: \[o, "0\.2", "0\.25", "0\.3", "0\.4", "0\.5", "0\.6", "0\.8", "1\.0"\] \},\n)(?!\t\t\{ cle: "gcode")'),
         r'''\1		{ cle: "gcode", titre: T("aps_gcode", "Start and end G-code"),
		  aide: T("aps_gcode_help", "The commands sent before and after each print. If you changed them on your printer, or if the print does not start, choose the universal start: it works on every firmware, without macros."),
		  options: [o, T("aps_gcode_universal", "Universal start and end (no macro needed)"), T("aps_gcode_own", "My own: I will paste them in Printer settings > Machine G-code")] },
'''),
    ])


def appliquer_reglages_sous_barre(patch):
    # Pages de réglages : la barre du haut (préréglage, Simple/Avancé/Expert, recherche) prend toute la largeur,
    # et dessous on a les catégories à gauche puis les réglages juste à côté (façon PrusaSlicer).
    # Avant, les réglages commençaient après toute la largeur de la barre du haut : ils flottaient loin à droite.
    # La zone des réglages (partagée par les onglets du panneau) est accueillie par l'onglet affiché.
    patch('src/slic3r/GUI/Tab.hpp', [
        (re.compile(r'(    wxScrolledWindow\* page_view\(\) const \{ return m_page_view; \}[^\n]*\n)(?!    // APslicer : la zone des réglages)'),
         r'\1    // APslicer : la zone des réglages vient se placer à droite des catégories, sous la barre du haut\n'
         r'    void aps_accueillir_page(wxWindow* zone);\n'),
        (re.compile(r'(\tTabCtrl\*\t\t\tm_tabctrl;\n)(?!\twxBoxSizer\* m_aps_corps)'),
         r'\1\twxBoxSizer* m_aps_corps {nullptr};  // APslicer : catégories | réglages\n'
         r'\twxBoxSizer* m_aps_gauche {nullptr}; // APslicer : catégories (+ sélecteur de buse)\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('    m_tabctrl->Bind(wxEVT_KEY_DOWN, &Tab::OnKeyDown, this);\n\n    m_main_sizer->Add(m_tabctrl, 0, wxEXPAND | wxALL, 0 );\n',
         '    m_tabctrl->Bind(wxEVT_KEY_DOWN, &Tab::OnKeyDown, this);\n\n'
         '    // APslicer : catégories à gauche, réglages juste à droite, le tout sous la barre du haut\n'
         '    m_aps_corps  = new wxBoxSizer(wxHORIZONTAL);\n'
         '    m_aps_gauche = new wxBoxSizer(wxVERTICAL);\n'
         '    m_aps_gauche->Add(m_tabctrl, 0, wxEXPAND | wxALL, 0 );\n'
         '    m_aps_corps->Add(m_aps_gauche, 0, wxEXPAND);\n'
         '    m_main_sizer->Add(m_aps_corps, 1, wxEXPAND);\n'),
        ('        m_main_sizer->Add(m_variant_sizer, 0, wxEXPAND | wxTOP, m_em_unit);\n    } else if (dynamic_cast<TabFilament *>(this)) {\n',
         '        (m_aps_gauche ? m_aps_gauche : m_main_sizer)->Add(m_variant_sizer, 0, wxEXPAND | wxTOP, m_em_unit); // APslicer : sous les catégories\n    } else if (dynamic_cast<TabFilament *>(this)) {\n'),
        ('        m_main_sizer->Add(m_variant_sizer, 0, wxEXPAND | wxTOP, m_em_unit);\n    }\n}\n',
         '        (m_aps_gauche ? m_aps_gauche : m_main_sizer)->Add(m_variant_sizer, 0, wxEXPAND | wxTOP, m_em_unit); // APslicer : sous les catégories\n    }\n}\n'),
        ('        m_main_sizer->Show(m_tabctrl);\n', '        m_main_sizer->Show(m_tabctrl, true, true); // APslicer : la liste est dans un sous-ensemble\n'),
        ('        m_main_sizer->Hide(m_tabctrl);\n', '        m_main_sizer->Hide(m_tabctrl, true); // APslicer : la liste est dans un sous-ensemble\n'),
        ('    m_main_sizer->Show(m_variant_sizer, show);\n', '    m_main_sizer->Show(m_variant_sizer, show, true); // APslicer : sous les catégories\n'),
        (re.compile(r'(void Tab::activate_selected_page\(std::function<void\(\)> throw_if_canceled\)\n\{\n    if \(!m_active_page\)\n        return;\n)(?!    // APslicer : l onglet qui dessine)'),
         r'\1    // APslicer : l onglet qui dessine ses réglages accueille la zone, à droite de ses catégories\n'
         r'    if (m_page_view && m_page_view->GetParent() != this)\n'
         r'        aps_accueillir_page(m_page_view);\n'),
        (re.compile(r'\A(?![\s\S]*void Tab::aps_accueillir_page)([\s\S]*?)(// BBS: open/close this tab\nvoid Tab::set_expanded)'),
         r'\1// APslicer : la zone des réglages (partagée par les onglets du panneau) vient à droite des catégories\n'
         r'void Tab::aps_accueillir_page(wxWindow* zone)\n'
         r'{\n'
         r'    if (zone == nullptr || m_aps_corps == nullptr)\n'
         r'        return;\n'
         r'    if (zone->GetParent() != this) {\n'
         r'        if (wxSizer* s = zone->GetContainingSizer())\n'
         r'            s->Detach(zone);\n'
         r'        zone->Reparent(this);\n'
         r'    }\n'
         r'    if (m_aps_corps->GetItem(zone) == nullptr)\n'
         r'        m_aps_corps->Add(zone, 1, wxEXPAND | wxLEFT, FromDIP(SidebarProps::ContentMargin()));\n'
         r'    zone->Show();\n'
         r'    Layout();\n'
         r'}\n\n\2'),
    ])
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('    apsl_row->Add(m_left_sizer, 0, wxEXPAND);\n',
         '    apsl_row->Add(m_left_sizer, 1, wxEXPAND); // APslicer : l onglet affiché accueille aussi la zone des réglages\n'),
        ('        m_left_sizer->Add( m_tab_print, 0, wxEXPAND );\n', '        m_left_sizer->Add( m_tab_print, 1, wxEXPAND );\n'),
        ('        m_left_sizer->Add(m_tab_print_plate, 0, wxEXPAND);\n', '        m_left_sizer->Add(m_tab_print_plate, 1, wxEXPAND);\n'),
        ('        m_left_sizer->Add( m_tab_print_object, 0, wxEXPAND );\n', '        m_left_sizer->Add( m_tab_print_object, 1, wxEXPAND );\n'),
        ('        m_left_sizer->Add( m_tab_print_part, 0, wxEXPAND );\n', '        m_left_sizer->Add( m_tab_print_part, 1, wxEXPAND );\n'),
        ('        m_left_sizer->Add(m_tab_print_layer, 0, wxEXPAND);\n', '        m_left_sizer->Add(m_tab_print_layer, 1, wxEXPAND);\n'),
        ('        m_left_sizer->Add( m_tab_filament, 0, wxEXPAND );\n', '        m_left_sizer->Add( m_tab_filament, 1, wxEXPAND );\n'),
        ('        m_left_sizer->Add( m_tab_printer, 0, wxEXPAND );\n', '        m_left_sizer->Add( m_tab_printer, 1, wxEXPAND );\n'),
        ('#if __WXOSX__\n    apsl_row->Add(m_tmp_panel, 1, wxEXPAND | wxALL, 0);\n    m_tmp_panel->GetSizer()->Add( m_page_view, 1, wxEXPAND );\n#else\n'
         '    apsl_row->Add( m_page_view, 1, wxEXPAND | wxTOP, 3 * em_unit(this) + 2 * FromDIP(SidebarProps::ContentMarginV()) + FromDIP(4) ); // APslicer : aligné sur la 1re catégorie\n#endif\n',
         '    // APslicer : la zone des réglages est accueillie par l onglet affiché (à droite de ses catégories)\n'
         '    if (Tab* t = dynamic_cast<Tab*>(m_current_tab))\n'
         '        t->aps_accueillir_page(m_page_view);\n'
         '#if __WXOSX__\n    m_tmp_panel->Hide();\n#endif\n'),
        (re.compile(r'(?<!onglet affiché\n)(    m_left_sizer->Layout\(\);\n    if \(auto dialog = dynamic_cast<wxDialog\*>\(GetParent\(\)\)\) \{\n)'),
         r'    cur_tab->aps_accueillir_page(m_page_view); // APslicer : réglages à droite des catégories de l onglet affiché\n\1'),
    ])


def appliquer_demarrage_adaptatif(patch):
    # Écran de démarrage : sa taille suit l'écran (un tiers de la largeur, en 16:9, sans dépasser 70 % de la hauteur),
    # le logo et les textes suivent cette taille, et le bloc de gauche est centré.
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*static wxSize aps_taille_demarrage)([\s\S]*?)(    SplashScreen\(wxPoint pos = wxDefaultPosition\)\n)'),
         r'\1    // APslicer : taille de l écran de démarrage selon l écran où il s ouvre\n'
         r'    static wxSize aps_taille_demarrage(const wxPoint& pos)\n'
         r'    {\n'
         r'        int idx = pos == wxDefaultPosition ? wxNOT_FOUND : wxDisplay::GetFromPoint(pos);\n'
         r'        if (idx == wxNOT_FOUND) idx = 0;\n'
         r'        const wxRect zone = wxDisplay(unsigned(idx)).GetClientArea();\n'
         r'        int w = std::clamp(zone.GetWidth() / 3, std::min(FromDIP(800, nullptr), zone.GetWidth() * 55 / 100), 1400);\n'
         r'        int h = w * 9 / 16;\n'
         r'        if (h > zone.GetHeight() * 7 / 10) { h = zone.GetHeight() * 7 / 10; w = h * 16 / 9; }\n'
         r'        return wxSize(std::max(w, 320), std::max(h, 180));\n'
         r'    }\n\n\2'),
        ('        : wxSplashScreen(wxBitmap(FromDIP(wxSize(960, 540), nullptr)), wxSPLASH_CENTRE_ON_SCREEN,',
         '        : wxSplashScreen(wxBitmap(aps_taille_demarrage(pos)), wxSPLASH_CENTRE_ON_SCREEN,'),
        (re.compile(r'(        scale_font\(m_font_version, 1\.15f\);\n)(?!        // APslicer : textes et logo)'),
         r'\1        // APslicer : textes et logo à l échelle de l écran de démarrage\n'
         r'        m_echelle = std::clamp(double(m_window->GetClientSize().GetHeight()) / m_window->FromDIP(540), 0.6, 2.5);\n'
         r'        if (std::abs(m_echelle - 1.0) > 0.05)\n'
         r'            for (wxFont* f : {&m_font_titre, &m_font_version, &m_font_action, &m_font_infos})\n'
         r'                scale_font(*f, float(m_echelle));\n'),
        ('        const int    logo    = m_window->FromDIP(96);\n',
         '        const int    logo    = int(m_window->FromDIP(96) * m_echelle); // APslicer : suit la taille\n'),
        (re.compile(r'(    wxFont m_font_infos   = Label::Body_13;\n)(?!    double m_echelle)'),
         r'\1    double m_echelle      = 1.0; // APslicer : taille de l écran de démarrage / taille de base\n'),
        ('        const int    marge  = m_window->FromDIP(28);\n',
         '        auto E = [this](int v) { return int(m_window->FromDIP(v) * m_echelle + 0.5); }; // APslicer : à l échelle\n'
         '        const int    marge  = E(28);\n'),
        (re.compile(r'        int y = marge;\n        if \(m_logo_bmp\.IsOk\(\)\) \{\n            dc\.DrawBitmap\(m_logo_bmp, marge, y, true\);[\s\S]*?            y \+= m_window->FromDIP\(10\);\n        \}\n'),
         '        // APslicer : bloc de gauche centré dans sa colonne\n'
         '        auto centre = [gauche](int largeur_elt) { return std::max(0, (gauche - largeur_elt) / 2); };\n'
         '        int y = marge;\n'
         '        if (m_logo_bmp.IsOk()) {\n'
         '            dc.DrawBitmap(m_logo_bmp, centre(m_logo_bmp.GetWidth()), y, true);\n'
         '            y += m_logo_bmp.GetHeight() + E(18);\n'
         '        }\n'
         '        dc.SetTextForeground(wxColour("#F2F2F2"));\n'
         '        dc.SetFont(m_font_titre);\n'
         '        dc.DrawText("APslicer", centre(dc.GetTextExtent("APslicer").GetWidth()), y);\n'
         '        y += dc.GetTextExtent("APslicer").GetHeight() + E(2);\n'
         '\n'
         '        dc.SetFont(m_font_version);\n'
         '        dc.DrawText(m_text_version, centre(dc.GetTextExtent(m_text_version).GetWidth()), y);\n'
         '        y += dc.GetTextExtent(m_text_version).GetHeight() + E(14);\n'
         '\n'
         '        dc.SetTextForeground(wxColour("#E8590C"));\n'
         '        dc.SetFont(m_font_action);\n'
         '        for (const wxString& l : couper(dc, m_text_action, gauche - 2 * marge)) {\n'
         '            dc.DrawText(l, centre(dc.GetTextExtent(l).GetWidth()), y);\n'
         '            y += dc.GetTextExtent("Ag").GetHeight();\n'
         '        }\n'
         '        y += E(26);\n'
         '\n'
         '        dc.SetTextForeground(wxColour("#C9CBD0"));\n'
         '        dc.SetFont(m_font_infos);\n'
         '        const int largeur = gauche - 2 * marge;\n'
         '        const int ligne_h = dc.GetTextExtent("Ag").GetHeight();\n'
         '        for (const wxString& para : { _L("Free and open-source slicer for every FDM 3D printer: more than 2,500 printers and their filaments, ready to use."),\n'
         '                                      format_wxstr(_L("Based on %1%, itself based on Bambu Studio, PrusaSlicer and Slic3r by Alessandro Ranellucci and the RepRap community."), "OrcaSlicer"),\n'
         '                                      _L("Made by AntPlayer. Licensed under the GNU AGPLv3.") }) {\n'
         '            for (const wxString& l : couper(dc, para, largeur)) { dc.DrawText(l, centre(dc.GetTextExtent(l).GetWidth()), y); y += ligne_h; }\n'
         '            y += E(10);\n'
         '        }\n'),
        ('        const int    progress_h = m_window->FromDIP(4);\n', '        const int    progress_h = E(4);\n'),
    ])


def appliquer_textes_entiers(patch):
    # Aucun texte coupé, quelle que soit la langue ou la largeur de la fenêtre.
    # Nom de l'application : au milieu de la fenêtre, et non au milieu de la place restante dans la barre
    patch('src/slic3r/GUI/BBLTopbar.cpp', [
        ('        int x = rect.x + wxMax(FromDIP(4), (rect.width - total_w) / 2);\n',
         '        // APslicer : centré sur la fenêtre, sans sortir de la place disponible\n'
         '        const int milieu = GetParent()->GetClientSize().GetWidth() / 2 - GetPosition().x;\n'
         '        int x = rect.x + wxMax(FromDIP(4), wxMin(milieu - total_w / 2, rect.width - total_w - FromDIP(4)));\n'),
    ])
    # Onglets du haut : largeur selon le texte (avant : largeur fixe) ; réduit à son icône, un onglet dit son nom au survol
    patch('src/slic3r/GUI/Notebook.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_largeur_onglet)([\s\S]*?)(void ButtonsListCtrl::Rescale\(\)\n)'),
         r"""\1// APslicer : largeur d'un onglet selon son texte (icône + texte + marges)
static int aps_largeur_onglet(Button* btn, const wxString& texte, int em)
{
    if (texte.empty())
        return 40 * em / 10;
    wxClientDC dc(btn);
    dc.SetFont(btn->GetFont());
    return wxMax(90 * em / 10, dc.GetTextExtent(texte).GetWidth() + 54 * em / 10);
}

\2"""),
        ('btn->SetMinSize({(btn->GetLabel().empty() ? 40 : 132) * em / 10, 36 * em / 10});', 'btn->SetMinSize({aps_largeur_onglet(btn, btn->GetLabel(), em), 36 * em / 10});'),
        ('btn->SetMinSize({(text.empty() ? 40 : 136) * em / 10, 36 * em / 10});', 'btn->SetMinSize({aps_largeur_onglet(btn, text, em), 36 * em / 10});'),
        ('    btn->SetMinSize({(compact ? 40 : 136) * em / 10, 36 * em / 10});\n',
         '    btn->SetMinSize({aps_largeur_onglet(btn, compact ? wxString() : m_pageLabels[n], em), 36 * em / 10});\n'
         '    btn->SetToolTip(compact ? m_pageLabels[n] : wxString());\n'),
    ])
    # Global / Objets : si les deux textes ne tiennent pas à largeur égale, chaque moitié prend la largeur de son texte
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('m_mode_region->SetMaxSize({em_unit(this) * 12, -1});', 'm_mode_region->SetMaxSize({em_unit(this) * 15, -1}); // APslicer : 12 coupait les langues longues'),
    ])
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('		float fontScale = 0;\n		{\n			thumbSize = textSize[0];\n',
         '		float fontScale = 0;\n		int   aps_moitie[2] = {0, 0}; // APslicer : largeur de chaque moitié\n		{\n			thumbSize = textSize[0];\n'),
        ('			if (trackSize.x > maxWidth) {\n                fontScale   = float(maxWidth) / trackSize.x;\n                thumbSize.x -= (trackSize.x - maxWidth) / 2;\n                trackSize.x = maxWidth;\n			}\n',
         '			aps_moitie[0] = aps_moitie[1] = thumbSize.x;\n'
         '			if (maxWidth > 0 && trackSize.x > maxWidth) {\n'
         '                // APslicer : d abord des moitiés inégales, puis un texte plus petit seulement si ça ne suffit pas\n'
         '                aps_moitie[0] = textSize[0].x + BS * 12;\n'
         '                aps_moitie[1] = textSize[1].x + BS * 12;\n'
         '                trackSize.x   = aps_moitie[0] + aps_moitie[1] + BS * 2;\n'
         '                if (trackSize.x > maxWidth) {\n'
         '                    fontScale     = float(maxWidth) / trackSize.x;\n'
         '                    aps_moitie[0] = int(aps_moitie[0] * fontScale);\n'
         '                    aps_moitie[1] = maxWidth - BS * 2 - aps_moitie[0];\n'
         '                    trackSize.x   = maxWidth;\n'
         '                }\n'
         '			}\n'),
        ('			fontScale = scale;\n', '			const float aps_texte = (fontScale > 0 ? fontScale : 1.f) * scale; // APslicer : garde la réduction du texte\n'),
        ('#endif\n            if (fontScale) {\n                memdc.SetFont(dc.GetFont().Scaled(fontScale));\n',
         '#else\n            const float aps_texte = fontScale;\n#endif\n            if (aps_texte) {\n                memdc.SetFont(dc.GetFont().Scaled(aps_texte));\n'),
        ('wxRect({ i == 0 ? BS : (trackSize.x - thumbSize.x - BS), BS}, thumbSize)', 'wxRect({ i == 0 ? BS : (trackSize.x - aps_moitie[1] - BS), BS}, wxSize(aps_moitie[i], thumbSize.y))'),
        ('{BS + (thumbSize.x - textSize[0].x) / 2, text_y}', '{BS + (aps_moitie[0] - textSize[0].x) / 2, text_y}'),
        ('{trackSize.x - thumbSize.x - BS + (thumbSize.x - textSize[1].x) / 2, text_y_1}', '{trackSize.x - aps_moitie[1] - BS + (aps_moitie[1] - textSize[1].x) / 2, text_y_1}'),
    ])
    # Préférences : listes plus larges ; noms de langues écrits dans leur langue
    # (les constantes DESIGN_* sont définies à l'identique dans plusieurs fichiers : on ne touche qu'à leur usage ici)
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('wxDefaultPosition, DESIGN_LARGE_COMBOBOX_SIZE,', 'wxDefaultPosition, wxSize(FromDIP(250), -1),'),
        ('wxDefaultPosition, DESIGN_COMBOBOX_SIZE,', 'wxDefaultPosition, wxSize(FromDIP(250), -1),'),
        ('wxString::FromUTF8("Czech")', 'wxString::FromUTF8("Čeština")'),
        ('wxString::FromUTF8("Ukrainian")', 'wxString::FromUTF8("Українська")'),
        ('wxString::FromUTF8("Turkish")', 'wxString::FromUTF8("Türkçe")'),
        ('wxString::FromUTF8("Catalan")', 'wxString::FromUTF8("Català")'),
    ])
    # Ctrl+P, F5… dans une page web de l'application : pas de fenêtre d'impression ni de rechargement façon navigateur
    patch('src/slic3r/GUI/Widgets/WebView.cpp', [
        (re.compile(r'(        webView->EnableContextMenu\(true\);\n)(?!        webView->EnableBrowserAcceleratorKeys)'),
         r'\1        webView->EnableBrowserAcceleratorKeys(false); // APslicer : pas de raccourcis de navigateur\n'),
    ])
    # Assistant : autant d'imprimantes par ligne que la fenêtre le permet, aucune coupée au bord
    patch('resources/web/guide/21/common.css', [
        ('	gap: 7px;\n}\n\n/* PRINTER BLOCK */', '	gap: 7px;\n}\n/* APslicer : le nombre de colonnes suit la largeur */\n#Content .PrinterArea { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }\n.PrinterBlock { min-width: 0; box-sizing: border-box; }\n.PName { overflow-wrap: anywhere; }\n\n/* PRINTER BLOCK */'),
        ('#Content[layout="compact-list"] .PrinterArea {\n	grid-template-columns: repeat(4, 1fr);', '#Content[layout="compact-list"] .PrinterArea {\n	grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));'),
        ('#Content[layout="compact-cover"] .PrinterArea {\n	grid-template-columns: repeat(3, 1fr);', '#Content[layout="compact-cover"] .PrinterArea {\n	grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));'),
    ])
    # Accueil : les dessins servent de masque ; une image à part est refusée par le navigateur sur une page locale
    plus = "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23000' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='6' y='6' width='52' height='52' rx='8'/%3E%3Cpath d='M32 18v28M18 32h28'/%3E%3C/svg%3E"
    ouvrir = "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23000' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M38 6h12a8 8 0 0 1 8 8v36a8 8 0 0 1-8 8H14a8 8 0 0 1-8-8V16'/%3E%3Cpath d='M12 6c12 0 20 6 20 18v22M18 32l14 14 14-14'/%3E%3C/svg%3E"
    patch('resources/web/homepage/css/home.css', [
        ('-webkit-mask-image: url(../img/i4.png); mask-image: url(../img/i4.png);', f'-webkit-mask-image: url("data:image/svg+xml,{plus}"); mask-image: url("data:image/svg+xml,{plus}");'),
        ('-webkit-mask-image: url(../img/i5.png); mask-image: url(../img/i5.png);', f'-webkit-mask-image: url("data:image/svg+xml,{ouvrir}"); mask-image: url("data:image/svg+xml,{ouvrir}");'),
    ])
    # Icônes des messages : le signe seul, sans l'orque ni les vagues d'OrcaSlicer
    for nom in ('question', 'exclamation', 'info', 'notification_slicing_complete', 'block_notification_error'):
        patch(f'resources/images/{nom}.svg', [
            (re.compile(r'<path d="(?:M23\.527,29\.084|M19\.774,28|M26\.361,28\.441|M1\.5,30\.5)[^>]*/>'), ''),
            ('viewBox="0 0 32 32"', 'viewBox="-1 -1 27 27"'),
        ])


def appliquer_haut_degage(patch):
    # « Découper » et « Exporter » sont en bas du panneau : ceux du haut ne se montrent que si ce panneau est caché,
    # et les onglets gardent la place pour leur texte.
    patch('src/slic3r/GUI/MainFrame.hpp', [
        (re.compile(r'(    void        show_option\(bool show\);\n)(?!    void        apslicer_option_haut)'),
         r'\1    void        apslicer_option_haut(); // APslicer : boutons du haut selon le panneau de gauche\n'
         r'    bool        m_aps_option_voulue{true};\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('_L("Project"), "tab_auxiliary_active"', '_L("Project"), "tab_aps_projet"'),
        (re.compile(r'void MainFrame::show_option\(bool show\)\n\{\n(?!    // APslicer)'),
         r'void MainFrame::apslicer_option_haut() { show_option(m_aps_option_voulue); }\n\n'
         r'void MainFrame::show_option(bool show)\n{\n'
         r'    // APslicer : en bas du panneau de gauche, les mêmes boutons ; ceux du haut servent quand le panneau est caché\n'
         r'    m_aps_option_voulue = show;\n'
         r'    if (m_slice_btn == nullptr || m_print_btn == nullptr || m_slice_option_btn == nullptr || m_print_option_btn == nullptr) return;\n'
         r'    if (m_plater != nullptr && m_plater->is_sidebar_enabled() && !m_plater->is_sidebar_collapsed()) show = false;\n'),
        (re.compile(r'(            m_print_option_btn->Hide\(\);\n            Layout\(\);\n)(?!            fit_tab_labels)'), r'\1            fit_tab_labels(); // APslicer\n'),
        (re.compile(r'(            m_print_option_btn->Show\(\);\n            Layout\(\);\n)(?!            fit_tab_labels)'), r'\1            fit_tab_labels(); // APslicer\n'),
        ('        int right = ScreenToClient(side->ClientToScreen({})).x;\n',
         '        // APslicer : boutons du haut cachés = toute la largeur est libre\n'
         '        int right = side->IsShown() ? ScreenToClient(side->ClientToScreen({})).x : GetClientSize().GetWidth();\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(        notification_manager->set_sidebar_collapsed\(sidebar\.IsShown\(\)\);\n        m_aui_mgr\.Update\(\);\n    \}\n)(?!    // APslicer)'),
         r'\1    // APslicer : panneau caché ou montré = boutons du haut montrés ou cachés\n'
         r'    if (wxGetApp().mainframe != nullptr) wxGetApp().mainframe->apslicer_option_haut();\n'),
    ])


def appliquer_barre_outils_fleches(patch):
    # Barre d'outils au-dessus du plateau : les icônes ne rétrécissent plus en dessous de 85 %. Quand tout ne tient pas,
    # une flèche de chaque côté fait défiler la suite ; au bout, on revient au début.
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('    long int_val = std::min(int(std::lround(scale / icon_sc * 100)), 100);\n    std::string val = std::to_string(int_val);\n',
         '    // APslicer : au moins 85 % ; en dessous, la barre défile avec des flèches\n'
         '    long int_val = std::max(85, std::min(int(std::lround(scale / icon_sc * 100)), 100));\n    std::string val = std::to_string(int_val);\n'
         '    if (app_config->get("toolkit_size") == val) return;\n'),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        (re.compile(r'(    int get_main_toolbar_offset\(\) const;\n)(?!    // APslicer)'),
         r'\1    // APslicer : barre d outils plus large que la vue = flèches de défilement\n'
         r'    float m_aps_defil{0.f};\n'
         r'    struct ApsDefil { float gauche{0.f}, droite{0.f}, fleche{0.f}, maxi{0.f}, debut{0.f}, fin{0.f}, suivant{0.f}, precedent{0.f}, cran_suivant{0.f}, cran_precedent{0.f}; };\n'
         r'    ApsDefil aps_defil() const;\n'
         r'    void     aps_fleches_barre();\n'),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*GLCanvas3D::aps_defil\(\))([\s\S]*?)(int GLCanvas3D::get_main_toolbar_offset\(\) const\n)'),
         r"""\1// APslicer : place libre pour la barre, largeur d'une flèche et défilement maximal (0 = tout tient)
GLCanvas3D::ApsDefil GLCanvas3D::aps_defil() const
{
    // Barre courte et centrée : 60 % de la vue au plus, le reste des outils se voit avec les flèches
    ApsDefil    d;
    const float vue    = get_canvas_size().get_width();
    const float barre  = get_top_toolbar_width();
    const float largeur = std::min(std::max(0.6f * vue, 12.f * get_top_toolbar_height()), vue - 2.f * get_collapse_toolbar_width());
    d.gauche = 0.5f * (vue - largeur);
    d.droite = d.gauche + largeur;
    if (m_canvas_type == ECanvasType::CanvasView3D && m_main_toolbar.is_enabled() && barre > d.droite - d.gauche) {
        d.fleche = 0.6f * get_top_toolbar_height();
        d.maxi   = std::max(0.f, barre - (d.droite - d.gauche - 2.f * d.fleche));

        // Seulement des outils entiers entre les flèches : celui qui serait coupé attend la page suivante
        std::vector<std::pair<float, float>> outils;
        float x = 0.f;
        m_main_toolbar.aps_places(outils, x);
        x += m_main_toolbar.get_width() + get_separator_toolbar_width(true);
        m_gizmos.aps_places(outils, x);
        x += m_gizmos.get_scaled_total_width() + get_separator_toolbar_width(false);
        m_assemble_view_toolbar.aps_places(outils, x);
        const float place = d.droite - d.gauche - 2.f * d.fleche, position = std::clamp(m_aps_defil, 0.f, d.maxi);
        const float bord  = 0.06f * get_top_toolbar_height();
        d.debut     = d.gauche + d.fleche;
        d.fin       = d.droite - d.fleche;
        d.suivant   = d.maxi;
        d.precedent = 0.f;
        d.cran_suivant   = d.maxi;
        for (const auto& [debut, fin] : outils) { // un outil de plus ou de moins, pour la molette
            const float cran = std::clamp(debut - bord, 0.f, d.maxi);
            if (cran < position - 0.5f) d.cran_precedent = cran;
            if (cran > position + 0.5f) { d.cran_suivant = cran; break; }
        }
        const float origine = d.debut - position;
        for (const auto& [debut, fin] : outils) {
            if (debut < position - 0.5f) { // caché ou coupé à gauche
                d.debut     = std::max(d.debut, origine + fin + bord);
                d.precedent = std::max(0.f, fin + bord - place);
            } else if (fin > position + place + 0.5f) { // caché ou coupé à droite
                d.fin     = std::min(d.fin, origine + debut - bord);
                d.suivant = std::clamp(debut - bord, 0.f, d.maxi);
                break;
            }
        }
    }
    return d;
}

// APslicer : une flèche discrète de chaque côté ; au bout de la barre, on repart de l'autre côté
void GLCanvas3D::aps_fleches_barre()
{
    const ApsDefil d = aps_defil();
    if (d.maxi <= 0.f) {
        m_aps_defil = 0.f;
        return;
    }
    m_aps_defil = std::clamp(m_aps_defil, 0.f, d.maxi);
    const float  h    = get_top_toolbar_height();
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(0.f, 0.f));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, 0.f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowMinSize, ImVec2(1.f, 1.f));
    for (const bool vers_droite : {false, true}) {
        // Le fond de la flèche va jusqu'au premier outil entier
        const float cadre = vers_droite ? d.droite - d.fin : d.debut - d.gauche;
        ImGui::SetNextWindowPos(ImVec2(vers_droite ? d.fin : d.gauche, 0.f), ImGuiCond_Always);
        ImGui::SetNextWindowSize(ImVec2(cadre, h), ImGuiCond_Always);
        ImGui::PushStyleColor(ImGuiCol_WindowBg, ImVec4(0.f, 0.f, 0.f, 0.f));
        ImGui::Begin(vers_droite ? "##aps_barre_suite" : "##aps_barre_debut", nullptr,
                     ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoFocusOnAppearing);
        if (ImGui::InvisibleButton("##fleche", ImVec2(cadre, h))) {
            if (vers_droite)
                m_aps_defil = m_aps_defil >= d.maxi - 1.f ? 0.f : d.suivant;
            else
                m_aps_defil = m_aps_defil <= 1.f ? d.maxi : d.precedent;
            // Le GL de cette image est déjà décidé : redessiner juste après, sans attendre un mouvement de souris
            m_canvas->CallAfter([this]() { set_as_dirty(); request_extra_frame(); wxWakeUpIdle(); });
        }
        const ImVec2 p     = ImGui::GetWindowPos();
        ImGui::GetWindowDrawList()->AddRectFilled(p, ImVec2(p.x + cadre, p.y + h), m_is_dark ? IM_COL32(46, 46, 49, 240) : IM_COL32(250, 250, 250, 240),
                                                  0.2f * h, vers_droite ? ImDrawFlags_RoundCornersBottomRight : ImDrawFlags_RoundCornersBottomLeft);
        const float  cx    = vers_droite ? p.x + cadre - 0.5f * d.fleche : p.x + 0.5f * d.fleche, cy = p.y + 0.5f * h, t = 0.22f * d.fleche;
        const float  sens  = vers_droite ? 1.f : -1.f;
        const ImU32  trait = ImGui::IsItemHovered() ? IM_COL32(int(::aptheme::rf() * 255), int(::aptheme::gf() * 255), int(::aptheme::bf() * 255), 255) : (m_is_dark ? IM_COL32(220, 220, 220, 200) : IM_COL32(60, 66, 70, 200));
        const ImVec2 pts[3] = {ImVec2(cx - sens * 0.5f * t, cy - t), ImVec2(cx + sens * 0.5f * t, cy), ImVec2(cx - sens * 0.5f * t, cy + t)};
        ImGui::GetWindowDrawList()->AddPolyline(pts, 3, trait, 0, std::max(1.5f, 0.09f * d.fleche));
        ImGui::End();
        ImGui::PopStyleColor();
    }
    ImGui::PopStyleVar(4);
}

\2"""),
        (re.compile(r'(int GLCanvas3D::get_main_toolbar_offset\(\) const\n\{\n)(?!    // APslicer)'),
         r'\1    // APslicer : barre qui défile\n'
         r'    if (const ApsDefil d = aps_defil(); d.maxi > 0.f)\n'
         r'        return int(d.gauche + d.fleche - std::clamp(m_aps_defil, 0.f, d.maxi));\n'),
        ('    _render_paint_toolbar();\n\n    // The options window of a pressed toolbar item', '    _render_paint_toolbar();\n    aps_fleches_barre(); // APslicer\n\n    // The options window of a pressed toolbar item'),
        ('                               m_gizmos.get_overlay_state_hash() })\n        boost::hash_combine(hash, state_hash);\n',
         '                               m_gizmos.get_overlay_state_hash(),\n                               size_t(get_main_toolbar_offset() + (1 << 20)) }) // APslicer : barre qui défile\n        boost::hash_combine(hash, state_hash);\n'),
    ])


def appliquer_clic_droit_objet(patch):
    # Clic droit sur un ou plusieurs objets : orienter, ranger, tout sélectionner ; sur plusieurs, aussi copier, coller, cloner.
    commun = (r'    append_menu_item(MENU, wxID_ANY, _L("Auto orient"), "",\n'
              r'        [](wxCommandEvent&) { plater()->set_prepare_state(Job::PREPARE_STATE_DEFAULT); plater()->orient(); }, "", nullptr,\n'
              r'        []() { return plater()->can_arrange(); }, m_parent);\n'
              r'    append_menu_item(MENU, wxID_ANY, _L("Arrange"), "",\n'
              r'        [](wxCommandEvent&) { plater()->set_prepare_state(Job::PREPARE_STATE_DEFAULT); plater()->arrange(); }, "", nullptr,\n'
              r'        []() { return plater()->can_arrange(); }, m_parent);\n'
              r'    append_menu_item(MENU, wxID_ANY, _L("Select All"), "",\n'
              r'        [](wxCommandEvent&) { plater()->select_all(); }, "", nullptr, []() { return true; }, m_parent);\n')
    patch('src/slic3r/GUI/GUI_Factories.cpp', [
        (re.compile(r'(    append_menu_item_align_distribute\(&m_object_menu\);\n)(?!    // APslicer)'),
         r'\1    // APslicer : orienter, ranger, tout sélectionner\n' + commun.replace('MENU', '&m_object_menu')),
        (re.compile(r'(            index\+\+;\n        \}\n)(        append_menu_item_center\(menu\);\n)'),
         r'\1        append_menu_items_copy_paste(menu); // APslicer\n        append_menu_item_clone(menu);\n        menu->AppendSeparator();\n\2'),
        (re.compile(r'(        append_menu_items_convert_unit\(transform_menu\);\n        append_menu_item_align_distribute\(menu\);\n)(?!        // APslicer)'),
         r'\1' + re.sub(r'(?m)^', '    ', r'    // APslicer : orienter, ranger, tout sélectionner' + '\n' + commun.replace('MENU', 'menu').replace(r'\n', '\n')).rstrip(' ')),
    ])


def appliquer_retours_3_3_5(patch):
    # Barre d'outils qui défile : les icônes restent entre les deux flèches, rien ne dépasse derrière
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'(void GLCanvas3D::_render_overlay_toolbars\(\)\n\{\n    glsafe\(::glDisable\(GL_DEPTH_TEST\)\);\n\n)(?!    // APslicer)'),
         r'\1    // APslicer : dessin limité à la place entre les deux flèches\n'
         r'    const ApsDefil defil  = aps_defil();\n'
         r'    const auto     limite = [this, &defil](bool actif) {\n'
         r'        if (defil.maxi <= 0.f) return;\n'
         r'        if (actif) {\n'
         r'            glsafe(::glEnable(GL_SCISSOR_TEST));\n'
         r'            glsafe(::glScissor(int(defil.debut), 0, int(defil.fin - defil.debut), get_canvas_size().get_height()));\n'
         r'        } else\n'
         r'            glsafe(::glDisable(GL_SCISSOR_TEST));\n'
         r'    };\n'
         r'    limite(true);\n'),
        ('    _render_main_toolbar();\n    _render_collapse_toolbar();\n    _render_assemble_view_toolbar();\n',
         '    _render_main_toolbar();\n    limite(false);\n    _render_collapse_toolbar();\n    limite(true);\n    _render_assemble_view_toolbar();\n'),
        ('    _render_gizmos_overlay();\n\n    if (m_layers_editing.last_object_id', '    _render_gizmos_overlay();\n    limite(false);\n\n    if (m_layers_editing.last_object_id'),
    ])
    # Accueil : trois raccourcis de plus (imprimantes, filaments, modèles 3D)
    patch('src/slic3r/GUI/WebViewDialog.cpp', [
        (re.compile(r'(        \{"show_in_folder", _u8L\("Show in folder"\)\},\n)(?!        \{"aps_imprimantes")'),
         r'\1        {"aps_imprimantes", _u8L("Printers")}, // APslicer : raccourcis de l accueil\n'
         r'        {"aps_imprimantes_aide", _u8L("Add another printer (brand and model)")},\n'
         r'        {"aps_filaments", _u8L("Filaments")},\n'
         r'        {"aps_filaments_aide", _u8L("Add other filaments (brands and types)")},\n'
         r'        {"aps_modeles", _u8L("3D Models")},\n'
         r'        {"aps_modeles_aide", _u8L("Download Models")},\n'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(            else if \(command_str\.compare\("homepage_openproject"\) == 0\) \{\n                this->request_open_project\(\{\}\);\n            \}\n)(?!            // APslicer)'),
         r'\1            // APslicer : raccourcis de l accueil\n'
         r'            else if (command_str.compare("aps_accueil_imprimantes") == 0) {\n'
         r'                CallAfter([this] { run_wizard(RunReason::RR_USER, StartPage::SP_PRINTERS); });\n'
         r'            }\n'
         r'            else if (command_str.compare("aps_accueil_filaments") == 0) {\n'
         r'                CallAfter([this] { run_wizard(RunReason::RR_USER, StartPage::SP_FILAMENTS); });\n'
         r'            }\n'
         r'            else if (command_str.compare("aps_accueil_modeles") == 0) {\n'
         r'                CallAfter([this] { if (mainframe != nullptr) mainframe->select_tab(wxString("apslicer_models")); });\n'
         r'            }\n'),
    ])
    patch('resources/web/homepage/index.html', [
        (re.compile(r'(				<div class="TextS1" data-i18n="open_project">Open Project</div>\n				<div class="MenuDesc">3mf</div>\n			</div>\n		</div>)[ \t]*\n(?!		<!-- APslicer)'),
         r"""\1
		<!-- APslicer : raccourcis -->
		<div class="MenuItem" onClick="ApsRaccourci('imprimantes')">
			<div class="MenuIcon"><span class="ApsIcone ApsImprimantes"></span></div>
			<div>
				<div class="TextS1" data-i18n="aps_imprimantes">Printers</div>
				<div class="MenuDesc" data-i18n="aps_imprimantes_aide">Add another printer (brand and model)</div>
			</div>
		</div>
		<div class="MenuItem" onClick="ApsRaccourci('filaments')">
			<div class="MenuIcon"><span class="ApsIcone ApsFilaments"></span></div>
			<div>
				<div class="TextS1" data-i18n="aps_filaments">Filaments</div>
				<div class="MenuDesc" data-i18n="aps_filaments_aide">Add other filaments (brands and types)</div>
			</div>
		</div>
		<div class="MenuItem" onClick="ApsRaccourci('modeles')">
			<div class="MenuIcon"><span class="ApsIcone ApsModeles"></span></div>
			<div>
				<div class="TextS1" data-i18n="aps_modeles">3D Models</div>
				<div class="MenuDesc" data-i18n="aps_modeles_aide">Download Models</div>
			</div>
		</div>
"""),
    ])
    patch('resources/web/homepage/js/home.js', [
        (re.compile(r'\A(?![\s\S]*function ApsRaccourci)([\s\S]*?)(function OnOpenRecentFile\( strPath \)\n)'),
         r"""\1// APslicer : raccourcis de l'accueil (imprimantes, filaments, modèles 3D)
function ApsRaccourci( nom )
{
	SendWXMessage( JSON.stringify({ sequence_id: Math.round(new Date() / 1000), command: "aps_accueil_" + nom }) );
}

\2"""),
    ])
    def masque(dessin):
        return ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='%23000' "
                "stroke-width='.8' stroke-linecap='round' stroke-linejoin='round'%3E" + dessin + "%3C/svg%3E\")")
    dessins = {
        'ApsImprimantes': "%3Cpath d='M3.500 17.500v-15h13v15M1.500 17.500h17M3.500 6.500h13M8 4.500h4v4l-2 2-2-2zM6.500 14.500h7'/%3E",
        'ApsFilaments': "%3Ccircle cx='9.500' cy='10' r='7.500'/%3E%3Ccircle cx='9.500' cy='10' r='4.800'/%3E%3Ccircle cx='9.500' cy='10' r='1.500'/%3E%3Cpath d='M17 10v7.500h2'/%3E",
        'ApsModeles': "%3Ccircle cx='5' cy='5' r='3.300'/%3E%3Crect x='11.500' y='1.700' width='6.600' height='6.600'/%3E%3Cpath d='M5 11.500l3.500 6.500h-7zM14.800 11.300l3.300 1.700v3.500l-3.300 1.700-3.300-1.700v-3.500zM11.500 13l3.300 1.700 3.300-1.700M14.800 14.700v3.500'/%3E",
    }
    regles = '\n/* APslicer : raccourcis de l accueil, sur plusieurs lignes si la fenêtre est étroite */\n' \
             '#MenuArea { height: auto; flex: 0 0 auto; flex-wrap: wrap; gap: 16px; padding: 20px 0; }\n' \
             '#MenuArea .MenuItem { margin-right: 0; padding-right: 14px; box-sizing: border-box; width: 277px; }\n' \
             '.ApsIcone { display: block; width: 56px; height: 56px; background-color: var(--main-color); }\n' + \
             ''.join(f'.{n} {{ -webkit-mask: {masque(d)} center/86% no-repeat; mask: {masque(d)} center/86% no-repeat; }}\n' for n, d in dessins.items())
    patch('resources/web/homepage/css/home.css', [
        (re.compile(r'\A(?![\s\S]*ApsIcone)([\s\S]*?)(\n\.MenuDesc\n\{)'), lambda m: m.group(1) + regles + m.group(2)),
    ])


def appliquer_retours_3_3_6(patch):
    # Outils au-dessus du plateau : toujours la même taille (85 %), et ceux qui sont cachés derrière les flèches ne se cliquent pas
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'    const std::string& auto_val = app_config->get\("toolkit_size"\);\n\n    if \(auto_val\.empty\(\)\)\n        return icon_sc \* aps_tactile;\n[\s\S]*?    return 0\.01f \* int_val \* icon_sc \* aps_tactile;\n'),
         r'    // APslicer : taille fixe ; ce qui ne tient pas se voit avec les flèches\n    (void) is_limited;\n    return 0.85f * icon_sc * aps_tactile;\n'),
        (re.compile(r'(void GUI_App::set_auto_toolbar_icon_scale\(float scale\) const\n\{\n)[\s\S]*?\n\}\n'),
         r'\1    (void) scale; // APslicer : la barre défile au lieu de rétrécir\n}\n'),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        (re.compile(r'(    ApsDefil aps_defil\(\) const;\n)(?!    bool     aps_hors_barre)'),
         r'\1    bool     aps_hors_barre(double x) const { const ApsDefil d = aps_defil(); return d.maxi > 0.f && (x < d.debut || x > d.fin); }\n'),
        (re.compile(r'(    bool     aps_hors_barre\([^\n]+\n)(?!    bool     aps_barre_repli)'),
         r'\1    bool     aps_barre_repli(const GLToolbar* barre) const { return barre == &collapse_toolbar(); }\n'),
    ])
    patch('src/slic3r/GUI/GLToolbar.cpp', [
        (re.compile(r'(int GLToolbar::contains_mouse_horizontal\(const Vec2d& mouse_pos, const GLCanvas3D& parent\) const\n\{\n)(?!    if \(parent\.aps_hors)'),
         r'\1    if (parent.aps_hors_barre(mouse_pos.x()) && !parent.aps_barre_repli(this)) return -1; // APslicer : outil caché derrière une flèche\n'),
    ])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        ('    if (! m_enabled)\n        return Undefined;\n\n    float icons_size = m_layout.scaled_icons_size();\n    float border     = m_layout.scaled_border();\n\n    //BBS: GUI refactor: GLToolbar&&Gizmo adjust\n',
         '    if (! m_enabled || m_parent.aps_hors_barre(mouse_pos.x())) // APslicer : outil caché derrière une flèche\n        return Undefined;\n\n    float icons_size = m_layout.scaled_icons_size();\n    float border     = m_layout.scaled_border();\n\n    //BBS: GUI refactor: GLToolbar&&Gizmo adjust\n'),
    ])
    # Pages de réglages : la valeur est plus près de son nom (colonne à la largeur du plus long nom de la page, 36 em au plus ;
    # un nom plus long passe sur deux lignes), et des pointillés discrets relient le nom à la valeur.
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'(    auto& group = m_optgroups\[i\];\n)(    if \(!group->activate\(throw_if_canceled\)\))'),
         r"""\1    // APslicer : colonne des noms à la largeur utile de la page (la même pour tous ses groupes)
    if (group->custom_ctrl == nullptr && group->label_width == 52) {
        const int  em = std::max(1, em_unit(m_parent));
        wxClientDC dc(m_parent);
        dc.SetFont(Label::Body_14);
        int large = 20;
        for (const auto& g : m_optgroups)
            for (const Line& l : g->get_lines()) {
                const int w = (dc.GetTextExtent(l.label).GetWidth() + em - 1) / em + 3;
                if (w <= 36) large = std::max(large, w);
            }
        group->label_width = large;
    }
\2"""),
    ])
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        (re.compile(r'(        h_pos = draw_text\(dc, wxPoint\(h_pos, v_pos\), label [^\n]*is_url_string, true\);\n)(?!        // APslicer)'),
         r'\1'
         '        // APslicer : pointillés du nom jusqu à la valeur, pour suivre la ligne des yeux\n'
         '        if (const int debut = rect_label.GetRight() + ctrl->m_em_unit, fin = h_pos - ctrl->m_em_unit; fin - debut > 2 * ctrl->m_em_unit) {\n'
         '            dc.SetPen(*wxTRANSPARENT_PEN);\n'
         '            dc.SetBrush(wxBrush(wxGetApp().dark_mode() ? wxColour(86, 86, 92) : wxColour(200, 200, 200)));\n'
         '            const int pas = std::max(5, ctrl->m_em_unit * 7 / 10), pt = std::max(1, ctrl->m_em_unit / 8);\n'
         '            for (int x = fin - (fin - debut) / pas * pas; x <= fin; x += pas)\n'
         '                dc.DrawRectangle(x, v_pos + height / 2 + ctrl->m_em_unit / 3, pt, pt);\n'
         '        }\n'),
    ])
    # Listes de choix : assez larges pour leur plus long choix
    patch('src/slic3r/GUI/Field.cpp', [
        (re.compile(r'(                    temp->Append\(_\(el\)\);\n                \}\n                \+\+i;\n            \}\n		\}\n)(?!        // APslicer)'),
         r"""\1        // APslicer : liste assez large pour son plus long choix (28 em au plus)
        if (m_opt.width < 0) {
            int large = 0;
            for (unsigned int k = 0; k < temp->GetCount(); ++k)
                large = std::max(large, temp->GetTextExtent(temp->GetString(k)).GetWidth() + 5 * m_em_unit);
            if (large > size.GetWidth()) {
                size.SetWidth(std::min(large, 28 * m_em_unit));
                temp->SetMinSize(wxSize(size.GetWidth(), temp->GetMinSize().GetHeight()));
                temp->SetSize(wxSize(size.GetWidth(), temp->GetSize().GetHeight()));
            }
        }
"""),
    ])
    # Liste des imprimantes : la même image qu'en haut, aussi pour une imprimante d'origine (son nom y est celui du modèle)
    # ou modifiée (image de l'imprimante dont elle vient) — voir APslicerListeImprimantes.hpp.
    # Peser ma bobine : bouton à côté de « Filament restant sur la bobine »
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerBobine\.hpp")([\s\S]*?#include "OG_CustomCtrl\.hpp"\n)'), r'\1#include "APslicerBobine.hpp"\n#include <wx/dcclient.h>\n'),
        ('        optgroup->append_single_option_line("filament_remaining_weight"); // APslicer\n',
         '        { // APslicer : filament restant, avec le bouton « Peser ma bobine »\n'
         '            Line bobine = optgroup->create_single_option_line("filament_remaining_weight");\n'
         '            bobine.append_widget(apslicer_bouton_bobine);\n'
         '            optgroup->append_line(bobine);\n'
         '        }\n'),
    ])
    patch('src/slic3r/GUI/OptionsGroup.cpp', [
        ('        if (line.get_extra_widgets().size() == 1 && !staticbox) {\n',
         '        // APslicer : le bouton « Peser ma bobine » se met à côté de la valeur, pas sous le groupe\n'
         '        const bool aps_a_cote = custom_ctrl != nullptr && option_set.front().opt.opt_key == "filament_remaining_weight";\n'
         '        if (line.get_extra_widgets().size() == 1 && !staticbox && !aps_a_cote) {\n'),
    ])
    # Bouton « i » entre Rétablir et Calibration : demander une imprimante, une idée, signaler un problème (page GitHub)
    patch('src/slic3r/GUI/BBLTopbar.cpp', [
        ('    ID_APSL_PREFS, // APslicer : bouton Paramètres\n', '    ID_APSL_PREFS, // APslicer : bouton Paramètres et demandes\n    ID_APSL_DEMANDE,\n'),
        (re.compile(r'(    m_redo_item->SetDisabledBitmap\(redo_inactive_bitmap\);\n)(?!\n    // APslicer)'),
         r'\1\n    // APslicer : demandes et problèmes\n    this->AddSpacer(FromDIP(10));\n'
         r'    this->AddTool(ID_APSL_DEMANDE, "", create_scaled_bitmap("topbar_aps_info", nullptr, TOPBAR_ICON_SIZE),\n'
         r'                  _L("Ask for a printer, suggest an idea or report a problem"));\n'),
        (re.compile(r'(    this->Bind\(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, \[\]\(wxAuiToolBarEvent&\) \{ wxGetApp\(\)\.open_preferences\(\); \}, ID_APSL_PREFS\);[^\n]*\n)(?!    this->Bind\(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, \[\]\(wxAuiToolBarEvent&\) \{ // APslicer)'),
         r'\1    this->Bind(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, [](wxAuiToolBarEvent&) { // APslicer\n'
         r'        wxLaunchDefaultBrowser("https://github.com/AntPlayer0/APslicer/issues/new/choose", wxBROWSER_NEW_WINDOW); }, ID_APSL_DEMANDE);\n'),
        (re.compile(r'(        apsl->SetBitmap\(create_scaled_bitmap\("settings", this, TOPBAR_ICON_SIZE\)\);\n)(?!    if \(wxAuiToolBarItem\* demande)'),
         r'\1    if (wxAuiToolBarItem* demande = this->FindTool(ID_APSL_DEMANDE)) // APslicer\n'
         r'        demande->SetBitmap(create_scaled_bitmap("topbar_aps_info", this, TOPBAR_ICON_SIZE));\n'),
    ])
    # Onglet « Communauté » (à venir), à côté de « Modèles »
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(#include "APslicerModels\.hpp"\n)(?!#include "APslicerCommunaute\.hpp")'), r'\1#include "APslicerCommunaute.hpp"\n'),
        (re.compile(r'(        m_tabpanel->AddPage\("apslicer_models", models_page, _L\("Models"\), "tab_aps_modeles"\);\n)(?!        auto\* communaute)'),
         r'\1        auto* communaute = new LazyPage<CommunautePanel>(m_tabpanel, "apslicer_communaute", 62);\n'
         r'        m_lazy_pages.push_back(communaute);\n'
         r'        m_tabpanel->AddPage("apslicer_communaute", communaute, _L_CONTEXT("Community", "Main tab"), "tab_aps_communaute");\n'),
    ])
    patch('localization/i18n/list.txt', [
        (re.compile(r'(src/slic3r/GUI/APslicerMods\.hpp\n)(?!src/slic3r/GUI/APslicerBobine)'), r'\1src/slic3r/GUI/APslicerBobine.hpp\nsrc/slic3r/GUI/APslicerCommunaute.hpp\n'),
    ])


def appliquer_securite_fichiers(patch):
    # Un projet 3MF peut contenir un « script de post-traitement » : une commande lancée sur le PC à l'export du G-code
    # (même famille que la faille CVE-2023-47268 de PrusaSlicer). Elle est retirée du projet, sauf accord explicite.
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(\n)(                        auto choise = wxGetApp\(\)\.app_config->get\("no_warn_when_modified_gcodes"\);\n)'),
         lambda m: m.group(0) if 'aps_scripts' in m.string else m.group(1) + r"""                        // APslicer : commande cachée dans le projet (script de post-traitement)
                        {
                            std::set<std::string> aps_scripts;
                            auto relever = [&aps_scripts](DynamicPrintConfig& c, bool vider) {
                                if (auto* o = c.option<ConfigOptionStrings>("post_process")) {
                                    for (const std::string& v : o->values)
                                        if (!v.empty()) aps_scripts.insert(v);
                                    if (vider) o->values.clear();
                                }
                            };
                            relever(config, false);
                            for (Preset& pr : preset_bundle->prints)
                                if (pr.is_project_embedded) relever(pr.config, false);
                            if (!aps_scripts.empty()) {
                                std::string liste;
                                for (const std::string& v : aps_scripts) liste += v.substr(0, 300) + "\n";
                                MessageDialog dlg(q, format_wxstr(_L("Security warning: this file wants to run a program on your computer when you export the G-code:\n\n%1%\nA 3D model never needs this. Keep it only if you wrote this command yourself. Keep it?"), from_u8(liste)),
                                                  _L("Suspicious file"), wxICON_WARNING | wxYES_NO | wxNO_DEFAULT);
                                if (dlg.ShowModal() != wxID_YES) {
                                    relever(config, true);
                                    for (Preset& pr : preset_bundle->prints)
                                        if (pr.is_project_embedded) relever(pr.config, true);
                                }
                            }
                        }

""" + m.group(2)),
    ])


def appliquer_securite_archives(patch):
    # Archive piégée (« bombe » : quelques Ko qui se déplient en dizaines de Go) : refusée partout, avec un message clair.
    patch('src/libslic3r/miniz_extension.hpp', [
        (re.compile(r'(?<!is_zip_bomb\(mz_zip_archive \*zip\);\n)(bool open_zip_reader\(mz_zip_archive \*zip, const std::string &fname_utf8\);\n)'),
         r"""// APslicer: true when the entries expand to an amount no real project reaches, relative to the archive size.
bool is_zip_bomb(mz_zip_archive *zip);
\1"""),
        (re.compile(r'(bool close_zip_writer\(mz_zip_archive \*zip\);\n)(?!bool is_zip_bomb_file)'),
         r'\1bool is_zip_bomb_file(const std::string &fname_utf8);\n'),
    ])
    patch('src/libslic3r/miniz_extension.cpp', [
        (re.compile(r'\nbool open_zip_reader\(mz_zip_archive \*zip, const std::string &fname\)\n\{\n    return open_zip\(zip, fname\.c_str\(\), true\);\n\}\n'),
         r"""
// APslicer: real projects expand about 5 to 20 times. Deflate tops out near 1000, which only padding reaches.
bool is_zip_bomb(mz_zip_archive *zip)
{
    constexpr mz_uint64 always_allowed = mz_uint64(1) << 30;
    constexpr mz_uint64 max_ratio      = 150;
    const mz_uint64     limit          = std::max(always_allowed, max_ratio * mz_zip_get_archive_size(zip));
    mz_uint64           total          = 0;
    for (mz_uint i = 0; i < mz_zip_reader_get_num_files(zip); ++i) {
        mz_zip_archive_file_stat stat;
        if (!mz_zip_reader_file_stat(zip, i, &stat))
            continue;
        if (stat.m_uncomp_size > limit - total)
            return true;
        total += stat.m_uncomp_size;
    }
    return false;
}

bool open_zip_reader(mz_zip_archive *zip, const std::string &fname)
{
    if (!open_zip(zip, fname.c_str(), true))
        return false;
    if (is_zip_bomb(zip)) {
        BOOST_LOG_TRIVIAL(error) << "Refusing an archive that expands abnormally: " << fname;
        close_zip(zip, true);
        zip->m_last_error = MZ_ZIP_FILE_TOO_LARGE;
        return false;
    }
    return true;
}

bool is_zip_bomb_file(const std::string &fname)
{
    mz_zip_archive zip;
    mz_zip_zero_struct(&zip);
    if (!open_zip(&zip, fname.c_str(), true))
        return false;
    const bool bomb = is_zip_bomb(&zip);
    close_zip(&zip, true);
    return bomb;
}
"""),
        (re.compile(r'\A(?!#include <algorithm>\n)'), '#include <algorithm>\n'),
    ])
    # Coordonnées impossibles (infini, « pas un nombre ») dans un STL, OBJ, 3MF… : elles font planter la découpe
    patch('src/libslic3r/Model.cpp', [
        (re.compile(r'(\n)((?:// [^\n]*\n)*Model Model::read_from_step\()'),
         lambda m: m.group(0) if 'check_finite_geometry' in m.string else m.group(1) + r"""// APslicer: infinite or NaN coordinates come only from damaged or crafted files, and break slicing.
static void check_finite_geometry(const Model &model)
{
    for (const ModelObject *object : model.objects)
        for (const ModelVolume *volume : object->volumes)
            for (const stl_vertex &vertex : volume->mesh().its.vertices)
                if (!std::isfinite(vertex.x()) || !std::isfinite(vertex.y()) || !std::isfinite(vertex.z()))
                    throw Slic3r::RuntimeError(_L("The file format is incompatible and cannot be parsed."));
}

""" + m.group(2)),
        (re.compile(r'(?<!check_finite_geometry\(model\);\n\n)(    for \(ModelObject \*o : model\.objects\)\n        o->input_file = input_file;\n)'),
         r'    check_finite_geometry(model);\n\n\1'),
        (re.compile(r'(?<!check_finite_geometry\(model\);\n\n)(    for \(ModelObject \*o : model\.objects\) \{\n//        if \(boost::algorithm::iends_with\(input_file, "\.zip\.amf"\)\))'),
         r'    check_finite_geometry(model);\n\n\1'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(    if \(input_files\.empty\(\)\)\n        return std::vector<size_t>\(\);\n)(?!\n    // APslicer : archive piégée)'),
         r"""\1
    // APslicer : archive piégée, refusée avant toute lecture
    for (const fs::path& file : input_files) {
        const std::string nom = file.string();
        if ((boost::algorithm::iends_with(nom, ".3mf") || boost::algorithm::iends_with(nom, ".amf")) && is_zip_bomb_file(nom)) {
            MessageDialog(q, format_wxstr(_L("%1% was not opened: this file is a trap that would fill the memory of your computer. Delete it and download the model from another source."),
                                          from_path(file.filename())),
                          _L("Suspicious file"), wxICON_WARNING | wxOK).ShowModal();
            return empty_result;
        }
    }
"""),
    ])


def appliquer_confiance(patch):
    # Imprimante aux réglages non confirmés : un message, une fois par modèle (APslicerConfiance.hpp)
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(#include "APslicerSupprimer\.hpp"\n)(?!#include "APslicerConfiance)'), r'\1#include "APslicerConfiance.hpp"\n'),
        (re.compile(r'(void Sidebar::update_all_preset_comboboxes\(bool update_filament_combos\)\n\{\n    PresetBundle &preset_bundle = \*wxGetApp\(\)\.preset_bundle;\n)(?!    apslicer_avertir)'),
         r'\1    apslicer_avertir_non_verifiee(preset_bundle.printers.get_edited_preset().config);\n'),
    ])
    # Très grandes machines (delta de 2 m) : la hauteur maximale par tête était limitée à 1 m et bloquait la découpe
    patch('src/libslic3r/PrintConfig.cpp', [
        (re.compile(r'(this->add\("extruder_printable_height", coFloats\);(?:\n    def->[^\n]*){4}\n    def->max      = )1000;'), r'\g<1>10000;'),
        # Creality K2 : 30 mm chez le fabricant ; 0 = non utilisé
        (re.compile(r'(this->add\("retraction_distances_when_cut",coFloats\);(?:\n    def->[^\n]*){3}\n    def->min = )10;\n    def->max = 18;'), r'\g<1>0;\n    def->max = 100;'),
    ])


def appliquer_sans_plateau(patch):
    # Un G-code de départ qui coupe le plateau (« M140 S0 ») désigne une machine sans plateau chauffant : le slicer ne le
    # rallume plus à la 2e couche. Sous Klipper, cette demande arrêtait l'impression.
    patch('src/libslic3r/GCode.hpp', [
        (re.compile(r'(\n    bool +m_second_layer_things_done[^\n]*\n)(?!    // APslicer: the start)'),
         r'\1    // APslicer: the start G-code turns the bed off (M140 S0): the machine has no heated bed.\n    bool m_bed_off_by_start_gcode{ false };\n'),
    ])
    patch('src/libslic3r/GCode.cpp', [
        (re.compile(r'(initial_extruder_id\);\n)(    if \(print\.config\(\)\.gcode_flavor != gcfKlipper\) \{\n        // Set bed temperature if)'),
         r"""\1    // APslicer: a start G-code that turns the bed off ("M140 S0") belongs to a printer without a heated bed, Klipper included.
    int start_bed_temp = -1;
    m_bed_off_by_start_gcode = custom_gcode_sets_temperature(machine_start_gcode, 140, 190, false, start_bed_temp) && start_bed_temp == 0;
\2"""),
        (re.compile(r'(std::string set_temp_gcode = m_writer\.set_bed_temperature\(bed_temp, wait\);\n    if \(! temp_set_by_gcode)\)'), r'\1 && ! m_bed_off_by_start_gcode)'),
        (re.compile(r'(\n        )(gcode \+= m_writer\.set_bed_temperature\(bed_temp\);\n        // Mark the temperature)'),
         r'\1if (! m_bed_off_by_start_gcode)\1    \2'),
    ])


def appliquer_accessibilite(patch):
    # Dyslexie, vue, daltonisme : réglages appliqués tout de suite (APslicerTheme.hpp)
    patch('src/slic3r/GUI/Widgets/Label.cpp', [
        (re.compile(r'(        face = "NanumGothic";\n    \}\n)(?!\n    // APslicer : police)'),
         r"""\1
    // APslicer : police et taille choisies dans Accessibilité
    if (*::aptheme::police_nom() != 0)
        face = ::aptheme::police_nom();
    size = (size * ::aptheme::accessibilite().taille + 50) / 100;
"""),
        (re.compile(r'(void Label::initSysFont\(\)\n\{\n)(?!    static bool polices)'), r'\1    static bool polices_chargees = false; // APslicer : rappelée quand la police change\n'),
        ('    bool load_fonts = true;\n#ifdef __linux__\n    load_fonts = !fc', '    bool load_fonts = !polices_chargees;\n#ifdef __linux__\n    load_fonts = load_fonts && (!fc'),
        (re.compile(r'(load_fonts = load_fonts && \([^;]*fc_font_available\("Sarabun"\));'), r'\1 || !fc_font_available("APslicer Lecture"));'),
        (re.compile(r'(        wxFont::AddPrivateFont\(wxString::FromUTF8\(resource_path \+ "/fonts/Sarabun-SemiBold\.ttf"\)\);\n)(?!        for)'),
         r"""\1        for (const char* f : {"APslicer_Lecture_Regular", "APslicer_Lecture_Bold", "AtkinsonHyperlegibleNext_Regular", "AtkinsonHyperlegibleNext_Bold"})
            wxFont::AddPrivateFont(wxString::FromUTF8(resource_path + "/fonts/" + f + ".ttf"));
"""),
        (re.compile(r'(#endif\n)(    Head_48 = )'), r'\1    polices_chargees = true;\n\2'),
    ])
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        (re.compile(r'inline wxColour darkModeColorFor2\(wxColour const &color\)\n\{\n(    // APslicer texte et fond)'),
         r"""static wxColour couleur_du_mode(wxColour const &color);

// APslicer : contraste renforcé et daltonisme, par-dessus les couleurs du mode
inline wxColour darkModeColorFor2(wxColour const &color) { return ::aptheme::couleur_accessible(couleur_du_mode(color), gDarkMode); }

static wxColour couleur_du_mode(wxColour const &color)
{
\1"""),
    ])
    lire = ('::aptheme::set_accessibilite(app_config->get("apslicer_police"), app_config->get("apslicer_taille_texte"),\n'
            '                                      app_config->get_bool("apslicer_contraste"), app_config->get("apslicer_vision"), app_config->get("language"));')
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\n    ::Label::initSysFont\(\);\n(?=\n    // Register wxInspector)(?<!APSL)'),
         '\n    if (app_config != nullptr) // APslicer : accessibilité\n        ' + lire.replace('\\', '\\\\') + '\n    ::Label::initSysFont(); \n'),
        ('"apslicer_bg_color", "apslicer_scene_color"};', '"apslicer_bg_color", "apslicer_scene_color",\n                                                    "apslicer_police", "apslicer_taille_texte", "apslicer_contraste", "apslicer_vision"};'),
        (re.compile(r'(        init_label_colours\(\);\n)(        recreate_GUI\(_L\("Applying the colours"\)\);)'),
         lambda m: m.group(1) + '        // APslicer : police, taille, contraste, daltonisme\n        ' + lire + '\n        ::Label::initSysFont();\n        init_fonts();\n' + m.group(2)),
    ])
    patch('src/slic3r/GUI/ImGuiWrapper.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : police choisie dans Accessibilité)([\s\S]*?)(    default_font = io\.Fonts->AddFontFromFileTTF\()'),
         r"""\1    // APslicer : police choisie dans Accessibilité ; la police d'origine complète les signes absents
    const std::string aps_normale = ::aptheme::police_fichier(false), aps_grasse = ::aptheme::police_fichier(true);
    if (!aps_normale.empty()) {
        font_name_regular    = aps_normale.c_str();
        font_name_bold       = aps_grasse.c_str();
        needs_glyph_fallback = true;
    }
\2"""),
        (re.compile(r'\A(?![\s\S]*APslicer : la police a changé)([\s\S]*?\n)(    if \(m_font_texture == 0\) ?\{?\n)'),
         r"""\1    // APslicer : la police a changé dans les Paramètres
    if (static int vue = 0; vue != ::aptheme::accessibilite().generation) {
        vue = ::aptheme::accessibilite().generation;
        destroy_font();
    }
\2"""),
        (re.compile(r'\A(?![\s\S]*APslicer : taille du texte de la vue 3D)([\s\S]*?)(\n#ifdef _WIN32\n    // Render the text a bit larger)'),
         r"""\1
    // APslicer : taille du texte de la vue 3D
    default_font->Scale *= ::aptheme::accessibilite().taille / 100.f;
    bold_font->Scale *= ::aptheme::accessibilite().taille / 100.f;
\2"""),
    ])
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        (re.compile(r'(    m_viewer\.reset_default_extrusion_roles_colors\(\);\n)(    m_viewer\.load\(std::move\(data\)\);)'),
         r"""\1    // APslicer : aperçu lisible par les daltoniens (clarté différente pour chaque type de ligne, dégradé « cividis »)
    if (!::aptheme::accessibilite().vision.empty()) {
        using R = libvgcode::EGCodeExtrusionRole;
        const std::vector<std::pair<R, libvgcode::Color>> roles = {
            {R::Perimeter, {230, 159, 0}}, {R::ExternalPerimeter, {213, 94, 0}}, {R::OverhangPerimeter, {0, 58, 125}},
            {R::InternalInfill, {86, 180, 233}}, {R::SolidInfill, {204, 121, 167}}, {R::TopSolidInfill, {240, 228, 66}},
            {R::Ironing, {255, 244, 180}}, {R::BridgeInfill, {0, 114, 178}}, {R::InternalBridgeInfill, {120, 150, 215}},
            {R::BottomSurface, {130, 60, 105}}, {R::Skirt, {130, 130, 130}}, {R::Brim, {85, 85, 85}},
            {R::SupportMaterial, {0, 158, 115}}, {R::SupportMaterialInterface, {165, 225, 200}}, {R::SupportTransition, {0, 90, 66}},
            {R::WipeTower, {195, 195, 195}}};
        for (const auto& [role, couleur] : roles)
            m_viewer.set_extrusion_role_color(role, couleur);
        const libvgcode::Palette degrade = {{0, 34, 78}, {18, 53, 112}, {59, 73, 108}, {87, 93, 109}, {112, 113, 115}, {138, 134, 120},
                                            {165, 156, 116}, {195, 179, 105}, {225, 204, 85}, {254, 232, 56}};
        for (int vue = int(libvgcode::EViewType::Speed); vue <= int(libvgcode::EViewType::Jerk); ++vue)
            m_viewer.set_color_range_palette(libvgcode::EViewType(vue), degrade);
    }
\2"""),
    ])
    patch('src/slic3r/GUI/Widgets/WebViewHostDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : accessibilité des pages web)([\s\S]*?"--main-color:"\) \+ ::aptheme::shade\(1\) \+ ";\}";\n|[\s\S]*?\{--main-color:"\) \+ ::aptheme::shade\(1\) \+ ";\}";\n)'),
         r"""\1    // APslicer : accessibilité des pages web. Le navigateur intégré ne voit pas nos polices : elle est jointe à la page.
    if (const std::string fichier = ::aptheme::police_fichier(false); !fichier.empty()) {
        static std::string nom, donnees;
        if (nom != fichier) {
            boost::nowide::ifstream f(resources_dir() + "/fonts/" + fichier, std::ios::binary);
            const std::string octets((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
            donnees = wxBase64Encode(octets.data(), octets.size()).ToStdString();
            nom     = fichier;
        }
        s += "@font-face{font-family:'APslicer Page';src:url(data:font/ttf;base64," + donnees + ");}";
        s += "body,body *{font-family:'APslicer Page',system-ui,sans-serif !important;}";
    }
    if (::aptheme::accessibilite().taille != 100)
        s += "body{zoom:" + std::to_string(::aptheme::accessibilite().taille) + "%;}";
"""),
        (re.compile(r'\A(?![\s\S]*#include <wx/base64\.h>)([\s\S]*?#include "slic3r/GUI/APslicerTheme\.hpp"\n)'),
         r'\1#include <iterator>\n#include <boost/nowide/fstream.hpp>\n#include <wx/base64.h>\n#include "libslic3r/Utils.hpp"\n'),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(?<!accessibilité\n)(    t\.section\(kGeneral, L\("Features"\)\);)'),
         r"""    t.section(kGeneral, L("Accessibility")); // APslicer
    t.choice("apslicer_police", L("Font"),
             {{"", L("Default font")}, {"dyslexie", L("Dyslexia-friendly")}, {"lisible", L("Easier to read")}},
             {L("Dyslexia-friendly: heavier bottoms and more space between the letters. Easier to read: letters and digits that cannot be confused.")});
    t.choice("apslicer_taille_texte", L("Text size"), {{"100", L("Standard size")}, {"110", L("Large")}, {"120", L("Very large")}});
    t.checkbox("apslicer_contraste", L("Stronger contrast"), {L("Pale texts and lines become darker, or lighter in dark mode.")});
    t.choice("apslicer_vision", L("Colour blindness"),
             {{"", L("Default colours")}, {"rouge_vert", L("Red and green")}, {"bleu_jaune", L("Blue and yellow")}},
             {L("Changes the colours that carry a meaning, such as green for good and red for a problem, and the colours of the sliced preview.")});
    // fin accessibilité
\1"""),
    ])


def appliquer_partage(patch):
    # Bouton « Partager mes réglages » ; « Mon imprimante est modifiée » a une clé au lieu du crayon
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(#include "APslicerConfiance\.hpp"\n)(?!#include "APslicerPartage)'), r'\1#include "APslicerPartage.hpp"\n'),
        (re.compile(r'(auto\* apsl_mods = new ScalableButton\(p->m_panel_printer_title, wxID_ANY, )"edit"'), r'\1"aps_cle"'),
        (re.compile(r"\A(?![\s\S]*auto\* apsl_partage)([\s\S]*?)(        // APslicer : supprimer l'imprimante choisie\n)"),
         r"""\1        // APslicer : partager ses réglages
        auto* apsl_partage = new ScalableButton(p->m_panel_printer_title, wxID_ANY, "aps_partage");
        apsl_partage->SetToolTip(_L("Share my settings"));
        apsl_partage->Bind(wxEVT_BUTTON, [apsl_partage](wxCommandEvent&) { apslicer_menu_partager(apsl_partage); });

\2"""),
        (re.compile(r'(        h_sizer_title->Add\(apsl_mods, [^\n]*\n)(?!        h_sizer_title->Add\(apsl_partage)'),
         r'\1        h_sizer_title->Add(apsl_partage, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n'),
    ])


def appliquer_pages_reglages(patch):
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'(?<!own printer\."\)\},\n)(        \{"all_vendors", )'),
         r'''        {"aps_closed_printer", _u8L("With its original electronics, this printer only reads files made by its manufacturer's software, so APslicer cannot prepare its prints. Save your model as an STL file and open it in that software.")},
        {"aps_no_printer", _u8L("No printer found. Try typing only its brand, or create your own printer.")},
\1'''),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(?<!modèle\n)        p->image_printer->SetBitmap\(create_scaled_bitmap\("printer_placeholder", this, PRINTER_THUMBNAIL_SIZE\.GetHeight\(\)\)\);\n        printer_thumbnails\[printer_type\] = "printer_placeholder";[^\n]*\n'),
         r'''        // APslicer : image d'après le nom quand le réglage n'a plus de modèle
        const std::string aps_image = ApsListeImprimantes::image_de(from_u8(selected_preset.name));
        p->image_printer->SetBitmap(create_scaled_bitmap(aps_image, this, PRINTER_THUMBNAIL_SIZE.GetHeight()));
        if (!printer_type.empty()) printer_thumbnails[printer_type] = aps_image;
'''),
    ])
    # Imprimantes et Filaments partagent la même zone : l'onglet quitté doit la vider, sinon ses réglages restent affichés
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\{ m_param_dialog->panel\(\)->set_active_tab\(t\);'), r'{ m_param_dialog->panel()->aps_changer_onglet(t);'),
        (re.compile(r'\{ m_param_panel->set_active_tab\(tp\);'), r'{ m_param_panel->aps_changer_onglet(tp);'),
    ])
    patch('src/slic3r/GUI/ParamsPanel.hpp', [
        (re.compile(r'( +void set_active_tab\(wxPanel ?\* ?tab\);\n)(?! +void aps_changer)'), r'\1        void aps_changer_onglet(wxPanel* tab); // APslicer : vide la zone de l onglet quitté, puis affiche tab\n'),
    ])
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        (re.compile(r'\A(?![\s\S]*::aps_changer_onglet)([\s\S]*?)(// This is special, DO NOT call it from outer except from Tab\n)'),
         r"""\1void ParamsPanel::aps_changer_onglet(wxPanel* tab)
{
    if (Tab* avant = dynamic_cast<Tab*>(m_current_tab); avant != nullptr && m_current_tab != tab) {
        avant->clear_pages();
        avant->unselect_tree_item();
    }
    set_active_tab(tab);
}

\2"""),
    ])


def appliquer_marge_noms(patch):
    # Le nom d'un réglage passe à la ligne un peu avant la valeur : il ne touche plus jamais la case ou le champ
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        ('int(opt_group->label_width * m_em_unit) ? 2 : 1)', 'int((opt_group->label_width - 2) * m_em_unit) ? 2 : 1)'),
        ('int(ctrl->opt_group->label_width * ctrl->m_em_unit) ? 2 : 1)', 'int((ctrl->opt_group->label_width - 2) * ctrl->m_em_unit) ? 2 : 1)'),
        ('auto add_label_width = [&h_pos, this](CtrlLine &ctrl_line, wxString const & label, int label_width) {',
         'auto add_label_width = [&h_pos, this](CtrlLine &ctrl_line, wxString const & label, int label_width, int marge = 0) { // APslicer : marge avant la valeur'),
        ('auto size = Label::split_lines(dc, label_width, label, multiline_text);', 'auto size = Label::split_lines(dc, label_width > marge ? label_width - marge : label_width, label, multiline_text);'),
        ('add_label_width(ctrl_line, label, opt_group->label_width * m_em_unit);', 'add_label_width(ctrl_line, label, opt_group->label_width * m_em_unit, 2 * m_em_unit);'),
        ('    auto size = Label::split_lines(dc, width, text, multiline_text);\n',
         '    // APslicer : le nom garde un espace avant la case ou la valeur\n'
         '    auto size = Label::split_lines(dc, is_main && width > 2 * ctrl->m_em_unit ? width - 2 * ctrl->m_em_unit : width, text, multiline_text);\n'),
    ])


def appliquer_grand_texte(patch):
    # Texte agrandi ou police adaptée : les cadres suivent
    patch('src/slic3r/GUI/Plater.cpp', [
        ('#define PRINTER_PANEL_SIZE (    wxSize(70, 60)) // ORCA',
         '#define PRINTER_PANEL_SIZE (wxSize(70 * ::aptheme::accessibilite().taille / 100, 60 * ::aptheme::accessibilite().taille / 100 + (*::aptheme::police_nom() ? 8 : 0))) // ORCA, APslicer : suit la taille du texte'),
        ('text_ctrl->SetSize(wxSize(-1, FromDIP(16))); // Centers text vertically\n\n    text_ctrl->Bind(wxEVT_SET_FOCUS, [this](wxFocusEvent& e) {\n        if (p->dia',
         'text_ctrl->SetSize(wxSize(-1, std::max(FromDIP(16), text_ctrl->GetCharHeight()))); // Centers text vertically\n\n    text_ctrl->Bind(wxEVT_SET_FOCUS, [this](wxFocusEvent& e) {\n        if (p->dia'),
    ])
    # Linux : Pango lit la liste des polices dès le premier ajout ; sans ce rappel, il ignore les suivantes
    patch('src/slic3r/GUI/Widgets/Label.cpp', [
        (re.compile(r'(#include <fontconfig/fontconfig\.h>\n)(?!#include <pango)'), r'\1#include <pango/pangocairo.h>\n#include <pango/pangofc-fontmap.h>\n#include <wx/fontenum.h>\n'),
        (re.compile(r'(\+ f \+ "\.ttf"\)\);\n)(?!#ifdef __linux__)'),
         r"""\1#ifdef __linux__
        // APslicer : Pango a lu la liste des polices dès le premier ajout, il faut la relire
        if (PangoFontMap* polices = pango_cairo_font_map_get_default(); PANGO_IS_FC_FONT_MAP(polices))
            pango_fc_font_map_config_changed(PANGO_FC_FONT_MAP(polices));
        wxFontEnumerator::InvalidateCache();
#endif
"""),
    ])


def appliquer_places_outils(patch):
    # Place de chaque outil de la barre, pour ne jamais en montrer un coupé par une flèche
    patch('src/slic3r/GUI/GLToolbar.hpp', [
        (re.compile(r'(    float get_width\(\)[^\n]*\n)(?!    // APslicer : place)'),
         r"""\1    // APslicer : place (début, fin) de chaque outil visible, la barre commençant à x
    void  aps_places(std::vector<std::pair<float, float>>& places, float x) const;
"""),
    ])
    patch('src/slic3r/GUI/GLToolbar.cpp', [
        (re.compile(r'\A(?![\s\S]*GLToolbar::aps_places)([\s\S]*?)(float GLToolbar::get_width_horizontal\(\) const\n)'),
         r"""\1// APslicer : même calcul que get_width_horizontal
void GLToolbar::aps_places(std::vector<std::pair<float, float>>& places, float x) const
{
    x += m_layout.border * m_layout.scale;
    for (const GLToolbarItem* outil : m_items) {
        if (!outil->is_visible())
            continue;
        float taille = outil->is_separator() ? m_layout.separator_size : (float) m_layout.icons_size;
        if (!outil->is_separator()) {
            if (outil->is_action_with_text())
                taille += outil->get_extra_size_ratio() * m_layout.icons_size;
            if (outil->is_action_with_text_image())
                taille += m_layout.text_size;
            places.emplace_back(x, x + taille * m_layout.scale);
        }
        x += (taille + m_layout.gap_size) * m_layout.scale;
    }
}

\2"""),
    ])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.hpp', [
        (re.compile(r'(    float get_scaled_total_width\(\) const;\n)(?!    void  aps_places)'),
         r'\1    void  aps_places(std::vector<std::pair<float, float>>& places, float x) const; // APslicer : place de chaque outil visible\n'),
    ])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        (re.compile(r'\A(?![\s\S]*GLGizmosManager::aps_places)([\s\S]*?)(float GLGizmosManager::get_scaled_total_width\(\) const\n)'),
         r"""\1void GLGizmosManager::aps_places(std::vector<std::pair<float, float>>& places, float x) const
{
    x += m_layout.scaled_border();
    for (size_t i = get_selectable_idxs().size(); i > 0; --i, x += m_layout.scaled_stride_x())
        places.emplace_back(x, x + m_layout.scaled_icons_size());
}

\2"""),
    ])


def appliquer_boutons_reglages(patch):
    # Boutons des pages de réglages : largeur fixe, mais jamais plus petite que leur texte (langues longues, grand texte)
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        (re.compile(r'        this->SetMinSize\(FromDIP\(wxSize\(120, 26\)\)\);\n        this->SetSize\(FromDIP\(wxSize\(120, 26\)\)\);\n(        this->SetCornerRadius\([^\n]*\n)        this->SetFont\(Label::Body_14\);\n'),
         r"""        this->SetFont(Label::Body_14);
        // APslicer : assez large pour le texte entier
        const wxSize taille(std::max(FromDIP(120), GetTextExtent(GetLabel()).GetWidth() + FromDIP(24)), FromDIP(26));
        this->SetMinSize(taille);
        this->SetSize(taille);
\1"""),
    ])


def appliquer_editer(patch):
    # Bouton « Éditer » : ordre et visibilité des onglets, ordre des imprimantes (APslicerPerso.hpp)
    patch('src/slic3r/GUI/BBLTopbar.cpp', [
        (re.compile(r'(    ID_APSL_DEMANDE,\n)(?!    ID_APSL_EDITER)'), r'\1    ID_APSL_EDITER, // APslicer : ranger les onglets, les outils et les imprimantes\n'),
        (re.compile(r'(    this->AddTool\(ID_APSL_PREFS, [^\n]*\n)(?!    this->AddSpacer\(FromDIP\(10\)\);\n    this->AddTool\(ID_APSL_EDITER)'),
         r"""\1    this->AddSpacer(FromDIP(10));
    this->AddTool(ID_APSL_EDITER, _L_CONTEXT("Edit", "Customize the interface"), create_scaled_bitmap("topbar_aps_editer", nullptr, TOPBAR_ICON_SIZE),
                  _L("Customize APslicer: order of the tabs and printers, tools shown, position of the bars"));
"""),
        (re.compile(r'\A(?![\s\S]*apslicer_personnaliser)([\s\S]*?\}, ID_APSL_DEMANDE\);\n)'),
         r'\1    this->Bind(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, [](wxAuiToolBarEvent&) { wxGetApp().CallAfter([] { apslicer_personnaliser(); }); }, ID_APSL_EDITER); // APslicer\n'),
        (re.compile(r'\A(?![\s\S]*FindTool\(ID_APSL_EDITER\))([\s\S]*?        demande->SetBitmap\([^\n]*\n)'),
         r"""\1    if (wxAuiToolBarItem* editer = this->FindTool(ID_APSL_EDITER)) // APslicer
        editer->SetBitmap(create_scaled_bitmap("topbar_aps_editer", this, TOPBAR_ICON_SIZE));
"""),
        (re.compile(r'\A(?![\s\S]*APslicerPerso\.hpp)([\s\S]*?#include "slic3r/GUI/Widgets/StateColor\.hpp"\n)'), r'\1#include "APslicerPerso.hpp"\n'),
    ])
    patch('src/slic3r/GUI/Notebook.hpp', [
        (re.compile(r'(    void RemovePage\(size_t n\);\n)(?!    // APslicer)'),
         r"""\1    // APslicer : place les boutons dans cet ordre (numéros de page) ; ceux qui n'y sont pas sont cachés
    void   aps_ranger(const std::vector<size_t>& ordre);
    size_t aps_nombre() const { return m_pageButtons.size(); }
"""),
        (re.compile(r'(    ButtonsListCtrl\* GetBtnsListCtrl\(\) const [^\n]*\n)(?!    // APslicer)'),
         r"""\1    // APslicer : ordre des onglets choisi dans « Éditer ». Les pages gardent leur numéro, seuls les boutons bougent.
    static std::vector<std::string> aps_liste(const char* cle); // réglage « a|b|c »
    std::vector<size_t>             aps_ordre() const;
    void                            aps_ranger_onglets();
"""),
        (re.compile(r'(        GetBtnsListCtrl\(\)->InsertPage\(n, text, bSelect, bmp_name, bmp\);\n)(?!        aps_ranger)'), r'\1        aps_ranger_onglets(); // APslicer\n'),
        (re.compile(r'(            GetBtnsListCtrl\(\)->RemovePage\(page\);\n)(?!            aps_ranger)'), r'\1            aps_ranger_onglets(); // APslicer\n'),
    ])
    patch('src/slic3r/GUI/Notebook.cpp', [
        ('    m_buttons_sizer->Insert(n, new wxSizerItem(btn));\n', '    m_buttons_sizer->Insert(std::min(n, m_buttons_sizer->GetItemCount()), new wxSizerItem(btn)); // APslicer : des onglets peuvent être cachés\n'),
        ('    m_buttons_sizer->Remove(n);\n', '    m_buttons_sizer->Detach(btn); // APslicer : l ordre affiché peut être différent\n'),
        (re.compile(r'\A(?![\s\S]*ButtonsListCtrl::aps_ranger)([\s\S]*?)(void ButtonsListCtrl::RemovePage\(size_t n\)\n)'),
         r"""\1void ButtonsListCtrl::aps_ranger(const std::vector<size_t>& ordre)
{
    m_buttons_sizer->Clear(false);
    for (Button* btn : m_pageButtons)
        btn->Hide();
    int visibles = 0;
    for (const size_t i : ordre)
        if (i < m_pageButtons.size()) {
            m_buttons_sizer->Add(m_pageButtons[i]);
            m_pageButtons[i]->Show();
            ++visibles;
        }
    m_buttons_sizer->SetCols(std::max(1, visibles));
    m_sizer->Layout();
}

std::vector<std::string> Notebook::aps_liste(const char* cle)
{
    std::vector<std::string> r;
    const std::string        texte = Slic3r::GUI::wxGetApp().app_config != nullptr ? Slic3r::GUI::wxGetApp().app_config->get(cle) : std::string();
    if (!texte.empty())
        boost::split(r, texte, boost::is_any_of("|"));
    return r;
}

// Les onglets connus prennent, entre eux, l'ordre choisi ; un onglet inconnu (extension) garde sa place.
std::vector<size_t> Notebook::aps_ordre() const
{
    const std::vector<std::string> choisi = aps_liste("apslicer_ordre_onglets");
    std::vector<size_t>            places, ordre(m_pageNames.size());
    for (size_t i = 0; i < ordre.size(); ++i)
        ordre[i] = i;
    for (const size_t i : ordre)
        if (std::find(choisi.begin(), choisi.end(), std::string(m_pageNames[i].utf8_str())) != choisi.end())
            places.push_back(i);
    size_t rang = 0;
    for (const std::string& id : choisi)
        if (const int page = FindPageByName(wxString::FromUTF8(id)); page != wxNOT_FOUND && rang < places.size())
            ordre[places[rang++]] = size_t(page);
    return ordre;
}

void Notebook::aps_ranger_onglets()
{
    const std::vector<std::string> caches = aps_liste("apslicer_onglets_caches");
    std::vector<size_t>            ordre  = aps_ordre();
    ordre.erase(std::remove_if(ordre.begin(), ordre.end(), [&](size_t i) {
        return std::find(caches.begin(), caches.end(), std::string(m_pageNames[i].utf8_str())) != caches.end();
    }), ordre.end());
    GetBtnsListCtrl()->aps_ranger(ordre);
}

\2"""),
        (re.compile(r'(#include <wx/window\.h>\n)(?!#include <boost/algorithm)'),
         r'\1#include <boost/algorithm/string/classification.hpp>\n#include <boost/algorithm/string/split.hpp>\n#include "libslic3r/AppConfig.hpp"\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('    int   count = sizer->GetItemCount();\n', '    int   count = int(ctrl->aps_nombre()); // APslicer : des onglets peuvent être cachés\n'),
    ])


def appliquer_lisible(patch):
    # Mode sombre : textes, traits et outils grisés assez clairs pour être lus
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('{"#6B6B6B", "#818183"}', '{"#6B6B6B", "#A2A2A6"}'),
        ('{"#ACACAC", "#65656A"}', '{"#ACACAC", "#8A8A90"}'),
        ('{"#6B6A6A", "#909090"}', '{"#6B6A6A", "#ADADB1"}'),
        ('{"#DBDBDB", "#4A4A51"}', '{"#DBDBDB", "#62626A"}'),
    ])
    for f in ('src/slic3r/GUI/Tab.cpp', 'src/slic3r/GUI/Widgets/TabCtrl.cpp'):
        patch(f, [('std::make_pair(0x6B6B6C, (int) StateColor::NotChecked)', 'std::make_pair(wxColour("#6B6B6A"), (int) StateColor::NotChecked)')])
    patch('src/slic3r/GUI/Notebook.cpp', [ # survol d'un onglet : gris foncé, jamais un voile clair sous le texte blanc
        ('std::pair{wxColour(107, 107, 107), (int) StateColor::Hovered}', 'std::pair{wxColour(82, 91, 94), (int) StateColor::Hovered}'),
    ])
    patch('src/slic3r/GUI/Widgets/StaticLine.cpp', [
        ('    dc.SetPen(wxPen(StateColor::darkModeColorFor(lineColor)));',
         '    dc.SetPen(wxPen(StateColor::darkModeColorFor(wxColour("#FFFFFF")) != wxColour("#FFFFFF") && lineColor == wxColour("#EEEEEE") ? wxColour(104, 104, 109) : StateColor::darkModeColorFor(lineColor))); // APslicer : trait visible'),
    ])
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        ('wxColour(86, 86, 92) : wxColour(200, 200, 200)', 'wxColour(140, 140, 146) : wxColour(150, 150, 150)'),
    ])
    patch('src/slic3r/GUI/GLTexture.cpp', [
        ('disable_color[3] = {200, 200, 200};', 'disable_color[3] = {165, 165, 165};'),
        ('disable_color_dark[3] = {76, 76, 85};', 'disable_color_dark[3] = {128, 128, 136};'),
    ])


def appliquer_tailles(patch):
    # Barre d'outils élargie en tirant une flèche ; résumé de l'aperçu agrandi ou réduit par son coin
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        (re.compile(r'(    float m_aps_defil\{0\.f\};[^\n]*\n)(?!    float m_aps_part)'),
         r"""\1    float m_aps_part{0.f};        // part de la vue donnée à la barre d'outils (0 = pas encore lue)
    bool  m_aps_tire{false}, m_aps_bouge{false}, m_aps_curseur{false};
    int   m_aps_molette{0};       // molette pas encore utilisée (pavé tactile : petits pas)
"""),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        ('std::max(0.6f * vue, 12.f * get_top_toolbar_height())', 'std::max((m_aps_part > 0.f ? m_aps_part : 0.6f) * vue, 6.f * get_top_toolbar_height())'),
        (re.compile(r'    const ApsDefil d = aps_defil\(\);\n    if \(d\.maxi <= 0\.f\) \{\n        m_aps_defil = 0\.f;\n        return;\n    \}\n    m_aps_defil = std::clamp\(m_aps_defil, 0\.f, d\.maxi\);\n'),
         r"""    if (m_aps_part <= 0.f) {
        const std::string part = wxGetApp().app_config->get("apslicer_largeur_barre");
        m_aps_part = part.empty() ? 0.6f : std::clamp(float(std::atof(part.c_str())) / 100.f, 0.15f, 1.f);
    }
    ApsDefil d = aps_defil();
    // Tout est affiché : il reste une petite prise à chaque bout pour resserrer la barre
    const bool entiere = d.maxi <= 0.f;
    if (entiere) {
        m_aps_defil = 0.f;
        if (m_canvas_type != ECanvasType::CanvasView3D || !m_main_toolbar.is_enabled() || m_main_toolbar.get_width() == 0.f)
            return;
        d.fleche = 0.3f * get_top_toolbar_height();
        d.debut  = float(get_main_toolbar_offset());
        d.fin    = d.debut + get_top_toolbar_width();
        d.gauche = d.debut - d.fleche;
        d.droite = d.fin + d.fleche;
    } else
        m_aps_defil = std::clamp(m_aps_defil, 0.f, d.maxi);
    bool curseur = m_aps_tire;
"""),
        (re.compile(r'        if \(ImGui::InvisibleButton\("##fleche", ImVec2\(cadre, h\)\)\) \{\n'),
         r"""        const bool clic = ImGui::InvisibleButton("##fleche", ImVec2(cadre, h));
        curseur |= ImGui::IsItemHovered();
        // Tirer une flèche change la largeur de la barre, qui reste centrée ; un simple clic montre la suite des outils
        if (ImGui::IsItemActivated()) { m_aps_tire = true; m_aps_bouge = false; }
        if (ImGui::IsItemActive() && (m_aps_bouge || std::abs(ImGui::GetMouseDragDelta(ImGuiMouseButton_Left, 0.f).x) > 5.f)) {
            const float vue = float(get_canvas_size().get_width());
            m_aps_bouge = true;
            m_aps_part  = std::clamp(2.f * std::abs(ImGui::GetMousePos().x - 0.5f * vue) / std::max(1.f, vue), 0.15f, 1.f);
            m_canvas->CallAfter([this]() { set_as_dirty(); request_extra_frame(); wxWakeUpIdle(); });
        }
        if (ImGui::IsItemDeactivated()) {
            m_aps_tire = false;
            if (m_aps_bouge) wxGetApp().app_config->set("apslicer_largeur_barre", std::to_string(int(m_aps_part * 100.f + 0.5f)));
        }
        if (clic && !m_aps_bouge && !entiere) {
"""),
        (re.compile(r'        const ImVec2 pts\[3\] = \{ImVec2\(cx - sens \* 0\.5f \* t, cy - t\), ImVec2\(cx \+ sens \* 0\.5f \* t, cy\), ImVec2\(cx - sens \* 0\.5f \* t, cy \+ t\)\};\n        ImGui::GetWindowDrawList\(\)->AddPolyline\(([^\n]*)\n'),
         r"""        const ImVec2 pts[3] = {ImVec2(cx - sens * 0.5f * t, cy - t), ImVec2(cx + sens * 0.5f * t, cy), ImVec2(cx - sens * 0.5f * t, cy + t)};
        if (entiere) // deux petits traits : la prise
            for (const float dx : {-0.12f, 0.12f})
                ImGui::GetWindowDrawList()->AddLine(ImVec2(cx + dx * d.fleche * 2.f, cy - 0.18f * h), ImVec2(cx + dx * d.fleche * 2.f, cy + 0.18f * h), trait, std::max(1.f, 0.03f * h));
        else
            ImGui::GetWindowDrawList()->AddPolyline(\1
"""),
        (re.compile(r'(        ImGui::End\(\);\n        ImGui::PopStyleColor\(\);\n    \}\n    ImGui::PopStyleVar\(4\);\n)(\}\n\nint GLCanvas3D::get_main_toolbar_offset)'),
         r"""\1    if (curseur != m_aps_curseur) { // double flèche ↔ : la barre se tire
        m_aps_curseur = curseur;
        m_canvas->SetCursor(curseur ? wxCursor(wxCURSOR_SIZEWE) : *wxSTANDARD_CURSOR);
    }
\2"""),
    ])
    patch('src/slic3r/GUI/GCodeViewer.hpp', [
        (re.compile(r'(    float m_legend_height;\n)(?!    float m_aps)'), r'\1    float m_aps_legende{0.f}; // APslicer : taille du résumé de l aperçu (1 = normale, 0 = pas encore lue)\n    bool  m_aps_prise{false}; // coin du résumé tenu par la souris\n    int   m_aps_classe{-1};   // petite (1) ou grande (0) vue, pour retenir les choix à part\n'),
    ])
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        (re.compile(r'(    imgui\.begin\(std::string\("Legend"\), [^\n]*\n)(?!    // APslicer)'),
         r"""\1    // APslicer : taille choisie en tirant le coin en bas à gauche
    if (m_aps_legende <= 0.f) {
        const std::string taille = wxGetApp().app_config->get(apsapercu::cle("apslicer_taille_resume"));
        m_aps_legende = taille.empty() ? (apsapercu::petit() ? 0.85f : 1.f) : std::clamp(float(std::atof(taille.c_str())) / 100.f, 0.6f, 1.6f);
    }
    ImGui::SetWindowFontScale(m_aps_legende);
"""),
        (re.compile(r'(    legend_height = ImGui::GetCurrentWindow\(\)->Size\.y;\n)    imgui\.end\(\);\n'),
         r"""\1    const ImVec2 aps_pos = ImGui::GetWindowPos(), aps_taille = ImGui::GetWindowSize();
    apsapercu::largeur_legende() = aps_taille.x;
    imgui.end();
    { // APslicer : prise dans le coin
        const wxColour couleur = ::aptheme::accent_texte(true); // le cadre est toujours foncé
        const auto     etat    = apsapercu::prise(ImVec2(aps_pos.x, aps_pos.y + aps_taille.y), 22.f * m_scale, m_aps_prise, couleur, 2.f * m_scale);
        if (etat == apsapercu::Prise::Tenue) { // le coin suit la souris : la largeur est proportionnelle à la taille du texte
            // Tout part du début du geste : la taille affichée a une image de retard, s'en servir ferait trembler le cadre
            static float debut_souris = 0.f, debut_largeur = 1.f, debut_taille = 1.f;
            if (ImGui::IsMouseClicked(ImGuiMouseButton_Left)) { debut_souris = ImGui::GetMousePos().x; debut_largeur = std::max(1.f, aps_taille.x); debut_taille = m_aps_legende; }
            m_aps_legende = std::clamp(debut_taille * (debut_largeur + debut_souris - ImGui::GetMousePos().x) / debut_largeur, 0.6f, 1.6f);
        } else if (etat == apsapercu::Prise::Lachee)
            wxGetApp().app_config->set(apsapercu::cle("apslicer_taille_resume"), std::to_string(int(m_aps_legende * 100.f + 0.5f)));
        if (etat != apsapercu::Prise::Libre) {
            wxGetApp().plater()->get_current_canvas3D()->set_as_dirty();
            wxGetApp().plater()->get_current_canvas3D()->request_extra_frame();
        }
    }
"""),
    ])


def appliquer_340(patch):
    # 1) Changer les couleurs, la langue ou la place des onglets refait la fenêtre : le projet en cours est gardé
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(__FUNCTION__ << "recreate_GUI enter";\n)(?!    // APslicer)'),
         r"""\1    // APslicer : la fenêtre est refaite, le projet en cours est mis de côté puis rouvert
    boost::filesystem::path aps_projet;
    wxString                aps_nom;
    bool                    aps_modifie = false;
    if (is_editor() && plater_ != nullptr && !plater_->only_gcode_mode() && !plater_->using_exported_file() &&
        (!plater_->model().objects.empty() || !plater_->model().cad_recipe.empty())) {
        aps_nom     = plater_->get_project_filename(".3mf");
        if (aps_nom.empty() && !plater_->get_project_name().empty())
            aps_nom = plater_->get_project_name() + ".3mf"; // jamais enregistré : on garde au moins le nom affiché
        aps_modifie = !plater_->up_to_date(false, false);
        aps_projet  = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("apslicer_%%%%%%%%.3mf");
        if (plater_->export_3mf(aps_projet, SaveStrategy::SplitModel | SaveStrategy::ShareMesh | SaveStrategy::Silence | SaveStrategy::FullPathSources) != 0 ||
            !boost::filesystem::exists(aps_projet)) {
            BOOST_LOG_TRIVIAL(error) << "APslicer : projet non mis de côté, la fenêtre n'est pas refaite";
            show_error(mainframe, _L("Failed to save the project.\\nPlease check whether the folder exists online or if other programs have the project file open."));
            return; // les réglages choisis s'appliqueront au prochain lancement
        }
    }
"""),
        (re.compile(r'(    plater_->trigger_restore_project\(1\);\n)(?!    if \(!aps_projet)(    mainframe->prebuild_pages_when_idle)'),
         r"""\1    if (!aps_projet.empty())
        plater_->CallAfter([this, aps_projet, aps_nom, aps_modifie]() { // après la remise à zéro demandée juste au-dessus
            plater_->load_project(from_path(aps_projet), aps_modifie ? wxString("<reprise>") : wxString("<reprise_propre>"));
            if (!aps_nom.empty()) plater_->set_project_filename(aps_nom);
            if (!plater_->model().objects.empty() || !plater_->model().cad_recipe.empty()) {
                boost::system::error_code ec;
                boost::filesystem::remove(aps_projet, ec);
            }
        });
\2"""),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        ('    auto check = [&filename, this] (bool yes_or_no) {\n', '    auto check = [&filename, aps_reprise, this] (bool yes_or_no) {\n        if (aps_reprise) return true;\n'),
        (re.compile(r'(    auto filename = filename2;\n)(?!    const bool aps_reprise)(    auto check = )'),
         r'\1    const bool aps_reprise = originfile.StartsWith("<reprise"); // APslicer : projet remis en place après un changement d affichage\n\2'),
        ('    if (originfile == "<silence>") {\n        strategy = strategy | LoadStrategy::Silence;', '    if (originfile == "<silence>" || aps_reprise) {\n        strategy = strategy | LoadStrategy::Silence;'),
        ('    if (!load_restore)\n        up_to_date(true, false);\n    else\n        p->dirty_state', '    if (!load_restore && originfile != "<reprise>")\n        up_to_date(true, false);\n    else\n        p->dirty_state'),
    ])
    # 2) Couleur principale : des couleurs étaient lues avant le choix de la personne (elles restaient orange)
    for f, nom in (('UpgradePanel', 'TEXT_NORMAL_CLR'), ('PurgeModeDialog', 'BorderSelectedColor'), ('StatusPanel', 'BUTTON_HOVER_COL'), ('StatusPanel', 'STAGE_TEXT_COL'),
                   ('FilamentMapPanel', 'BorderSelectedColor'), ('ColorDecomposeDialog', 'COLOR_BRAND'), ('CapsuleButton', 'BorderSelectColor'),
                   ('TabButton', 'BORDER_HOVER_COL'), ('Widgets/ImageSwitchButton', 'DEFAULT_HOVER_COL'),
                   ('DeviceTab/wgtDeviceNozzleSelect', 's_hgreen_clr'), ('DeviceTab/wgtDeviceNozzleRack', 's_hgreen_clr')):
        patch(f'src/slic3r/GUI/{f}.cpp', [(re.compile(r'^static (?:const )?wxColour ' + nom + r'(?: *= *::aptheme::accent\(\)|\(::aptheme::accent_cstr\(\)\));', re.M), f'#define {nom} ::aptheme::accent() // APslicer : lue à chaque usage')])
    patch('src/slic3r/GUI/Widgets/AxisCtrlButton.cpp', [
        (re.compile(r'^static const wxColour bd = ::aptheme::accent\(\);\n', re.M), ''),
        ('border_color.append(bd, StateColor::Hovered);', 'border_color.append(::aptheme::accent(), StateColor::Hovered);')])
    patch('src/slic3r/GUI/IMSlider.cpp', [
        (re.compile(r'^static const ImU32 BRAND_COLOR +=( IM_COL32\([^\n]*\));', re.M), r'#define BRAND_COLOR\1 // APslicer : lue à chaque usage'),
        ('ImGui::PushStyleColor(ImGuiCol_::ImGuiCol_Text, ImGuiWrapper::COL_ORCA); // ORCA: Use orca color for slider value text',
         'const wxColour aps_texte = ::aptheme::accent_texte(m_is_dark); // APslicer : lisible sur le fond sombre\n'
         '    ImGui::PushStyleColor(ImGuiCol_::ImGuiCol_Text, ImVec4(aps_texte.Red() / 255.f, aps_texte.Green() / 255.f, aps_texte.Blue() / 255.f, 1.f));')])
    # 3) Images de la vue 3D et de l'aperçu : couleur principale ; icônes sombres : couleur assez claire pour se voir
    patch('src/slic3r/GUI/BitmapCache.hpp', [
        (re.compile(r'(\tstatic NSVGimage\* nsvgParseFromFileWithReplace\([^\n]*\n)(?!\t// APslicer)'),
         r'\1\t// APslicer : dessin de la vue 3D, à la couleur principale choisie\n\tstatic NSVGimage* aps_svg(const char* filename);\n')])
    patch('src/slic3r/GUI/BitmapCache.cpp', [
        (re.compile(r'(#include "GUI_Utils\.hpp"\n)(?!#include "GUI_App)'), r'\1#include "GUI_App.hpp"\n'),
        (re.compile(r'\A(?![\s\S]*BitmapCache::aps_svg)([\s\S]*?\n)(wxBitmap\* BitmapCache::load_svg\()'),
         r"""\1NSVGimage* BitmapCache::aps_svg(const char* filename)
{
    const std::string couleur = wxGetApp().dark_mode() ? ::aptheme::accent_sur_sombre() : std::string(::aptheme::shade(0));
    if (couleur == ::aptheme::default_hex())
        return nsvgParseFromFile(filename, "px", 96.0f);
    return nsvgParseFromFileWithReplace(filename, "px", 96.0f, {{::aptheme::default_hex(), couleur}});
}

\2"""),
        (re.compile(r'(replaces\["\\"#E8590C\\""\] = std::string\("\\""\) \+ )::aptheme::shade\(1\)'), r'\1aps_sombre'),
        (re.compile(r'(replaces\[":#E8590C"\] = std::string\(":"\) \+ )::aptheme::shade\(1\)'), r'\1aps_sombre'),
        (re.compile(r'(    if \(dark_mode\) \{\n)(?=        replaces\["\\"#262E30\\""\])'),
         r"""\1        // APslicer : une case cochée garde un fond foncé ; les dessins fins doivent se voir
        const bool        aps_fond   = (bitmap_name.find("check") != std::string::npos || bitmap_name.find("toggle") != std::string::npos || bitmap_name.find("radio") != std::string::npos) && bitmap_name.find("_off") == std::string::npos;
        const std::string aps_sombre = aps_fond ? std::string(::aptheme::shade(1)) : ::aptheme::accent_sur_sombre();
"""),
    ])
    patch('src/slic3r/GUI/GLTexture.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "BitmapCache\.hpp")([\s\S]*?#include "GLTexture\.hpp"\n)'), r'\1#include "BitmapCache.hpp"\n'),
        (re.compile(r'nsvgParseFromFile\(filename\.c_str\(\), "px", 96\.0f\)'), 'BitmapCache::aps_svg(filename.c_str())')])
    patch('src/slic3r/GUI/ImGuiWrapper.cpp', [
        ('    NSVGimage* image = nsvgParseFromFile(filename.c_str(), "px", 96.0f);', '    NSVGimage* image = BitmapCache::aps_svg(filename.c_str());'),
        ('{ { "\\"#808080\\"", "\\"#FFFFFF\\"" } });', '{ { "\\"#808080\\"", "\\"#FFFFFF\\"" }, { ::aptheme::default_hex(), wxGetApp().dark_mode() ? ::aptheme::accent_sur_sombre() : std::string(::aptheme::shade(0)) } });')])
    # 4) « Simple / Avancé / Expert » : texte lisible en sombre, cadre à la taille du texte
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('        dc.SetTextForeground(::aptheme::accent());\n        const wxSize ts', '        dc.SetTextForeground(::aptheme::accent_texte(Slic3r::GUI::wxGetApp().dark_mode()));\n        const wxSize ts'),
        ('    const wxSize button_size = FromDIP(wxSize(104, 22)); // APslicer : place pour « Avancé ▾ »',
         '    wxSize button_size = FromDIP(wxSize(104, 22)); // APslicer : place pour « Avancé ▾ »\n'
         '    for (const wxString& nom : {_L("Simple"), _L("Advanced"), _L("Expert")}) // toutes les langues et polices\n'
         '        button_size.x = std::max(button_size.x, GetTextExtent(nom).x + FromDIP(30));')])


def appliquer_341(patch):
    # 1) Aperçu : petite vue = l'essentiel d'abord ; cadre du G-code à la taille voulue
    patch('src/slic3r/GUI/GUI_App.hpp', [('    bool show_gcode_window() const { return m_show_gcode_window; }', '    bool show_gcode_window() const; // APslicer : à part pour les petites vues')])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerApercu\.hpp)([\s\S]*?#include "slic3r/GUI/APslicerTheme\.hpp"\n)'), r'\1#include "slic3r/GUI/APslicerApercu.hpp"\n'),
        ('void GUI_App::toggle_show_gcode_window()\n{\n    m_show',
         """// APslicer : le choix est retenu à part pour les petites vues
bool GUI_App::show_gcode_window() const { return apsapercu::petit() ? app_config->get("apslicer_gcode_petit") != "non" : m_show_gcode_window; }

void GUI_App::toggle_show_gcode_window()
{
    if (apsapercu::petit()) {
        app_config->set("apslicer_gcode_petit", show_gcode_window() ? "non" : "oui");
        return;
    }
    m_show"""),
    ])
    patch('src/slic3r/GUI/GCodeViewer.hpp', [
        (re.compile(r'(        public:\n)(            float m_scale = 1\.0f;\n            GCodeWindow\(\) = default;)'),
         r"""            mutable float m_aps_l{-1.f}, m_aps_h{0.f}; // APslicer : taille choisie (0 = automatique, -1 = pas encore lue)
            mutable bool  m_aps_prise{false};

\1\2"""),
    ]) if 'mutable float m_aps_l' not in open('src/slic3r/GUI/GCodeViewer.hpp', encoding='utf-8').read() else None
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        ('    static const ImVec4 LINE_NUMBER_COLOR    = ImGuiWrapper::COL_ORANGE_LIGHT;\n    static const ImVec4 SELECTION_RECT_COLOR = ImGuiWrapper::COL_ORANGE_DARK;\n',
         '    const wxColour aps_couleur = ::aptheme::accent_texte(true); // APslicer : couleur principale, lisible sur ce fond sombre\n    const ImVec4 LINE_NUMBER_COLOR    = {aps_couleur.Red() / 255.f, aps_couleur.Green() / 255.f, aps_couleur.Blue() / 255.f, 1.0f};\n    const ImVec4 SELECTION_RECT_COLOR = LINE_NUMBER_COLOR;\n'),
        (re.compile(r'\A(?![\s\S]*APslicerApercu\.hpp)([\s\S]*?#include "slic3r/GUI/APslicerTheme\.hpp"\n)'), r'\1#include "slic3r/GUI/APslicerApercu.hpp"\n'),
        (re.compile(r'(    float legend_height = 0\.0f;\n)(    render_legend\(legend_height, canvas_width)'),
         r"""\1    // APslicer : petite ou grande vue ; le résumé replié ou ouvert est retenu pour chacune
    apsapercu::set_taille(canvas_width, canvas_height, m_scale);
    if (const int classe = apsapercu::petit() ? 1 : 0; classe != m_aps_classe) {
        m_aps_classe  = classe;
        m_aps_legende = 0.f;
        const std::string etat = wxGetApp().app_config->get(apsapercu::cle("apslicer_resume"));
        m_fold = etat.empty() ? apsapercu::petit() : etat == "replie";
    }
\2"""),
        ('        m_fold = !m_fold;\n    }', '        m_fold = !m_fold;\n        wxGetApp().app_config->set(apsapercu::cle("apslicer_resume"), m_fold ? "replie" : "ouvert"); // APslicer\n    }'),
        ("""        ImGui::Dummy({ 0, 0 });
        imgui.end();
        ImGui::PopStyleColor(7);
        ImGui::PopStyleVar(2);
        return;""", """        ImGui::Dummy({ 0, 0 });
        { // APslicer : replié, l'essentiel reste écrit (durée, poids, longueur, coût)
            const PrintStatistics& ps = wxGetApp().plater()->get_partplate_list().get_current_fff_print().print_statistics();
            const bool             pouces = wxGetApp().app_config->get("use_inches") == "1";
            const double           diviseur = pouces ? GizmoObjectManipulation::in_to_mm : 1000.0;
            char                   nombres[64];
            ::sprintf(nombres, pouces ? "%.2f in" : "%.2f m", ps.total_used_filament / diviseur);
            std::string essentiel = short_time(get_time_dhms(total_estimated_time)) + "   " + format_compact_weight(ps.total_weight, pouces) + "   " + nombres;
            if (ps.total_cost > 0.0) {
                ::sprintf(nombres, "%.2f", ps.total_cost);
                essentiel += "   " + _u8L("Cost") + " " + nombres;
            }
            ImGui::Dummy({ window_padding, window_padding });
            ImGui::SameLine(window_padding * 3);
            imgui.text(essentiel);
            ImGui::Dummy({ window_padding, window_padding });
            legend_height = ImGui::GetWindowSize().y;
        }
        imgui.end();
        ImGui::PopStyleColor(7);
        ImGui::PopStyleVar(2);
        return;"""),
        ("""    // window height
    const float wnd_height = bottom - top;
""", """    // APslicer : hauteur et largeur choisies en tirant le coin ; sinon quelques lignes seulement sur une petite vue
    if (m_aps_l < 0.f) {
        const std::string taille = wxGetApp().app_config->get("apslicer_gcode_taille");
        const size_t      barre  = taille.find('|');
        m_aps_l = barre == std::string::npos ? 0.f : std::max(0.f, float(std::atof(taille.c_str())));
        m_aps_h = barre == std::string::npos ? 0.f : std::max(0.f, float(std::atof(taille.c_str() + barre + 1)));
    }
    const float aps_haut = m_aps_h > 0.f ? m_aps_h * m_scale : apsapercu::petit() ? 130.f * m_scale : bottom - top;
    // window height
    const float wnd_height = std::min(bottom - top, std::max(aps_haut, 50.f * m_scale));
"""),
        (re.compile(r'(        required_width = id_width \+ max_text_width;\n    \}\n)(?!    // APslicer)'),
         r"""\1    // APslicer
    if (m_aps_l > 0.f) required_width = std::min(required_width, std::max(m_aps_l, 90.f) * m_scale);
"""),
        (re.compile(r'(    imgui\.end\(\);\n)(    ImGui::PopStyleVar\(\);\n\}\n\nvoid GCodeViewer::SequentialView::GCodeWindow::stop_mapping_file)'),
         r"""    const ImVec2 aps_pos = ImGui::GetWindowPos(), aps_taille = ImGui::GetWindowSize(); // APslicer
\1    { // APslicer : prise dans le coin
        const auto etat = apsapercu::prise(ImVec2(aps_pos.x, aps_pos.y + aps_taille.y), 15.f * m_scale, m_aps_prise, ::aptheme::accent_texte(true), 2.f * m_scale);
        if (etat == apsapercu::Prise::Tenue) {
            m_aps_l = std::max(90.f, (aps_pos.x + aps_taille.x - ImGui::GetMousePos().x) / m_scale);
            m_aps_h = std::max(50.f, (ImGui::GetMousePos().y - aps_pos.y) / m_scale);
        } else if (etat == apsapercu::Prise::Lachee)
            wxGetApp().app_config->set("apslicer_gcode_taille", std::to_string(int(m_aps_l)) + "|" + std::to_string(int(m_aps_h)));
        if (etat != apsapercu::Prise::Libre) {
            wxGetApp().plater()->get_current_canvas3D()->set_as_dirty();
            wxGetApp().plater()->get_current_canvas3D()->request_extra_frame();
        }
    }
\2"""),
    ])
    # 2) Barre des onglets à gauche ou à droite : une colonne au bord de la fenêtre, contre le panneau s'il est du même côté
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('(wxGetApp().app_config->get("aps_onglets") == "bas" ? wxNB_BOTTOM : wxNB_TOP) | wxTAB_TRAVERSAL', 'aps_place_onglets() | wxTAB_TRAVERSAL'),
        (re.compile(r'\A(?![\s\S]*static long aps_place_onglets)([\s\S]*?\n)(void MainFrame::init_tabpanel\(\) \{)'),
         r"""\1// APslicer : bord de la fenêtre où se met la barre des onglets
static long aps_place_onglets()
{
    const std::string ou = wxGetApp().app_config->get("aps_onglets");
    return ou == "bas" ? wxNB_BOTTOM : ou == "gauche" ? wxNB_LEFT : ou == "droite" ? wxNB_RIGHT : wxNB_TOP;
}

\2"""),
        (re.compile(r'(    int   count = int\(ctrl->aps_nombre\(\)\); // APslicer[^\n]*\n)(?!    if \(ctrl->aps_vertical)'),
         r"""\1    if (ctrl->aps_vertical()) { // en colonne : le nom si la fenêtre est large, sinon l'icône seule (nom en bulle)
        const bool etroit = GetClientSize().GetWidth() < FromDIP(1500);
        for (int i = 1; i < count; ++i)
            ctrl->SetCompact(size_t(i), etroit);
        ctrl->aps_centrer(etroit);
        ctrl->InvalidateBestSize();
        m_tabpanel->SendSizeEvent();
        m_tabpanel->Refresh();
        return;
    }
"""),
    ])
    patch('src/slic3r/GUI/Notebook.hpp', [
        ('(style & wxBK_BOTTOM) ? style : (style | wxBK_TOP))) // APslicer : onglets en bas possibles', '(style & wxBK_ALIGN_MASK) ? style : (style | wxBK_TOP))) // APslicer : onglets sur les quatre bords'),
        ('        m_bookctrl = new ButtonsListCtrl(this, side_tools);', '        m_bookctrl = new ButtonsListCtrl(this, side_tools, !IsVertical()); // APslicer : IsVertical() = barre en haut ou en bas'),
        ('            flags.CentreVertical();', '            flags.Expand(); // APslicer : la colonne prend toute la hauteur'),
        ('    ButtonsListCtrl(wxWindow* parent, wxBoxSizer* side_tools = NULL);', '    ButtonsListCtrl(wxWindow* parent, wxBoxSizer* side_tools = NULL, bool aps_colonne = false);\n    bool aps_vertical() const { return m_aps_colonne; }\n    void aps_centrer(bool centrer); // colonne : icônes seules au milieu, noms à gauche'),
        (re.compile(r'(private:\n)(    wxFlexGridSizer\*                m_buttons_sizer;)'), r'\1    bool                            m_aps_colonne{false}; // APslicer : onglets l un sous l autre\n\2'),
    ])
    patch('src/slic3r/GUI/Notebook.cpp', [
        ('ButtonsListCtrl::ButtonsListCtrl(wxWindow *parent, wxBoxSizer* side_tools) :\n    wxControl(parent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxBORDER_NONE | wxTAB_TRAVERSAL)\n',
         'ButtonsListCtrl::ButtonsListCtrl(wxWindow *parent, wxBoxSizer* side_tools, bool aps_colonne) :\n    wxControl(parent, wxID_ANY, wxDefaultPosition, wxDefaultSize, wxBORDER_NONE | wxTAB_TRAVERSAL), m_aps_colonne(aps_colonne)\n'),
        ('    m_sizer = new wxBoxSizer(wxHORIZONTAL);\n    this->SetSizer(m_sizer);', '    m_sizer = new wxBoxSizer(m_aps_colonne ? wxVERTICAL : wxHORIZONTAL); // APslicer\n    this->SetSizer(m_sizer);'),
        ('    m_sizer->Add(m_buttons_sizer, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxBOTTOM, m_btn_margin);', '    if (m_aps_colonne) m_buttons_sizer->AddGrowableCol(0);\n    m_sizer->Add(m_buttons_sizer, 0, m_aps_colonne ? wxEXPAND : wxALIGN_CENTER_VERTICAL | wxLEFT | wxBOTTOM, m_btn_margin); // APslicer'),
        ('        m_sizer->Add(side_tools, 0, wxALIGN_CENTER_VERTICAL | wxRIGHT | wxBOTTOM, m_btn_margin);', '        m_sizer->Add(side_tools, 0, m_aps_colonne ? wxALIGN_CENTER_HORIZONTAL : wxALIGN_CENTER_VERTICAL | wxRIGHT | wxBOTTOM, m_btn_margin); // APslicer'),
        ('        m_sizer->Insert(1, m_overflow_button, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxBOTTOM, m_btn_margin);', '        m_sizer->Insert(1, m_overflow_button, 0, m_aps_colonne ? wxALIGN_CENTER_HORIZONTAL : wxALIGN_CENTER_VERTICAL | wxLEFT | wxBOTTOM, m_btn_margin); // APslicer'),
        ('new wxSizerItem(btn)); // APslicer', 'new wxSizerItem(btn, 0, m_aps_colonne ? wxEXPAND : 0)); // APslicer'),
        ('    m_buttons_sizer->SetCols(m_buttons_sizer->GetCols() + 1);', '    if (m_aps_colonne) btn->SetCenter(false); // noms alignés à gauche\n    else m_buttons_sizer->SetCols(m_buttons_sizer->GetCols() + 1);'),
        ('            m_buttons_sizer->Add(m_pageButtons[i]);', '            m_buttons_sizer->Add(m_pageButtons[i], 0, m_aps_colonne ? wxEXPAND : 0);'),
        ('    m_buttons_sizer->SetCols(std::max(1, visibles));', '    m_buttons_sizer->SetCols(m_aps_colonne ? 1 : std::max(1, visibles));'),
    ])
    patch('src/slic3r/GUI/Notebook.cpp', [
        (re.compile(r'\A(?![\s\S]*ButtonsListCtrl::aps_centrer)([\s\S]*?)(void ButtonsListCtrl::aps_ranger\()'),
         r"""\1void ButtonsListCtrl::aps_centrer(bool centrer)
{
    for (Button* btn : m_pageButtons) {
        btn->SetCenter(centrer, FromDIP(12));
        btn->Refresh();
    }
}

\2""")])
    patch('src/slic3r/GUI/Widgets/Button.hpp', [
        (re.compile(r'(    bool isCenter    = true;\n)(?!    int  aps_marge)'), r'\1    int  aps_marge   = 0; // APslicer : espace à gauche quand le texte n est pas centré\n'),
        ('    void SetCenter(bool isCenter);', '    void SetCenter(bool isCenter, int aps_marge = 0);')])
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        ('void Button::SetCenter(bool isCenter) { this->isCenter = isCenter; }', 'void Button::SetCenter(bool isCenter, int aps_marge) { this->isCenter = isCenter; this->aps_marge = aps_marge; } // APslicer'),
        ('        rcContent.Deflate(offset.x, offset.y);\n    }\n', '        rcContent.Deflate(offset.x, offset.y);\n    } else\n        rcContent.x += aps_marge; // APslicer\n')])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        ('{{"haut", L("At the top")}, {"bas", L("At the bottom")}},\n             {L("Where the bar', '{{"haut", L("At the top")}, {"bas", L("At the bottom")}, {"gauche", L("Left side")}, {"droite", L("Right side")}},\n             {L("Where the bar')])
    # 3) Outils de la barre : noms et enregistrement utilisables par la fenêtre « Déplacer les outils »
    patch('src/slic3r/GUI/ToolbarCustomizeDialog.hpp', [
        (re.compile(r'(ToolbarLayout load_toolbar_layout\(\);\n)(?!// APslicer)'), r'\1// APslicer : enregistre et montre un nouvel ordre ; nom d un outil dans la langue choisie\nvoid     save_toolbar_layout(const ToolbarLayout& layout);\nwxString toolbar_tool_name(const std::string& id);\n'),
        (re.compile(r'(#include "ToolbarLayout\.hpp"\n\n)(?!#include)'), r'\1#include <string>\n#include <wx/string.h>\n\n')])
    patch('src/slic3r/GUI/ToolbarCustomizeDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*void save_toolbar_layout)([\s\S]*?\n)(void show_toolbar_customize_dialog\(wxWindow\* parent\)\n\{)'),
         r"""\1wxString toolbar_tool_name(const std::string& id) { return toolbar_item_name(id); }

void save_toolbar_layout(const ToolbarLayout& layout) // APslicer
{
    GLCanvas3D* canvas = wxGetApp().plater() != nullptr ? wxGetApp().plater()->get_view3D_canvas3D() : nullptr;
    if (canvas != nullptr)
        canvas->close_toolbar_group_lists();
    const std::string value = serialize_toolbar_layout(layout);
    if (value.empty())
        wxGetApp().app_config->erase("toolbar", "layout");
    else
        wxGetApp().app_config->set("toolbar", "layout", value);
    if (canvas != nullptr)
        canvas->apply_toolbar_layout();
}

\2"""),
    ])
    # 4) Icônes à côté du plateau : à droite, à gauche, au-dessus, en dessous ou cachées
    patch('src/slic3r/GUI/PartPlate.hpp', [
        (re.compile(r'(    void calc_vertex_for_icons\(int index, PickingModel &model\);\n)(?!    void aps)'), r'\1    void aps_ranger_icones(); // APslicer\n'),
        (re.compile(r'(    void set_default_wipe_tower_pos_for_plate\(int plate_idx, bool init_pos = false\);\n)(?!    void aps)(?=    class BedTextureInfo)'), r'\1    void aps_ranger_icones(); // APslicer\n'),
    ])
    patch('src/slic3r/GUI/PartPlate.cpp', [
        (re.compile(r'\A(?![\s\S]*static Vec2d aps_place_icone)([\s\S]*?\n)(void PartPlate::calc_vertex_for_icons\(int index, PickingModel &model\)\n)'),
         r"""\1// APslicer : côté du plateau où se mettent les icônes ; rend le coin en haut à gauche de l'icône
static std::string aps_cote_icones() { return wxGetApp().app_config != nullptr ? wxGetApp().app_config->get("apslicer_icones_plateau") : std::string(); }
static Vec2d aps_place_icone(const BoundingBoxf& bed, int index, float size, float gap_left, float gap_y, float gap_top)
{
    const std::string cote = aps_cote_icones();
    const double      pas  = index * (size + gap_y) + gap_top;
    if (cote == "gauche") return Vec2d(bed.min.x() - gap_left - size, bed.max.y() - pas);
    if (cote == "haut")   return Vec2d(bed.min.x() + pas, bed.max.y() + gap_left + size);
    if (cote == "bas")    return Vec2d(bed.min.x() + pas, bed.min.y() - 0.08 * bed.size().y());
    return Vec2d(bed.max.x() + gap_left, bed.max.y() - pas);
}

// Les icônes changent de côté : leurs dessins et leurs zones de clic sont refaits
void PartPlate::aps_ranger_icones()
{
    if (m_plater == nullptr || m_shape.empty()) return;
    PresetBundle* preset = wxGetApp().preset_bundle;
    const bool dual_bbl = preset->is_bbl_vendor() && preset->get_printer_extruder_count() == 2;
    GLCanvas3D* canvas = m_plater->get_view3D_canvas3D();
    if (canvas != nullptr)
        for (const int id : {0, 1, 2, 3, 4, 5, 7, int(PLATE_FILAMENT_MAP_ID), int(PLATE_IMEX_MODE_ID)})
            canvas->remove_raycasters_for_picking(SceneRaycaster::EType::Bed, picking_id_component(id));
    calc_vertex_for_icons(0, m_del_icon);
    calc_vertex_for_icons(1, m_orient_icon);
    calc_vertex_for_icons(2, m_arrange_icon);
    calc_vertex_for_icons(3, m_lock_icon);
    calc_vertex_for_icons(4, m_plate_settings_icon);
    calc_vertex_for_icons(dual_bbl ? 5 : 6, m_plate_filament_map_icon);
    calc_vertex_for_icons(dual_bbl ? 6 : 5, m_move_front_icon);
    if (canvas != nullptr) register_raycasters_for_picking(*canvas);
    refresh_imex_icon();
}

void PartPlateList::aps_ranger_icones()
{
    for (PartPlate* plate : m_plate_list) plate->aps_ranger_icones();
}

\2"""),
        ('    p += Vec2d(gap_left,-1 * (index * (size + gap_y) + gap_top));\n\n    if (m_plater && m_plater->get_build_volume_type() == BuildVolume_Type::Circle)',
         '    p = aps_place_icone(bed_ext, index, size, gap_left, gap_y, gap_top); // APslicer\n\n    if (const std::string cote = aps_cote_icones(); cote != "haut" && cote != "bas" && m_plater && m_plater->get_build_volume_type() == BuildVolume_Type::Circle)'),
        ('    p += Vec2d(gap_left, -1 * (imex_icon_index * (size + gap_y) + gap_top));', '    p = aps_place_icone(bed_ext, imex_icon_index, size, gap_left, gap_y, gap_top); // APslicer'),
        (re.compile(r'(void PartPlate::render_icons\(bool bottom, bool only_name, int hover_id\)\n\{\n)(?!    if \(aps)'), r'\1    if (aps_cote_icones() == "cache") only_name = true; // APslicer\n'),
        (re.compile(r'(    register_model_for_picking\(canvas, m_triangles, picking_id_component\(0\)\);\n)(?!    if \(aps)'), r'\1    if (aps_cote_icones() == "cache") return; // APslicer : icônes cachées, rien à cliquer\n'),
    ])
    # 5) Mode clair : pointillés plus nets ; ligne choisie de la liste des objets à la couleur principale
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [('wxColour(140, 140, 146) : wxColour(150, 150, 150)', 'wxColour(140, 140, 146) : wxColour(110, 110, 114)')])
    patch('src/slic3r/GUI/GUI_ObjectList.cpp', [('StateColor::darkModeColorFor(wxColour("#BFE1DE"))', 'StateColor::darkModeColorFor(wxColour(::aptheme::shade(6)))')])
    # 6) Beaucoup de bobines : la liste défile plus tôt quand le panneau est court, les objets restent visibles
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(    auto height_with_borders = combo_sizer->GetSize\(\)\.GetHeight\(\);[^\n]*\n)(?!    // APslicer)'),
         r"""\1    // APslicer : au plus un cinquième de la hauteur du panneau, jamais moins de deux lignes
    if (const int haut = GetClientSize().GetHeight(); haut > 0 && height_with_borders > 0)
        preferred_rows = std::clamp(preferred_rows, 1, std::max(2, haut / 5 / height_with_borders));
"""),
    ])
    # Version 3.4.2 : Après essai de la 3.4.1
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        ('        render_legend_color_arr_recommen(window_padding);\n\n\n    legend_height =',
         '        render_legend_color_arr_recommen(window_padding);\n    ImGui::Dummy({ window_padding, 14.f * m_scale }); // APslicer : place pour le coin à tirer, sans cacher le texte\n\n    legend_height =')])
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        ('        gcode_window.render(legend_height + 2, std::max(10.f, (float)canvas_height - 40), (float)canvas_width - (float)right_margin, gcode_id);\n',
         "    { // APslicer : sous le résumé s'il reste de la place, sinon à sa gauche\n        const float bas = std::max(10.f, (float)canvas_height - 40);\n        const bool  cote = bas - legend_height < 150.f * gcode_window.m_scale;\n        gcode_window.render(cote ? 0.f : legend_height + 2, bas, (float)canvas_width - (float)right_margin - (cote ? apsapercu::largeur_legende() + 6.f : 0.f), gcode_id);\n    }\n")])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*m_aps_molette\ \+=\ )([\s\S]*?)' + re.escape("    // A marker's details move with the view, so zooming can bring them")),
         lambda m: m.group(1) + "    // APslicer : la molette au-dessus de la barre fait défiler les outils, un par un\n    if (const ApsDefil d = aps_defil(); d.maxi > 0.f && evt.GetY() < get_top_toolbar_height() && evt.GetX() >= d.gauche && evt.GetX() <= d.droite) {\n        m_aps_molette += evt.GetWheelRotation();\n        for (const int cran = std::max(1, evt.GetWheelDelta()); std::abs(m_aps_molette) >= cran; m_aps_molette -= m_aps_molette > 0 ? cran : -cran) {\n            const ApsDefil ici = aps_defil();\n            m_aps_defil = m_aps_molette < 0 ? ici.cran_suivant : ici.cran_precedent;\n        }\n        set_as_dirty();\n        request_extra_frame();\n        wxWakeUpIdle();\n        return;\n    }\n\n    // A marker's details move with the view, so zooming can bring them")])
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('    if (!gDarkMode)\n        return ::aptheme::user_colour_for(color);\n',
         '    if (!gDarkMode) {\n        static const wxColour bord("#DBDBDB"), bord_net("#8E9196"); // cadres et cases : assez foncés pour se voir sur du blanc\n        return color == bord ? bord_net : ::aptheme::user_colour_for(color);\n    }\n')])
    patch('src/slic3r/GUI/BitmapCache.cpp', [
        (re.compile(r'\A(?![\s\S]*cases\ visibles\ sur\ du\ blanc)([\s\S]*?)' + re.escape('        replaces["#949494"] = "#7C8282"; // ORCA replace icon line color for light theme\n')),
         lambda m: m.group(1) + '        replaces["#949494"] = "#7C8282"; // ORCA replace icon line color for light theme\n        if (bitmap_name.find("check_") != std::string::npos || bitmap_name.find("radio_") != std::string::npos) replaces["#DBDBDB"] = "#8E9196"; // APslicer : cases visibles sur du blanc\n')])
    patch('src/slic3r/GUI/Plater.cpp', [
        ('    if (min_size.y > p->m_panel_filament_content->GetMaxHeight())\n        min_size.y = p->m_panel_filament_content->GetMaxHeight();\n',
         '    const bool aps_defile = min_size.y > p->m_panel_filament_content->GetMaxHeight() + FromDIP(8); // APslicer : sinon tout tient\n    if (aps_defile)\n        min_size.y = p->m_panel_filament_content->GetMaxHeight();\n    else\n        p->m_panel_filament_content->SetMaxSize(wxDefaultSize);\n    p->m_panel_filament_content->SetScrollRate(0, aps_defile ? FromDIP(20) : 0);\n')])
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        (re.compile(r'\A(?![\s\S]*panneau\ étroit,\ le\ dessin)([\s\S]*?)' + re.escape('        m_mode_sizer->SetMinSize(-1, FromDIP(30));\n        m_top_panel->SetSizer(m_mode_sizer);\n')),
         lambda m: m.group(1) + '        m_mode_sizer->SetMinSize(-1, FromDIP(30));\n        m_top_panel->SetSizer(m_mode_sizer);\n        m_top_panel->Bind(wxEVT_SIZE, [this](wxSizeEvent& e) { // APslicer : panneau étroit, le dessin laisse sa place aux boutons\n            e.Skip();\n            if (m_mode_sizer == nullptr || m_process_icon == nullptr) return;\n            const int  image = m_process_icon->GetBestSize().GetWidth() + FromDIP(SidebarProps::TitlebarMargin());\n            const bool place = m_mode_sizer->CalcMin().GetWidth() + (m_process_icon->IsShown() ? 0 : image) <= e.GetSize().GetWidth();\n            if (place != m_process_icon->IsShown()) { m_process_icon->Show(place); m_mode_sizer->Layout(); }\n        });\n')])
    # Version 3.4.3 : guide de calibration, commandes cachées dans un réglage importé, taille proposée
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('{ wxLaunchDefaultBrowser("https://www.orcaslicer.com/wiki/calibration_guide", wxBROWSER_NEW_WINDOW); }',
         '{ aps_guide(wxGetApp().mainframe); }')])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('_L("Calibration Guide"), _L("Calibration Guide")',
         '_L("Improve my prints") + dots, _L("Improve my prints")')])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerGuide)([\s\S]*?)' + re.escape('#include "slic3r/plugin/host/PluginPages.hpp"\n')),
         lambda m: m.group(1) + '#include "slic3r/plugin/host/PluginPages.hpp"\n#include "APslicerGuide.hpp"\n')])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_commandes_retirees\.clear)([\s\S]*?)' + re.escape('    cfiles = import_configs(cfiles, [this](std::string const & name) {\n')),
         lambda m: m.group(1) + '    wxGetApp().preset_bundle->aps_commandes_retirees.clear();\n    cfiles = import_configs(cfiles, [this](std::string const & name) {\n')])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*retirees\.empty\(\))([\s\S]*?)' + re.escape('    MessageDialog dlg2(this,msg ,\n')),
         lambda m: m.group(1) + '    if (const auto& retirees = wxGetApp().preset_bundle->aps_commandes_retirees; !retirees.empty()) { // APslicer\n        std::string liste;\n        for (const std::string& c : retirees) liste += c.substr(0, 300) + "\\n";\n        msg += "\\n\\n" + format_wxstr(_L("For your safety, commands that run a program on your computer were removed from these settings:\\n%1%Add them again in the print settings only if you wrote them yourself."), from_u8(liste));\n    }\n    MessageDialog dlg2(this,msg ,\n')])
    patch('src/libslic3r/PresetBundle.cpp', [
        ('        if (!version) return false;\n\n        std::string type_subdir;',
         '        if (!version) return false;\n\n        // APslicer : un réglage reçu de quelqu\'un ne doit pas pouvoir lancer un programme (script de post-traitement)\n        if (auto *scripts = config.option<ConfigOptionStrings>("post_process")) {\n            for (const std::string &commande : scripts->values)\n                if (!commande.empty()) aps_commandes_retirees.push_back(commande);\n            scripts->values.clear();\n        }\n\n        std::string type_subdir;')])
    patch('src/libslic3r/PresetBundle.cpp', [
        (re.compile(r'\A(?![\s\S]*if\ \(is_zip_bomb\(\&zip_archive\)\))([\s\S]*?)' + re.escape('                BOOST_LOG_TRIVIAL(info) << __FUNCTION__ << " Success to initialize reader ZIP archive";\n            }\n')),
         lambda m: m.group(1) + '                BOOST_LOG_TRIVIAL(info) << __FUNCTION__ << " Success to initialize reader ZIP archive";\n            }\n            if (is_zip_bomb(&zip_archive)) { // APslicer : archive piégée\n                BOOST_LOG_TRIVIAL(error) << __FUNCTION__ << " Refusing an archive that expands abnormally: " << file;\n                mz_zip_reader_end(&zip_archive);\n                std::fclose(zipFile);\n                fs::remove_all(temp_folder, ec);\n                continue;\n            }\n')])
    patch('src/libslic3r/PresetBundle.cpp', [
        (re.compile(r'\A(?![\s\S]*miniz_extension)([\s\S]*?)' + re.escape('#include <miniz/miniz.h>\n')),
         lambda m: m.group(1) + '#include <miniz/miniz.h>\n#include "miniz_extension.hpp"\n')])
    patch('src/libslic3r/PresetBundle.hpp', [
        (re.compile(r'\A(?![\s\S]*aps_commandes_retirees)([\s\S]*?)' + re.escape('    bool import_json_presets(')),
         lambda m: m.group(1) + '    std::vector<std::string> aps_commandes_retirees; // APslicer : commandes enlevées au dernier import, pour prévenir la personne\n\n    bool import_json_presets(')])
    patch('src/slic3r/GUI/Plater.cpp', [
        ('MessageDialog dlg(q, _L("Your object appears to be too large, do you want to scale it down to fit the print bed automatically?"), _L("Object too large"),',
         'MessageDialog dlg(q, _L("Your object appears to be too large, do you want to scale it down to fit the print bed automatically?") + "\\n\\n" + aps_tailles(size, max_ratio), _L("Object too large"),')])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_tailles\ =\ )([\s\S]*?)' + re.escape('        //BBS: when the object is too large, let the user choose whether to scale it down\n')),
         lambda m: m.group(1) + '        // APslicer : taille d\'origine et taille proposée, pour choisir en connaissance de cause\n        const auto aps_tailles = [](const Vec3d& taille, double rapport) {\n            const auto mm = [](const Vec3d& t) { return wxString::Format("%.1f x %.1f x %.1f mm", t.x(), t.y(), t.z()); };\n            return format_wxstr(_L("Current size: %1%\\nReduced size: %2% (%3%%%)"), mm(taille), mm(Vec3d(taille / rapport)), wxString::Format("%.1f", 100. / rapport));\n        };\n        //BBS: when the object is too large, let the user choose whether to scale it down\n')])
    # Version 3.4.3 : macro de départ absente = impression Klipper pas lancée
    patch('src/slic3r/Utils/Moonraker.cpp', [
        (re.compile(r'\A(?![\s\S]*apsmacros::macro_absente)([\s\S]*?)' + re.escape('    const char *name = get_name();\n    const auto upload_filename = upload_data.upload_path.filename();\n')),
         lambda m: m.group(1) + '    // APslicer : ne pas lancer une impression dont la macro de départ manque dans l\'imprimante\n    if (upload_data.post_action == PrintHostPostUploadAction::StartPrint) {\n        const std::string macro = apsmacros::macro_absente(upload_data.source_path.string(), [this](const std::string& chemin, std::string& reponse) {\n            bool ok   = false;\n            auto http = Http::get(make_url(chemin));\n            set_auth(http);\n            http.timeout_connect(3).timeout_max(5)\n                .on_complete([&](std::string body, unsigned) { reponse = std::move(body); ok = true; })\n                .on_error([&](std::string, std::string, unsigned) {})\n                .perform_sync();\n            return ok;\n        });\n        if (!macro.empty()) {\n            error_fn(GUI::format_wxstr(_L("The printer does not know the command %1%, used by the start G-code. The print was not started, because the printer would skip heating and homing.\\nAdd this macro to the printer, or replace the start G-code in the printer settings."), macro));\n            return false;\n        }\n    }\n\n    const char *name = get_name();\n    const auto upload_filename = upload_data.upload_path.filename();\n')])
    patch('src/slic3r/Utils/OctoPrint.cpp', [
        (re.compile(r'\A(?![\s\S]*apsmacros::macro_absente)([\s\S]*?)' + re.escape('bool OctoPrint::upload(PrintHostUpload upload_data, ProgressFn prorgess_fn, ErrorFn error_fn, InfoFn info_fn) const\n{\n')),
         lambda m: m.group(1) + 'bool OctoPrint::upload(PrintHostUpload upload_data, ProgressFn prorgess_fn, ErrorFn error_fn, InfoFn info_fn) const\n{\n    // APslicer : ne pas lancer une impression dont la macro de départ manque dans l\'imprimante\n    if (upload_data.post_action == PrintHostPostUploadAction::StartPrint) {\n        const std::string macro = apsmacros::macro_absente(upload_data.source_path.string(), [this](const std::string& chemin, std::string& reponse) {\n            bool ok   = false;\n            auto http = Http::get(make_url(chemin));\n            set_auth(http);\n            http.timeout_connect(3).timeout_max(5)\n                .on_complete([&](std::string body, unsigned) { reponse = std::move(body); ok = true; })\n                .on_error([&](std::string, std::string, unsigned) {})\n                .perform_sync();\n            return ok;\n        });\n        if (!macro.empty()) {\n            error_fn(GUI::format_wxstr(_L("The printer does not know the command %1%, used by the start G-code. The print was not started, because the printer would skip heating and homing.\\nAdd this macro to the printer, or replace the start G-code in the printer settings."), macro));\n            return false;\n        }\n    }\n\n')])
    patch('src/slic3r/Utils/Moonraker.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerMacros)([\s\S]*?)' + re.escape('#include "Moonraker.hpp"\n')),
         lambda m: m.group(1) + '#include "Moonraker.hpp"\n#include "APslicerMacros.hpp"\n')])
    patch('src/slic3r/Utils/OctoPrint.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicerMacros)([\s\S]*?)' + re.escape('#include "OctoPrint.hpp"\n')),
         lambda m: m.group(1) + '#include "OctoPrint.hpp"\n#include "APslicerMacros.hpp"\n')])
    # Version 3.4.3 : outils du plateau en colonne (APslicerColonne.cpp)
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        (re.compile(r'\A(?![\s\S]*aps_colonne_outils)([\s\S]*?)' + re.escape('    void     aps_fleches_barre();\n')),
         lambda m: m.group(1) + '    void     aps_fleches_barre();\n    int      aps_colonne() const; // APslicer : outils en colonne, -1 à gauche, 1 à droite, 0 = barre en haut\n    float    aps_colonne_fenetre_x(float x) const;\n    void     aps_colonne_outils();\n')])
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        ('aps_hors_barre(double x) const { const',
         'aps_hors_barre(double x) const { if (aps_colonne() != 0) return true; const')])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*outils\ en\ colonne,\ dessinés\ avec)([\s\S]*?)' + re.escape('    // APslicer : dessin limité à la place entre les deux flèches\n')),
         lambda m: m.group(1) + '    // APslicer : outils en colonne, dessinés avec les fenêtres\n    if (aps_colonne() != 0) {\n        m_gizmos.render_overlay(); // prépare seulement les images\n        _render_collapse_toolbar();\n        if (m_layers_editing.last_object_id >= 0 && m_layers_editing.object_max_z() > 0.0f)\n            m_layers_editing.render_overlay(*this);\n        return;\n    }\n\n    // APslicer : dessin limité à la place entre les deux flèches\n')])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        ('    aps_fleches_barre(); // APslicer\n',
         '    if (aps_colonne() != 0) aps_colonne_outils(); else aps_fleches_barre(); // APslicer\n')])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer\ :\ rien\ en\ haut)([\s\S]*?)' + re.escape('float GLCanvas3D::get_top_toolbar_width() const\n{\n')),
         lambda m: m.group(1) + 'float GLCanvas3D::get_top_toolbar_width() const\n{\n    if (aps_colonne() != 0) return 0.f; // APslicer : rien en haut\n')])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\A(?![\s\S]*int\(aps_colonne_fenetre_x)([\s\S]*?)' + re.escape('int GLCanvas3D::get_main_toolbar_offset() const\n{\n')),
         lambda m: m.group(1) + 'int GLCanvas3D::get_main_toolbar_offset() const\n{\n    // APslicer : outils en colonne, puis barre qui défile\n    if (aps_colonne() != 0) return int(aps_colonne_fenetre_x(0.f));\n')])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.hpp', [
        (re.compile(r'\A(?![\s\S]*aps_types_barre)([\s\S]*?)' + re.escape('    GizmoObjectManipulation& get_object_manipulation() { return m_object_manipulation; }\n')),
         lambda m: m.group(1) + '    std::vector<EType> aps_types_barre() const; // APslicer : outils de la barre, groupes compris\n    GizmoObjectManipulation& get_object_manipulation() { return m_object_manipulation; }\n')])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        (re.compile(r'\A(?![\s\S]*::aps_types_barre)([\s\S]*?)' + re.escape('void GLGizmosManager::aps_places(')),
         lambda m: m.group(1) + 'std::vector<GLGizmosManager::EType> GLGizmosManager::aps_types_barre() const\n{\n    std::vector<EType> types;\n    for (const EType type : m_bar_types)\n        if (static_cast<size_t>(type) < m_gizmos.size() && m_gizmos[type]->is_selectable()) types.push_back(type);\n    return types;\n}\n\nvoid GLGizmosManager::aps_places(')])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        ('        generate_icons_texture();\n\n    do_render_overlay(true);\n',
         '        generate_icons_texture();\n\n    if (m_parent.aps_colonne() == 0) // APslicer : sinon les outils sont en colonne\n        do_render_overlay(true);\n')])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        ('render_input_window(0.5 * cnv_w + 0.5f * top_x * cnv_w, get',
         'render_input_window(m_parent.aps_colonne_fenetre_x(0.5f * cnv_w + 0.5f * top_x * cnv_w), get')])
    patch('src/slic3r/GUI/Gizmos/GLGizmosManager.cpp', [
        ('idx), group_slots); group >= 0) {',
         'idx), group_slots); group >= 0 && m_parent.aps_colonne() == 0) {')])
    patch('src/slic3r/GUI/GLToolbar.cpp', [
        ('false); render_group_marks(parent); break;',
         'false); if (parent.aps_colonne() == 0) render_group_marks(parent); break;')])
    patch('src/slic3r/GUI/GLToolbar.hpp', [
        (re.compile(r'\A(?![\s\S]*bool\ aps_visible)([\s\S]*?)' + re.escape('    bool is_separator() const { return m_type == Separator; }\n')),
         lambda m: m.group(1) + '    bool is_separator() const { return m_type == Separator; }\n    bool aps_visible() const { return m_data.visible; } // APslicer : sans tenir compte des groupes\n')])
    patch('src/slic3r/CMakeLists.txt', [
        (re.compile(r'\A(?![\s\S]*APslicerColonne)([\s\S]*?)' + re.escape('    GUI/ToolbarCustomizeDialog.cpp\n')),
         lambda m: m.group(1) + '    GUI/APslicerColonne.cpp\n    GUI/ToolbarCustomizeDialog.cpp\n')])

    # Visibilité, quelle que soit la couleur choisie : cases, listes déroulantes, textes posés sur la couleur principale
    patch('src/slic3r/GUI/BitmapCache.cpp', [
        (re.compile(r'\A(?![\s\S]*cadre d une case cochée)([\s\S]*?)' + re.escape('    replaces["\\"#00FF00\\""] = "\\"#52c7b8\\"";\n')),
         lambda m: m.group(1) + '    replaces["\\"#00FF00\\""] = "\\"#52c7b8\\"";\n    if (bitmap_name.find("check_") != std::string::npos) { // APslicer : cadre d une case cochée (visible sur une ligne choisie) et coche lisible\n        const wxColour fond(dark_mode ? ::aptheme::shade(1) : ::aptheme::shade(0));\n        replaces["#E8590D"]     = dark_mode ? ::aptheme::accent_sur_sombre(4.5) : std::string(::aptheme::shade(0));\n        replaces["stroke:#fff"] = "stroke:" + std::string(::aptheme::texte_lisible(*wxWHITE, fond).GetAsString(wxC2S_HTML_SYNTAX).ToUTF8());\n    }\n'),
        (re.compile(r'\A(?![\s\S]*cases visibles sur du noir)([\s\S]*?)' + re.escape('        replaces["#DBDBDB"] = "#4A4A51"; // ORCA border color\n')),
         lambda m: m.group(1) + '        replaces["#DBDBDB"] = "#4A4A51"; // ORCA border color\n        if ((bitmap_name.find("check_") != std::string::npos || bitmap_name.find("radio_") != std::string::npos) && bitmap_name.find("disabled") == std::string::npos) replaces["#DBDBDB"] = "#94949C"; // APslicer : cases visibles sur du noir\n'),
    ])
    patch('src/slic3r/GUI/Widgets/DropDown.cpp', [
        ('std::make_pair(0x363636, (int) StateColor::Normal))\n    , selector_border_color', 'std::make_pair(0x262E30, (int) StateColor::Normal)) // APslicer : bien lisible\n    , selector_border_color'),
        ('                dc.SetBrush(wxBrush(selector_background_color.colorForStates(states | StateColor::Checked)));\n            dc.SetPen(wxPen(selector_border_color',
         '                dc.SetBrush(wxBrush(selector_background_color.colorForStates(states | StateColor::Checked)));\n            else\n                dc.SetBrush(wxBrush(StateColor::darkModeColorFor(wxColour("#E8E8E8")))); // APslicer : ligne survolée\n            dc.SetPen(wxPen(selector_border_color'),
    ])
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        ('        dc.SetTextForeground(text_color.colorForStates(states));\n#if 0',
         '        // APslicer : un texte blanc devient noir sur une couleur principale très claire\n        const wxColour couleur = text_color.colorForStates(states);\n        dc.SetTextForeground((states & StateColor::Enabled) && background_color.count() > 0 && background_color2.count() == 0 ?\n                                 ::aptheme::texte_lisible(couleur, background_color.colorForStates(states)) : couleur);\n#if 0')])
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('dc.SetTextForeground(*wxWHITE);', 'dc.SetTextForeground(::aptheme::texte_lisible(*wxWHITE, ::aptheme::accent()));'),
        ('            memdc.SetTextForeground(text_color.colorForStates(state ^ StateColor::Checked));', '            memdc.SetTextForeground(::aptheme::texte_lisible(text_color.colorForStates(state ^ StateColor::Checked), i == 0 ? thumb_color.colorForStates(StateColor::Checked | StateColor::Enabled) : track_color.colorForStates(state)));'),
        ('            memdc.SetTextForeground(text_color2.count() == 0 ? text_color.colorForStates(state) : text_color2.colorForStates(state));',
         '            memdc.SetTextForeground(::aptheme::texte_lisible(text_color2.count() == 0 ? text_color.colorForStates(state) : text_color2.colorForStates(state), i == 1 ? thumb_color.colorForStates(StateColor::Checked | StateColor::Enabled) : track_color.colorForStates(state)));')])
    patch('src/slic3r/GUI/Field.cpp', [
        ('dc2.SetFont(wxFont(11, wxFONTFAMILY_DEFAULT, wxFONTSTYLE_NORMAL, wxFONTWEIGHT_NORMAL));', 'dc2.SetFont(btn->GetFont()); // APslicer : même police que les autres champs')])
    patch('src/slic3r/GUI/ImGuiWrapper.cpp', [
        ('ImGuiCol_Border, ImVec4(0.f / 255.f, 150.f / 255.f, 136.f / 255.f, 1.f)', 'ImGuiCol_Border, ImVec4(::aptheme::rf(), ::aptheme::gf(), ::aptheme::bf(), 1.f)'),
        ('decode_color_to_float_array("#008172")', 'decode_color_to_float_array(::aptheme::accent_cstr())')])
    patch('src/slic3r/GUI/wxExtensions.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_image_visible)([\s\S]*?)' + re.escape('wxBitmap create_scaled_bitmap(  const std::string& bmp_name_in,')),
         lambda m: m.group(1) + r"""// APslicer : une imprimante noire ne se voit pas sur un fond sombre ; son image est posée sur un carré clair
static wxBitmap aps_image_visible(const wxBitmap& image)
{
    wxImage img = image.ConvertToImage();
    if (!img.IsOk()) return image;
    if (!img.HasAlpha()) img.InitAlpha();
    const int      l = img.GetWidth(), h = img.GetHeight();
    const double   r = std::max(2.0, std::min(l, h) * 0.12); // coins arrondis
    unsigned char *rgb = img.GetData(), *alpha = img.GetAlpha();
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < l; ++x) {
            const int    i  = y * l + x;
            const double dx = std::max({r - x - 0.5, x + 0.5 - (l - r), 0.0}), dy = std::max({r - y - 0.5, y + 0.5 - (h - r), 0.0});
            const double a  = alpha[i] / 255.0;
            const int    fond[3] = {0xE4, 0xE6, 0xEA};
            for (int c = 0; c < 3; ++c) rgb[3 * i + c] = (unsigned char) (rgb[3 * i + c] * a + fond[c] * (1.0 - a) + 0.5);
            alpha[i] = (unsigned char) (255.0 * std::clamp(r + 0.5 - std::sqrt(dx * dx + dy * dy), 0.0, 1.0) + 0.5);
        }
    wxBitmap resultat(img);
    resultat.SetScaleFactor(image.GetScaleFactor());
    return resultat;
}

wxBitmap create_scaled_bitmap(  const std::string& bmp_name_in,"""),
        (re.compile(r'\A(?![\s\S]*return aps_image_visible)([\s\S]*?bmp->SetScaleFactor\(win \? win->GetDPIScaleFactor\(\) : \(wxWindow::FromDIP\(100, nullptr\) / 100\.0\)\);\n#endif\n)'),
         r'\1    if (dark_mode && !grayscale && boost::ends_with(bmp_name, "_cover")) return aps_image_visible(*bmp); // APslicer\n'),
        (re.compile(r'(#include <boost/algorithm/string/replace\.hpp>\n)(?!#include <boost/algorithm/string/predicate)'), r'\1#include <boost/algorithm/string/predicate.hpp>\n'),
        (re.compile(r'(#include <wx/string\.h>\n)(?!#include <wx/image)'), r'\1#include <wx/image.h>\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*image de l imprimante suit le thème)([\s\S]*?void Sidebar::sys_color_changed\(\)[\s\S]*?)' + re.escape('    p->image_printer->SetSize(FromDIP(PRINTER_THUMBNAIL_SIZE));\n')),
         lambda m: m.group(1) + '    update_printer_thumbnail(); // APslicer : image de l imprimante suit le thème\n    p->image_printer->SetSize(FromDIP(PRINTER_THUMBNAIL_SIZE));\n')])

    # Fond très foncé ou très clair choisi : le mode (dessins clairs ou foncés) suit ce fond
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('    // When the user has explicitly chosen a mode, honour it directly.\n    // Falling through',
         '    // APslicer : un fond choisi décide du mode, sinon les dessins et les cadres ne se voient plus\n    if (const int mode = ::aptheme::mode_du_fond(wxGetApp().app_config->get("apslicer_bg_color")); mode >= 0) return mode == 1;\n    // When the user has explicitly chosen a mode, honor it directly.\n    // Falling through'),
        ('        // APslicer : texte et fond tout de suite\n        init_label_colours();\n',
         '        // APslicer : texte et fond, puis mode clair ou sombre, tout de suite\n        Update_dark_mode_flag();\n        force_colors_update();\n        init_label_colours();\n')])
    for fichier in ('GLCanvas3D.cpp', 'Plater.cpp', 'PrivacyUpdateDialog.cpp', 'GLTexture.cpp', 'AboutDialog.cpp', 'GUI_Utils.cpp'):
        patch('src/slic3r/GUI/' + fichier, [('wxGetApp().app_config->get("dark_color_mode") == "1"', 'wxGetApp().dark_mode()')])
    patch('src/slic3r/GUI/TroubleshootDialog.cpp', [('app_config->get("dark_color_mode") == "1"', 'wxGetApp().dark_mode()')])
    patch('src/slic3r/GUI/BitmapCache.cpp', [
        ('    const std::string couleur = wxGetApp().dark_mode() ? ::aptheme::accent_sur_sombre() : std::string(::aptheme::shade(0));',
         '    const std::string couleur = wxGetApp().dark_mode() ? ::aptheme::accent_sur_sombre() : ::aptheme::accent_sur_clair();'),
        (re.compile(r'\A(?![\s\S]*dessins fins assombris)([\s\S]*?)' + re.escape('        replaces["#949494"] = "#7C8282"; // ORCA replace icon line color for light theme\n')),
         lambda m: m.group(1) + '        replaces["#949494"] = "#7C8282"; // ORCA replace icon line color for light theme\n        if (bitmap_name.find("check") == std::string::npos && bitmap_name.find("toggle") == std::string::npos) { // APslicer : dessins fins assombris si la couleur est très claire\n            replaces["\\"#E8590C\\""] = "\\"" + ::aptheme::accent_sur_clair() + "\\"";\n            replaces[":#E8590C"]   = ":" + ::aptheme::accent_sur_clair();\n        }\n')])
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        ('std::pair(wxColour(focus_clr), (int) StateColor::Focused),\n                                    std::pair(wxColour(clr_arr[3]), (int) StateColor::Normal));',
         'std::pair(wxColour(focus_clr), (int) StateColor::Focused),\n                                    std::pair(style == ButtonStyle::Confirm ? ::aptheme::accent_bord(is_dark) : wxColour(clr_arr[3]), (int) StateColor::Normal)); // APslicer : se détache du fond'),
        # capture de la souris perdue : le geste est annulé, il ne vaut pas un clic, et le bouton ne reste pas enfoncé
        ('    wxMouseEvent evt;\n    mouseReleased(evt);\n', '    pressedDown = false; // APslicer : geste annulé, pas un clic\n    state_handler.set_state(0, StateHandler::Pressed);\n')])
    # Voile de survol qui reste (souris partie pendant un menu, une fenêtre ou une veille) : Windows n'envoie pas toujours la sortie
    patch('src/slic3r/GUI/Widgets/StateHandler.cpp', [
        (re.compile(r'\A(?![\s\S]*ApsVeille)([\s\S]*?)' + re.escape('StateHandler::StateHandler(wxWindow * owner)\n    : owner_(owner)\n')),
         lambda m: m.group(1) + r"""// APslicer : tant qu'un élément se croit survolé ou enfoncé, vérifie que c'est vrai. Windows oublie parfois de signaler
// la sortie de la souris (menu, autre fenêtre, veille) : l'élément gardait alors un voile clair.
class ApsVeille : public wxTimer
{
public:
    static ApsVeille& get() { static auto* v = new ApsVeille; return *v; } // jamais détruit : wx se ferme avant
    void suivre(StateHandler* h)
    {
        if (std::find(m_suivis.begin(), m_suivis.end(), h) == m_suivis.end()) m_suivis.push_back(h);
        if (!IsRunning()) Start(500);
    }
    void oublier(StateHandler* h)
    {
        m_suivis.erase(std::remove(m_suivis.begin(), m_suivis.end(), h), m_suivis.end());
        if (m_suivis.empty() && IsRunning()) Stop();
    }
    void Notify() override
    {
        if (wxGetMouseState().LeftIsDown()) return; // geste en cours
        wxPoint         ou;
        const wxWindow* dessous = wxFindWindowAtPointer(ou);
        const auto      copie   = m_suivis;
        for (StateHandler* h : copie)
            if (std::find(m_suivis.begin(), m_suivis.end(), h) != m_suivis.end() && h->aps_verifier(dessous)) oublier(h);
    }

private:
    std::vector<StateHandler*> m_suivis;
};

bool StateHandler::aps_verifier(const wxWindow* dessous)
{
    while (dessous != nullptr && dessous != owner_) dessous = dessous->GetParent();
    set_state(0, dessous == owner_ ? Pressed : (Pressed | Hovered));
    return (states_ & Hovered) == 0;
}

StateHandler::StateHandler(wxWindow * owner)
    : owner_(owner)
"""),
        ('StateHandler::~StateHandler() { owner_->RemoveEventHandler(this); }', 'StateHandler::~StateHandler()\n{\n    if (aps_suivi_) ApsVeille::get().oublier(this);\n    owner_->RemoveEventHandler(this);\n}'),
        (re.compile(r'\A(?![\s\S]*aps_suivi_ = true)([\s\S]*?void StateHandler::changed\(wxEvent &event\)\n\{[\s\S]*?\n    \}\n)(    if \(old != states_ && )'),
         r"""\1#ifdef __WXMSW__
    if (states_ & (Hovered | Pressed)) { // APslicer
        aps_suivi_ = true;
        ApsVeille::get().suivre(this);
    }
#endif
\2"""),
        (re.compile(r'(#include <wx/window\.h>\n)(?!#include <wx/timer)'), r'\1#include <wx/timer.h>\n#include <wx/utils.h>\n'),
    ])
    patch('src/slic3r/GUI/Widgets/StateHandler.hpp', [
        ('    void set_state(int state, int mask);\n\nprivate:', '    void set_state(int state, int mask);\n\n    // APslicer : efface un survol ou un appui qui n\'est plus vrai ; `dessous` = fenêtre sous la souris. Vrai si plus rien à suivre.\n    bool aps_verifier(const wxWindow* dessous);\n\nprivate:\n    bool aps_suivi_ = false; // APslicer\n')])
    # PC modeste (carte graphique intégrée ou peu de cœurs) : réglages d'affichage allégés, une seule fois, modifiables
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*aps_alleger_affichage)([\s\S]*?)' + re.escape('bool GUI_App::init_opengl()\n{\n')),
         lambda m: m.group(1) + r"""// APslicer : au premier lancement, un PC modeste reçoit un affichage 3D plus léger. Seuls les réglages encore à leur
// valeur d'origine changent, et une seule fois : la personne reste libre de tout remettre dans Paramètres > Graphismes.
static void aps_alleger_affichage(AppConfig* config)
{
    if (config == nullptr || !config->get("apslicer_affichage_regle").empty()) return;
    config->set("apslicer_affichage_regle", "1");
    const std::string carte = OpenGLManager::get_gl_info().get_renderer();
    bool              modeste = std::thread::hardware_concurrency() <= 4;
    for (const char* nom : {"Intel(R) HD", "Intel(R) UHD", "HD Graphics", "llvmpipe", "Microsoft Basic", "GDI Generic"})
        modeste = modeste || carte.find(nom) != std::string::npos;
    BOOST_LOG_TRIVIAL(info) << "APslicer : affichage " << (modeste ? "allégé" : "normal") << ", carte " << carte;
    if (!modeste) return;
    if (config->get(SETTING_OPENGL_AA_SAMPLES) == "4") config->set(SETTING_OPENGL_AA_SAMPLES, "2");
    if (config->get(SETTING_OPENGL_FPS_CAP) == "0") config->set(SETTING_OPENGL_FPS_CAP, "60");
    if (config->get_bool(SETTING_OPENGL_REALISTIC_GLOSS)) config->set_bool(SETTING_OPENGL_REALISTIC_GLOSS, false);
}

bool GUI_App::init_opengl()
{
"""),
        ('    bool status = m_opengl_mgr->init_gl();\n    if (status)\n        m_opengl_initialized = true;\n    return status;\n#else\n    return m_opengl_mgr->init_gl();\n#endif',
         '    bool status = m_opengl_mgr->init_gl();\n    if (status) {\n        m_opengl_initialized = true;\n        aps_alleger_affichage(app_config); // APslicer\n    }\n    return status;\n#else\n    const bool status = m_opengl_mgr->init_gl();\n    if (status) aps_alleger_affichage(app_config); // APslicer\n    return status;\n#endif'),
    ])
    patch('src/slic3r/GUI/Widgets/StateColor.hpp', [
        ('    static void SetDarkMode(bool dark);\n', '    static void SetDarkMode(bool dark);\n    static bool aps_sombre(); // APslicer\n') if 'aps_sombre' not in open('src/slic3r/GUI/Widgets/StateColor.hpp', encoding='utf-8').read() else ('\0', '\0')])
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('void StateColor::SetDarkMode(bool dark) { gDarkMode = dark; }\n', 'void StateColor::SetDarkMode(bool dark) { gDarkMode = dark; }\nbool StateColor::aps_sombre() { return gDarkMode; } // APslicer\n') if 'aps_sombre' not in open('src/slic3r/GUI/Widgets/StateColor.cpp', encoding='utf-8').read() else ('\0', '\0')])
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        ('bool is_dark = StateColor::darkModeColorFor("#FFFFFF") != wxColour("#FFFFFF");', 'bool is_dark = StateColor::aps_sombre(); // APslicer : juste même avec un fond choisi')])

    # Couleur principale presque égale au fond : ses traits et ses remplissages s'en détachent quand même
    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        (re.compile(r'\A(?![\s\S]*se confond avec le fond choisi)([\s\S]*?static wxColour couleur_du_mode\(wxColour const &color\)\n\{\n)'),
         r'\1    // APslicer : la couleur principale se confond avec le fond choisi (noir sur noir, jaune sur jaune)\n'
         r'    if (color == ::aptheme::accent() && ::aptheme::contraste(color, ::aptheme::fond_actuel(gDarkMode)) < 1.25) return ::aptheme::accent_bord(gDarkMode);\n')])
    patch('src/slic3r/GUI/BitmapCache.cpp', [
        ('dark_mode ? ::aptheme::accent_sur_sombre(4.5) : std::string(::aptheme::shade(0));', 'dark_mode ? ::aptheme::accent_sur_sombre(4.5) : std::string(::aptheme::accent_bord(false).GetAsString(wxC2S_HTML_SYNTAX).ToUTF8());')])
    patch('src/slic3r/GUI/Widgets/WebViewHostDialog.cpp', [
        ('"--main-color:" + ::aptheme::shade(0) + ";--main-color-fixed:" + ::aptheme::shade(0) + ";"', '"--main-color:" + ::aptheme::accent_web(false) + ";--main-color-fixed:" + ::aptheme::accent_web(false) + ";"'),
        ('"html:root[data-orca-theme=\\"dark\\"]{--main-color:") + ::aptheme::shade(1) + ";}"',
         '"html:root[data-orca-theme=\\"dark\\"]{--main-color:") + ::aptheme::accent_web(true) + ";--main-color-fixed:" + ::aptheme::accent_web(true)\n         + ";--checked-bg:" + ::aptheme::mix_hex(::aptheme::palette().r, ::aptheme::palette().g, ::aptheme::palette().b, 0x3A, 0x3C, 0x42, 0.68) + ";}"')])
    # À propos : la mention d'origine garde le nom de son auteur, et les liens suivent la couleur choisie
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        ('_L("Copyright(C) 2026 OrcaSlicer Pte Ltd All Rights Reserved")', 'wxString::FromUTF8("© 2026 OrcaSlicer Pte Ltd (OrcaSlicer) · AntPlayer (APslicer)")'),
        ('style=\\"color:#009789\\" ', ''),
        ('"<html>"\n              "<body bgcolor= \\"" + bgr_clr_str + "\\" >"', '"<html>"\n              "<body bgcolor= \\"" + bgr_clr_str + "\\" link=\\"" + aps_lien + "\\">"'),
        ('          const auto text = from_u8(\n', '          const std::string aps_lien = ::aptheme::accent_texte(wxGetApp().dark_mode()).GetAsString(wxC2S_HTML_SYNTAX).ToStdString(); // APslicer\n          const auto text = from_u8(\n') if 'aps_lien' not in open('src/slic3r/GUI/AboutDialog.cpp', encoding='utf-8').read() else ('\0', '\0'),
        ('"<html><body bgcolor=\\"" + fond_txt + "\\"><p>"', '"<html><body bgcolor=\\"" + fond_txt + "\\" link=\\"" + ::aptheme::accent_texte(wxGetApp().dark_mode()).GetAsString(wxC2S_HTML_SYNTAX).ToStdString() + "\\"><p>"'),
    ])
    patch('src/slic3r/GUI/Widgets/TextInput.cpp', [
        ('dc.SetTextForeground(label_color.colorForStates(states));',
         'dc.SetTextForeground((states & StateColor::Enabled) && background_color.count() > 0 ? ::aptheme::texte_lisible(label_color.colorForStates(states), background_color.colorForStates(states)) : label_color.colorForStates(states)); // APslicer')])

    patch('src/slic3r/GUI/Widgets/StateColor.cpp', [
        ('inline wxColour darkModeColorFor2(wxColour const &color) { return ::aptheme::couleur_accessible(couleur_du_mode(color), gDarkMode); }',
         'inline wxColour darkModeColorFor2(wxColour const &color)\n{\n    const wxColour c = couleur_du_mode(color);\n    if (const auto& u = ::aptheme::user_colours(); u.has_bg && c == u.bg) return c; // fond choisi : pas foncé en plus par le contraste renforcé\n    return ::aptheme::couleur_accessible(c, gDarkMode);\n}'),
        ('    if (wxColour teinte; ::aptheme::dark_accent_shade(color, teinte)) return',
         '    if (const auto& u = ::aptheme::user_colours(); u.has_bg && color == u.bg) return color; // APslicer : déjà converti\n    if (wxColour teinte; ::aptheme::dark_accent_shade(color, teinte)) return') if 'déjà converti' not in open('src/slic3r/GUI/Widgets/StateColor.cpp', encoding='utf-8').read() else ('\0', '\0')])
    # Windows : un champ créé hors réserve (X et Y d'une position) restait caché pour toujours à chaque visite de la page
    patch('src/slic3r/GUI/Field.cpp', [
        ('        reinterpret_cast<std::deque<wxWindow *>*>(win->GetClientData())->push_back(win);\n#else',
         '        reinterpret_cast<std::deque<wxWindow *>*>(win->GetClientData())->push_back(win);\n    else if (!wxPendingDelete.Member(win))\n        wxPendingDelete.Append(win); // APslicer : pas de réserve pour ce champ, il est détruit au prochain repos\n#else'),
        (re.compile(r'\A(?![\s\S]*#include <wx/app\.h>)(#include "GUI\.hpp"[^\n]*\n)'), r'\1#include <wx/app.h>\n')])
    # À propos : l'histoire d'OrcaSlicer garde son nom (sinon APslicer se vante d'être « le plus utilisé »)
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        (re.compile(r'_L\(("(?:OrcaSlicer began in|Today, OrcaSlicer is)[^\n]*")\)\);'), r'wxGetTranslation(wxString::FromUTF8(L(\1))));')])
    # Ralentissement à force de passer de Préparer à Aperçu : ces quatre liaisons étaient ajoutées à chaque passage et jamais
    # retirées ; chaque perte du clavier (menu, fenêtre, autre champ) redessinait alors la vue 3D autant de fois. Une seule fois suffit.
    patch('src/slic3r/GUI/GLCanvas3D.hpp', [
        (re.compile(r'\A(?![\s\S]*m_aps_liaisons)([\s\S]*?\n)(\s*bool m_event_handlers_bound[^\n]*\n)'), r'\1\2    bool m_aps_liaisons{false}; // APslicer : liaisons faites une seule fois\n')])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'\n        m_canvas->Bind\((EVT_GLCANVAS_TOOLBAR_HIGHLIGHTER_TIMER|EVT_GLCANVAS_GIZMO_HIGHLIGHTER_TIMER|wxEVT_KILL_FOCUS|wxEVT_MOUSE_CAPTURE_LOST), \[this\]'),
         r'\n        if (!m_aps_liaisons) m_canvas->Bind(\1, [this]'),
        ('        m_event_handlers_bound = true;\n\n', '        m_event_handlers_bound = true;\n        m_aps_liaisons = true;\n\n')])
    # Vérité des textes et des liens (27/12) : licences, adresses mortes, noms de société
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        ('"http://www.angusj.co"', '"https://www.angusj.com"'),
        ('"https://code.google.com/p/shinyprofiler"', '"https://sourceforge.net/projects/shinyprofiler"'),
        ('"https://www.intel.cn/content/www/cn/zh/developer/tools/oneapi/onetbb.html"', '"https://github.com/uxlfoundation/oneTBB"'),
        ('"https://www.prusa3d.com"', '"https://github.com/prusa3d/PrusaSlicer"'),
        (re.compile(r'\A(?![\s\S]*"SpoolmanDB")([\s\S]*?\{ "zlib",[^\n]*\n)'), lambda m: m.group(1) + """        { "Ace", "", "https://github.com/ajaxorg/ace" },\n        { "AsyncMqtt", "", "https://github.com/redboltz/async_mqtt" },\n        { "Assimp", "", "https://github.com/assimp/assimp" },\n        { "Blosc", "", "https://github.com/Blosc/c-blosc" },\n        { "FFmpeg", "", "https://github.com/FFmpeg/FFmpeg" },\n        { "GMP", "", "https://gmplib.org" },\n        { "hidapi", "", "https://github.com/libusb/hidapi" },\n        { "jQuery", "", "https://jquery.com" },\n        { "libdatachannel", "", "https://github.com/paullouisageneau/libdatachannel" },\n        { "libjpeg-turbo", "", "https://github.com/libjpeg-turbo/libjpeg-turbo" },\n        { "libnoise", "", "https://github.com/SoftFever/Orca-deps-libnoise" },\n        { "libpng", "", "https://github.com/glennrp/libpng" },\n        { "mcut", "", "https://github.com/cutdigital/mcut" },\n        { "md4c", "", "https://github.com/mity/md4c" },\n        { "MPFR", "", "https://www.mpfr.org" },\n        { "NLopt", "", "https://github.com/stevengj/nlopt" },\n        { "OpenCV", "", "https://github.com/opencv/opencv" },\n        { "OpenEXR", "", "https://github.com/AcademySoftwareFoundation/openexr" },\n        { "OpenSSL", "", "https://www.openssl.org" },\n        { "OpenVDB", "", "https://github.com/AcademySoftwareFoundation/openvdb" },\n        { "pybind11", "", "https://github.com/pybind/pybind11" },\n        { "Python", "", "https://www.python.org" },\n        { "SolveSpace", "", "https://github.com/solvespace/solvespace" },\n        { "SpoolmanDB", "", "https://github.com/Donkie/SpoolmanDB" },\n        { "Swiper", "", "https://github.com/nolimits4web/swiper" },\n        { "three.js", "", "https://github.com/mrdoob/three.js" },\n        { "wxInspector", "", "https://github.com/Noisyfox/wxInspector" },\n        { "xterm.js", "", "https://github.com/xtermjs/xterm.js" },\n"""),
        (re.compile(r'\A(?![\s\S]*\{ "Bambu Studio")([\s\S]*?    m_entries = \{\n)'), lambda m: m.group(1) + """        { "OrcaSlicer", "", "https://github.com/OrcaSlicer/OrcaSlicer" },\n        { "Bambu Studio", "", "https://github.com/bambulab/BambuStudio" },\n"""),
        ('_L("Orca Slicer is based on PrusaSlicer and BambuStudio")',
         'format_wxstr(_L("Based on %1%, itself based on Bambu Studio, PrusaSlicer and Slic3r by Alessandro Ranellucci and the RepRap community."), "OrcaSlicer")'),
        ('"<font size=\\"5\\">%s.</font><br/>"', '"<font size=\\"5\\">%s</font><br/>"'),
        # « le plus utilisé au monde » : personne ne peut le prouver, on ne l'affirme pas
        (re.compile(r'\n    text_list\.push_back\([^\n]*Today, OrcaSlicer is[^\n]*'), '')])
    for vieux, neuf in (('labels=idee"', 'template=feature_request.yml"'), ('labels=imprimante&title=Imprimante%20manquante%20:%20"', 'template=imprimante_manquante.yml"'),
                        ('labels=probleme"', 'template=bug_report.yml"')):
        patch('src/slic3r/GUI/MainFrame.cpp', [('APslicer/issues/new?' + vieux, 'APslicer/issues/new?' + neuf)])
    patch('src/slic3r/GUI/TroubleshootDialog.cpp', [
        ('issues/new?labels=probleme"', 'issues/new?template=bug_report.yml"'),
        ('"https://github.com/OrcaSlicer/OrcaSlicer/commit/"', '"https://github.com/AntPlayer0/APslicer/commit/"')])
    patch('src/slic3r/GUI/MsgDialog.cpp', [('"https://github.com/SoftFever/OrcaSlicer/releases"', '"https://github.com/AntPlayer0/APslicer/releases"')])
    patch('src/slic3r/GUI/NetworkTestDialog.cpp', [('"OrcaSlicer(GitHub)", "https://github.com/OrcaSlicer/OrcaSlicer"', '"APslicer (GitHub)", "https://github.com/AntPlayer0/APslicer"')])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('strength_settings_top_bottom_shells#paint-penetration-layers', 'multimaterial_settings_multicolor#paint-penetration-layers'),
        ('multimaterial_settings_advanced#maximum-width-of-segmented-region', 'multimaterial_settings_advanced')])
    droits = '@SLIC3R_APP_NAME@ (C) 2026 AntPlayer. Based on OrcaSlicer (C) OrcaSlicer Pte Ltd. GNU AGPL v3'
    for f in ('OrcaSlicer.rc.in', 'OrcaSlicer-gcodeviewer.rc.in'):
        patch('src/dev-utils/platform/msw/' + f, [('VALUE "LegalCopyright", ""', 'VALUE "LegalCopyright", "' + droits + '"'), ('"CompanyName", "SoftFever"', '"CompanyName", "AntPlayer"')])
    patch('src/dev-utils/platform/osx/Info.plist.in', [('@SLIC3R_APP_NAME@ Copyright(C) 2026 OrcaSlicer Pte Ltd All Rights Reserved', droits)])
    patch('src/dev-utils/platform/unix/com.orcaslicer.OrcaSlicer.desktop', [('Name=OrcaSlicer\n', 'Name=APslicer\n')])
    patch('scripts/flatpak/com.orcaslicer.OrcaSlicer.metainfo.xml', [
        ('<name>OrcaSlicer</name>', '<name>APslicer</name>'), ('<name>SoftFever</name>', '<name>AntPlayer</name>'),
        ('<url type="homepage">https://www.orcaslicer.com</url>', '<url type="homepage">https://antplayer0.github.io/APslicer/</url>'),
        ('https://github.com/OrcaSlicer/OrcaSlicer/issues/', 'https://github.com/AntPlayer0/APslicer/issues/'),
        ('    <url type="donation">https://ko-fi.com/SoftFever</url>\n', ''),
        ('<url type="vcs-browser">https://github.com/OrcaSlicer/OrcaSlicer</url>', '<url type="vcs-browser">https://github.com/AntPlayer0/APslicer</url>'),
        ('<p>OrcaSlicer is a powerful', '<p>APslicer, based on OrcaSlicer, is a powerful'), ('OrcaSlicer also provides', 'APslicer also provides')])
    # À propos en japonais et en chinois : la fin des paragraphes disparaissait (pas d'espaces où couper la ligne). Coupe entre deux
    # caractères, jamais au milieu d'un mot latin ni juste avant une ponctuation. Lien du bas : hauteur suffisante.
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        ('bool is_zh = wxGetApp().app_config->get("language") == "zh_CN";',
         'const std::string aps_langue = wxGetApp().app_config->get("language");\n    bool is_zh = aps_langue.rfind("zh", 0) == 0 || aps_langue.rfind("ja", 0) == 0; // APslicer'),
        (re.compile(r'            wxString find_txt = "";\n            wxString count_txt = "";\n[\s\S]*?            staticText->SetLabel\(find_txt\);\n'),
         """            // APslicer : coupe propre des lignes
            const wxString& texte  = text_list[i];
            const wxString  fermants = wxString::FromUTF8("、。，．・：；？！）」』】〉》…ー々ぁぃぅぇぉっゃゅょァィゥェォッャュョ,.:;!?)");
            auto large = [](wxUniChar c) { return c.GetValue() >= 0x2E80; };
            wxString find_txt;
            size_t   debut = 0, coupe = 0;
            for (size_t o = 0; o < texte.length(); ++o) {
                if (o > debut && fermants.Find(texte[o]) == wxNOT_FOUND && (texte[o - 1] == ' ' || large(texte[o]) || large(texte[o - 1])))
                    coupe = o;
                if (staticText->GetTextExtent(texte.Mid(debut, o - debut + 1)).x > FromDIP(506) && o > debut) {
                    if (coupe <= debut) coupe = o;
                    find_txt += texte.Mid(debut, coupe - debut) + wxUniChar(10);
                    debut = coupe;
                }
            }
            find_txt += texte.Mid(debut);
            staticText->SetLabel(find_txt);
"""),
        ('m_html->SetMinSize(wxSize(FromDIP(-1), FromDIP(16)));', 'm_html->SetMinSize(wxSize(FromDIP(-1), FromDIP(22)));')])
    # Accueil : « Orca Cloud » était coupé à côté de « Connexion » ; il passe à la ligne
    patch('resources/web/homepage/css/home.css', [
        (re.compile(r'\A(?![\s\S]*APslicer : nom du service)([\s\S]*?\n)(\.AccountName\n\{)'),
         r'\1/* APslicer : nom du service en entier, sur deux lignes si la place manque */\n.AccountSecondary\n{\n\twhite-space: normal;\n}\n\n\2')])
    # Menu Simple / Avancé / Expert : cadre et flèche invisibles quand la couleur principale se confond avec le fond (jaune sur jaune)
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('dc.SetPen(wxPen(::aptheme::accent(), 1));', 'dc.SetPen(wxPen(::aptheme::accent_bord(Slic3r::GUI::wxGetApp().dark_mode()), 1));'),
        ('dc.SetPen(*wxTRANSPARENT_PEN);\n        dc.SetBrush(wxBrush(::aptheme::accent()));', 'dc.SetPen(*wxTRANSPARENT_PEN);\n        dc.SetBrush(wxBrush(::aptheme::accent_bord(Slic3r::GUI::wxGetApp().dark_mode())));')])
    # Vue 3D en ukrainien : l'apostrophe de « об'єкт » s'affichait « ? »
    patch('src/slic3r/GUI/ImGuiWrapper.cpp', [
        ('    0x0100, 0x024F, // Latin Extended-A and Extended-B\n    0x0370', '    0x0100, 0x024F, // Latin Extended-A and Extended-B\n    0x02B9, 0x02BF, // APslicer : apostrophe ukrainienne\n    0x0370')])
    # Bouton choisi au clavier : cadre à la couleur principale (il restait bleu-vert) ; noir ou blanc sur un bouton rempli
    patch('src/slic3r/GUI/Widgets/Button.cpp', [
        ('wxColour focus_clr = clr_arr[is_dark ? 8 : 9];', 'wxColour focus_clr = style == ButtonStyle::Confirm ? wxColour(is_dark ? "#FFFFFF" : "#262E30") : ::aptheme::accent_texte(is_dark); // APslicer')])
    # Après essai (27/12, 22 h 37) : le nom « Cube » écrit sur l'objet. Ctrl+E l'allumait par erreur et il restait allumé pour toujours :
    # éteint à chaque démarrage, on peut toujours l'allumer pour la séance (menu d'affichage de la vue 3D).
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        ('m_labels.show(wxGetApp().app_config->get_bool("show_labels"));', 'm_labels.show(false); // APslicer : jamais allumé tout seul')])
    # Liens des notifications : à la couleur principale et lisibles (bleu-vert foncé sur gris foncé)
    patch('src/slic3r/GUI/NotificationManager.cpp', [
        ('	m_HyperTextColor = m_is_dark ? ImVec4(0, 0.588, 0.533, 1) : ImVec4(0, 0.588, 0.533, 1);',
         '	const wxColour aps_lien = ::aptheme::accent_texte(m_is_dark); // APslicer\n	m_HyperTextColor = ImVec4(aps_lien.Red() / 255.f, aps_lien.Green() / 255.f, aps_lien.Blue() / 255.f, 1.f);')])

    # Accueil : petit texte sous « Nouveau projet », « Imprimantes »… presque invisible en mode sombre
    patch('resources/web/homepage/css/home.css', [('.MenuDesc\n{\n\tcolor: var(--fg-color-disabled);', '.MenuDesc\n{\n\tcolor: var(--fg-color-label);')])
    # « Afficher les étiquettes » était dans le même petit menu que « Ajouter une forme » : un clic à côté et le nom s'écrivait sur l'objet.
    # Il reste dans le menu d'affichage de la vue 3D, dans Affichage et au clavier.
    patch('src/slic3r/GUI/GUI_Factories.cpp', [
        (re.compile(r'    append_menu_items_copy_paste\(&m_default_menu, false\);\n\n    m_default_menu\.AppendSeparator\(\);\n\n    append_menu_check_item\(&m_default_menu, wxID_ANY, _L\("Show Labels"\)[\s\S]*?m_parent\);\n'),
         '    append_menu_items_copy_paste(&m_default_menu, false); // APslicer : « Show Labels » reste dans le menu d affichage\n')])
    # Nouvelle forme : elle se posait exactement sur celle du milieu (le contrôle de place d'origine se trompe dès qu'il y a deux objets).
    # On cherche la place libre la plus proche du milieu du plateau actif, en tenant compte de la taille de l'objet.
    patch('src/slic3r/GUI/GUI_ObjectList.cpp', [
        ("""    new_object->instances[0]->set_offset(center ? to_3d(Vec2d(empty_cell(0), empty_cell(1)), -new_object->origin_translation.z()) : bb.center());
""", """    Vec2d aps_place(empty_cell(0), empty_cell(1)); // APslicer
    if (center && model.objects.size() > 1) {
        const BoundingBoxf3 plaque = wxGetApp().plater()->get_partplate_list().get_curr_plate()->get_build_volume();
        const Vec2d         milieu(plaque.center().x(), plaque.center().y());
        const double        marge = 10., dx = bb.size().x() / 2. + marge, dy = bb.size().y() / 2. + marge, pas = 5.;
        std::vector<BoundingBoxf3> pris;
        for (const ModelObject* o : model.objects)
            if (o != new_object)
                for (size_t i = 0; i < o->instances.size(); ++i) pris.emplace_back(o->instance_bounding_box(i));
        const int nx = int(plaque.size().x() / pas), ny = int(plaque.size().y() / pas);
        double    mieux = -1.;
        for (int ix = -nx; ix <= nx; ++ix)
            for (int iy = -ny; iy <= ny; ++iy) {
                const Vec2d  c = milieu + pas * Vec2d(ix, iy);
                const double d = (c - milieu).squaredNorm();
                if ((mieux >= 0. && d >= mieux) || c.x() - dx + marge < plaque.min.x() || c.x() + dx - marge > plaque.max.x() ||
                    c.y() - dy + marge < plaque.min.y() || c.y() + dy - marge > plaque.max.y())
                    continue;
                if (std::none_of(pris.begin(), pris.end(), [&](const BoundingBoxf3& b) {
                        return b.min.x() < c.x() + dx && b.max.x() > c.x() - dx && b.min.y() < c.y() + dy && b.max.y() > c.y() - dy; })) {
                    mieux     = d;
                    aps_place = c;
                }
            }
    }
    new_object->instances[0]->set_offset(center ? to_3d(aps_place, -new_object->origin_translation.z()) : bb.center());
""")])

    # « Ajouter des modèles » se répétait dans ce menu après un changement de langue ou de couleurs
    patch('src/slic3r/GUI/GUI_Factories.cpp', [
        ('_L("Add Primitive") , _L("Add Handy models"), _L("Paste"), _L("Show Labels")', '_L("Add Primitive") , _L("Add Handy models"), _L("Add Models"), _L("Paste"), _L("Show Labels")')])
    appliquer_3_4_4(patch)


def appliquer_3_4_4(patch):
    # --- Accueil : page « Mes clouds » (Orca Cloud, Bambu Cloud, Creality Cloud, chacun avec son vrai nom) ---
    patch('src/slic3r/GUI/WebViewDialog.cpp', [
        ('        {"aps_modeles_aide", _u8L("Download Models")},\n    };',
         '''        {"aps_modeles_aide", _u8L("Download Models")},
        {"aps_clouds", _u8L("My clouds")}, // APslicer : page « Mes clouds »
        {"aps_clouds_intro", _u8L("A cloud keeps a copy of your settings on the Internet. Each one belongs to its own company, with its own account. None is required: APslicer works without an account.")},
        {"aps_cloud_orca", _u8L("The online service of OrcaSlicer. It keeps your printer, filament and print settings, and finds them again on another computer.")},
        {"aps_cloud_bambu", _u8L("The service of Bambu Lab, for its own printers: remote printing and settings.")},
        {"aps_cloud_creality", _u8L("The website of Creality: 3D models to download. It opens in the Models tab.")},
        {"aps_cloud_connecte", _u8L("Connected")},
        {"aps_cloud_ouvrir", _u8L("Open")},
        {"aps_cloud_seconnecter", _u8L("Log in")},
        {"aps_cloud_module", _u8L("Install the network plug-in")},
        {"aps_cloud_activer", _u8L("Enable")},
    };''')])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(            else if \(command_str\.compare\("aps_accueil_modeles"\) == 0\) \{\n[^\n]*\n            \}\n)(?!            else if \(command_str\.compare\("aps_accueil_creality)'),
         lambda m: m.group(1) + '''            else if (command_str.compare("aps_accueil_creality") == 0) {
                CallAfter([this] {
                    if (mainframe == nullptr) return;
                    ::aptheme::site_modeles_demande() = "Creality Cloud";
                    mainframe->select_tab(wxString("apslicer_models"));
                });
            }
''')])
    patch('resources/web/homepage/index.html', [
        (re.compile(r'''		<div menu="orca_cloud" class="BtnItem" onClick="GotoCloud\(\)">
			<div>(?:Orca ?)?Cloud</div>'''),
         '''		<div menu="aps_clouds" class="BtnItem" onClick="GotoMenu('aps_clouds')">
			<div data-i18n="aps_clouds">My clouds</div>'''),
        (re.compile(r'(<div id="RightBoard">\n)(?!<!-- APslicer : Mes clouds)'),
         lambda m: m.group(1) + '''<!-- APslicer : Mes clouds -->
<div class="thin-scroll ApsClouds" board="aps_clouds" style="display:none">
	<div class="Content-Title TextS1" data-i18n="aps_clouds">My clouds</div>
	<div class="ApsCloudIntro" data-i18n="aps_clouds_intro">A cloud keeps a copy of your settings on the Internet.</div>
	<div class="ApsCloud" id="ApsCloudOrca">
		<div class="ApsCloudTexte">
			<div class="TextS1">Orca Cloud</div>
			<div class="MenuDesc" data-i18n="aps_cloud_orca">The online service of OrcaSlicer.</div>
			<div class="ApsCloudEtat"><span data-i18n="aps_cloud_connecte">Connected</span> <b></b></div>
		</div>
		<div class="ButtonStyleConfirm ButtonTypeChoice ApsHors" role="button" tabindex="0" onClick="SendSimpleCommand('homepage_orca_login_or_register')" data-i18n="aps_cloud_seconnecter">Log in</div>
		<div class="ButtonStyleRegular ButtonTypeChoice ApsDans" role="button" tabindex="0" onClick="GotoCloud()" data-i18n="aps_cloud_ouvrir">Open</div>
	</div>
	<div class="ApsCloud" id="ApsCloudBambu">
		<div class="ApsCloudTexte">
			<div class="TextS1">Bambu Cloud</div>
			<div class="MenuDesc" data-i18n="aps_cloud_bambu">The service of Bambu Lab, for its own printers.</div>
			<div class="ApsCloudEtat"><span data-i18n="aps_cloud_connecte">Connected</span> <b></b></div>
		</div>
		<div class="ButtonStyleConfirm ButtonTypeChoice ApsHors ApsAvecModule" role="button" tabindex="0" onClick="SendSimpleCommand('homepage_bambu_login_or_register')" data-i18n="aps_cloud_seconnecter">Log in</div>
		<div class="ButtonStyleRegular ButtonTypeChoice ApsHors ApsSansModule" role="button" tabindex="0" onClick="BeginDownloadNetworkPlugin()" data-i18n="aps_cloud_module">Install the network plug-in</div>
		<div class="ButtonStyleRegular ButtonTypeChoice ApsActiver" role="button" tabindex="0" onClick="SendSimpleCommand('aps_accueil_bambu')" data-i18n="aps_cloud_activer">Enable</div>
	</div>
	<div class="ApsCloud">
		<div class="ApsCloudTexte">
			<div class="TextS1">Creality Cloud</div>
			<div class="MenuDesc" data-i18n="aps_cloud_creality">The website of Creality: 3D models to download.</div>
		</div>
		<div class="ButtonStyleRegular ButtonTypeChoice" role="button" tabindex="0" onClick="ApsRaccourci('creality')" data-i18n="aps_cloud_ouvrir">Open</div>
	</div>
</div>
''')])
    patch('resources/web/homepage/js/home.js', [
        (re.compile(r'\A(?![\s\S]*function ApsCloudEtat)([\s\S]*?)(function SetAccountSignedOut\(strProvider\) \{\n  var account = AccountRows\[strProvider\];\n)'),
         lambda m: m.group(1) + '''// APslicer : la page « Mes clouds » montre le même état que la barre de gauche
function ApsCloudEtat(strProvider, strName) {
  var carte = $(strProvider === "orca" ? "#ApsCloudOrca" : "#ApsCloudBambu");
  carte.toggleClass("ApsConnecte", strName !== null);
  carte.find(".ApsCloudEtat b").text(strName || "");
}

''' + m.group(2) + '  ApsCloudEtat(strProvider, null);\n'),
        (re.compile(r'(function SetAccountSignedIn\(strProvider, strAvatar, strName, strHandle\) \{\n  var account = AccountRows\[strProvider\];\n)(?!  ApsCloudEtat)'),
         r'\1  ApsCloudEtat(strProvider, strName);\n'),
        ("""|| [];

    if (providers.indexOf("bbl") >= 0) {
      $("#BambuCloudSection").show();
""", """|| [];

    $("#ApsCloudBambu").toggleClass("ApsEteint", providers.indexOf("bbl") < 0); // APslicer
    if (providers.indexOf("bbl") >= 0) {
      $("#BambuCloudSection").show();
"""),
        ("""    $("#NoPluginTip").css("display", bMissing ? "block" : "none");
    $("#BambuAccount")""", """    $("#NoPluginTip").css("display", bMissing ? "block" : "none");
    $("#ApsCloudBambu").toggleClass("ApsManque", bMissing); // APslicer
    $("#BambuAccount")"""),
        ("addClass(\"BtnItemSelected\");\n\t}\n}\n\nfunction GotoCloud", "addClass(\"BtnItemSelected\");\n\t\t$(\".BtnItem[menu='aps_clouds']\").addClass(\"BtnItemSelected\"); // APslicer\n\t}\n}\n\nfunction GotoCloud"),
    ])
    patch('resources/web/homepage/css/home.css', [
        (re.compile(r'\A(?![\s\S]*\.ApsCloud\b)([\s\S]*)\Z'), lambda m: m.group(1).rstrip('\n') + '''

/* APslicer : page « Mes clouds » */
.ApsClouds { flex: 1 1 auto; box-sizing: border-box; height: 100%; padding: 28px 24px; overflow-y: auto; }
.ApsCloudIntro { max-width: 760px; margin: 10px 0 20px; line-height: 1.5; color: var(--fg-color-label); }
.ApsCloud { display: flex; align-items: center; gap: 24px; max-width: 760px; box-sizing: border-box; padding: 16px 18px; margin-bottom: 12px;
	border: 1px solid var(--border-color); border-radius: 8px; }
.ApsCloudTexte { flex: 1 1 auto; min-width: 0; line-height: 1.45; }
.ApsCloud .ButtonTypeChoice { flex: 0 0 auto; }
.ApsCloudEtat { display: none; margin-top: 4px; color: var(--main-color-fixed); overflow-wrap: anywhere; }
.ApsConnecte .ApsCloudEtat { display: block; }
.ApsConnecte .ApsHors, .ApsCloud:not(.ApsConnecte) .ApsDans, .ApsManque .ApsAvecModule, .ApsCloud:not(.ApsManque) .ApsSansModule,
.ApsEteint .ApsAvecModule, .ApsEteint .ApsSansModule, .ApsCloud:not(.ApsEteint) .ApsActiver { display: none; }
''')])
    # --- Bord réservé : une ligne simple au-dessus de la zone exclue du plateau ---
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'(#include "APslicerBobine\.hpp"\n)(?!#include "APslicerBord)'), r'\1#include "APslicerBord.hpp"\n'),
        (re.compile(r'(        optgroup->append_single_option_line\("parallel_printheads_count"\);\n)(?!        \{ // APslicer : bord)'),
         lambda m: m.group(1) + '''        { // APslicer : bord réservé (ligne de purge de la machine)
            Line bord{L("Reserved edge"), L("Width to keep free on each side of the bed, for example when the printer draws its own purge line there.")};
            ConfigOptionDef repere; // sans option, la ligne ferait planter la page (option_set.front())
            repere.label = L("Reserved edge");
            repere.mode  = comSimple;
            bord.append_option(Option{repere, "aps_bord"});
            bord.widget = apslicer_bouton_bord;
            optgroup->append_line(bord);
        }
''')])
    patch('localization/i18n/list.txt', [
        (re.compile(r'(src/slic3r/GUI/APslicerBobine\.hpp\n)(?!src/slic3r/GUI/APslicerBord)'), r'\1src/slic3r/GUI/APslicerBord.hpp\n')])
    # --- Paramètres avec la police dyslexie : fenêtre et listes assez larges pour leurs textes ---
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('    m_pref_tabs->SelectItem(0);\n\n    m_sizer_body->Add(m_pref_tabs',
         '    m_pref_tabs->SelectItem(0);\n'
         '    if (const int aps_large = m_pref_tabs->GetFullSize() + int(m_pref_tabs->GetCount()) * 16 + FromDIP(20); aps_large > GetMinSize().x)\n'
         '        SetMinSize(wxSize(aps_large, GetMinSize().y)); // APslicer : dernier onglet entier\n\n    m_sizer_body->Add(m_pref_tabs'),
        ('wxDefaultPosition, wxSize(FromDIP(250), -1), 0, nullptr, wxCB_READONLY);', 'wxDefaultPosition, wxSize(aps_largeur_liste(m_parent), -1), 0, nullptr, wxCB_READONLY);'),
        (re.compile(r'\A(?![\s\S]*static int aps_largeur_liste)([\s\S]*?)(PreferencesDialog::PreferencesDialog\(|wxBoxSizer \*PreferencesDialog::create_item_title)'),
         lambda m: m.group(1) + '''// APslicer : 250 de large, plus si la police choisie est plus large (police dyslexie, grand texte)
static int aps_largeur_liste(wxWindow* w)
{
    int t = 0;
    w->GetTextExtent("Automatique (mode tablette)", &t, nullptr, nullptr, nullptr, &Label::Body_14);
    return std::clamp(t + w->FromDIP(48), w->FromDIP(250), w->FromDIP(330));
}

''' + m.group(2))])
    # --- Connexion : trois étapes en images, dans la langue du logiciel (le bouton restait en anglais hors français) ---
    patch('src/slic3r/GUI/PrinterWebView.cpp', [
        (re.compile(r'(        \{"aps_conn_delay", [^\n]*\n)(?!        \{"aps_conn_bouton")'),
         lambda m: m.group(1) + '''        {"aps_conn_bouton", _u8L("Connect a printer")},
        {"aps_conn_img1", _u8L("On the printer's screen, open the network or Wi-Fi settings and note the IP address, for example 192.168.1.42.")},
        {"aps_conn_img2", _u8L("The computer and the printer must be on the same network (same box or router).")},
        {"aps_conn_img3", _u8L("Click the button below and type the address. APslicer finds the type of printer by itself.")},
''')])
    patch('resources/web/orca/missing_connection.html', [
        ('id="ApsConnecter" onclick="ApsConnecter()">+ Connect a printer</button>', 'onclick="ApsConnecter()">+ <span data-i18n="aps_conn_bouton">Connect a printer</span></button>'),
        ("""  if ((navigator.language || "").toLowerCase().indexOf("fr") === 0)
    document.getElementById("ApsConnecter").textContent = "+ Connecter une imprimante";
""", ""),
        ('<div class="container" style="max-width:640px;', '<div class="container" style="max-width:820px;'),
        ('        <p data-i18n="aps_conn_step2">Enter the printer\'s IP address: Wi-Fi, cable (RJ45), or both. APslicer uses whichever answers.</p>\n',
         '''        <div class="aps-etapes">
            <div class="aps-etape"><b>1</b>
                <svg viewBox="0 0 160 110"><rect x="22" y="10" width="116" height="90" rx="6"/><path d="M66 38a20 20 0 0 1 28 0M72 45a11 11 0 0 1 16 0"/><circle class="p" cx="80" cy="52" r="2.500"/><rect class="v" x="38" y="66" width="84" height="20" rx="4"/><text x="80" y="80">192.168.1.42</text></svg>
                <div data-i18n="aps_conn_img1">On the printer's screen, open the network or Wi-Fi settings and note the IP address.</div></div>
            <div class="aps-etape"><b>2</b>
                <svg viewBox="0 0 160 110"><rect x="8" y="34" width="48" height="32" rx="3"/><path d="M2 74h60M56 50h12M92 50h12"/><rect class="v" x="68" y="42" width="24" height="16" rx="3"/><path d="M74 42V28M86 42V28"/><path d="M104 22h44v58h-44zM104 34h44M120 34v8l6 6 6-6v-8M112 70h28"/></svg>
                <div data-i18n="aps_conn_img2">The computer and the printer must be on the same network.</div></div>
            <div class="aps-etape"><b>3</b>
                <svg viewBox="0 0 160 110"><rect x="14" y="16" width="132" height="78" rx="6"/><path d="M14 32h132"/><rect class="v" x="28" y="44" width="104" height="18" rx="4"/><text x="80" y="57">192.168.1.42</text><path d="M66 78l9 8 18-16"/></svg>
                <div data-i18n="aps_conn_img3">Click the button below and type the address.</div></div>
        </div>
'''),
        ('        <div class="aps-note" data-i18n="aps_conn_step2_help">The IP address is shown on the printer\'s screen, in its network or Wi-Fi settings.</div>\n', ''),
        ("  .aps-note { color: #888; margin-top: 10px; line-height: 1.5; }\n", '''  .aps-note { color: var(--fg-color-label); margin-top: 10px; line-height: 1.5; }
  .aps-etapes { display: flex; flex-wrap: wrap; justify-content: center; gap: 16px; margin-top: 22px; }
  .aps-etape { flex: 1 1 210px; max-width: 250px; box-sizing: border-box; padding: 14px; border: 1px solid var(--border-color); border-radius: 8px;
               line-height: 1.45; text-align: center; color: var(--fg-color-text); }
  .aps-etape b { display: block; font-size: 18px; color: var(--main-color-fixed); }
  .aps-etape svg { width: 100%; max-width: 190px; margin: 6px 0 10px; fill: none; stroke: var(--fg-color-label); stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
  .aps-etape svg .v { stroke: var(--main-color-fixed); }
  .aps-etape svg .p { fill: var(--fg-color-label); }
  .aps-etape svg text { fill: var(--fg-color-text); stroke: none; font-size: 11px; text-anchor: middle; }
''')])

    # Couleur d'accent lue au moment du dessin (une variable globale garderait celle du démarrage)
    patch('src/slic3r/GUI/LaneFeedsDialog.cpp', [
        (re.compile(r'static const wxColour ACCENT_COLOR\([^\n]*\);\n'), lambda m: '#define ACCENT_COLOR wxColour(::aptheme::accent_cstr())\n'),
    ])
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('    wxColour active_btn_fg = wxColour("#FEFEFE");\n', '    wxColour active_btn_fg = ::aptheme::texte_lisible(*wxWHITE, ::aptheme::accent());\n'),
    ])
    # Galicien (nouveau chez OrcaSlicer) : pas proposé tant que nos phrases ne sont pas toutes traduites
    patch('src/slic3r/GUI/Preferences.cpp', [('        wxLANGUAGE_GALICIAN,\n', '')])
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'(        \{"aps_mods_no", _u8L\("No, it is original"\)\},\n)(?!        \{"aps_mods_doubt")'),
         lambda m: m[1] + '        {"aps_mods_doubt", _u8L("Not sure? Choose “No, it is original”.")},\n'),
    ])
    # Largeur de pont en % sur une machine à buses mélangées (Snapmaker U1 0,4+0,6) : le pourcentage se calcule sur la
    # plus petite buse, sinon 100 % de la grosse buse était refusé à tort en ligne de commande
    patch('src/libslic3r/PrintConfig.cpp', [
        ('            double abs_width = cfg.get_abs_value(key, max_nozzle_diameter);\n',
         '            double abs_width = cfg.get_abs_value(key, key == "bridge_line_width" ? min_nozzle_diameter : max_nozzle_diameter);\n'),
    ])
    # Ligne avec un bouton et sans champ (« Bord réservé ») : nom lisible aussi en mode sombre
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        (re.compile(r'(        const wxColour\* text_clr = field \? field->label_color\(\) : og_line\.label_color\(\);\n)(?!        // APslicer)'),
         lambda m: m[1] + '        // APslicer : une ligne sans champ prend la couleur habituelle des noms, lisible en clair et en sombre\n'
                   '        const wxColour aps_clr = wxGetApp().get_label_clr_sys();\n'
                   '        if (!field && (text_clr == nullptr || *text_clr == *wxBLACK)) text_clr = &aps_clr;\n'),
    ])
    # « Mes clouds » : Bambu Cloud toujours montré ; éteint dans les Paramètres, un bouton « Activer » l'allume
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(            else if \(command_str\.compare\("aps_accueil_creality"\) == 0\) \{\n(?:(?!            \}\n).*\n)*            \}\n)(?!            else if \(command_str\.compare\("aps_accueil_bambu)'),
         lambda m: m[1] + '            else if (command_str.compare("aps_accueil_bambu") == 0) { // APslicer : Bambu Cloud allumé depuis « Mes clouds »\n'
                   '                CallAfter([this] {\n'
                   '                    app_config->add_cloud_provider(BBL_CLOUD_PROVIDER);\n'
                   '                    app_config->save();\n'
                   '                    if (WebViewPanel* accueil = WebViewPanel::if_built()) accueil->SendCloudProvidersInfo();\n'
                   '                });\n'
                   '            }\n'),
    ])
    # Barre du haut : « Nouveau projet » au lieu de « Sans titre » tant que le projet n'a pas de nom (affichage seulement)
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(    //update topbar title\n)(?!    const wxString affiche)([\s\S]*?\n\}\n)'),
         lambda m: m[1] + '    const wxString affiche = m_project_name == _L("Untitled") ? _L("New Project") : m_project_name; // APslicer\n'
                   + m[2].replace('SetTitle(m_project_name', 'SetTitle(affiche')),
        ('        title = "*" + m_project_name;\n    else\n        title = m_project_name;\n',
         '        title = "*";\n    title += m_project_name == _L("Untitled") ? _L("New Project") : m_project_name; // APslicer\n'),
    ])
    # « Imprimer » : jamais grisé parce que le profil choisi n'a pas d'adresse (APslicerImprimer.hpp)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('    else if (action == eSendGcode)\n    {\n        if (!current_plate->is_slice_result_valid())\n            enable = false;\n        if (!can_send_gcode())\n            enable = false;\n',
         '    else if (action == eSendGcode)\n    {\n        // APslicer : sans adresse, le clic propose de connecter l\'imprimante (APslicerImprimer.hpp)\n        if (!current_plate->is_slice_result_valid())\n            enable = false;\n'),
        # Plaque déjà découpée (l'Aperçu découpe tout seul) : le bouton grisé dit pourquoi
        ('    const SideButton* b = imprimer ? m_print_btn : m_slice_btn;\n    return b != nullptr ? b->GetLabel() : wxString();\n',
         '    const SideButton* b = imprimer ? m_print_btn : m_slice_btn;\n'
         '    if (!imprimer && b != nullptr && !b->IsEnabled() && m_slice_select == eSlicePlate && m_plater != nullptr &&\n'
         '        !m_plater->is_background_process_slicing()) {\n'
         '        const PartPlate* plaque = m_plater->get_partplate_list().get_curr_plate();\n'
         '        if (plaque != nullptr && plaque->is_slice_result_valid()) return _L("Already sliced");\n'
         '    }\n'
         '    if (!imprimer && b != nullptr && !apslicer_plusieurs_plaques()) return _L("Slice"); // une seule plaque : pas de choix à faire\n'
         '    return b != nullptr ? b->GetLabel() : wxString();\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(#include "APslicerBoutonsBas\.hpp"\n)(?!#include "APslicerImprimer\.hpp")'), r'\1#include "APslicerImprimer.hpp"\n'),
        ('        return;\n\n    PrintHostJob upload_job(physical_printer_config);\n',
         '        return;\n\n    // APslicer : pas d\'adresse dans le profil choisi : celle d\'un autre profil du même modèle, ou la fenêtre de connexion\n'
         '    DynamicPrintConfig aps_envoi;\n'
         '    if (aps_adresse(*physical_printer_config).empty()) {\n'
         '        aps_envoi = *physical_printer_config;\n'
         '        if (!aps_choisir_connexion(this, aps_envoi)) return;\n'
         '        physical_printer_config = &aps_envoi;\n'
         '    }\n\n    PrintHostJob upload_job(physical_printer_config);\n'),
        # le bouton propose « Imprimer » d'office quand ce modèle est connecté dans un autre profil
        (re.compile(r'(                                 : MainFrame::PrintSelectType::eSendGcode;\n        \}\n)(?!        // APslicer : même modèle)'),
         r'\1        // APslicer : même modèle connecté dans un autre profil\n'
         r'        if (print_btn_type != MainFrame::PrintSelectType::ePrintPlate && !aps_connexions_du_modele().empty())\n'
         r'            print_btn_type = MainFrame::PrintSelectType::eSendGcode;\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.hpp', [
        (re.compile(r'(    bool        apslicer_bouton_actif\(bool imprimer\) const;\n)(?!    bool        apslicer_plusieurs_plaques)'),
         r'\1    bool        apslicer_plusieurs_plaques() const;\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*bool MainFrame::apslicer_plusieurs_plaques)([\s\S]*?)(bool MainFrame::apslicer_bouton_actif\(bool imprimer\) const\n)'),
         lambda m: m[1] + 'bool MainFrame::apslicer_plusieurs_plaques() const\n{\n    return m_plater != nullptr && m_plater->get_partplate_list().get_plate_count() > 1;\n}\n\n' + m[2]),
    ])

    # « Imprimer » juste après une connexion : le changement de profil annule la découpe, et le nom du fichier ne peut plus être
    # calculé (« un index non entier… », initial_tool). On redécoupe, puis la fenêtre d'envoi s'ouvre toute seule.
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(    void on_action_send_gcode\(SimpleEvent&\);\n)(?!    int m_aps_imprimer_apres)'),
         r'\1    int m_aps_imprimer_apres{0}; // APslicer : envoi après la découpe : 2 = attend la découpe, 1 = relancé, 0 = rien\n'),
        (re.compile(r'(        unsigned int state = this->p->update_restart_background_process\(false, false\);\n        if \(state & priv::UPDATE_BACKGROUND_PROCESS_INVALID\)\n            return;\n)(?!        // APslicer)(        default_output_file = this->p->background_process\.output_filepath_for_project\(\n            into_path\(this->p->get_project_filename\("\.3mf"\)\)\);\n    \} catch \(const Slic3r::PlaceholderParserError& ex\) \{\n        // Show the error with monospaced font\.\n        show_error\(this, ex\.what\(\), true\);\n        return;\n    \} catch \(const std::exception& ex\) \{\n        show_error\(this, ex\.what\(\), false\);\n        return;\n    \}\n    default_output_file = fs::path\(Slic3r::fold_utf8_to_ascii\(default_output_file\.string\(\)\)\);\n    if \(use_3mf\) \{)'),
         r'\1        // APslicer : découpe plus à jour : la refaire avant (une seule fois), puis revenir ici\n'
         r'        const bool deja_relance = this->p->m_aps_imprimer_apres == 1;\n'
         r'        this->p->m_aps_imprimer_apres = 0;\n'
         r'        if (plate_idx == PLATE_CURRENT_IDX && this->p->printer_technology == ptFFF && !deja_relance && !this->p->background_process.finished()) {\n'
         r'            this->p->m_aps_imprimer_apres = 2;\n'
         r'            wxPostEvent(this, SimpleEvent(EVT_GLTOOLBAR_SLICE_PLATE));\n'
         r'            return;\n'
         r'        }\n\2'),
        (re.compile(r'(        this->background_process\.get_current_plate\(\)->update_slice_result_valid_state\(slice_valid\);\n    \}\n)(?!    // APslicer : « Imprimer »)'),
         r'\1    // APslicer : « Imprimer » attendait la fin de cette découpe\n'
         r'    if (m_aps_imprimer_apres == 2) {\n        m_aps_imprimer_apres = evt.success() ? 1 : 0;\n'
         r'        if (evt.success()) q->CallAfter([this] { q->send_gcode_legacy(); });\n'
         r'    }\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        # l'adresse est vérifiée avant l'envoi (une box peut en changer) ; le profil n'est pas modifié
        (re.compile(r'(        if \(!aps_choisir_connexion\(this, aps_envoi\)\) return;\n        physical_printer_config = &aps_envoi;\n    \})\n(?!    aps_envoi = )'),
         r'\1\n    aps_envoi = DynamicPrintConfig(*physical_printer_config);\n    aps_verifier_adresse(this, aps_envoi);\n    physical_printer_config = &aps_envoi;\n'),
    ])

    # Envoyer la même plaque à plusieurs imprimantes (APslicerPlusieurs.hpp)
    patch('src/slic3r/Utils/CrealityPrint.cpp', [
        (re.compile(r'\A(?![\s\S]*int apslicer_creality_etat)([\s\S]*?)(// Sends the CFS slot query and returns the reply)'),
         lambda m: m[1] + """// APslicer : l'imprimante envoie son état dès la connexion
int apslicer_creality_etat(const std::string& hote)
{
    try {
        net::io_context                      ioc;
        websocket::stream<beast::tcp_stream> ws{ioc};
        ws_connect(ioc, ws, hote, "9999", std::chrono::seconds(3));
        const auto fin = std::chrono::steady_clock::now() + std::chrono::seconds(4);
        beast::get_lowest_layer(ws).expires_at(fin);
        const json j = json::parse(ws_await_reply(ioc, ws, fin, "\\"state\\"", [](const std::string&) { return true; }), nullptr, false);
        beast::error_code ec;
        beast::get_lowest_layer(ws).socket().close(ec);
        if (!j.is_object() || !j.contains("state")) return -2;
        return j["state"].is_number_integer() ? j["state"].get<int>() : j["state"].is_string() ? std::atoi(j["state"].get<std::string>().c_str()) : -2;
    } catch (const std::exception& e) {
        BOOST_LOG_TRIVIAL(info) << "APslicer : " << hote << " ne répond pas : " << e.what();
        return -1;
    }
}

""" + m[2]),
    ])
    patch('src/slic3r/Utils/PrintHost.hpp', [
        (re.compile(r'(    std::unique_ptr<PrintHost> printhost;\n)(?!    std::vector<std::unique_ptr<PrintHost>> aps_autres)'),
         r'\1    std::vector<std::unique_ptr<PrintHost>> aps_autres; // APslicer : la même plaque pour ces imprimantes aussi\n'),
        (re.compile(r'(        , printhost\(std::move\(other\.printhost\)\)\n)(?!        , aps_autres)'), r'\1        , aps_autres(std::move(other.aps_autres))\n'),
        (re.compile(r'(        printhost   = std::move\(other\.printhost\);\n)(?!        aps_autres)'), r'\1        aps_autres  = std::move(other.aps_autres);\n'),
    ])
    patch('src/slic3r/GUI/BackgroundSlicingProcess.cpp', [
        ('    GUI::wxGetApp().printhost_job_queue().enqueue(std::move(m_upload_job));\n',
         """    // APslicer : une copie du fichier par imprimante (la file efface chaque fichier après son envoi)
    std::vector<PrintHostJob> aps_suite;
    for (std::unique_ptr<PrintHost>& hote : m_upload_job.aps_autres) {
        PrintHostJob j;
        j.upload_data = m_upload_job.upload_data;
        j.upload_data.source_path = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("." SLIC3R_APP_KEY ".upload.%%%%-%%%%-%%%%-%%%%");
        for (auto it = j.upload_data.extended_info.begin(); it != j.upload_data.extended_info.end();) // bobines du boîtier : propres à la première imprimante
            it = it->first.rfind("colorMatch_", 0) == 0 ? j.upload_data.extended_info.erase(it) : std::next(it);
        std::string erreur;
        if (copy_file(m_upload_job.upload_data.source_path.string(), j.upload_data.source_path.string(), erreur) != SUCCESS)
            throw Slic3r::ExportError(_utf8(L("Copying of the temporary G-code to the output G-code failed.")));
        j.printhost = std::move(hote);
        aps_suite.push_back(std::move(j));
    }
    m_upload_job.aps_autres.clear();
    GUI::wxGetApp().printhost_job_queue().enqueue(std::move(m_upload_job)); // APslicer : la première, puis les autres
    for (PrintHostJob& j : aps_suite) GUI::wxGetApp().printhost_job_queue().enqueue(std::move(j));
"""),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r"    // APslicer : pas d'adresse dans le profil choisi[^\n]*\n[\s\S]*?\n    physical_printer_config = &aps_envoi;\n"),
         "    // APslicer : quelle(s) imprimante(s) ? Adresses connues, recherche sur le réseau, puis la fenêtre de connexion (APslicerImprimer.hpp)\n"
         "    DynamicPrintConfig aps_envoi = *physical_printer_config;\n"
         "    std::vector<DynamicPrintConfig> aps_autres;\n"
         "    if (p->m_aps_imprimer_apres == 1) { aps_envoi = p->m_aps_envoi; aps_autres = p->m_aps_autres; } // déjà choisi, la découpe vient d'être refaite\n"
         "    else if (!aps_preparer_envoi(this, aps_envoi, aps_autres)) return;\n"
         "    p->m_aps_envoi  = aps_envoi;\n"
         "    p->m_aps_autres = aps_autres;\n"
         "    physical_printer_config = &aps_envoi;\n"),
        (re.compile(r'(    int m_aps_imprimer_apres\{0\};[^\n]*\n)(?!    DynamicPrintConfig m_aps_envoi)'),
         r'\1    DynamicPrintConfig m_aps_envoi;\n    std::vector<DynamicPrintConfig> m_aps_autres;\n'),
        (re.compile(r'(        upload_job\.upload_data\.source_path = p->m_print_job_data\._3mf_path;\n    \}\n)(?!\n    // APslicer : les autres)'),
         r'\1\n    // APslicer : les autres imprimantes cochées\n    for (DynamicPrintConfig& c : aps_autres)\n        if (std::unique_ptr<PrintHost> hote(PrintHost::get_print_host(&c)); hote) upload_job.aps_autres.push_back(std::move(hote));\n'),
    ])
    # Réglage modifié (libellé, catégorie, fenêtre des changements) : dans la couleur choisie, pas toujours en orange.
    # Les avertissements restent orange : là, la couleur a un sens. Flèches « revenir en arrière » : undo.svg, revert_btn.svg, toolbar_reset*.svg
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(                m_color_highlight_label_default = texte;\n            \}\n        \}\n    \}\n)(?!    m_color_label_modified = ::aptheme)'),
         r'\1    m_color_label_modified = ::aptheme::accent_texte(is_dark_mode); // APslicer : réglage modifié, dans la couleur choisie\n'),
        (re.compile(r'(const wxColour GUI_App::get_label_default_clr_modified\(\)\n\{\n)    return dark_mode\(\) \? wxColour\(253, 111, 40\) : wxColour\(252, 77, 1\);\n'),
         r'\1    return ::aptheme::accent_texte(dark_mode()); // APslicer\n'),
    ])
    # Onglets Impression / Imprimantes / Filaments : menu du préréglage à taille raisonnable et réglable, « Enregistrer » à côté
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerPoignee\.hpp")([\s\S]*?#include "Tab\.hpp"\n)'), r'\1#include "APslicerPoignee.hpp"\n'),
        ('        m_top_sizer->Add(m_presets_choice, 3, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing())); // APslicer : plus large que la recherche\n',
         '        m_top_sizer->Add(m_presets_choice, 0, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing()));\n'
         '        m_top_sizer->Add(new ApsPoigneeProfil(m_top_panel, m_presets_choice, m_search_item), 0, wxALIGN_CENTER_VERTICAL); // APslicer : largeur réglable\n'),
        ('    m_top_sizer->Add(m_search_item      , 1, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(SidebarProps::ContentMargin())); // APslicer : toujours affichée\n',
         '    m_top_sizer->Add(m_search_item      , 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(SidebarProps::ContentMargin())); // APslicer : toujours affichée\n'
         '    m_top_sizer->AddStretchSpacer(1); // APslicer : tout reste groupé à gauche\n'),
    ])
    # Même plaque pour une imprimante d'un autre modèle : redécoupée en arrière-plan (APslicerAutreModele.hpp), après l'envoi de la plaque
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerAutreModele\.hpp")([\s\S]*?#include "APslicerImprimer\.hpp"\n)'), r'\1#include "APslicerAutreModele.hpp"\n'),
        (re.compile(r'(    std::vector<DynamicPrintConfig> m_aps_autres;\n)(?!    std::vector<ApsConnexion> m_aps_differentes)'),
         r'\1    std::vector<ApsConnexion> m_aps_differentes, m_aps_a_redecouper; // autres modèles : choisis, puis en attente de la fin de l\'envoi\n'
         r'    bool m_aps_seulement_differentes{false};\n    PrintHostUpload m_aps_envoi_commun;\n    void aps_redecouper();\n'),
        ('    if (p->m_aps_imprimer_apres == 1) { aps_envoi = p->m_aps_envoi; aps_autres = p->m_aps_autres; } // déjà choisi',
         '    if (p->m_aps_imprimer_apres == 1) { aps_envoi = p->m_aps_envoi; aps_autres = p->m_aps_autres; } // choix déjà fait'),
        ('    else if (!aps_preparer_envoi(this, aps_envoi, aps_autres)) return;\n',
         '    else if (!aps_preparer_envoi(this, aps_envoi, aps_autres, p->m_aps_differentes, p->m_aps_seulement_differentes)) return;\n'),
        ('    p->export_gcode(fs::path(), false, std::move(upload_job));\n',
         '    p->m_aps_a_redecouper = p->m_aps_differentes; // APslicer : les autres modèles, une fois cet envoi préparé\n'
         '    p->m_aps_envoi_commun = upload_job.upload_data;\n'
         '    if (p->m_aps_seulement_differentes) { p->aps_redecouper(); return; }\n'
         '    p->export_gcode(fs::path(), false, std::move(upload_job)); // APslicer\n'),
        (re.compile(r"(    // APslicer : « Imprimer » attendait la fin de cette découpe\n    if \(m_aps_imprimer_apres == 2\) \{\n[^\n]*\n[^\n]*\n    \}\n)(?!    else if \(!m_aps_a_redecouper)"),
         r'\1    else if (!m_aps_a_redecouper.empty()) {\n        if (evt.success()) q->CallAfter([this] { aps_redecouper(); });\n        else m_aps_a_redecouper.clear(); // annulé ou en erreur : on ne continue pas sans la personne\n    }\n'),
        (re.compile(r'(?<!\} // aps_redecouper\n)\nThumbnailsList Plater::priv::generate_thumbnails\('), lambda m: """
// APslicer : la plaque pour les imprimantes d'un autre modèle, l'une après l'autre, en arrière-plan. Le projet ouvert ne change pas.
void Plater::priv::aps_redecouper()
{
    const std::vector<ApsConnexion> liste = std::move(m_aps_a_redecouper);
    m_aps_a_redecouper.clear();
    PartPlate* plaque = partplate_list.get_curr_plate();
    if (plaque == nullptr || wxGetApp().preset_bundle == nullptr) return;
    const std::vector<int> filaments = plaque->get_extruders();
    if (filaments.size() > 1) {
        show_error(q, _L("This plate uses several filaments: APslicer cannot slice it again by itself for another printer model. Choose that printer, check the colors, then print."));
        return;
    }
    for (const ApsConnexion& c : liste) {
        try {
            auto config = std::make_shared<DynamicPrintConfig>(aps_config_autre_modele(*wxGetApp().preset_bundle, c.profil, filaments.empty() ? 0 : size_t(std::max(1, filaments.front()) - 1)));
            auto modele = std::make_shared<Model>(aps_modele_autre_plateau(model, [plaque](size_t o, size_t i) { return plaque->contain_instance(int(o), int(i)); }, *config));
            // les images de la pièce viennent de la vue 3D : préparées ici, dans le fil principal
            auto images = std::make_shared<ThumbnailsList>();
            for (const auto& [format, taille] : GCodeThumbnails::make_and_check_thumbnail_list(*config).first)
                for (ThumbnailData& d : generate_thumbnails(ThumbnailsParams{{taille}, true, true, true, true, partplate_list.get_curr_plate_index()}, Camera::EType::Ortho))
                    images->push_back(std::move(d));
            auto fichier = std::make_shared<fs::path>(fs::temp_directory_path() / fs::unique_path("." SLIC3R_APP_KEY ".upload.%%%%-%%%%-%%%%-%%%%"));
            auto fini    = std::make_shared<bool>(false);
            const std::string texte = format(_u8L("Slicing for %1%"), c.nom);
            queue_job(q->get_ui_job_worker(),
                [config, modele, images, fichier, fini, texte](Job::Ctl& ctl) {
                    *fini = aps_decouper_autre_modele(*modele, *config, fichier->string(),
                        [&ctl, &texte](int pct) { ctl.update_status(std::clamp(pct, 0, 99), texte); return !ctl.was_canceled(); },
                        [images](const ThumbnailsParams& p) {
                            ThumbnailsList l;
                            for (const ThumbnailData& d : *images)
                                if (!p.sizes.empty() && l.empty() && int(d.width) == int(p.sizes.front().x()) && int(d.height) == int(p.sizes.front().y())) l.push_back(d);
                            return l;
                        });
                    ctl.update_status(100, texte);
                },
                [this, c, fichier, fini, commun = m_aps_envoi_commun](bool annule, std::exception_ptr& erreur) {
                    std::string message;
                    if (erreur) {
                        try { std::rethrow_exception(erreur); }
                        catch (const std::exception& e) { message = e.what(); }
                        catch (...) { message = "?"; }
                        erreur = nullptr;
                    }
                    if (annule || !*fini) {
                        boost::system::error_code ec;
                        fs::remove(*fichier, ec);
                        if (!message.empty()) show_error(q, from_u8(c.nom + " : " + message));
                        return;
                    }
                    DynamicPrintConfig connexion = c.config;
                    PrintHostJob       envoi(&connexion);
                    if (envoi.empty()) return;
                    envoi.upload_data.source_path = *fichier;
                    envoi.upload_data.post_action = commun.post_action;
                    std::string nom = Slic3r::fold_utf8_to_ascii(commun.upload_path.stem().string() + "_" + connexion.opt_string("printer_model"));
                    std::replace(nom.begin(), nom.end(), ' ', '_');
                    envoi.upload_data.upload_path = nom + ".gcode";
                    wxGetApp().printhost_job_queue().enqueue(std::move(envoi));
                });
        } catch (const std::exception& e) {
            show_error(q, from_u8(c.nom + " : " + e.what()));
        }
    }
} // aps_redecouper

ThumbnailsList Plater::priv::generate_thumbnails("""),
    ])
    # Bambu Lab : « Imprimer avec Bambu Connect » (programme officiel), à côté des autres choix du bouton Imprimer
    patch('src/slic3r/GUI/MainFrame.hpp', [
        (re.compile(r'(        ePrintMultiMachine   = 9)\n'), r'\1,\n        eApsBambuConnect     = 10 // APslicer\n'),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerBambuConnect\.hpp")([\s\S]*?#include "MainFrame\.hpp"\n)'), r'\1#include "APslicerBambuConnect.hpp"\n'),
        (re.compile(r'(    case MainFrame::ePrintMultiMachine:   return "print_multi_machine";\n)(?!    case MainFrame::eApsBambuConnect)'),
         r'\1    case MainFrame::eApsBambuConnect:     return "bambu_connect";\n'),
        (re.compile(r'(    case MainFrame::ePrintMultiMachine:   return _L\("Send to Multi-device"\);\n)(?!    case MainFrame::eApsBambuConnect)'),
         r'\1    case MainFrame::eApsBambuConnect:     return _L("Print with Bambu Connect"); // APslicer\n'),
        (re.compile(r'(    actions\.push_back\(eExportSlicedFile\);\n    actions\.push_back\(eExportAllSlicedFile\);\n)(?!    if \(preset_bundle && preset_bundle->is_bbl_vendor)'),
         r'\1    if (preset_bundle && preset_bundle->is_bbl_vendor()) actions.push_back(eApsBambuConnect); // APslicer\n'),
        ('            /* else if (m_print_select == ePrintMultiMachine)\n',
         '            else if (m_print_select == eApsBambuConnect)\n                aps_ouvrir_bambu_connect(m_plater); // APslicer\n            /* APslicer : else if (m_print_select == ePrintMultiMachine)\n'),
        ('    else if (action == eExportSlicedFile)\n    {\n', '    else if (action == eExportSlicedFile || action == eApsBambuConnect)\n    {\n'),
    ])
    # Pastilles de couleur des filaments : toujours un contour qui se détache, quel que soit le fond
    patch('src/slic3r/GUI/wxExtensions.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerTheme\.hpp")([\s\S]*?#include "FilamentBitmapUtils\.hpp"\n)'), r'\1#include "APslicerTheme.hpp"\n'),
        ('        if (clr.Red() > 224 && clr.Blue() > 224 && clr.Green() > 224) {\n            dc.SetPen(*wxGREY_PEN);\n            dc.DrawRectangle(0, 0, icon_width, icon_height);\n        }\n',
         '        dc.SetPen(wxPen(::aptheme::contour(clr), std::max(1, icon_height / 18))); // APslicer : contour visible sur tous les fonds\n'
         '        dc.SetBrush(*wxTRANSPARENT_BRUSH);\n        dc.DrawRectangle(0, 0, icon_width, icon_height);\n'),
        (re.compile(r'(            // Set transparent background mode for text rendering\n)(?=            dc\.SetBackgroundMode)'),
         '            // APslicer : plusieurs couleurs : un trait foncé puis un trait clair, visibles sur tous les fonds\n'
         '            dc.SetPen(wxPen(wxColour(60, 60, 60)));\n            dc.DrawRectangle(0, 0, icon_width, icon_height);\n'
         '            dc.SetPen(wxPen(wxColour(230, 230, 230)));\n            dc.DrawRectangle(1, 1, icon_width - 2, icon_height - 2);\n\n'
         '            // Transparent background for the text (APslicer)\n'),
    ])
    patch('src/slic3r/GUI/GCodeViewer.cpp', [
        (re.compile(r'(    draw_list->AddRectFilled\(min, max, ImGuiWrapper::to_ImU32\(color\)\);\n)(?=\}\n)'),
         r'\1    const wxColour bord = ::aptheme::contour(wxColour(color.r_uchar(), color.g_uchar(), color.b_uchar())); // APslicer : visible sur tous les fonds\n'
         r'    draw_list->AddRect(min, max, IM_COL32(bord.Red(), bord.Green(), bord.Blue(), 255));\n'),
    ])
    patch('src/slic3r/GUI/Gizmos/GLGizmoMmuSegmentation.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "slic3r/GUI/APslicerTheme\.hpp")([\s\S]*?#include "GLGizmoMmuSegmentation\.hpp"\n)'),
         r'\1#include "slic3r/GUI/APslicerTheme.hpp"\n\n#include <imgui/imgui.h>\n\n'
         r'// APslicer : contour visible sur tous les fonds, comme les autres pastilles\n'
         r'static ImU32 aps_contour(const Slic3r::ColorRGBA& c)\n{\n    const wxColour b = ::aptheme::contour(wxColour(c.r_uchar(), c.g_uchar(), c.b_uchar()));\n'
         r'    return IM_COL32(b.Red(), b.Green(), b.Blue(), 255);\n}\n'),
        ('ImVec2(start_position.x + height + height / 2, start_position.y + height), IM_COL32_BLACK);', 'ImVec2(start_position.x + height + height / 2, start_position.y + height), aps_contour(extruders_colors[extruder_idx]));'),
        ('ImVec2(p.x + height + height / 2, p.y + height), IM_COL32_BLACK);', 'ImVec2(p.x + height + height / 2, p.y + height), aps_contour(extruders_colors[selection_idx]));'),
    ])
    # La pastille peut mesurer un ou deux points de plus que son bouton : le bouton prend sa taille, sinon le contour est rogné
    patch('src/slic3r/GUI/PresetComboBoxes.cpp', [
        (re.compile(r'(            clr_picker->SetBitmap\(\*get_extruder_color_icon\("#F0F0F0FF", [^\n]*\n)(?!        \{ // APslicer)'),
         r'\1        { // APslicer : bouton à la taille de la pastille, contour compris\n'
         r'            const int cote = std::max(clr_picker->FromDIP(20), int(lround(2 * wxGetApp().em_unit())));\n'
         r'            clr_picker->SetMinSize(wxSize(cote, cote));\n'
         r'            clr_picker->SetSize(wxSize(cote, cote));\n        }\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        ('        p->m_flushing_volume_btn->SetBorderColor(wxColour("#FF6F00"));\n',
         '        p->m_flushing_volume_btn->SetBorderColor(::aptheme::accent_texte(wxGetApp().dark_mode())); // APslicer : modifié = couleur choisie\n'),
    ])
    # La couleur choisie est lue AVANT de calculer celle des réglages modifiés : au démarrage, ils restaient en orange (29/12)
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('void GUI_App::init_label_colours()\n{\n    bool is_dark_mode = dark_mode();\n    m_color_label_modified',
         'void GUI_App::init_label_colours()\n{\n    bool is_dark_mode = dark_mode();\n'
         '    if (app_config != nullptr) // APslicer : la couleur choisie d\'abord, les suivantes en dépendent\n'
         '        ::aptheme::set_accent(app_config->get("apslicer_accent").empty() ? std::string(::aptheme::default_hex()) : app_config->get("apslicer_accent"));\n'
         '    m_color_label_modified'),
        (re.compile(r'(    m_color_label_modified = ::aptheme::accent_texte\(is_dark_mode\);[^\n]*\n)(?!    ImGuiWrapper::COL_MODIFIED)'),
         r'\1    ImGuiWrapper::COL_MODIFIED = ImVec4(m_color_label_modified.Red() / 255.f, m_color_label_modified.Green() / 255.f, m_color_label_modified.Blue() / 255.f, 1.f); // outils 3D\n'),
    ])
    patch('src/slic3r/GUI/ImGuiWrapper.hpp', [('    static const ImVec4 COL_MODIFIED;\n', '    static ImVec4 COL_MODIFIED; // APslicer : suit la couleur choisie\n')])
    patch('src/slic3r/GUI/ImGuiWrapper.cpp', [('const ImVec4 ImGuiWrapper::COL_MODIFIED ', 'ImVec4 ImGuiWrapper::COL_MODIFIED ')])
    patch('src/slic3r/GUI/Widgets/SwitchButton.cpp', [
        ('std::make_pair(0xF1754F, (int) StateColor::Normal)', 'std::make_pair(::aptheme::hexl(0), (int) StateColor::Normal)'),
        ('std::make_pair(0xF1754E, (int) StateColor::NotChecked)', 'std::make_pair(::aptheme::hexl(0), (int) StateColor::NotChecked)'),
    ])

    # Plus aucun dossier ni fichier « orcaslicer » sur le PC (29/12) : tout ce qu'APslicer écrit porte son nom,
    # et les anciens sont renommés ou effacés s'ils sont vides, sans rien perdre
    patch('src/libslic3r/Model.cpp', [
        (re.compile(r'(// BBS: backup dir\n)(?=std::string Model::get_backup_path\(\)\n)'),
         r'\1// APslicer : enlève les dossiers vides laissés dans les fichiers temporaires de Windows. Un dossier qui contient encore\n'
         r'// un projet n’est jamais touché (remove refuse un dossier non vide).\n'
         r'static void aps_ranger_dossiers_vides(const boost::filesystem::path& racine)\n{\n'
         r'    boost::system::error_code ec;\n    std::vector<boost::filesystem::path> jours;\n'
         r'    for (boost::filesystem::directory_iterator it(racine, ec), fin; !ec && it != fin; it.increment(ec))\n'
         r'        jours.push_back(it->path());\n'
         r'    for (const auto& jour : jours)\n        if (boost::filesystem::is_directory(jour, ec)) boost::filesystem::remove(jour, ec);\n'
         r'    boost::filesystem::remove(racine, ec);\n}\n\n'),
        ('        buf << "/orcaslicer_model/";\n',
         '        static std::once_flag aps_une_fois;\n'
         '        std::call_once(aps_une_fois, [&parent_path] { // APslicer : dossier d\'avant la 3.4.7, à côté du nôtre\n'
         '            aps_ranger_dossiers_vides(parent_path.parent_path() / "orcaslicer_model");\n'
         '            aps_ranger_dossiers_vides(parent_path / "open_projects");\n        });\n'
         '        buf << "/open_projects/";\n'),
        (re.compile(r'(#include "Model\.hpp"\n)(?![\s\S]*?#include <mutex>)'), r'\1#include <mutex>\n'),
    ])
    patch('src/slic3r/GUI/Mcp/McpPaths.cpp', [('/ "orca_action_replay"', '/ "apslicer_action_replay"')])
    patch('src/slic3r/Utils/InstanceID.cpp', [
        ('    return boost::filesystem::path(base_dir) / ".orcaslicer_machine_id";\n',
         '    // APslicer : son propre nom ; l\'ancien fichier est renommé, le numéro reste le même\n'
         '    const boost::filesystem::path nouveau = boost::filesystem::path(base_dir) / ".apslicer_machine_id";\n'
         '    const boost::filesystem::path ancien  = boost::filesystem::path(base_dir) / ".orcaslicer_machine_id";\n'
         '    boost::system::error_code ec;\n'
         '    if (!boost::filesystem::exists(nouveau, ec) && boost::filesystem::exists(ancien, ec))\n'
         '        boost::filesystem::rename(ancien, nouveau, ec);\n'
         '    return nouveau;\n'),
    ])
    patch('src/slic3r/plugin/PluginFsUtils.cpp', [
        ('    return (fs::path(data_dir()) / "orca_plugins").string();\n',
         '    // APslicer : son propre nom ; l\'ancien dossier est renommé avec tout ce qu\'il contient (s\'il est bloqué, on continue avec lui)\n'
         '    const fs::path nouveau = fs::path(data_dir()) / "apslicer_plugins", ancien = fs::path(data_dir()) / "orca_plugins";\n'
         '    boost::system::error_code ec;\n'
         '    if (!fs::exists(nouveau, ec) && fs::exists(ancien, ec)) {\n'
         '        fs::rename(ancien, nouveau, ec);\n        if (ec) return ancien.string();\n    }\n'
         '    return nouveau.string();\n'),
        ('    add_or_create_dir(fs::path(data_dir()) / "orca_plugins");', '    add_or_create_dir(fs::path(get_orca_plugins_dir()));'),
    ])
    patch('src/slic3r/plugin/PluginLoader.cpp', [
        ('    return boost::filesystem::path(data_dir()) / "orca_plugins";', '    return boost::filesystem::path(get_orca_plugins_dir());')])
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    for f in glob.glob(os.path.join(ROOT, 'tests/slic3rutils/*.[ch]pp')) + glob.glob(os.path.join(ROOT, 'tools/mcp/*.py')):
        patch(os.path.relpath(f, ROOT), [('"orca_plugins"', '"apslicer_plugins"')])
    # Windows : la grosse bibliothèque du dossier d'installation (OrcaSlicer.dll). Pas « APslicer.dll » : son fichier
    # de symboles porterait le même nom que celui d'APslicer.exe
    patch('src/OrcaSlicer_app_msvc.cpp', [('OrcaSlicer.dll', 'APslicer_core.dll')])
    patch('src/CMakeLists.txt', [
        ('    add_library(OrcaSlicer SHARED OrcaSlicer.cpp OrcaSlicer.hpp)\nelse ()',
         '    add_library(OrcaSlicer SHARED OrcaSlicer.cpp OrcaSlicer.hpp)\n'
         '    set_target_properties(OrcaSlicer PROPERTIES OUTPUT_NAME "APslicer_core") # chargée par APslicer.exe\nelse ()')])
    patch('CMakeLists.txt', [
        ('''set (CPACK_NSIS_EXTRA_INSTALL_COMMANDS "ExecWait '$SYSDIR\\\\\\\\ie4uinit.exe -show'")''',
         '''set (CPACK_NSIS_EXTRA_INSTALL_COMMANDS "Delete '$INSTDIR\\\\\\\\OrcaSlicer.dll'\\nExecWait '$SYSDIR\\\\\\\\ie4uinit.exe -show'")''')])
    for f in ('scripts/check_exception_throw_info.ps1', 'scripts/test_check_exception_throw_info.ps1'):
        patch(f, [('OrcaSlicer.pdb', 'APslicer_core.pdb'), ('OrcaSlicer.dll', 'APslicer_core.dll')], required=False)
    # Windows : nom enregistré pour l'ouverture des .3mf, .stl… (il était partagé avec OrcaSlicer s'il est installé)
    patch('scripts/msix/AppxManifest.xml', [('<rescap3:MigrationProgId>Orca.Slicer.1<', '<rescap3:MigrationProgId>APslicer.1<')], required=False)
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('= L" Orca.Slicer.1";', '= L"APslicer.1";'),
        ('    is_new |= set_into_win_registry(HKEY_CURRENT_USER, reg_prog_id_command.c_str(), prog_command.c_str());\n    if (is_new)\n',
         '    is_new |= set_into_win_registry(HKEY_CURRENT_USER, reg_prog_id_command.c_str(), prog_command.c_str());\n'
         '    // APslicer : l\'ancien nom est effacé s\'il ouvre bien ce logiciel (sinon il appartient à OrcaSlicer, on n\'y touche pas)\n'
         '    const std::wstring ancien = reg_base + L"\\\\ Orca.Slicer.1";\n'
         '    wchar_t            ancien_commande[2 * MAX_PATH] = {};\n'
         '    DWORD              ancien_taille = sizeof(ancien_commande);\n'
         '    if (::RegGetValueW(HKEY_CURRENT_USER, (ancien + L"\\\\Shell\\\\Open\\\\Command").c_str(), nullptr, RRF_RT_REG_SZ, nullptr, ancien_commande,\n'
         '                       &ancien_taille) == ERROR_SUCCESS && prog_command == ancien_commande)\n'
         '        ::RegDeleteTreeW(HKEY_CURRENT_USER, ancien.c_str());\n'
         '    if (is_new)\n'),
    ])
    # Cohabitation avec OrcaSlicer (29/12) : rien en commun, ni dossiers, ni compte, ni numéros, ni fichiers.
    # 1. Fichiers temporaires : un dossier APslicer à part (les calibrages et les .step y prenaient le même nom que chez OrcaSlicer)
    patch('src/OrcaSlicer.cpp', [
        ('    std::string temp_path = per_user_temp_dir(wxFileName::GetTempDir().utf8_str().data(), per_user_temp_id());\n    // Some',
         '    std::string temp_path = per_user_temp_dir(wxFileName::GetTempDir().utf8_str().data(), per_user_temp_id());\n'
         '#ifdef _WIN32\n    temp_path += "/APslicer"; // APslicer : son propre dossier, rien en commun avec OrcaSlicer\n#endif\n    // Some')])
    patch('src/libslic3r/utils.cpp', [('return base + "/orcaslicer_" + user_id;', 'return base + "/apslicer_" + user_id;')])
    patch('tests/libslic3r/test_utils.cpp', [('/orcaslicer_', '/apslicer_')])
    # 2. Compte : la clé de connexion change à chaque usage ; partagée, chaque logiciel déconnectait l'autre
    patch('src/slic3r/Utils/OrcaCloudServiceAgent.cpp', [
        ('SECRET_STORE_SERVICE = "OrcaSlicer/Auth";\n',
         'SECRET_STORE_SERVICE = "APslicer/Auth";   // APslicer : sa propre connexion\n'
         'constexpr const char* SECRET_STORE_ANCIEN  = "OrcaSlicer/Auth"; // avant la 3.4.7, partagée avec OrcaSlicer\n'),
        ('L"Local\\\\OrcaTokenRefresh_"', 'L"Local\\\\APslicerTokenRefresh_"'),
        ('                if (!out_secret.empty()) {\n                    secret_stored = true;\n                    return true;\n                }\n            }\n        }\n    }\n\n    return false;\n',
         '                if (!out_secret.empty()) {\n                    secret_stored = true;\n                    return true;\n                }\n            }\n'
         '#ifdef _WIN32\n'
         '            // APslicer : reprend une fois la connexion d\'avant, sauf si OrcaSlicer est installé (elle est alors à lui)\n'
         '            if (!GUI::apslicer_logiciel_installe("OrcaSlicer") && store.Load(SECRET_STORE_ANCIEN, username, secret) && secret.IsOk()) {\n'
         '                out_secret.assign(static_cast<const char*>(secret.GetData()), secret.GetSize());\n'
         '                if (!out_secret.empty()) {\n'
         '                    if (store.Save(SECRET_STORE_SERVICE, SECRET_STORE_USER, secret))\n'
         '                        store.Delete(SECRET_STORE_ANCIEN);\n'
         '                    secret_stored = true;\n                    return true;\n                }\n            }\n'
         '#endif\n        }\n    }\n\n    return false;\n'),
        ('#include "libslic3r/PresetBundle.hpp"\n\n#if defined(_WIN32)\n#include <Windows.h>\n#endif\n',
         '#include "libslic3r/PresetBundle.hpp"\n\n#if defined(_WIN32)\n#include <Windows.h>\n#include "slic3r/GUI/APslicerUrl.hpp"\n#endif\n'),
    ])
    # 3. Agents IA : un autre numéro de port, sinon le deuxième logiciel ouvert ne peut pas démarrer le sien
    patch('src/slic3r/GUI/Mcp/McpOptions.hpp', [('kDefaultPort = 13619;', 'kDefaultPort = 13629; // APslicer : OrcaSlicer prend 13619')])
    for f in ('tests/slic3rutils/test_mcp_config.cpp', 'docs/HLSD/mcp-server.md', 'tools/mcp/README.md'):
        patch(f, [('== 13619)', '== 13629)'), ('port is 13619,', 'port is 13629,'), ('(13619)', '(13629)'), ('port=13619,', 'port=13629,')], required=False)
    # 4. Linux : ses propres raccourcis et icônes dans le menu
    patch('src/slic3r/GUI/DesktopIntegrationDialog.cpp', [
        ('com.orcaslicer.OrcaSlicer', 'com.antplayer.APslicer'), ('%2%OrcaSlicer%3%.png', '%2%APslicer%3%.png'),
        ('%2%OrcaSlicer-gcodeviewer%3%.png', '%2%APslicer-gcodeviewer%3%.png'),
        ('"Name=OrcaSlicer', '"Name=APslicer'), ('"Icon=OrcaSlicer', '"Icon=APslicer'),
        ('OrcaSlicerGcodeViewer%2%.desktop', 'APslicerGcodeViewer%2%.desktop'), ('OrcaSlicerURLProtocol', 'APslicerURLProtocol')])
    patch('src/dev-utils/platform/unix/com.orcaslicer.OrcaSlicer.desktop', [
        ('application/x-amf;x-scheme-handler/orcaslicer;', 'application/x-amf;x-scheme-handler/apslicer;x-scheme-handler/orcaslicer;')])
    # 5. Mac : sa propre identité, sinon macOS prend les deux logiciels pour le même
    for f in ('src/dev-utils/platform/osx/Info.plist.in', 'cmake/modules/MacOSXBundleInfo.plist.in'):
        patch(f, [('<string>com.orcaslicer.OrcaSlicer</string>', '<string>com.antplayer.APslicer</string>'),
                  ('      <array>\n        <string>orcasliceropen</string>\n', '      <array>\n        <string>apslicer</string>\n        <string>orcasliceropen</string>\n')])
    patch('CMakeLists.txt', [('BUNDLE_IDENTIFIER "com.orcaslicer.OrcaSlicer")', 'BUNDLE_IDENTIFIER "com.antplayer.APslicer")'),
                             ('058245e8-20e0-4a95-9ab7-1acfe17ad511', '7c1f0a52-3b7e-4d0c-9a55-6d1f2b8e4c37')])
    # Onglet Modèles : les sites voient le vrai navigateur, pas « Bambu Studio » (MakerWorld lui envoyait une page faite pour ce logiciel)
    patch('src/slic3r/GUI/Widgets/WebView.hpp', [
        ('CreateWebView(wxWindow *parent, wxString const &url);',
         'CreateWebView(wxWindow *parent, wxString const &url, bool navigateur = false); // APslicer : navigateur = page d\'un site, vue comme par un vrai navigateur')])
    patch('src/slic3r/GUI/Widgets/WebView.cpp', [
        ('    bool m_script_handler_added = false;\n};', '    bool m_script_handler_added = false;\n    bool m_navigateur = false; // APslicer : page d\'un site\n};'),
        ('CreateWebView(wxWindow * parent, wxString const & url)\n', 'CreateWebView(wxWindow * parent, wxString const & url, bool navigateur)\n'),
        ('#ifdef __WIN32__\n        webView->SetUserAgent(wxString::Format("Mozilla/5.0 (Windows',
         '#ifdef __WIN32__\n        if (navigateur) // APslicer\n            static_cast<WebViewEdge*>(webView)->SetColorScheme(Slic3r::GUI::wxGetApp().dark_mode() ? COREWEBVIEW2_PREFERRED_COLOR_SCHEME_DARK : COREWEBVIEW2_PREFERRED_COLOR_SCHEME_LIGHT);\n'
         '        else\n        webView->SetUserAgent(wxString::Format("Mozilla/5.0 (Windows'),
        ('wxBORDER_NONE);\n#ifdef __linux__\n        webView->SetUserAgent(', 'wxBORDER_NONE);\n        if (!navigateur) // APslicer\n#ifdef __linux__\n        webView->SetUserAgent('),
        ('CallAfter([webView, addScriptMessageHandler] {\n#endif\n            if (', 'CallAfter([webView, addScriptMessageHandler, navigateur] {\n#endif\n            if (navigateur) {\n                // APslicer : un site n\'a pas à parler au logiciel\n            } else if ('),
        ('    webView->SetRefData(new WebViewRef(webView));\n    g_webviews.push_back(webView);', '    webView->SetRefData(new WebViewRef(webView));\n    webview_ref(webView)->m_navigateur = navigateur; // APslicer\n    g_webviews.push_back(webView);'),
        ('    for (auto webView : g_webviews) {\n#ifdef __linux__', '    for (auto webView : g_webviews) {\n        if (WebViewRef* ref = webview_ref(webView); ref != nullptr && ref->m_navigateur) { // APslicer : la page du site reste ouverte\n'
         '#ifdef __WIN32__\n            if (auto* edge = dynamic_cast<WebViewEdge*>(webView))\n                edge->SetColorScheme(dark ? COREWEBVIEW2_PREFERRED_COLOR_SCHEME_DARK : COREWEBVIEW2_PREFERRED_COLOR_SCHEME_LIGHT);\n#endif\n            continue;\n        }\n#ifdef __linux__'),
    ])
    # Creality : « surveillance par la caméra » demandée avant d'imprimer, à côté de la calibration (cochée au départ)
    patch('src/slic3r/GUI/PrintHostDialogs.hpp', [
        ('    bool        m_enableSelfTest;\n    PrintHost*  m_printhost;\n', '    bool        m_enableSelfTest;\n    int         m_surveillance{-1}; // APslicer : -1 pas demandé, 0 non, 1 oui\n    PrintHost*  m_printhost;\n')])
    patch('src/slic3r/GUI/PrintHostDialogs.cpp', [
        ('        group_sizer->Add(checkbox_sizer);\n        group_sizer->AddSpacer(VERT_SPACING);\n    }\n\n    // --- Color mapping UI ---\n',
         '        group_sizer->Add(checkbox_sizer);\n        group_sizer->AddSpacer(VERT_SPACING);\n    }\n\n'
         '    // APslicer : la caméra arrête une impression ratée (réglage gardé dans l\'imprimante)\n    {\n'
         '        m_surveillance      = app_config->get("recent", "apslicer_creality_surveillance") == "0" ? 0 : 1;\n'
         '        auto checkbox_sizer = new wxBoxSizer(wxHORIZONTAL);\n        auto checkbox       = new ::CheckBox(this);\n'
         '        checkbox->SetValue(m_surveillance == 1);\n        checkbox->Bind(wxEVT_TOGGLEBUTTON, [this](wxCommandEvent& e) {\n'
         '            m_surveillance = e.IsChecked() ? 1 : 0;\n'
         '            wxGetApp().app_config->set("recent", "apslicer_creality_surveillance", m_surveillance ? "1" : "0");\n            e.Skip();\n        });\n'
         '        checkbox_sizer->Add(checkbox, 0, wxALL | wxALIGN_CENTER, FromDIP(2));\n'
         '        auto checkbox_text = new wxStaticText(this, wxID_ANY, _L("Enable AI monitoring of printing"));\n'
         '        checkbox_text->SetFont(::Label::Body_13);\n        checkbox_text->SetForegroundColour(StateColor::darkModeColorFor(wxColour("#323A3D")));\n'
         '        checkbox_sizer->Add(checkbox_text, 0, wxALL | wxALIGN_CENTER, FromDIP(2));\n'
         '        group_sizer->Add(checkbox_sizer);\n        group_sizer->AddSpacer(VERT_SPACING);\n    }\n\n    // --- Color mapping UI (APslicer) ---\n'),
        ('    info["enableSelfTest"] = m_enableSelfTest ? "1" : "0";\n\n    // Color mapping: colorMatch_0',
         '    info["enableSelfTest"] = m_enableSelfTest ? "1" : "0";\n    if (m_surveillance >= 0) info["apsSurveillance"] = m_surveillance ? "1" : "0"; // APslicer\n\n    // Color mapping: colorMatch_0')])
    patch('src/slic3r/Utils/CrealityPrint.cpp', [
        ('expires_after(ws_settings.reply);\n\n        const std::vector<std::string> commands = start_print_commands(multi_color, gcode_path, extended_info);\n',
         'expires_after(ws_settings.reply);\n\n        // APslicer : détection par la caméra et mise en pause, réglées juste avant le départ\n'
         '        if (const auto s = extended_info.find("apsSurveillance"); s != extended_info.end())\n'
         '            ws_send(ioc, ws, to_string(s->second == "1" ? json{{"method", "set"}, {"params", {{"aiSw", 1}, {"aiDetection", 1}, {"aiPausePrint", 1}}}} :\n'
         '                                                          json{{"method", "set"}, {"params", {{"aiDetection", 0}}}}));\n'
         '        const std::vector<std::string> commands = start_print_commands(multi_color, gcode_path, extended_info);\n')])
    # Un modèle qui arrive s'adapte à l'imprimante : couleurs, taille, place (APslicerArrivee.hpp)
    patch('src/slic3r/GUI/Plater.cpp', [
        ('#include "APslicerAutreModele.hpp"\n#include "APslicerListe', '#include "APslicerAutreModele.hpp"\n#include "APslicerArrivee.hpp"\n#include "APslicerListe'),
        ('(load_model && !load_config)) {\n                        std::set<int> extruderIds;',
         '(load_model && !load_config)) {\n                        // APslicer : une seule couleur si l\'imprimante ne change pas de filament toute seule\n'
         '                        aps_adapter_couleurs(q, model);\n                        std::set<int> extruderIds;'),
        ('            BOOST_LOG_TRIVIAL(info) << __FUNCTION__ << ":" << __LINE__ << boost::format(", before load_model_objects, count %1%")%model.objects.size();\n            auto loaded_idxs',
         '            // APslicer : pièce plus grande que l\'imprimante : redimensionner, importer quand même ou annuler\n'
         '            if (!is_project_file && !load_old_project && !aps_verifier_taille(q, model, Vec3d(this->bed.build_volume().bounding_volume2d().size().x(), this->bed.build_volume().bounding_volume2d().size().y(), this->bed.build_volume().printable_height())))\n'
         '                continue;\n'
         '            BOOST_LOG_TRIVIAL(info) << __FUNCTION__ << ":" << __LINE__ << boost::format(", APslicer: before load_model_objects, count %1%")%model.objects.size();\n            auto loaded_idxs'),
        ('        auto loaded_idxs = load_model_objects(new_model->objects, false, false, new_model_auto_drop,\n',
         '        if (!aps_verifier_taille(q, *new_model, Vec3d(this->bed.build_volume().bounding_volume2d().size().x(), this->bed.build_volume().bounding_volume2d().size().y(), this->bed.build_volume().printable_height()))) { // APslicer\n'
         '            q->skip_thumbnail_invalid = false;\n            return empty_result;\n        }\n'
         '        auto loaded_idxs = load_model_objects(new_model->objects, false /* APslicer */, false, new_model_auto_drop,\n'),
        ('    q->schedule_background_process(true);\n    q->mark_plate_toolbar_image_dirty();\n    if (invalid_bed_exclude_area) {',
         '    // APslicer : pièces d\'un projet étranger rangées sur le plateau, un autre seulement s\'il manque de la place\n'
         '    if (load_model && !load_config && !obj_idxs.empty() && std::any_of(input_files.begin(), input_files.end(), [](const fs::path& p) { return boost::algorithm::iends_with(p.string(), ".3mf"); }))\n'
         '        aps_ranger_si_besoin(obj_idxs);\n'
         '    q->schedule_background_process(true);\n    q->mark_plate_toolbar_image_dirty(); // APslicer\n    if (invalid_bed_exclude_area) {'),
        ('            else if (max_ratio > 10) {', '            else if (allow_negative_z && max_ratio > 10) {'),
        ('const fs::path& file)\n{\n    if (is_geometry_only_3mf(file.string()))',
         'const fs::path& file)\n{\n    // APslicer : un modèle téléchargé dans l\'onglet Modèles n\'apporte que ses pièces, jamais ses réglages ni ses plateaux\n'
         '    if (file.parent_path().filename() == "apslicer_modeles")\n        return LoadType::LoadGeometry;\n    if (is_geometry_only_3mf(file.string()))'),
    ])
    # Sélection : Ctrl + glisser à vide = rectangle (comme Maj), Ctrl+A marche même si le clavier est ailleurs dans « Préparer »
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        ('            if (evt.LeftDown() && evt.ShiftDown() && m_picking_enabled && m_layers_editing.state != LayersEditing::Editing) {',
         '            // APslicer : Ctrl + glisser dans le vide sélectionne aussi par rectangle, en gardant ce qui est déjà choisi\n'
         '            // (dans les Paramètres, le simple glisser sur le plateau vide peut faire pareil ; à côté du plateau, il tourne toujours la vue)\n'
         '            const bool aps_vide = !evt.AltDown() && !any_gizmo_active && m_hover_volume_idxs.empty() && m_canvas_type == CanvasView3D;\n'
         '            const bool aps_zone = aps_vide && (evt.CmdDown() || (aps_sur_plateau() && wxGetApp().app_config->get_bool("apslicer_zone_plateau")));\n'
         '            if (evt.LeftDown() && (evt.ShiftDown() || aps_zone) &&\n'
         '                m_picking_enabled && m_layers_editing.state != LayersEditing::Editing) {'),
        ('start_dragging(m_mouse.position, evt.ShiftDown() ? GLSelectionRectangle::Select', 'start_dragging(m_mouse.position, evt.ShiftDown() || aps_zone ? GLSelectionRectangle::Select'),
        ('            //if (evt.ShiftDown() || evt.AltDown())\n            if (evt.ShiftDown())\n',
         '            //if (evt.ShiftDown() || evt.AltDown())\n            if (m_rectangle_selection.get_state() == GLSelectionRectangle::Select) // APslicer : touche relâchée avant la souris : la sélection compte quand même\n'),
        ('                _update_selection_from_hover();\n\n            m_rectangle_selection.stop_dragging();\n        }\n        else if (evt.LeftUp() && !m_mouse.dragging && m_hover_ghost_head >= 0)',
         '                _update_selection_from_hover();\n\n'
         '            // APslicer : simple clic sur un plateau, sans tracer de zone : ce plateau est choisi, comme d\'habitude\n'
         '            const bool aps_clic = !evt.ShiftDown() && !evt.CmdDown() && m_rectangle_selection.get_width() < 4.f && m_rectangle_selection.get_height() < 4.f && aps_sur_plateau();\n'
         '            m_rectangle_selection.stop_dragging();\n            if (aps_clic) click_plate(m_hover_plate_idxs.front(), false, Vec2d::Zero());\n        }\n'
         '        else if (evt.LeftUp() && !m_mouse.dragging && m_hover_ghost_head >= 0)'),
        ('    bool any_gizmo_active = m_gizmos.get_current() != nullptr;\n',
         '    // APslicer : la souris est sur le plateau lui-même (pas sur ses petits boutons)\n'
         '    const auto aps_sur_plateau = [this] { return !m_hover_plate_idxs.empty() && m_hover_plate_idxs.front() % int(PartPlate::GRABBER_COUNT) == 0; };\n'
         '    bool any_gizmo_active = m_gizmos.get_current() != nullptr; // APslicer\n'),
        ('        if (selected_object_idx >= 0)\n            post_event(SimpleEvent(EVT_GLCANVAS_SWITCH_TO_OBJECT));\n        else\n',
         '        if (selected_object_idx >= 0)\n            post_event(SimpleEvent(EVT_GLCANVAS_SWITCH_TO_OBJECT));\n'
         '        else if (m_canvas_type == CanvasView3D && m_picking_enabled && !any_gizmo_active && m_hover_volume_idxs.empty() && aps_sur_plateau()) {\n'
         '            // APslicer : double-clic sur le plateau : toutes ses pièces sont sélectionnées\n'
         '            m_mouse.ignore_left_up = true;\n            post_event(SimpleEvent(EVT_GLCANVAS_SELECT_CURR_PLATE_ALL));\n        }\n        else\n'),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        ('    const Choices drag_actions = {{"0", L("None")}, {"1", L("Pan")}, {"2", L("Rotate")}};\n    t.choice(',
         '    // APslicer\n    t.checkbox("apslicer_zone_plateau", L("Drag on the plate to select an area"),\n'
         '               {L("Dragging on an empty spot of the plate draws a selection area. Dragging beside the plate still turns the view.")});\n'
         '    const Choices drag_actions = {{"0", L("None")}, {"1", L("Pan")}, {"2", L("Rotate")}}; // APslicer\n    t.choice('),
    ])
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('    if (canvas == nullptr || focus == canvas->get_wxglcanvas() || focus_is_text_field(focus) || m_plater->sidebar().IsDescendant(focus))\n        return false;\n    switch',
         '    if (canvas == nullptr || focus == canvas->get_wxglcanvas() || focus_is_text_field(focus))\n        return false;\n'
         '    // APslicer : tout sélectionner sans devoir cliquer d\'abord sur la vue 3D ; Suppr, Copier… marchent juste après\n'
         '    if (m_plater->is_view3D_shown() && chord == wxGetApp().shortcuts().binding(Shortcut::SelectAll)) {\n'
         '        m_plater->select_curr_plate_all();\n        if (canvas->get_wxglcanvas() != nullptr) canvas->get_wxglcanvas()->SetFocus();\n        return true;\n    }\n'
         '    if (m_plater->sidebar().IsDescendant(focus))\n        return false;\n    switch'),
    ])
    # Tour de purge : Suppr la retire comme une pièce, en décochant son réglage (avant : refus sans explication)
    patch('src/slic3r/GUI/Plater.cpp', [
        ('    return !get_selection().is_empty() && !get_selection().is_wipe_tower();\n}\n\nbool Plater::priv::can_delete_all() const',
         '    return !get_selection().is_empty(); // APslicer : la tour de purge aussi (voir remove_selected)\n}\n\nbool Plater::priv::can_delete_all() const'),
        ('    if (!p->can_delete())\n        return;\n\n    Plater::TakeSnapshot snapshot(this, "Delete Selected Objects");\n',
         '''    if (!p->can_delete())
        return;

    // APslicer : la tour de purge n'est pas une pièce, elle vient d'un réglage : la supprimer décoche ce réglage
    if (p->get_curr_selection().is_wipe_tower()) {
        const auto regler = [](bool oui) {
            Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINT);
            if (tab == nullptr) return;
            DynamicPrintConfig conf = *tab->get_config();
            conf.set_key_value("enable_prime_tower", new ConfigOptionBool(oui));
            tab->load_config(conf);
            tab->on_value_change("enable_prime_tower", oui); // mêmes avertissements que la case à cocher
        };
        p->get_current_canvas3D()->deselect_all();
        regler(false);
        const auto* tour = wxGetApp().preset_bundle->prints.get_edited_preset().config.option<ConfigOptionBool>("enable_prime_tower");
        if (tour != nullptr && !tour->value)
            get_notification_manager()->push_notification(NotificationType::CustomNotification, NotificationManager::NotificationLevel::RegularNotificationLevel,
                _u8L("Prime tower removed: its setting is now off. Without it, colors may mix a little."), _u8L("Put it back"),
                [regler](wxEvtHandler*) { wxGetApp().CallAfter([regler] { regler(true); }); return true; });
        return;
    }

    Plater::TakeSnapshot snapshot(this, "Delete Selected Objects"); // APslicer
'''),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        ('            if (n == "delete" || n == "clone") return p->can_delete();\n',
         '            if (n == "delete") return p->can_delete();\n            if (n == "clone") return p->can_delete() && !m_selection.is_wipe_tower();\n'),
    ])
    # Bouton « Aide » à côté de « Éditer » : la visite, les conseils d'impression, les demandes
    patch('src/slic3r/GUI/BBLTopbar.cpp', [
        (re.compile(r'(    ID_APSL_EDITER, [^\n]*\n)(?!    ID_APSL_AIDE)'), r'\1    ID_APSL_AIDE,\n'),
        (re.compile(r'(                  _L\("Customize APslicer: order of the tabs and printers, tools shown, position of the bars"\)\);\n)(?!    this->AddSpacer\(FromDIP\(10\)\);\n    this->AddTool\(ID_APSL_AIDE)'),
         r"""\1    this->AddSpacer(FromDIP(10));
    this->AddTool(ID_APSL_AIDE, _L("Help"), create_scaled_bitmap("topbar_aps_aide", nullptr, TOPBAR_ICON_SIZE));
"""),
        (re.compile(r'\A(?![\s\S]*aps_visite\(\))([\s\S]*?\}, ID_APSL_EDITER\); // APslicer\n)'),
         r"""\1    this->Bind(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, [this](wxAuiToolBarEvent&) { // APslicer
        wxMenu menu;
        const auto ligne = [&menu](const wxString& texte, void (*action)()) {
            menu.Bind(wxEVT_MENU, [action](wxCommandEvent&) { wxGetApp().CallAfter([action] { action(); }); }, menu.Append(wxID_ANY, texte)->GetId());
        };
        ligne(_L("Discover APslicer") + dots, [] { aps_visite(); });
        ligne(_L("Improve my prints") + dots, [] { aps_guide(wxGetApp().mainframe); });
        menu.AppendSeparator();
        ligne(_L("Ask for a printer, suggest an idea or report a problem"),
              [] { wxLaunchDefaultBrowser("https://github.com/AntPlayer0/APslicer/issues/new/choose", wxBROWSER_NEW_WINDOW); });
        PopupToolMenu(ID_APSL_AIDE, menu);
    }, ID_APSL_AIDE);
"""),
        (re.compile(r'\A(?![\s\S]*FindTool\(ID_APSL_AIDE\))([\s\S]*?        editer->SetBitmap\([^\n]*\n)'),
         r"""\1    if (wxAuiToolBarItem* aide = this->FindTool(ID_APSL_AIDE)) // APslicer
        aide->SetBitmap(create_scaled_bitmap("topbar_aps_aide", this, TOPBAR_ICON_SIZE));
"""),
        (re.compile(r'(#include "APslicerPerso\.hpp"\n)(?!#include "APslicerGuide\.hpp")'), r'\1#include "APslicerGuide.hpp"\n#include "APslicerVisite.hpp"\n'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('    BOOST_LOG_TRIVIAL(info) << "finished post_init";\n//BBS',
         '    if (!m_automation || app_config->get("apslicer_visite_vue") == "montrer")\n        CallAfter([] { aps_visite_premiere_fois(); }); // APslicer : la visite, une seule fois\n\n    BOOST_LOG_TRIVIAL(info) << "finished post_init";\n\n//BBS'),
        (re.compile(r'\A(?![\s\S]*#include "APslicerVisite\.hpp")([\s\S]*?#include "libslic3r/I18N\.hpp"\n#include "libslic3r/Point\.hpp"\n)'), r'\1#include "APslicerVisite.hpp" // après libslic3r/I18N.hpp\n'),
    ])
