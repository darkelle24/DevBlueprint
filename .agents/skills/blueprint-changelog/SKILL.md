---
name: blueprint-changelog
description: Documenter les changements, les contrats et les migrations dans le changelog DevBlueprint.
---

# Tenir le changelog DevBlueprint

Consultez le [standard du changelog](../../../.blueprint/instructions/git/changelog.md).
Utilisez `blueprint changelog missing` et `blueprint changelog draft` pour
contrôler la branche courante. Documentez le SHA définitif dans la source,
puis lancez `blueprint changelog generate --apply` et `blueprint changelog validate`.
Pour un merge, prévisualisez `blueprint changelog merge --source <branche>
--target <cible>`, puis utilisez `--commit <SHA>` après l’intégration.
Ne demandez pas de synthèse à un modèle si les entrées sont déjà structurées.

Rendez visibles les ruptures avec 💥, `!` et **BREAKING CHANGE**, ainsi que
les interventions 🛠️, dépréciations 🗑️ et ajouts de rétrocompatibilité 🦖.
Vérifiez les liens 📖 et les commandes et reliez les preuves de migration
exécutées. Conservez les entrées historiques lors de la mise à jour.
