---
schema_version: 1
id: GUIDE-003
type: guide
title: Développer DevBlueprint
status: implemented
summary: Construction du package, évolution du template et tests internes.
tags: []
relations: []
---

# Développer DevBlueprint

Depuis la racine, installez `.[test]` dans un environnement virtuel.
Utilisez Pytest pour contrôler les contrats, le rendu, la
mise à jour et les modules. Exécutez `python -m build` puis
`python code/development/check_wheel.py` pour contrôler la distribution Python.
Le [guide de bootstrap](../../docs/guides/bootstrap.md) décrit la reconstruction
de la CLI et le parcours de mise à jour.

Appliquez [DEC-005](../../docs/decisions/deterministic-automation.md) aux
scripts, aux migrations et aux modules. Exposez les vérifications et
transformations mécaniques via le SDK, la CLI ou un outil existant.

Un manifeste de module doit valider `module.schema.json`. Utilisez
`python code/development/new_module.py example-tool` pour obtenir un squelette
interne sous `code/development/drafts/`. Complétez le manifeste et les tests avant de le
déplacer vers le catalogue. Enregistrez une implémentation contrôlée dans le SDK
et ajoutez les preuves de compatibilité avant de la distribuer.

Les migrations mécaniques évoluent via le rendu Copier et la comparaison par
fichier. Une migration sémantique pourra produire un prompt ciblé, avec les
chemins et les résultats à valider. Consignez séparément les arbitrages humains
et leurs preuves. Pour préparer une version, contrôlez la roue, les changements
du manifeste, les migrations de test et la CI.
