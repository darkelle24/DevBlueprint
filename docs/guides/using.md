---
schema_version: 1
id: GUIDE-001
type: guide
title: Créer et maintenir un projet DevBlueprint
status: implemented
summary: Parcours de création, configuration, validation et mise à jour.
tags: []
relations:
  - type: relates_to
    target: ARC-001
---

# Créer et maintenir un projet DevBlueprint

Installez la CLI depuis la racine avec `python -m pip install .` dans votre
environnement virtuel. La roue embarque le template. Une installation depuis
une roue locale s'effectue avec `python -m pip install chemin/vers/devblueprint-1.0.0-py3-none-any.whl`.
La CLI accepte `--json` et `--project <dossier>`, placé avant la commande.

## Projet et outils

~~~shell
blueprint init ExampleProject --type library --language csharp
cd ExampleProject
blueprint module list
blueprint setup --plan
blueprint setup
blueprint module status
blueprint doctor
blueprint validate --json
~~~

`shared` mutualise l'installation par versions exactes, empreintes, plateforme,
architecture et versions de Node/npm. `project` isole le dossier dans
`.local/`. `docker` construit la recette de Markdownlint. OpenSpec et
Markdownlint utilisent Node.js et npm. OpenSpec requiert Node.js 22.20 ou
supérieur et npm 9 ou supérieur. Le registre se trouve sous
`%LOCALAPPDATA%/DevBlueprint` ou `${XDG_DATA_HOME:-~/.local/share}/devblueprint`.
Utilisez `DEVBLUEPRINT_HOME` avec un chemin absolu pour isoler le registre.
`uninstall` retire les références du clone, même après désactivation ou retrait
de Node/npm. Le cache partagé reste disponible.
`disable` retire un module facultatif du verrou et des plans. OpenSpec,
Markdownlint et Lychee sont requis pour le développement et la CI.

`validate` exécute les outils verrouillés. `validate --contracts-only`
sert au diagnostic des seuls contrats. Lychee vérifie les liens locaux et
fragments dans les fichiers Markdown de la documentation, d’OpenSpec et des
Skills communes, ainsi que les fichiers d’orientation à la racine.
`config/modules/lychee.yml` peut activer le passage Internet avec
`online: true` et régler les exclusions avec `exclude_remote`.

L'ordre de résolution est module, préférences utilisateur, projet, local et
CLI. Le fichier utilisateur est `config/modules/markdownlint.yml` sous
`DEVBLUEPRINT_HOME` ou le stockage Windows, et
`${XDG_CONFIG_HOME:-~/.config}/devblueprint/modules/markdownlint.yml` sous Linux.
Dans le projet, utilisez `config/modules/markdownlint.yml` et
`.local/config/modules/markdownlint.yml`. Exemple à adapter au projet :

~~~yaml
schema_version: 1
values:
  rules:
    MD013: true
  globs: ["README.md", "docs/**/*.md"]
~~~

`blueprint module config markdownlint --set rules.MD013=false` affiche les
valeurs et leurs origines. `setup` et `module configure` écrivent un extrait sous
`.local/generated/`. `blueprint vscode plan` affiche les recommandations et les
tâches des modules actifs. `blueprint vscode export` génère un espace de travail
local qui les applique. Ouvrez le fichier indiqué dans VS Code. Relancez l'export
après avoir changé les modules ou leur configuration.

## Documents et instructions

~~~shell
blueprint doc new design "Contrat public" --summary "Décider des garanties de l API"
blueprint doc validate
blueprint agent instructions --agent codex
blueprint event simulate tests.completed
~~~

Les relations externes non vérifiables sont signalées comme avertissements.
Les discussions examinent les options, les décisions consignent les choix,
les designs décrivent le produit et l'architecture décrit son organisation.
OpenSpec porte les exigences et changements. Les tests et le code
apportent les preuves. Les niveaux d'événements servent à inspecter les
politiques et à simuler leur sélection.

## Docker et publication

`blueprint docker plan --target ci` expose les modules et recettes applicables.
`blueprint docker prompt --agent codex` imprime une demande exploitable
hors ligne. Ajoutez explicitement une cible à `config/docker.yml` pour construire
et exécuter un test d'image avec `blueprint docker build` et
`blueprint docker test`. La cible définit `dockerfile`, `context`, `image` et
pour le test une liste `test` d'arguments. Ajoutez un fichier `.dockerignore`
adapté au contexte de construction.

Le modèle de publication GHCR utilise `docker/Dockerfile` avec la racine du
projet comme contexte. Pour l'activer, configurez `publication.enabled: true`
et la variable de dépôt GitHub `DEVBLUEPRINT_PUBLISH_IMAGES=true`. Il traite les
tags `v*` et les lancements manuels. Il produit les tags de version sémantique
et de commit selon la référence Git.

## Mise à jour

Versionnez d'abord le projet enfant et validez vos changements dans Git.
Après l'installation d'une nouvelle version compatible de la CLI :

~~~shell
blueprint update --plan --json
blueprint update
git diff
blueprint validate
~~~

Pour tester deux révisions déterminées du template d'un dépôt local approuvé,
ajoutez `--template <checkout-local> --ref <tag-ou-commit>` à `init` et à chaque
`update`. Le plan indique le commit Git qui sauvegarde l'état initial et les
chemins à modifier. En cas de conflit, comparez le fichier du projet avec le
rendu cible. Pour un fichier partagé, validez votre fusion ou personnalisation
dans Git et relancez avec `--preserve <chemin>`. Pour un fichier géré par le
socle, résolvez le conflit en rétablissant le fichier d'origine ou en adoptant
le rendu cible dans Git. Vérifiez l'état Git avant d'intégrer le résultat.

`blueprint lock check` vérifie les versions et les fichiers de référence.
`blueprint lock refresh --plan` affiche les changements de verrou que le CLI
installé peut vérifier. Git permet de revoir ces changements avant intégration.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=bf0c604f39d80acaac32cf21ea5b3abdfd80464915bc738e0f0d3ced6a8738c8 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [ARC-001 — Architecture de DevBlueprint V0.1](../architecture/architecture.md) |

<!-- blueprint:relations:end -->
