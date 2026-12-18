# Code signing policy / Règles de signature

Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

## Scope / Fichiers signés

Only the Windows release files of APslicer built by GitHub Actions from this public repository
(`AntPlayer0/APslicer`) are signed: `APslicer.exe`, the installer and the portable package.

Seuls les fichiers Windows d'APslicer fabriqués par GitHub Actions à partir de ce dépôt public sont signés.

## Team roles / Rôles

| Role | Member |
|---|---|
| Committer and reviewer | [AntPlayer0](https://github.com/AntPlayer0) |
| Approver (signing requests) | [AntPlayer0](https://github.com/AntPlayer0) |

All members use multi-factor authentication on GitHub and on SignPath.

## Privacy / Vie privée

APslicer does not send any personal data to its authors. The program contacts the network only to:
check for a new version and new printer profiles on GitHub (`api.github.com`, `github.com`,
`raw.githubusercontent.com`), and talk to the printers and online services the user configures.

APslicer n'envoie aucune donnée personnelle à ses auteurs. Il se connecte seulement pour vérifier
les nouvelles versions sur GitHub et pour parler aux imprimantes et services que l'utilisateur choisit.

## License / Licence

APslicer is free software under the GNU AGPL v3, based on OrcaSlicer. See [LICENSE.txt](LICENSE.txt).
