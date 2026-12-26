#pragma once

#include "ToolbarLayout.hpp"

#include <string>
#include <wx/string.h>

class wxWindow;

namespace Slic3r { namespace GUI {

// The layout saved in AppConfig ([toolbar] layout), the stock one when none is.
ToolbarLayout load_toolbar_layout();
// APslicer : enregistre et montre un nouvel ordre ; nom d un outil dans la langue choisie
void     save_toolbar_layout(const ToolbarLayout& layout);
wxString toolbar_tool_name(const std::string& id);

// Opens the modal Customize Toolbar dialog. On OK it saves the layout to AppConfig ([toolbar] layout) and
// rebuilds the Prepare canvas's main toolbar and gizmo bar.
void show_toolbar_customize_dialog(wxWindow* parent);

// Opens, after the current event, a menu at the pointer that offers the Customize Toolbar dialog: the menu a
// right click on the toolbar or the gizmo bar shows.
void show_toolbar_context_menu();

}} // namespace Slic3r::GUI
