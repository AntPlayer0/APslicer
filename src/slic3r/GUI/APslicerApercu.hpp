#pragma once

// APslicer : aperçu lisible sur tous les écrans. Petite fenêtre (portable, tablette) : le résumé démarre replié sur
// l'essentiel (durée, poids, coût) et le G-code est caché, pour laisser voir le modèle. Tout reste à un clic, et chaque
// choix est retenu, à part pour les petits et les grands écrans.

#include <algorithm>
#include <string>

#include <imgui.h>
#include <wx/colour.h>

namespace apsapercu {

// Vrai quand la vue est trop petite pour montrer les cadres ouverts à côté du modèle
inline bool& petit()
{
    static bool p = false;
    return p;
}

inline void set_taille(int largeur, int hauteur, float echelle)
{
    const float e = echelle > 0.f ? echelle : 1.f;
    petit() = float(hauteur) / e < 820.f || float(largeur) / e < 900.f;
}

// Nom d'un réglage retenu à part pour les petites vues
inline std::string cle(const char* nom) { return petit() ? std::string(nom) + "_petit" : std::string(nom); }

enum class Prise { Libre, Tenue, Lachee };

// Coin en bas à gauche d'un cadre, à tirer pour changer sa taille. La souris est lue directement : une fenêtre à part
// passerait derrière le cadre après un clic. Toujours à la couleur principale, pour se voir.
inline Prise prise(const ImVec2& coin, float cote, bool& tenue, const wxColour& couleur, float epaisseur)
{
    const bool survol = ImGui::IsMouseHoveringRect(ImVec2(coin.x, coin.y - cote), ImVec2(coin.x + cote, coin.y), false);
    if (survol && ImGui::IsMouseClicked(ImGuiMouseButton_Left)) tenue = true;
    Prise etat = Prise::Libre;
    if (tenue) {
        etat = ImGui::IsMouseDown(ImGuiMouseButton_Left) ? Prise::Tenue : Prise::Lachee;
        if (etat == Prise::Lachee) tenue = false;
    }
    const ImU32 trait = IM_COL32(couleur.Red(), couleur.Green(), couleur.Blue(), 255);
    const float t     = survol || tenue ? 1.6f * epaisseur : epaisseur;
    for (const float d : {0.35f, 0.6f, 0.85f}) // petits traits en biais
        ImGui::GetForegroundDrawList()->AddLine(ImVec2(coin.x + 0.15f * cote, coin.y - d * cote), ImVec2(coin.x + d * cote, coin.y - 0.15f * cote), trait, t);
    return etat;
}

// Largeur du résumé, pour poser le G-code à côté quand il n'y a plus de place dessous
inline float& largeur_legende()
{
    static float l = 0.f;
    return l;
}

} // namespace apsapercu
