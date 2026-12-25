"""APslicer 2 : barre d'outils au-dessus du plateau réunissant les outils des autres slicers, sans doublon.
OrcaSlicer a déjà ceux de Bambu Studio et de Creality Print (ajouter, plateau, orienter, ranger, instances, séparer,
hauteur de couche variable, couper, booléen, peinture des supports / de la couture / des couleurs / du fuzzy skin,
texte, SVG, mesure, assemblage, simplifier, oreilles de bordure). PrusaSlicer a en plus, dans sa barre : Supprimer,
Tout supprimer, Copier et Coller. On les ajoute (ils existent déjà dans le logiciel, en raccourcis et menus)."""
import re

FR = {'Delete all': 'Tout supprimer'}

ITEMS = '''
    // APslicer : outils de la barre de PrusaSlicer, Bambu Studio et Creality Print (déjà dans les menus et raccourcis d'APslicer)
    for (const auto& [nom, icone, bulle] : std::vector<std::tuple<const char*, const char*, const char*>>{
             {"delete", "aps_delete", L("Delete")},
             {"deleteall", "aps_delete_all", L("Delete all")},
             {"copy", "aps_copy", L("Copy")},
             {"paste", "aps_paste", L("Paste")},
             {"clone", "aps_clone", L("Clone")},
             {"undo", "aps_undo", L("Undo")},
             {"redo", "aps_redo", L("Redo")},
             {"selectall", "aps_selectall", L("Select All")},
             {"center", "aps_center", L("Center")},
             {"drop", "aps_drop", L("Drop")},
             {"mirrorx", "aps_mirrorx", L("Mirror along the X axis")},
             {"mirrory", "aps_mirrory", L("Mirror along the Y axis")},
             {"fill", "aps_fill", L("Fill bed with copies")},
             {"fit", "aps_fit", L("Scale to build volume")},
             {"fix", "aps_fix", L("Fix Model")}}) {
        item.name          = nom;
        item.icon_filename = std::string(icone) + (m_is_dark ? "_dark.svg" : ".svg");
        item.tooltip       = _u8L(bulle);
        item.sprite_id++;
        item.left.toggable        = false;
        item.left.render_callback = nullptr;
        const std::string n       = nom;
        item.left.action_callback = [this, n]() {
            if (m_canvas == nullptr) return;
            if (n == "delete") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_DELETE));
            else if (n == "deleteall") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_DELETE_ALL));
            else if (n == "copy") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_COPY));
            else if (n == "paste") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_PASTE));
            else if (n == "clone") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_CLONE));
            else if (Plater* p = wxGetApp().plater()) {
                if (n == "undo") p->undo();
                else if (n == "redo") p->redo();
                else if (n == "selectall") p->select_all();
                else if (n == "center") p->center_selection();
                else if (n == "drop") p->drop_selection();
                else if (n == "mirrorx") p->mirror(X);
                else if (n == "mirrory") p->mirror(Y);
                // Après le clic : ces actions peuvent ouvrir une fenêtre
                else if (n == "fill") m_canvas->CallAfter([p]() { p->fill_bed_with_copies(); });
                else if (n == "fit") m_canvas->CallAfter([p]() { p->scale_selection_to_fit_print_volume(); });
                else if (n == "fix") m_canvas->CallAfter([]() { wxGetApp().obj_list()->fix_through_cgal(); });
            }
        };
        item.visibility_callback  = GLToolbarItem::Default_Visibility_Callback;
        item.enabling_callback    = [this, n]() -> bool {
            Plater* p = wxGetApp().plater();
            if (p == nullptr) return false;
            if (n == "delete" || n == "clone") return p->can_delete();
            if (n == "deleteall") return p->can_delete_all();
            if (n == "copy") return p->can_copy_to_clipboard();
            if (n == "paste") return p->can_paste_from_clipboard();
            if (n == "undo") return p->can_undo();
            if (n == "redo") return p->can_redo();
            if (n == "selectall") return !p->model().objects.empty();
            if (n == "center") return m_selection.can_center();
            if (n == "drop") return !m_selection.is_empty() && !m_selection.is_wipe_tower() && m_selection.can_drop();
            if (n == "mirrorx" || n == "mirrory") return p->can_mirror();
            if (n == "fill") return p->can_increase_instances();
            if (n == "fit") return p->can_scale_to_print_volume();
            return p->can_fix_through_cgal();
        };
        if (!m_main_toolbar.add_item(item))
            return false;
    }

'''


def appliquer(patch):
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'(    item\.enabling_callback = \[\]\(\)->bool \{ return wxGetApp\(\)\.plater\(\)->can_layers_editing\(\); \};\n'
                    r'    if \(!m_main_toolbar\.add_item\(item\)\)\n        return false;\n)(?!\n    // APslicer : outils de la barre de PrusaSlicer)'),
         lambda m: m.group(1) + ITEMS),
    ])
    patch('src/slic3r/GUI/ToolbarLayout.cpp', [
        ('"more", "fewer", "splitobjects", "splitvolumes", "layersediting"};',
         '"more", "fewer", "splitobjects", "splitvolumes", "layersediting",\n'
         '                                              "delete", "deleteall", "copy", "paste", "clone", "undo", "redo",\n'
         '                                              "selectall", "center", "drop", "mirrorx", "mirrory", "fill", "fit", "fix"}; // APslicer : outils de PrusaSlicer'),
    ])
    patch('src/slic3r/GUI/ToolbarCustomizeDialog.cpp', [
        (re.compile(r'(        \{"layersediting", \{L\("Variable layer height"\)\}\},\n)(?!        \{"delete")'),
         r'\1        {"delete", {L("Delete")}},\n        {"deleteall", {L("Delete all")}},\n        {"copy", {L("Copy")}},\n        {"paste", {L("Paste")}},\n        {"clone", {L("Clone")}},\n        {"undo", {L("Undo")}},\n        {"redo", {L("Redo")}},\n        {"selectall", {L("Select All")}},\n        {"center", {L("Center")}},\n        {"drop", {L("Drop")}},\n        {"mirrorx", {L("Mirror along the X axis")}},\n        {"mirrory", {L("Mirror along the Y axis")}},\n        {"fill", {L("Fill bed with copies")}},\n        {"fit", {L("Scale to build volume")}},\n        {"fix", {L("Fix Model")}},\n'),
    ])
    patch('tests/slic3rutils/test_toolbar_layout.cpp', [
        ('CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste", "clone", "undo", "redo", "selectall", "center", "drop", "mirrorx", "mirrory", "fill", "fit", "fix"});'),
        ('CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste", "clone", "undo", "redo", "selectall", "center", "drop", "mirrorx", "mirrory", "fill", "fit", "fix"});'),
    ])
