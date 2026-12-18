"""APslicer : les catégories de réglages (Qualité, Solidité, Supports…) en menu déroulant.
Appelé par rebrand.py ; chaque patch ne s'applique qu'une fois."""
import re


def appliquer(patch):
    patch('src/slic3r/GUI/Widgets/TabCtrl.hpp', [
        (re.compile(r'(    int sel = -1;\n)(?!    bool m_dropdown)'),
         r'\1    bool m_dropdown = false;  // APslicer : catégories en menu déroulant\n    Button* m_drop = nullptr;\n'),
        (re.compile(r'(    void Unselect\(\);\n)(?!\n    // APslicer : montre)'),
         r'\1\n    // APslicer : montre les onglets comme un menu déroulant (un bouton « Catégorie ▾ »)\n    void SetDropdownMode(bool on);\n')])
    patch('src/slic3r/GUI/Widgets/TabCtrl.cpp', [
        (re.compile(r'(#include "slic3r/GUI/Widgets/StateHandler.hpp"\n)(?!#include <wx/menu\.h>)'),
         r'\1#include <wx/menu.h>\n'),
        (re.compile(r'(void TabCtrl::Unselect\(\) \{ SelectItem\(-1\); \}\n)(?!\nvoid TabCtrl::SetDropdownMode)'),
         r'''\1
void TabCtrl::SetDropdownMode(bool on)
{
    if (on == m_dropdown)
        return;
    m_dropdown = on;
    if (on && m_drop == nullptr) {
        m_drop = new Button();
        m_drop->Create(this, "", "", wxBORDER_NONE);
        m_drop->SetFont(bold.IsOk() ? bold : GetFont());
        m_drop->SetTextColor(StateColor(std::make_pair(::aptheme::accent(), (int) StateColor::Normal)));
        m_drop->SetBackgroundColor(StateColor());
        m_drop->SetCornerRadius(0);
        m_drop->SetPaddingSize({8, 4});
        GetSizer()->Insert(0, m_drop, 0, wxALIGN_LEFT | wxLEFT | wxTOP, 6);
    }
    GetSizer()->Show(sizer, !on);
    if (m_drop)
        m_drop->Show(on);
    relayout();
}
'''),
        (re.compile(r'\A(?![\s\S]*APslicer : seulement le bouton)([\s\S]*?void TabCtrl::relayout\(\)\n\{\n)'),
         r'''\1    if (m_dropdown) { // APslicer : seulement le bouton « Catégorie ▾ »
        if (m_drop) {
            m_drop->SetLabel((sel >= 0 && sel < int(btns.size()) ? btns[sel]->GetLabel() : wxString()) + wxString::FromUTF8("  \\xe2\\x96\\xbe"));
            m_drop->Rescale();
        }
        Layout();
        return;
    }
'''),
        # Les onglets ajoutés après le passage en menu restent visibles : on les cache à chaque mise en page.
        (re.compile(r'(    if \(m_dropdown\) \{ // APslicer : seulement le bouton « Catégorie ▾ »\n)(?!        GetSizer\(\)->Show\(sizer, false\))'),
         r'\1        GetSizer()->Show(sizer, false); // APslicer : la rangée d onglets reste cachée\n'),
        (re.compile(r'(void TabCtrl::buttonClicked\(wxCommandEvent& event\)\n\{\n)(?!    if \(m_drop)'),
         r'''\1    if (m_drop && event.GetEventObject() == m_drop) { // APslicer : liste des catégories
        wxMenu menu;
        for (size_t i = 0; i < btns.size(); ++i)
            menu.AppendRadioItem(wxID_HIGHEST + 200 + int(i), btns[i]->GetLabel())->Check(int(i) == sel);
        const int chosen = GetPopupMenuSelectionFromUser(menu, m_drop->GetPosition() + wxPoint(0, m_drop->GetSize().y));
        if (chosen >= wxID_HIGHEST + 200 && chosen < wxID_HIGHEST + 200 + int(btns.size()))
            SelectItem(chosen - wxID_HIGHEST - 200);
        return;
    }
'''),
        (re.compile(r'(    btns\[item\]->SetLabel\(value\);\n)(?!    if \(m_dropdown)'),
         r'\1    if (m_dropdown && int(item) == sel)\n        relayout();\n'),
        (re.compile(r'(    int states  = state_handler.states\(\);\n    if \(sel < 0\) \{)'),
         r'    int states  = state_handler.states();\n    if (m_dropdown) { // APslicer : juste une ligne sous le menu\n        dc.SetPen(wxPen(border_color.colorForStates(states), border_width));\n        dc.DrawLine(0, size.y - 1, size.x, size.y - 1);\n        return;\n    }\n    if (sel < 0) {'),
    ])
    # Panneau de réglages plus large par défaut (lisible, comme Prusa) ; il reste réglable à la souris
    patch('src/slic3r/GUI/AuiMgr.cpp', [
        ('.BestSize(wxSize(39 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit()));',
         '.BestSize(wxSize(50 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit())); // APslicer : plus large')])
    patch('tools/mcp/test-entries/slice_preview.md', [
        ("- The sidebar's default width is 39 em", "- The sidebar's default width is 50 em")])
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A(?![\s\S]*m_tabctrl->Set(?:Dropdown|Vertical)Mode)([\s\S]*?    m_tabctrl->SetFont\(Label::Body_14\);\n)'),
         r'\1    m_tabctrl->SetDropdownMode(true); // APslicer : catégories en menu déroulant\n')])
