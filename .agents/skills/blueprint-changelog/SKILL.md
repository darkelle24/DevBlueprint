---
name: blueprint-changelog
description: Documenter les changements, les contrats et les migrations dans le changelog DevBlueprint.
---

# Tenir le changelog DevBlueprint

Consultez le [standard du changelog](../../../.blueprint/instructions/git/changelog.md).
Utilisez `blueprint changelog missing` et `blueprint changelog draft` pour
établir la couverture du premier parent. Dans un projet doté du registre,
éditez la source puis lancez `blueprint changelog generate --apply`.
Terminez par `blueprint changelog validate`.

Rendez visibles les ruptures avec 💥, `!` et **BREAKING CHANGE**, ainsi que
les interventions 🛠️, dépréciations 🗑️ et ajouts de rétrocompatibilité 🦖.
Vérifiez les liens 📖 et les commandes et reliez les preuves de migration
exécutées. Conservez les entrées historiques lors de la mise à jour.
