# Instructions du projet

Lisez `project.yml` pour les chemins, cibles et modules actifs. Utilisez
`blueprint agent instructions --agent codex` ou `--agent hermes` quand une tâche
nécessite les instructions d'intégration.

Déléguez toute opération qu’un algorithme exécute de manière fiable à un
outil déterministe. Cherchez d’abord la commande ou la Skill DevBlueprint
adaptée, puis les modules et scripts disponibles.
Pour le réseau Markdown, consultez la
[Skill documentaire](code/template/.agents/skills/blueprint-documentation/SKILL.md).

Le dépôt suit les conventions DevBlueprint. Le socle installé réside dans
`.blueprint/` et évolue par mise à jour explicite. Lisez `code/AGENTS.md`
avant de modifier le produit, son template ou ses tests.
Avant de préparer un commit, lisez `.blueprint/instructions/git/commit.md`.

Sous Windows, utilisez PowerShell et les outils natifs, puis Docker Desktop
pour les besoins Linux ou d’isolation. N’invoquez jamais WSL directement
depuis la sandbox Windows. Appliquez les règles de gestion des processus,
de nettoyage et de validation décrites dans les
[instructions d’exécution](code/template/.blueprint/instructions/execution.md).

Utilisez `blueprint validate` pour valider le projet. En cas de panne de la CLI,
suivez le [guide de bootstrap](docs/guides/bootstrap.md).
