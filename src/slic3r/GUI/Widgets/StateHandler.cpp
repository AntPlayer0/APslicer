#include "StateHandler.hpp"
#include <wx/event.h>
#include "slic3r/GUI/Widgets/StateColor.hpp"
#include <vector>
#include <algorithm>
#include <wx/window.h>
#include <wx/timer.h>
#include <wx/utils.h>

wxDEFINE_EVENT(EVT_ENABLE_CHANGED, wxCommandEvent);

// APslicer : tant qu'un élément se croit survolé ou enfoncé, vérifie que c'est vrai. Windows oublie parfois de signaler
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
{
    owner_->PushEventHandler(this);
    if (owner->IsEnabled())
        states_ |= Enabled;
    if (owner->HasFocus())
        states_ |= Focused;
}

StateHandler::~StateHandler()
{
    if (aps_suivi_) ApsVeille::get().oublier(this);
    owner_->RemoveEventHandler(this);
}

void StateHandler::attach(StateColor const &color)
{
    colors_.push_back(&color);
}

void StateHandler::attach(std::vector<StateColor const *> const & colors)
{
    colors_.insert(colors_.end(), colors.begin(), colors.end());
}

void StateHandler::attach_child(wxWindow *child)
{
    auto ch = new StateHandler(this, child);
    children_.emplace_back(ch);
    ch->update_binds();
    states2_ |= ch->states();
}

void StateHandler::remove_child(wxWindow *child)
{
    children_.erase(std::remove_if(children_.begin(), children_.end(),
            [child](auto &c) { return c->owner_ == child; }), children_.end());
    states2_ = 0;
    for (auto & c : children_) states2_ |= c->states();
}

void StateHandler::update_binds()
{
    int bind_states = parent_ ? (parent_->bind_states_ & ~Enabled) : 0;
    for (auto c : colors_) {
        bind_states |= c->states();
    }
    bind_states = bind_states | (bind_states >> 16);
    int diff = bind_states ^ bind_states_;
    State       states[] = {Enabled, Checked, Focused, Hovered, Pressed};
    wxEventType events[] = {EVT_ENABLE_CHANGED, wxEVT_CHECKBOX, wxEVT_SET_FOCUS, wxEVT_ENTER_WINDOW, wxEVT_LEFT_DOWN};
    wxEventType events2[] = {0, 0, wxEVT_KILL_FOCUS, wxEVT_LEAVE_WINDOW, wxEVT_LEFT_UP};
    for (int i = 0; i < 5; ++i) {
        int s = states[i];
        if (diff & s) {
            if (bind_states & s) {
                Bind(events[i], &StateHandler::changed, this);
                if (events2[i])
                    Bind(events2[i], &StateHandler::changed, this);
            } else {
                Unbind(events[i], &StateHandler::changed, this);
                if (events2[i])
                    owner_->Unbind(events2[i], &StateHandler::changed, this);
            }
        }
    }
    bind_states_ = bind_states;
    for (auto &c : children_) c->update_binds();
}

void StateHandler::set_state(int state, int mask)
{
    if ((states_ & mask) == (state & mask)) return;
    int old = states_;
    states_ = (states_ & ~mask) | (state & mask);
    if (old != states_ && (old | states2_) != (states_ | states2_)) {
        if (parent_)
            parent_->changed(states_ | states2_);
        else
            owner_->Refresh();
    }
}

StateHandler::StateHandler(StateHandler *parent, wxWindow *owner)
    : StateHandler(owner)
{
    states_ &= ~Enabled;
    parent_ = parent;
}

void StateHandler::changed(wxEvent &event)
{
    event.Skip();
    wxEventType events[] = {EVT_ENABLE_CHANGED, wxEVT_CHECKBOX, wxEVT_SET_FOCUS, wxEVT_ENTER_WINDOW, wxEVT_LEFT_DOWN};
    wxEventType events2[] = {0, 0, wxEVT_KILL_FOCUS, wxEVT_LEAVE_WINDOW, wxEVT_LEFT_UP};
    int old = states_;
    // some events are from another window (ex: text_ctrl of TextInput), save state in states2_ to avoid conflicts
    for (int i = 0; i < 5; ++i) {
        if (events2[i]) {
            if (event.GetEventType() == events[i]) {
                states_ |= 1 << i;
                break;
            } else if (event.GetEventType() == events2[i]) {
                states_ &= ~(1 << i);
                break;
            }
        }
        else {
            if (event.GetEventType() == events[i]) {
                states_ ^= (1 << i);
                break;
            }
        }
    }
#ifdef __WXMSW__
    if (states_ & (Hovered | Pressed)) { // APslicer
        aps_suivi_ = true;
        ApsVeille::get().suivre(this);
    }
#endif
    if (old != states_ && (old | states2_) != (states_ | states2_)) {
        if (parent_)
            parent_->changed(states_ | states2_);
        else
            owner_->Refresh();
    }
}

void StateHandler::changed(int)
{
    int old = states2_;
    states2_ = 0;
    for (auto &c : children_) states2_ |= c->states();
    if (old != states2_ && (old | states_) != (states_ | states2_)) {
        if (parent_)
            parent_->changed(states_ | states2_);
        else
            owner_->Refresh();
    }
}
