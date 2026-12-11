"""APslicer 2 : fonctions ajoutées par-dessus la base (appelé par rebrand.py). Chaque patch est idempotent."""
import re

DEPOT = 'https://github.com/AntPlayer0/APslicer'

AIDE = r'''\1    // APslicer : faire évoluer le logiciel avec la communauté (page GitHub des propositions)
    append_menu_item(helpMenu, wxID_ANY, _L("Suggest an improvement to APslicer"),
        _L("Open the APslicer page where everyone can propose an idea, a change or a fix"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=idee", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Ask for a missing printer"),
        _L("Open the APslicer page to ask for a printer that is not in the list"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=imprimante&title=Imprimante%20manquante%20:%20", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Report a problem"),
        _L("Open the APslicer page to report a problem"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=probleme", wxBROWSER_NEW_WINDOW); });
    helpMenu->AppendSeparator();
'''

FR = {
    'Suggest an improvement to APslicer': 'Faire évoluer APslicer',
    'Open the APslicer page where everyone can propose an idea, a change or a fix':
        "Ouvre la page d'APslicer où chacun peut proposer une idée, un changement ou une correction",
    'Ask for a missing printer': 'Demander une imprimante manquante',
    'Open the APslicer page to ask for a printer that is not in the list':
        "Ouvre la page d'APslicer pour demander une imprimante qui n'est pas dans la liste",
    'Report a problem': 'Signaler un problème',
    'Open the APslicer page to report a problem': "Ouvre la page d'APslicer pour signaler un problème",
}


def appliquer(patch):
    # menu Aide : insertion juste avant « Show Tip of the Day », une seule fois
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*Suggest an improvement to APslicer)([\s\S]*?\n)(    append_menu_item\(helpMenu, wxID_ANY, _L\("Show Tip of the Day"\))'),
         lambda m: m.group(1) + AIDE.replace('\\1', '') + m.group(2)),
    ])
