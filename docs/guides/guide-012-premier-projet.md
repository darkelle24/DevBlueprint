---
schema_version: 1
id: GUIDE-012
type: guide
title: Créer et valider un premier projet
status: implemented
summary: Installer la CLI, générer un projet et réussir sa première validation.
tags: [automation]
relations:
  - {type: relates_to, target: GUIDE-001}
  - {type: relates_to, target: GUIDE-005}
created_on: '2026-12-03'
---

# Créer et valider un premier projet

## Prérequis

Installez Python 3.11 à 3.14 et Git. Pour installer les outils de validation,
prévoyez aussi Node.js 22.20 ou supérieur, npm 9 ou supérieur et un accès au
registre npm et à la distribution GitHub de Lychee lors du premier
téléchargement.

## Installer la CLI

Depuis la racine d’un checkout de DevBlueprint, créez un environnement
Python et installez la CLI avec le template inclus.

Sous Windows (PowerShell) :

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
$env:PATH = "$(Join-Path $PWD.Path '.venv\Scripts');$env:PATH"
blueprint --version
~~~

Sous Linux :

~~~sh
python -m venv .venv
.venv/bin/python -m pip install .
export PATH="$(pwd)/.venv/bin:$PATH"
blueprint --version
~~~

Le chemin ajouté reste valable dans ce terminal après un changement de dossier.

## Générer et contrôler le projet

Choisissez un nom de dossier disponible à côté du checkout DevBlueprint.
L’aperçu indique les fichiers prévus. La création initialise Git sur
`main` et génère notamment `project.yml` et `.blueprint/`.

~~~sh
blueprint init ../ExampleProject --type library --language python --plan
blueprint init ../ExampleProject --type library --language python
cd ../ExampleProject
blueprint validate --contracts-only
~~~

Le dernier contrôle vérifie les contrats du projet, indépendamment de
l’installation des outils de validation.

## Installer les outils et lancer la validation complète

~~~sh
blueprint setup --plan
blueprint setup
blueprint module status
blueprint validate
~~~

Lychee contrôle les liens locaux, Markdownlint vérifie le Markdown et
La roadmap vérifie les définitions et leurs relations. Une validation réussie
affiche `ok  yes`. Si un outil est indisponible, lancez `blueprint doctor`,
corrigez le prérequis signalé, puis relancez `blueprint setup`.

Pour poursuivre, essayez le [tutoriel documentaire](documentation.md#ajouter-et-relier-un-document).
Consultez le [guide utilisateur](using.md) pour configurer ou mettre à jour
le projet. La première mise à jour nécessite un commit Git et un arbre de
travail propre.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=e609fffa1a45ff0c0308b35ce905ff1f83833f28a3c94333c001b2c871c3689e -->

## Tags

- [Automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=7882833e1ed5bf4a5c8a18eb5f1b0e343f38c81e7563190f8bc5664e483fecc4 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [GUIDE-001 — Créer et maintenir un projet DevBlueprint](using.md) |
| Associé à | [GUIDE-005 — Tags, relations et navigation documentaire](documentation.md) |

<!-- blueprint:relations:end -->
