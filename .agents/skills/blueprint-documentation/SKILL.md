---
name: blueprint-documentation
description: Créer et retrouver les documents DevBlueprint, choisir des tags et des relations, puis synchroniser et valider le réseau Markdown.
---

# Documentation DevBlueprint

Pour trouver un point d’entrée, utilisez `blueprint doc find <ID>`,
`blueprint doc search <mot>` ou `blueprint tag show <tag> --limit 10`.
Explorez les relations avec `blueprint doc relations <ID>`,
`blueprint doc backlinks <ID>` ou `blueprint doc context <ID> --depth 1`.
Ouvrez seulement les chemins nécessaires.

Créez une page avec `blueprint doc new <type> <titre> --summary <résumé>`.
Choisissez des tags existants et déclarez les relations YAML par ID.
Rédigez le contenu, les descriptions et les justifications. Confiez les
liens, les fiches manquantes, les index et les backlinks à la CLI.

Après le lot de modifications, exécutez `blueprint doc sync`, puis
`blueprint doc validate`. En lecture seule, utilisez
`blueprint doc sync --check`. Consultez `--json` si le résumé de commande
ne suffit pas. Les règles de rédaction et de réparation figurent dans
[`.blueprint/instructions/documentation.md`](../../../.blueprint/instructions/documentation.md).
