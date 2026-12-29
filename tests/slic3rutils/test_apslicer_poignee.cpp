// APslicer : les poignées des champs G-code. Le logiciel garde les champs en réserve et les réutilise sur une autre page,
// alors que leurs poignées sont effacées avec l'ancienne page : un champ réutilisé ne doit jamais appeler une poignée effacée.
#include <catch2/catch_test_macros.hpp>

#include "slic3r/GUI/APslicerPoignee.hpp"

#include <wx/app.h>
#include <wx/frame.h>
#include <wx/init.h>
#include <wx/panel.h>
#include <wx/sizer.h>
#include <wx/textctrl.h>

using namespace Slic3r::GUI;

namespace {
int liens(wxEvtHandler* f)
{
    int    n = 0;
    size_t c = 0;
    for (auto* e = f->GetFirstDynamicEntry(c); e != nullptr; e = f->GetNextDynamicEntry(c))
        if (e->m_eventType == wxEVT_SHOW) ++n;
    return n;
}
}

TEST_CASE("a reused text field never calls a deleted handle", "[APslicer][Poignee]")
{
    if (wxTheApp == nullptr) wxApp::SetInstance(new wxApp);
    wxInitializer init;
    if (!init.IsOk()) SKIP("no display");

    auto* fenetre = new wxFrame(nullptr, wxID_ANY, "Poignees");
    auto* page    = new wxPanel(fenetre);
    auto* champ   = new wxTextCtrl(page, wxID_ANY, "G28", wxDefaultPosition, wxDefaultSize, wxTE_MULTILINE);
    const int    avant = liens(champ);
    const wxSize min0  = champ->GetMinSize();
    auto* rangee  = new wxBoxSizer(wxHORIZONTAL);
    page->SetSizer(rangee);
    aps_ajouter_champ_reglable(rangee, champ, wxEXPAND, 0);
    REQUIRE(page->GetChildren().size() == 3); // le champ et ses deux poignées
    wxWindow* hauteur = page->GetChildren()[1];
    wxWindow* largeur = page->GetChildren()[2];
    CHECK(liens(champ) == avant + 2);

    champ->Hide(); // la poignée suit son champ
    CHECK_FALSE(hauteur->IsShown());
    CHECK_FALSE(largeur->IsShown());

    champ->SetMinSize(wxSize(500, 400)); // agrandi à la souris

    auto* page2 = new wxPanel(fenetre);
    champ->GetContainingSizer()->Clear(); // exactement ce que fait free_window (Field.cpp) en quittant la page…
    champ->Reparent(page2);
    rangee->Clear(true);                  // … puis ce que fait la page
    CHECK(page->GetChildren().empty());   // aucune poignée orpheline
    CHECK(liens(champ) == avant);
    CHECK(champ->GetMinSize() == min0); // l'autre page retrouve la taille normale
    champ->Show();
    CHECK(champ->IsShown());
    delete fenetre;
}
