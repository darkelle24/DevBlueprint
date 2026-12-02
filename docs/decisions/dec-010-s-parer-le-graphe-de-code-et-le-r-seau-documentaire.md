---
schema_version: 1
id: DEC-010
type: decision
title: Séparer le graphe de code et le réseau documentaire
status: implemented
summary: Confier les symboles dérivés à Graphify et préserver les relations documentaires déclarées dans le YAML.
tags: [documentation, automation]
relations:
  - {type: relates_to, target: DEC-004}
  - {type: relates_to, target: ARC-001}
created_on: '2026-12-01'
---

# Séparer le graphe de code et le réseau documentaire

## Contexte

Une recherche textuelle localise rapidement un nom exact. Suivre une relation
entre classes, fonctions ou fichiers demande des informations structurelles.
Les documents DevBlueprint portent déjà leurs identifiants, tags et relations
explicites dans le front matter YAML.

## Décision

Le SDK appelle l'analyse AST et les commandes de navigation de Graphify. Le
moteur documentaire garde la maîtrise du YAML et OpenSpec celle des exigences.
Une requête Graphify oriente la lecture des sources. L'auteur vérifie les
preuves avant de consigner une décision ou d'ajouter une relation documentaire.

Indexer directement le dépôt faciliterait l'utilisation des chemins natifs,
mais transmettrait le filtrage de tous les fichiers au seul outil amont.
La copie filtrée limite les entrées, garde des chemins relatifs vérifiables et
autorise la publication atomique d'une nouvelle génération. Elle coûte de
l'espace temporaire et une lecture des sources pour vérifier la fraîcheur.

## Conséquences

La CLI réutilise le registre partagé, le verrou du projet et le répertoire
logique des artefacts. Les agents chargent une réponse bornée et vérifient sa
provenance dans le code. Une mise à jour documentaire et une reconstruction du
graphe restent deux opérations indépendantes.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=6bb46ea1be6d8e6546d2cc67146973cfb3fd4c3b15daa6ad03b6a326c002757f -->

## Tags

- [Documentation](../tags/documentation.md)
- [Automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=67b6ca7c8b1e40c5cd63cb770fa795a181dc825e7dff913b17af4faa22f62e97 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-004 — Réseau documentaire Markdown de DevBlueprint V0.1](documentation.md) |
| Associé à | [ARC-001 — Architecture de DevBlueprint V0.1](../architecture/architecture.md) |

<!-- blueprint:relations:end -->
