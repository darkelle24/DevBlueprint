---
name: blueprint-changelog
description: Documenter les changements, les contrats et les migrations dans le changelog DevBlueprint.
---

# Tenir le changelog DevBlueprint

Après un commit ordinaire, appelez `blueprint changelog record --input
<fichier.json> --json` (`-` pour stdin, `HEAD` par défaut). Fournissez `summary`
et `changes` (objets `type`, `description`, `scopes` facultatifs). Ajoutez
`references`, `migrations`, `compatibility` ou `version_summary` au besoin.
Ne fournissez ni Markdown ni métadonnées Git. Si `ok` vaut `true`, ne relancez
pas la génération. Sinon, corrigez les champs de `issues` et réessayez.

Pour un vrai merge, prévisualisez avec `blueprint changelog merge --source
<branche> --target <cible> --compact --json`, puis finalisez avec `--commit
<SHA> --apply --compact --json`. Ne résumez pas de nouveau les entrées intégrées.

Pour adopter le mode continu, reprendre une opération ou traiter une rupture,
consultez le [standard](../../../.blueprint/instructions/git/changelog.md).
