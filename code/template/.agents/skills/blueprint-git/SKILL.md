---
name: blueprint-git
description: Préparer des commits, contrôler Gitmoji et tenir le changelog DevBlueprint.
---

# Préparer des commits, contrôler Gitmoji et tenir le changelog DevBlueprint

Consultez les [conventions de commit](../../../.blueprint/instructions/git/commit.md)
et le [guide du changelog](../../../.blueprint/instructions/git/changelog.md)
selon la tâche. Utilisez `blueprint git validate` et `blueprint changelog status`
pour obtenir les preuves mécaniques avant de rédiger.

Avant de préparer l’index, exécutez `blueprint docs links repair --changed --apply`.
Examinez le résultat, indexez uniquement les fichiers du commit, puis utilisez
`blueprint docs links check --changed --staged` si aucun hook DevBlueprint
n’est installé. Pour rattraper un oubli, consultez la
[Skill Documentation](../blueprint-documentation/SKILL.md).

Pour une rupture effective, appliquez 💥, le marqueur `!` et la mention **BREAKING CHANGE** dans le changelog.

Conservez le type et les scopes décrivant le changement. Appliquez en
priorité 💥 au sujet d’un commit incompatible. Pour documenter les
changements de contrat, migrations et dépréciations, utilisez aussi la
[Skill Changelog](../blueprint-changelog/SKILL.md).
