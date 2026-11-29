---
schema_version: 1
id: ARC-001
type: architecture
title: Architecture de DevBlueprint V0.1
status: implemented
summary: Responsabilités du package Python et du dépôt enfant.
tags: []
relations:
  - type: implements
    target: DEC-001
  - type: implements
    target: DEC-002
---

# Architecture de DevBlueprint V0.1

Le package rassemble les contrats JSON Schema, la CLI, le SDK, les adaptateurs
Docker et documentaires et le moteur de distribution. Le fichier `project.yml`
décrit le projet et `blueprint.lock.yml` verrouille ses outils. Le catalogue
distribué décrit leurs capacités. Le registre local inventorie les installations
effectives par clone. Le projet garde son code, ses documents et sa configuration.

## Dépôt auto-hébergé

Le dépôt principal suit le contrat `project.yml` comme tout projet enfant.
`.blueprint/`, `.copier-answers.yml` et `blueprint.lock.yml` constituent
l'installation 0.1.2 consommée par le dépôt. `docs/`, `openspec/`,
`config/` et `docker/` contiennent ses propres documents, spécifications,
paramètres et recettes. Le dépôt adopte Markdownlint avec son verrou et sa
configuration de projet.

`code/src/` contient le package Python, le SDK, la CLI et les migrations
mécaniques. Les tests et outils internes résident sous `code/tests/` et
`code/development/`. Les instructions spécifiques au produit commencent
dans `code/AGENTS.md`. Le package candidat est construit depuis ces
sources et son template, même si l'installation racine est indisponible.

## Distribution et évolution

La roue inclut le template et sa politique de distribution. En développement,
l'opérateur peut aussi désigner un checkout local approuvé et une révision
Git, résolue en commit. Copier rend le sous-dossier `code/template/` dans une
zone temporaire, avec des directives limitées et des tâches désactivées.
Les anciens commits déclarant `template/` restent compatibles. L'archive ne
sélectionne que le sous-dossier du template, avec la configuration et la
politique à la racine. Le package
valide les chemins, le texte UTF-8, les fichiers autorisés ou obligatoires de la
source, le manifeste, le catalogue et le verrou.

`.copier-answers.yml` conserve les réponses d'origine et la révision.
`.blueprint/base.json` fixe la version, la révision et les empreintes SHA-256
des fichiers gérés ou partagés, avec fins de ligne normalisées. La mise à jour
exige un arbre Git propre et référence le `HEAD` existant comme sauvegarde.
Elle agrège les divergences de contenu et traite un chemin invalide comme une
erreur bloquante. Un fichier partagé modifié bloque l'application si le rendu
cible a également changé, sauf préservation explicite. Les chemins inconnus
et les fichiers du projet sont conservés.

Avant l'application, la CLI reprend le verrou du projet, revérifie Git et les
octets concernés, puis écrit chaque fichier atomiquement. En cas d'erreur
interceptée, elle restaure les écritures déjà réalisées. Git reste le point
de restauration après une interruption brutale. Le manifeste et la version
restent gérés. Les entrées actives du verrou doivent rester identiques et les
actifs correspondants sont vérifiés par rapport au package.

L'auto-mise à jour utilise ce même parcours. Le dossier `code/` est sous
propriété du projet, y compris le template candidat. La CI génère et met à jour
des projets temporaires. Pour la procédure de récupération et la mise à jour
manuelle, voir le [guide de bootstrap](../guides/bootstrap.md).

## Installation et intégrations

Le SDK résout et valide les paramètres, verrouille le registre et coordonne les
opérations. Le code Python d'installation provient du package de confiance.
L'adaptateur V0.1 gère Markdownlint, dont les opérations et formes de paramètres
sont fixées par le SDK. Ajouter un second outil demandera d'enregistrer son
adaptateur et sa configuration, selon le guide de développement. Les permissions
du module décrivent ses besoins et restent déclaratives. Le statut présente
l'état du registre. Le diagnostic exécute l'outil verrouillé.

L'installation en mode Docker construit la recette approuvée depuis le package
et sépare les installations par moteur Linux et architecture. Le projet peut
construire explicitement son propre Dockerfile depuis le contexte qu'il a déclaré.
La commande vérifie le périmètre du contexte et la présence d'un `.dockerignore`.
Son test exécute le conteneur en lecture seule, avec réseau désactivé et sans
capacités supplémentaires. Le contrôle de la recette applicative et des données
du contexte relève du projet. La publication GHCR suit son propre workflow
d'activation et de permissions.

Le standard Git prolonge le cœur sans module ni compte d'IA. Le validateur
des commits et celui du changelog partagent le catalogue et les règles de
qualification. Le changelog compare les entrées à la chaîne de premier
parent et calcule les périodes d'après les sources de version dans Git.
Les prompts transmettent des SHA et des commandes d'inspection à Codex
ou Hermes. Les agents utilisent les preuves du projet pour leurs analyses.

Les contrôles de release combinent couverture, état Git, sources de
version, politique et rapports d'audit du projet. Le schéma de document
porte l'identité et les relations REV. Une extension validée porte l'état
audité et les anomalies. La vérification finale rattache le commit dédié
de version et ses sources synchronisées au candidat inspecté. La CLI
présente les conditions bloquantes et les attestations de l'opérateur.
[Guide Git](../guides/git-standard.md)
