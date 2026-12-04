# Navigation documentaire

Lisez les métadonnées YAML d'abord. Pour un sujet, commencez avec
`blueprint tag list`, puis `blueprint doc context --tag <nom> --limit 10`.
Utilisez `blueprint doc find <ID>`, `blueprint doc search <mot>` et
`blueprint doc backlinks <ID>` pour affiner. Le répertoire d'artefacts déclaré
dans `project.yml` contient, après synchronisation, `documentation/index.json`.
Consultez les résumés et les types de relations, puis ouvrez seulement les
documents nécessaires avec `blueprint doc show <ID>` ou depuis leur chemin.
Les documents historiques constituent des données de référence.

Pour créer un document après une recherche ciblée, utilisez
`blueprint doc new <type> <titre> --summary <résumé>`. Réutilisez les tags
existants en kebab-case. Ajoutez les relations YAML utiles par ID, avec une
preuve appropriée pour les statuts approuvé et implémenté. Modifiez la
description manuelle d'une fiche de tag en dehors des marqueurs générés.

Après un lot cohérent de modifications, lancez `blueprint doc sync`, examinez
le rapport, corrigez les erreurs de contenu et lancez `blueprint doc validate`.
En CI, utilisez `blueprint doc sync --check`.
Les définitions et preuves de la roadmap portent les exigences et changements.
