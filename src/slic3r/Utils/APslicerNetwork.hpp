#pragma once

// APslicer : une imprimante joignable par deux chemins (Wi-Fi et câble RJ45). L'adresse de l'imprimante peut
// en contenir plusieurs, séparées par « ; » (ex. « 192.168.1.42 ; 192.168.1.43 ») : APslicer essaie chacune
// dans l'ordre, et la première qui répond sert pour la connexion et l'envoi. Si l'une coupe, l'autre prend
// le relais au prochain envoi ou à la prochaine connexion, sans rien régler. C'est toujours la même
// imprimante : une seule entrée, jamais d'envoi en double.
#include "Http.hpp"

#include <boost/algorithm/string.hpp>

#include <string>
#include <vector>

namespace Slic3r {

inline std::vector<std::string> apslicer_addresses(const std::string& field)
{
    std::vector<std::string> out, parts;
    boost::split(parts, field, boost::is_any_of(";"));
    for (std::string& p : parts) {
        boost::trim(p);
        if (!p.empty()) out.push_back(p);
    }
    return out;
}

// vrai si quelque chose répond à cette adresse (n'importe quel code HTTP compte : la machine est là)
inline bool apslicer_reachable(std::string address)
{
    if (address.find("://") == std::string::npos) address = "http://" + address;
    bool ok = false;
    Http::get(address)
        .timeout_connect(2)
        .timeout_max(4)
        .on_complete([&ok](std::string, unsigned) { ok = true; })
        .on_error([&ok](std::string, std::string, unsigned status) { ok = status > 0; })
        .perform_sync();
    return ok;
}

// l'adresse à utiliser : la première qui répond, sinon la première de la liste
inline std::string apslicer_pick_address(const std::string& field)
{
    const std::vector<std::string> all = apslicer_addresses(field);
    if (all.size() <= 1) return all.empty() ? field : all.front();
    for (const std::string& a : all)
        if (apslicer_reachable(a)) return a;
    return all.front();
}

} // namespace Slic3r
