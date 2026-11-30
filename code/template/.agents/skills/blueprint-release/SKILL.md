---
name: blueprint-release
description: Préparer une release DevBlueprint à partir du changelog et des preuves d’audit.
---

# Préparer une release DevBlueprint

Lancez `blueprint release versions --json`, `blueprint release suggest --json`
et `blueprint workflow plan release`. Vérifiez la cible, les changements
OpenSpec, les modules et les migrations. Consultez les
[instructions](../../../.blueprint/instructions/git/release.md).

Pour une cible approuvée, lancez `blueprint release prepare --version <version> --dry-run`.
Le rapport indique les contrôles et le niveau d’audit. Utilisez
`blueprint changelog missing` et `blueprint changelog draft --limit 10`
pour couvrir les commits manquants. Dans un projet déjà migré, éditez la source
`config/releases.yml`, régénérez puis vérifiez le changelog.

Enregistrez les preuves exactes dans les rapports REV. Vérifiez la version,
le candidat et les notes avec `blueprint release check`. Le commit de
release, le tag, le push et la publication demandent des accords distincts.
