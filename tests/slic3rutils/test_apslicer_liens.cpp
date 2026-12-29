// APslicer : liens « ouvrir dans un logiciel » des sites de modèles.
#include <catch2/catch_test_macros.hpp>

#include "slic3r/GUI/APslicerLiens.hpp"

using Slic3r::GUI::aps_fichier_du_lien;
using Slic3r::GUI::aps_nom_du_lien;
using Slic3r::GUI::aps_nom_du_titre;
using Slic3r::GUI::aps_nom_illisible;

TEST_CASE("slicer links give the address of their file", "[APslicer][Liens]")
{
    // encodée une fois, adresse signée et nom à part
    const wxString signe = "bambustudio://open?file=https%3A%2F%2Fcdn.exemple.com%2Fm%2Fa%2520b.3mf%3Fexp%3D12%26key%3Dab%252Bc&name=Ocarina%20bleu.3mf";
    CHECK(aps_fichier_du_lien(signe) == "https://cdn.exemple.com/m/a%20b.3mf?exp=12&key=ab%2Bc");
    CHECK(aps_nom_du_lien(signe) == "Ocarina bleu.3mf");
    // encodée deux fois, et version Mac sans « open?file= »
    CHECK(aps_fichier_du_lien("orcaslicer://open?file=https%253A%252F%252Fa.com%252Fx.stl") == "https://a.com/x.stl");
    CHECK(aps_fichier_du_lien("bambustudioopen://https%3A%2F%2Fa.com%2Fx.3mf%3Fk%3D1") == "https://a.com/x.3mf?k=1");
    // écrite telle quelle
    CHECK(aps_fichier_du_lien("prusaslicer://open?file=https://files.printables.com/a/b c.stl") == "https://files.printables.com/a/b%20c.stl");
    CHECK(aps_fichier_du_lien("cura://open?file=https://a.com/x.stl?k=1&t=2") == "https://a.com/x.stl?k=1&t=2");
    // jamais une page web ni un lien sans fichier
    CHECK(aps_fichier_du_lien("https://a.com/x.stl").IsEmpty());
    CHECK(aps_fichier_du_lien("bambustudio://open").IsEmpty());
    // un nom ne peut pas sortir du dossier
    CHECK(aps_nom_du_lien("bambustudio://open?file=x&name=..%2F..%2Fa.3mf") == "_.._a.3mf");
    // un numéro est remplacé par le titre de la page, un vrai nom est gardé
    CHECK(aps_nom_illisible("f528cdd2-8b10-4d02-8cc8-4996e83a7e85.3mf"));
    CHECK_FALSE(aps_nom_illisible("Benchy.3mf"));
    CHECK(aps_nom_du_titre("Caliper: 0.05 mm - Free 3D Print Model - MakerWorld") == "Caliper_ 0.05 mm");
}
