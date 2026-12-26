#include <catch2/catch_all.hpp>

#include "slic3r/Utils/APslicerMacros.hpp"

#include <sstream>
#include <string>

using namespace apsmacros;

TEST_CASE("Start macros are read before the first layer only", "[Moonraker]")
{
    std::istringstream gcode("; note\nM104 S200\n  print_start BED=60\nPRINT_PREPARED\n;LAYER_CHANGE\nSTART_PRINT\n");
    const auto macros = macros_du_depart(gcode);
    REQUIRE(macros.size() == 1);
    CHECK(macros.count("PRINT_START") == 1);
}

TEST_CASE("Known macros come from the printer's object list", "[Moonraker]")
{
    CHECK(macros_connues(R"({"result":{"objects":["toolhead","gcode_macro print_start"]}})").count("PRINT_START") == 1);
    // Anything that is not such a list says nothing about the printer.
    CHECK(macros_connues("<html>").empty());
    CHECK(macros_connues(R"({"result":{"objects":["toolhead"]}})").empty());
}
