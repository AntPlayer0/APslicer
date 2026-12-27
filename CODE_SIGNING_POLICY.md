# Code signing policy / Règles de signature

APslicer files are **not signed yet**: Windows may show an "unknown publisher" warning. Each version is published with its SHA-256 fingerprint so you can check your file.

Les fichiers d'APslicer **ne sont pas encore signés** : Windows peut afficher « éditeur inconnu ». Chaque version est publiée avec son empreinte SHA-256 pour vérifier ton fichier.

The rules below will apply once a free certificate has been granted. / Les règles ci-dessous s'appliqueront quand un certificat gratuit aura été obtenu.

## Scope / Fichiers signés

Only the Windows release files of APslicer built by GitHub Actions from this public repository
(`AntPlayer0/APslicer`) will be signed: `APslicer.exe`, the installer and the portable package.

Seuls les fichiers Windows d'APslicer fabriqués par GitHub Actions à partir de ce dépôt public seront signés.

## Team roles / Rôles

| Role | Member |
|---|---|
| Committer and reviewer | [AntPlayer0](https://github.com/AntPlayer0) |
| Approver (signing requests) | [AntPlayer0](https://github.com/AntPlayer0) |

Multi-factor authentication is required on every account involved. / La double vérification est obligatoire sur chaque compte concerné.

## Privacy / Vie privée

APslicer does not send any personal data to its authors. The program contacts the network only to:
check for a new version and new printer profiles on GitHub (`api.github.com`, `github.com`,
`raw.githubusercontent.com`), and talk to the printers and online services the user configures.

APslicer n'envoie aucune donnée personnelle à ses auteurs. Il se connecte seulement pour vérifier
les nouvelles versions sur GitHub et pour parler aux imprimantes et services que l'utilisateur choisit.

## License / Licence

APslicer is free software under the GNU AGPL v3, based on OrcaSlicer. See [LICENSE.txt](LICENSE.txt).
