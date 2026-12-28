#pragma once

// APslicer : trouver tout seul les imprimantes Klipper, OctoPrint et Prusa sur le réseau de la maison (environ 4 s).
//   - OctoPrint, PrusaLink et certains Klipper s'annoncent (Bonjour) ;
//   - Klipper (Moonraker) ne s'annonce pas d'habitude : on regarde quelles adresses du réseau local répondent sur son port (7125).
// Rien ne sort du réseau local, et la recherche ne part que quand la personne veut imprimer.
#include "slic3r/Utils/Bonjour.hpp"
#include "slic3r/Utils/CrealityPrint.hpp"
#include "slic3r/Utils/Http.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/asio.hpp>
#include <nlohmann/json.hpp>

#include <chrono>
#include <future>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <utility>
#include <vector>

namespace Slic3r::GUI {

struct ApsTrouvee { std::string nom, adresse; PrintHostType type{htOctoPrint}; };

// Les machines du réseau local (….1 à ….254) qui répondent sur ce port
inline std::vector<std::string> aps_ports_ouverts(const std::string& ip_locale, unsigned short port, int attente_ms)
{
    namespace asio = boost::asio;
    std::vector<std::string> ouverts;
    boost::system::error_code ec;
    const auto moi = asio::ip::make_address_v4(ip_locale, ec);
    if (ec) return ouverts;
    const auto o = moi.to_bytes();
    if (!(o[0] == 10 || (o[0] == 192 && o[1] == 168) || (o[0] == 172 && o[1] >= 16 && o[1] < 32))) return ouverts; // réseau privé seulement
    asio::io_context io;
    std::vector<std::unique_ptr<asio::ip::tcp::socket>> prises;
    for (unsigned n = 1; n < 255; ++n) {
        auto b = o;
        b[3]   = static_cast<unsigned char>(n);
        const asio::ip::address_v4 cible(b);
        prises.push_back(std::make_unique<asio::ip::tcp::socket>(io));
        prises.back()->async_connect({cible, port}, [&ouverts, cible](const boost::system::error_code& e) { if (!e) ouverts.push_back(cible.to_string()); });
    }
    io.run_for(std::chrono::milliseconds(attente_ms));
    for (auto& p : prises) p->close(ec);
    io.restart();
    io.poll(); // les connexions abandonnées se terminent avant que la liste disparaisse
    return ouverts;
}

// Klipper répond-il à cette adresse ? Rend son nom, vide sinon.
inline std::string aps_nom_klipper(const std::string& base)
{
    std::string nom;
    Http::get(base + "/printer/info")
        .timeout_connect(2)
        .timeout_max(3)
        .on_complete([&](std::string corps, unsigned) {
            const nlohmann::json j = nlohmann::json::parse(corps, nullptr, false);
            if (!j.is_object() || !j.contains("result") || !j["result"].is_object()) return;
            nom = j["result"].contains("hostname") && j["result"]["hostname"].is_string() ? j["result"]["hostname"].get<std::string>() : "Klipper";
        })
        .perform_sync();
    return nom;
}

inline std::vector<ApsTrouvee> aps_chercher_reseau(bool klipper)
{
    // Bonjour, en parallèle : la réponse peut arriver après nous, d'où l'état partagé
    struct Annonces { std::mutex m; std::vector<ApsTrouvee> l; std::promise<void> fini; };
    auto etat = std::make_shared<Annonces>();
    auto fin  = etat->fini.get_future();
    auto bonjour = Bonjour("octoprint").set_txt_keys({"version", "model"}).set_retries(2).set_timeout(2)
        .on_reply([etat](BonjourReply&& r) {
            if (const auto m = r.txt_data.find("model"); m != r.txt_data.end() && m->second == "SL1") return; // imprimante à résine
            if (!r.ip.is_v4()) return;
            std::string adresse = r.ip.to_string();
            if (r.port != 0 && r.port != 80) adresse += ":" + std::to_string(r.port);
            const bool prusa = boost::icontains(r.service_name, "prusa") || boost::icontains(r.hostname, "prusa");
            std::lock_guard<std::mutex> v(etat->m);
            etat->l.push_back({r.service_name.empty() ? r.hostname : r.service_name, adresse, prusa ? htPrusaLink : htOctoPrint});
        })
        .on_complete([etat] { etat->fini.set_value(); })
        .lookup();

    std::vector<ApsTrouvee> liste;
    std::set<std::string>   vues;
    if (klipper)
        for (const std::string& ip : aps_ports_ouverts(apslicer_ip_locale_vers("192.0.2.1"), 7125, 1200)) { // adresse d'exemple : rien n'est envoyé
            // l'adresse simple montre aussi la page de l'imprimante (Mainsail, Fluidd) ; sinon, le port de Klipper
            std::string adresse = ip, nom = aps_nom_klipper("http://" + ip);
            if (nom.empty()) { adresse = ip + ":7125"; nom = aps_nom_klipper("http://" + adresse); }
            if (nom.empty()) { adresse = ip; nom = "Klipper"; } // protégée par une clé : elle est là quand même
            liste.push_back({nom, adresse, htMoonraker});
            vues.insert(ip);
        }
    fin.wait_for(std::chrono::seconds(5));
    std::lock_guard<std::mutex> v(etat->m);
    for (ApsTrouvee& t : etat->l)
        if (vues.insert(t.adresse.substr(0, t.adresse.find(':'))).second) liste.push_back(std::move(t));
    return liste;
}

} // namespace Slic3r::GUI
