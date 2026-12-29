// APslicer : un modèle qui arrive s'adapte à l'imprimante (couleurs, taille).
#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include "libslic3r/Model.hpp"
#include "libslic3r/TriangleMesh.hpp"
#include "slic3r/GUI/APslicerArrivee.hpp"

using namespace Slic3r;
using namespace Slic3r::GUI;

static Slic3r::Polygon rectangle(double l, double p)
{
    return Slic3r::Polygon{Point::new_scale(0., 0.), Point::new_scale(l, 0.), Point::new_scale(l, p), Point::new_scale(0., p)};
}

TEST_CASE("a part bigger than the printer is measured", "[APslicer][Arrivee]")
{
    const Vec3d plateau(300., 300., 300.);
    double      angle = 0.;
    // elle passe
    CHECK(aps_rapport_taille(rectangle(300., 100.), 300., plateau, angle) <= 1.0001);
    CHECK(angle == 0.);
    // trop haute, trop large
    CHECK_THAT(aps_rapport_taille(rectangle(100., 100.), 450., plateau, angle), Catch::Matchers::WithinAbs(1.5, 1e-6));
    CHECK(aps_rapport_taille(rectangle(600., 500.), 10., plateau, angle) > 1.9);
    // longue et fine : elle passe en diagonale
    CHECK(aps_rapport_taille(rectangle(380., 20.), 10., plateau, angle) <= 1.0001);
    CHECK(angle > 0.);
    // plateau rectangulaire : tournée d'un quart de tour
    CHECK(aps_rapport_taille(rectangle(200., 290.), 10., Vec3d(300., 220., 250.), angle) <= 1.0001);
}

TEST_CASE("a multi color model becomes a single color one", "[APslicer][Arrivee]")
{
    Model        model;
    ModelObject* o = model.add_object();
    o->add_volume(make_cube(10., 10., 10.));
    ModelVolume* v2 = o->add_volume(make_cube(5., 5., 5.));
    CHECK(aps_filaments_du_modele(model) == std::set<int>{1});
    v2->config.set("extruder", 3);
    CHECK(aps_filaments_du_modele(model) == std::set<int>{1, 3});
    // une pièce qui n'est pas imprimée (modificateur) ne compte pas
    v2->set_type(ModelVolumeType::PARAMETER_MODIFIER);
    CHECK(aps_filaments_du_modele(model) == std::set<int>{1});
    v2->set_type(ModelVolumeType::MODEL_PART);
    o->config.set("extruder", 2);
    CHECK(aps_filaments_du_modele(model) == std::set<int>{2, 3});
    aps_une_seule_couleur(model);
    CHECK(aps_filaments_du_modele(model) == std::set<int>{1});
}
