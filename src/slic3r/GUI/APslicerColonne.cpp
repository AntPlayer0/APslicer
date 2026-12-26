// APslicer : barre d'outils du plateau en colonne, à gauche ou à droite de la vue (« Éditer »). La barre d'origine ne sait
// se dessiner qu'à l'horizontale : ici les mêmes outils, dans le même ordre, sont montrés par ImGui, qui fait aussi
// défiler la colonne à la molette. Les actions restent celles de la barre d'origine.

#include "GLCanvas3D.hpp"

#include "APslicerTheme.hpp"
#include "GLToolbar.hpp"
#include "GUI_App.hpp"
#include "Gizmos/GLGizmoBase.hpp"
#include "Gizmos/GLGizmosManager.hpp"
#include "ImGuiWrapper.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/Utils.hpp"

#include <algorithm>
#include <functional>
#include <map>
#include <string>
#include <vector>

#include <imgui.h>
#include <wx/glcanvas.h>
#include <wx/window.h>

namespace Slic3r::GUI {

// Image d'un outil, gardée tant que la taille, le mode et la couleur ne changent pas
static ImTextureID aps_image_outil(const std::string& fichier, unsigned cote)
{
    static std::map<std::string, ImTextureID> images;
    const std::string cle = fichier + "|" + std::to_string(cote) + "|" + ::aptheme::accent_cstr() + (wxGetApp().dark_mode() ? "|d" : "|c");
    const auto        it  = images.find(cle);
    if (it != images.end()) return it->second;
    ImTextureID id = nullptr;
    if (!fichier.empty()) IMTexture::load_from_svg_file(resources_dir() + "/images/" + fichier, cote, cote, id);
    return images[cle] = id;
}

int GLCanvas3D::aps_colonne() const
{
    if (m_canvas_type != ECanvasType::CanvasView3D || !m_main_toolbar.is_enabled()) return 0;
    const std::string ou = wxGetApp().app_config->get("apslicer_place_outils");
    return ou == "gauche" ? -1 : ou == "droite" ? 1 : 0;
}

float GLCanvas3D::aps_colonne_fenetre_x(float x) const
{
    const int cote = aps_colonne();
    return cote == 0 ? x : 8.f + (cote < 0 ? get_top_toolbar_height() : 0.f); // la fenêtre d'un outil s'ouvre à côté de la colonne
}

void GLCanvas3D::aps_colonne_outils()
{
    const int cote = aps_colonne();
    if (cote == 0) return;

    struct Outil { std::string icone, bulle; bool actif{true}, choisi{false}, trait{false}; std::function<void()> action; };
    std::vector<Outil> outils;
    const auto ajouter_barre = [&outils, this](GLToolbar& barre) {
        const std::vector<GLToolbarItem*>& liste = barre.get_items();
        for (int i = 0; i < int(liste.size()); ++i) {
            const GLToolbarItem* o = liste[size_t(i)];
            if (!o->aps_visible()) continue;
            if (o->is_separator()) { outils.push_back({{}, {}, true, false, true, {}}); continue; }
            std::string bulle = o->get_tooltip();
            if (!o->get_additional_tooltip().empty()) bulle += "\n" + o->get_additional_tooltip();
            outils.push_back({o->get_icon_filename(), std::move(bulle), o->is_enabled(), o->is_pressed(), false, [this, &barre, i] { barre.force_left_action(i, *this); }});
        }
    };
    ajouter_barre(m_main_toolbar);
    const auto gizmos = m_gizmos.aps_types_barre();
    if (!gizmos.empty()) outils.push_back({{}, {}, true, false, true, {}});
    for (const GLGizmosManager::EType type : gizmos)
        if (const GLGizmoBase* g = m_gizmos.get_gizmo(type); g != nullptr)
            outils.push_back({g->get_icon_filename(), g->get_name(), g->is_activable(), m_gizmos.get_current_type() == type, false, [this, type] { m_gizmos.click_toolbar_icon(type); }});
    if (m_assemble_view_toolbar.is_enabled()) ajouter_barre(m_assemble_view_toolbar);

    // Deux traits de suite, ou un trait au bout, ne servent à rien
    std::vector<Outil> montres;
    for (Outil& o : outils)
        if (!o.trait || (!montres.empty() && !montres.back().trait)) montres.push_back(std::move(o));
    while (!montres.empty() && montres.back().trait) montres.pop_back();
    if (montres.empty()) return;

    const float  large = get_top_toolbar_height(), marge = 0.1f * large, icone = large - 2.f * marge, trait = 0.25f * large;
    const float  vue_l = float(get_canvas_size().get_width()), vue_h = float(get_canvas_size().get_height());
    float        contenu = 2.f * marge;
    for (const Outil& o : montres) contenu += o.trait ? trait : large;
    // En haut, la place du bouton qui replie le panneau ; en bas, celle du cube d'orientation
    const float  haut    = 1.05f * large, bas = cote < 0 ? 170.f * get_scale() : 1.05f * large;
    const float  hauteur = std::max(3.f * large, std::min(contenu, vue_h - haut - bas));
    const ImVec2 pos(cote < 0 ? 0.f : vue_l - large, haut + std::max(0.f, 0.5f * (vue_h - haut - bas - hauteur)));

    ImGui::SetNextWindowPos(pos, ImGuiCond_Always);
    ImGui::SetNextWindowSize(ImVec2(large, hauteur), ImGuiCond_Always);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(0.f, marge));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, 0.15f * large);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowMinSize, ImVec2(1.f, 1.f));
    ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(0.f, 0.f));
    ImGui::PushStyleColor(ImGuiCol_WindowBg, m_is_dark ? ImVec4(0.18f, 0.18f, 0.19f, 0.94f) : ImVec4(0.98f, 0.98f, 0.98f, 0.94f));
    // Sans barre de défilement : la molette fait défiler la colonne, une petite flèche montre qu'il y a une suite
    ImGui::Begin("##aps_colonne", nullptr, ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoCollapse | ImGuiWindowFlags_NoMove |
                                               ImGuiWindowFlags_NoScrollbar | ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoFocusOnAppearing);
    ImDrawList*  dessin  = ImGui::GetWindowDrawList();
    const auto   couleur = [](float alpha) { return ImGui::GetColorU32(ImVec4(::aptheme::rf(), ::aptheme::gf(), ::aptheme::bf(), alpha)); };
    const ImU32  gris    = m_is_dark ? IM_COL32(255, 255, 255, 60) : IM_COL32(0, 0, 0, 50);
    std::function<void()> a_faire;
    for (size_t i = 0; i < montres.size(); ++i) {
        const Outil& o = montres[i];
        const ImVec2 p = ImGui::GetCursorScreenPos();
        if (o.trait) {
            ImGui::Dummy(ImVec2(large, trait));
            dessin->AddLine(ImVec2(p.x + 0.2f * large, p.y + 0.5f * trait), ImVec2(p.x + 0.8f * large, p.y + 0.5f * trait), gris, std::max(1.f, 0.025f * large));
            continue;
        }
        ImGui::PushID(int(i));
        const bool clic   = ImGui::InvisibleButton("##outil", ImVec2(large, large));
        const bool survol = ImGui::IsItemHovered();
        ImGui::PopID();
        const ImVec2 a(p.x + marge, p.y + marge), b(a.x + icone, a.y + icone);
        if (o.choisi || (survol && o.actif)) {
            dessin->AddRectFilled(a, b, couleur(o.choisi ? 0.35f : 0.18f), 0.12f * large);
            dessin->AddRect(a, b, couleur(1.f), 0.12f * large);
        }
        if (const ImTextureID image = aps_image_outil(o.icone, unsigned(std::max(8.f, icone))); image != nullptr)
            dessin->AddImage(image, a, b, ImVec2(0.f, 0.f), ImVec2(1.f, 1.f), IM_COL32(255, 255, 255, o.actif ? 255 : 90));
        if (survol && !o.bulle.empty()) {
            ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(8.f, 6.f));
            ImGui::SetTooltip("%s", o.bulle.c_str());
            ImGui::PopStyleVar();
        }
        if (clic && (o.actif || o.choisi)) a_faire = o.action;
    }
    const float defile = ImGui::GetScrollY(), maxi = ImGui::GetScrollMaxY();
    for (const bool en_bas : {false, true}) {
        if (en_bas ? defile >= maxi - 1.f : defile <= 1.f) continue;
        const float cx = pos.x + 0.5f * large, y = en_bas ? pos.y + hauteur - 0.14f * large : pos.y + 0.14f * large, t = 0.12f * large, s = en_bas ? 1.f : -1.f;
        dessin->AddCircleFilled(ImVec2(cx, y), 0.2f * large, m_is_dark ? IM_COL32(46, 46, 49, 235) : IM_COL32(250, 250, 250, 235));
        const ImVec2 pts[3] = {ImVec2(cx - t, y - s * 0.4f * t), ImVec2(cx, y + s * 0.6f * t), ImVec2(cx + t, y - s * 0.4f * t)};
        dessin->AddPolyline(pts, 3, couleur(1.f), 0, std::max(1.5f, 0.05f * large));
    }
    ImGui::End();
    ImGui::PopStyleColor();
    ImGui::PopStyleVar(5);

    if (a_faire) // après cette image : l'action peut redessiner la vue
        m_canvas->CallAfter([this, a_faire] { a_faire(); set_as_dirty(); request_extra_frame(); wxWakeUpIdle(); });
}

} // namespace Slic3r::GUI
