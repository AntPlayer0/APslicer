#include "TabCtrl.hpp"
#include "slic3r/GUI/APslicerTheme.hpp"

#include "slic3r/GUI/Widgets/StaticBox.hpp"
#include <wx/anybutton.h>
#include <wx/checklst.h>
#include <cstddef>
#include <utility>
#include <wx/colour.h>
#include <algorithm>
#include <wx/dc.h>
#include <wx/event.h>
#include <wx/gdicmn.h>
#include <wx/sizer.h>
#include <wx/string.h>
#include "slic3r/GUI/Widgets/Button.hpp"
#include "slic3r/GUI/Widgets/StateColor.hpp"
#include "slic3r/GUI/Widgets/StateHandler.hpp"
#include <wx/menu.h>

wxDEFINE_EVENT(wxEVT_TAB_SEL_CHANGING, wxCommandEvent);
wxDEFINE_EVENT(wxEVT_TAB_SEL_CHANGED, wxCommandEvent);

BEGIN_EVENT_TABLE(TabCtrl, StaticBox)

EVT_KEY_DOWN(TabCtrl::keyDown)

END_EVENT_TABLE()

/*
 * Called by the system of by wxWidgets when the panel needs
 * to be redrawn. You can also trigger this call by
 * calling Refresh()/Update().
 */

#define TAB_BUTTON_SPACE 2
#define TAB_BUTTON_PADDING_X 3
#define TAB_BUTTON_PADDING_Y 2
#define TAB_BUTTON_PADDING TAB_BUTTON_PADDING_X, TAB_BUTTON_PADDING_Y

TabCtrl::TabCtrl(wxWindow* parent, wxWindowID id, const wxPoint& pos, const wxSize& size, long style)
    : StaticBox(parent, id, pos, size, style)
{
#if 0
    radius = 5;
#else
    radius = 1;
#endif
    border_width = 1;
    SetBorderColor(0xcecece);
    sizer = new wxBoxSizer(wxHORIZONTAL);
    sizer->AddSpacer(10);
    auto hsizer = new wxBoxSizer(wxVERTICAL);
    hsizer->Add(sizer, 0, wxEXPAND | wxBOTTOM, border_width * 4);
    SetSizer(hsizer);
    Bind(wxEVT_COMMAND_BUTTON_CLICKED, &TabCtrl::buttonClicked, this);
    // wxString reason;
    // IsTransparentBackgroundSupported(&reason);
}

TabCtrl::~TabCtrl() { delete images; }

int TabCtrl::GetSelection() const { return sel; }

void TabCtrl::SelectItem(int item)
{
    if (item == sel || !sendTabCtrlEvent(true))
        return;
    if (sel >= 0) {
        wxCommandEvent e(wxEVT_CHECKBOX);
        auto b = btns[sel];
        e.SetEventObject(b);
        b->GetEventHandler()->ProcessEvent(e);
    }
    sel = item;
    if (sel >= 0) {
        wxCommandEvent e(wxEVT_CHECKBOX);
        auto b = btns[sel];
        e.SetEventObject(b);
        b->GetEventHandler()->ProcessEvent(e);
    }
    sendTabCtrlEvent();
    relayout();
    Refresh();
}

void TabCtrl::Unselect() { SelectItem(-1); }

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

void TabCtrl::SetVerticalMode(bool on)
{
    m_vertical = on;
    sizer->SetOrientation(on ? wxVERTICAL : wxHORIZONTAL);
    relayout();
}

void TabCtrl::Rescale()
{
    for (auto& b : btns)
        b->Rescale();
    relayout();
}

bool TabCtrl::SetFont(wxFont const& font)
{
    StaticBox::SetFont(font);
    bold = font.Bold();
    for (size_t i = 0; i < btns.size(); ++i)
        btns[i]->SetFont(i == sel ? bold : font);
    return true;
}

int TabCtrl::AppendItem(const wxString& item, int image, int selImage, void* clientData)
{
    Button* btn = new Button();
    btn->Create(this, item, "", wxBORDER_NONE);
    btn->SetFont(GetFont());
    btn->SetTextColor(
        StateColor(std::make_pair(wxColour("#6B6B6A"), (int) StateColor::NotChecked), std::make_pair(wxColour("#262E30"), (int) StateColor::Normal)));
    btn->SetBackgroundColor(StateColor());
    btn->SetCornerRadius(0);
    btn->SetPaddingSize({TAB_BUTTON_PADDING});
    btns.push_back(btn);
    if (btns.size() > 1)
        sizer->GetItem(sizer->GetItemCount() - 1)->SetMinSize({0, 0});
    sizer->Add(btn, 0, wxALIGN_CENTER_VERTICAL);
    sizer->AddStretchSpacer(1);
    relayout();
    return btns.size() - 1;
}

int TabCtrl::AppendItem(const wxString& item, const wxBitmap& bitmap, void* clientData)
{
    const int index = AppendItem(item, -1, -1, clientData);
    SetItemBitmap(index, bitmap);
    return index;
}

bool TabCtrl::DeleteItem(int item)
{
    if (item < 0 || item >= btns.size()) {
        return false;
    }
    const bool selection_changed = sel >= item;

    if (selection_changed) {
        sendTabCtrlEvent(true);
    }

    Button* btn = btns[item];
    btn->Destroy();
    btns.erase(btns.begin() + item);
    sizer->Remove(item * 2);
    if (btns.size() > 1)
        sizer->GetItem(sizer->GetItemCount() - 1)->SetMinSize({0, 0});

    if (selection_changed) {
        sel--; // `relayout()` uses `sel` so we need to update this before calling `relayout()`
    }
    relayout();
    if (selection_changed) {
        sendTabCtrlEvent();
    }

    return true;
}

void TabCtrl::DeleteAllItems()
{
    sizer->Clear(true);
    sizer->AddSpacer(10);
    btns.clear();
    if (sel >= 0) {
        sel = -1;
        sendTabCtrlEvent();
    }
}

unsigned int TabCtrl::GetCount() const { return btns.size(); }

wxString TabCtrl::GetItemText(unsigned int item) const { return item < btns.size() ? btns[item]->GetLabel() : wxString{}; }

void TabCtrl::SetItemText(unsigned int item, wxString const& value)
{
    if (item >= btns.size())
        return;
    btns[item]->SetLabel(value);
    if (m_dropdown && int(item) == sel)
        relayout();
}

void TabCtrl::SetItemBitmap(unsigned int item, const wxBitmap& bitmap)
{
    if (item >= btns.size())
        return;
    btns[item]->SetIcon(bitmap);
    relayout();
}

void TabCtrl::SetItemIndicator(unsigned int item, bool on)
{
    if (item >= btns.size())
        return;
    btns[item]->SetIndicator(on);
    relayout();
}

bool TabCtrl::GetItemBold(unsigned int item) const
{
    if (item >= btns.size())
        return false;
    return btns[item]->GetFont() == bold;
}

void TabCtrl::SetItemBold(unsigned int item, bool bold)
{
    if (item >= btns.size())
        return;
    btns[item]->SetFont(bold ? this->bold : GetFont());
    btns[item]->Rescale();
}

void* TabCtrl::GetItemData(unsigned int item) const
{
    if (item >= btns.size())
        return nullptr;
    return btns[item]->GetClientData();
}

void TabCtrl::SetItemData(unsigned int item, void* clientData)
{
    if (item >= btns.size())
        return;
    btns[item]->SetClientData(clientData);
}

void TabCtrl::AssignImageList(wxImageList* imageList)
{
    if (images == imageList)
        return;
    delete images;
    images = imageList;
}

void TabCtrl::SetItemTextColour(unsigned int item, const StateColor& col)
{
    if (item >= btns.size())
        return;
    btns[item]->SetTextColor(col);
}

int TabCtrl::GetFirstVisibleItem() const { return btns.size() == 0 ? -1 : 0; }

int TabCtrl::GetNextVisible(int item) const { return ++item < btns.size() ? item : -1; }

bool TabCtrl::IsVisible(unsigned int item) const { return true; }

void TabCtrl::DoSetSize(int x, int y, int width, int height, int sizeFlags)
{
    auto size = GetSize();
    wxWindow::DoSetSize(x, y, width, height, sizeFlags);
    if (size == GetSize())
        return;
    relayout();
}

#ifdef __WIN32__

WXLRESULT TabCtrl::MSWWindowProc(WXUINT nMsg, WXWPARAM wParam, WXLPARAM lParam)
{
    if (nMsg == WM_GETDLGCODE) {
        return DLGC_WANTARROWS;
    }
    return wxWindow::MSWWindowProc(nMsg, wParam, lParam);
}

#endif

void TabCtrl::relayout()
{
    if (m_vertical) { // APslicer : toutes les catégories l une sous l autre
        for (size_t i = 0; i < sizer->GetItemCount(); ++i) {
            wxSizerItem* it = sizer->GetItem(i);
            it->Show(true);
            if (it->IsSpacer()) { it->SetProportion(0); it->SetMinSize({0, FromDIP(2)}); }
            else { it->SetFlag(wxALIGN_LEFT | wxLEFT); it->SetBorder(FromDIP(12)); } // alignées à gauche, comme PrusaSlicer
        }
        Layout();
        return;
    }
    if (m_dropdown) { // APslicer : seulement le bouton « Catégorie ▾ »
        GetSizer()->Show(sizer, false); // APslicer : la rangée d onglets reste cachée
        if (m_drop) {
            m_drop->SetLabel((sel >= 0 && sel < int(btns.size()) ? btns[sel]->GetLabel() : wxString()) + wxString::FromUTF8("  \xe2\x96\xbe"));
            m_drop->Rescale();
        }
        Layout();
        return;
    }
    int offset = 10;
    int item   = sel + 1;
    int first  = 0;
    for (int i = 0; i < item; ++i)
        offset += btns[i]->GetMinSize().x;
    if (item < btns.size())
        offset += btns[item]->GetMinSize().x;
    int width = GetSize().x;
    for (int i = 0; i < btns.size(); ++i) {
        auto size = btns[i]->GetMinSize().x;
        if (i < sel && offset > width) {
            sizer->Show(i * 2 + 1, false);
            sizer->Show(i * 2 + 2, false);
            offset -= size;
            first = i + 1;
        } else if (i <= item) {
            sizer->Show(i * 2 + 1, true);
            sizer->Show(i * 2 + 2, true);
        } else if (offset <= width) {
            sizer->Show(i * 2 + 1, true);
            sizer->Show(i * 2 + 2, true);
            offset += size;
            item = i;
        } else {
            sizer->Show(i * 2 + 1, false);
            sizer->Show(i * 2 + 2, false);
        }
        sizer->GetItem(i * 2 + 2)->SetMinSize({0, 0});
    }
    if (item >= btns.size())
        --item;
    // Keep spacing 2 ~ 10 TAB_BUTTON_SPACE
    int b = GetSize().x - offset - 10 - (item + 1 - first) * 16;
    sizer->GetItem(item * 2 + 2)->SetMinSize({b > 0 ? b : 0, 0});
    Layout();
}

int TabCtrl::GetFullSize() const
{
    // Mirrors relayout(): a 10px leading spacer plus every button's min width.
    int width = 10;
    for (const Button* btn : btns)
        width += btn->GetMinSize().x;
    return width;
}

void TabCtrl::buttonClicked(wxCommandEvent& event)
{
    if (m_drop && event.GetEventObject() == m_drop) { // APslicer : liste des catégories
        wxMenu menu;
        for (size_t i = 0; i < btns.size(); ++i)
            menu.AppendRadioItem(wxID_HIGHEST + 200 + int(i), btns[i]->GetLabel())->Check(int(i) == sel);
        const int chosen = GetPopupMenuSelectionFromUser(menu, m_drop->GetPosition() + wxPoint(0, m_drop->GetSize().y));
        if (chosen >= wxID_HIGHEST + 200 && chosen < wxID_HIGHEST + 200 + int(btns.size()))
            SelectItem(chosen - wxID_HIGHEST - 200);
        return;
    }
    SetFocus();
    auto btn  = event.GetEventObject();
    auto iter = std::find(btns.begin(), btns.end(), btn);
    SelectItem(iter == btns.end() ? -1 : iter - btns.begin());
}

void TabCtrl::keyDown(wxKeyEvent& event)
{
    switch (event.GetKeyCode()) {
    case WXK_UP:
    case WXK_DOWN:
    case WXK_LEFT:
    case WXK_RIGHT:
        if ((event.GetKeyCode() == WXK_UP || event.GetKeyCode() == WXK_LEFT) && GetSelection() > 0) {
            SelectItem(GetSelection() - 1);
        } else if ((event.GetKeyCode() == WXK_DOWN || event.GetKeyCode() == WXK_RIGHT) && GetSelection() + 1 < btns.size()) {
            SelectItem(GetSelection() + 1);
        }
        break;
    }
}

void TabCtrl::doRender(wxDC& dc)
{
    wxSize size = GetSize();
    int states  = state_handler.states();
    if (m_dropdown) { // APslicer : juste une ligne sous le menu
        dc.SetPen(wxPen(border_color.colorForStates(states), border_width));
        dc.DrawLine(0, size.y - 1, size.x, size.y - 1);
        return;
    }
    if (m_vertical) { // APslicer : barre à gauche de la catégorie choisie
        if (sel >= 0 && sel < int(btns.size())) {
            wxColour c(::aptheme::accent_cstr());
            dc.SetPen(wxPen(c, 1));
            dc.SetBrush(c);
            const wxRect r = btns[sel]->GetRect();
            dc.DrawRoundedRectangle(FromDIP(2), r.y + FromDIP(2), FromDIP(4), r.height - FromDIP(4), FromDIP(2));
        }
        return;
    }
    if (sel < 0) {
        return;
    }

    auto x1       = btns[sel]->GetPosition().x;
    auto x2       = x1 + btns[sel]->GetSize().x;
    const int BS2 = (1 + border_width) / 2;
#if 0
    const int BS = border_width / 2;
    x1 -= TAB_BUTTON_SPACE; x2 += TAB_BUTTON_SPACE;
    dc.SetPen(wxPen(border_color.colorForStates(states), border_width));
    dc.SetBrush(*wxTRANSPARENT_BRUSH);
    dc.DrawLine(0, size.y - BS2, x1 - radius + BS2, size.y - BS2);
    dc.DrawArc(x1 - radius, size.y, x1, size.y - radius, x1 - radius, size.y - radius);
    dc.DrawLine(x1, size.y - radius, x1, radius);
    dc.DrawArc(x1 + radius, 0, x1, radius, x1 + radius, radius);
    dc.DrawLine(x1 + radius, BS, x2 - radius, BS);
    dc.DrawArc(x2, radius, x2 - radius, 0, x2 - radius, radius);
    dc.DrawLine(x2, radius, x2, size.y - radius);
    dc.DrawArc(x2, size.y - radius, x2 + radius, size.y, x2 + radius, size.y - radius);
    dc.DrawLine(x2 + radius - BS2, size.y - BS2, size.x, size.y - BS2);
#else
    dc.SetPen(wxPen(border_color.colorForStates(states), border_width));
    dc.DrawLine(0, size.y - BS2, size.x, size.y - BS2);
    wxColour c(::aptheme::accent_cstr()); // ORCA selected tab underline stroke color
    dc.SetPen(wxPen(c, 1));
    dc.SetBrush(c);
    dc.DrawRoundedRectangle(x1 - radius, size.y - BS2 - border_width * 3, x2 + radius * 2 - x1, border_width * 3, radius);
#endif
}

bool TabCtrl::sendTabCtrlEvent(bool changing)
{
    wxCommandEvent event(changing ? wxEVT_TAB_SEL_CHANGING : wxEVT_TAB_SEL_CHANGED, GetId());
    event.SetEventObject(this);
    event.SetInt(sel);
    GetEventHandler()->ProcessEvent(event);
    return true;
}
