# Instructions du projet

Lisez `project.yml` pour les chemins, cibles et modules actifs. Utilisez
`blueprint agent instructions --agent codex` ou `--agent hermes` quand une tâche
nécessite les instructions d'intégration.

Déléguez toute opération qu’un algorithme exécute de manière fiable à un
outil déterministe. Cherchez d’abord la commande ou la Skill DevBlueprint
adaptée, puis les modules et scripts disponibles.

Travaillez dans les dossiers du projet. Les fichiers sous `.blueprint/`
évoluent via `blueprint update --plan` et la mise à jour du socle.
Lisez `.blueprint/instructions/documentation.md` pour rechercher ou créer un document.
Exécutez `blueprint validate` avant de terminer une modification.
Avant de préparer un commit, lisez `.blueprint/instructions/git/commit.md`.

Sous Windows, utilisez PowerShell et les outils natifs, puis Docker Desktop
pour les besoins Linux ou d’isolation. N’invoquez jamais WSL directement
depuis la sandbox Windows. Suivez les
[instructions d’exécution](.blueprint/instructions/execution.md).
