---
schema_version: 1
id: PROJECT:SPEC-D6A1B67DD61EC8A4
owner: PROJECT
type: specification
title: Standard Git de DevBlueprint
summary: Standard Git de DevBlueprint
status: archived
tags: []
relations: []
legacy_source:
  path: openspec/specs/git-standard/spec.md
  sha256: d7c5ab27eb4afe1481c645823346119ae5c427565cee00c921c2371b67f420db
  byte_length: 3445
  mapped_title: Standard Git de DevBlueprint
---

# Standard Git de DevBlueprint

## Purpose

Rendre vérifiables les conventions de commits, la couverture du changelog
de la branche principale et les conditions d'une release.

## Requirements

### Requirement: Valider les messages selon le projet

La CLI MUST vérifier les associations entre Gitmojis Unicode, types et
scopes dans la politique effective du projet.

#### Scenario: Commit avec rupture

- **WHEN** un message respecte la politique de scope et déclare une rupture
- **THEN** la CLI accepte le message et identifie la rupture

#### Scenario: Hook existant

- **WHEN** le projet possède déjà un hook commit-msg indépendant
- **THEN** l'installation préserve le hook et indique le conflit

### Requirement: Couvrir le premier parent de la branche principale

La CLI MUST associer chaque entrée structurée à un commit du premier parent
sur la période configurée.

#### Scenario: Fusion classique

- **WHEN** un merge intègre plusieurs commits de branche
- **THEN** la couverture désigne le commit de merge et son premier parent
- **AND** les commits de la branche ne créent pas d'entrées supplémentaires

#### Scenario: Rattrapage du changelog

- **WHEN** un commit de maintenance autorisé modifie exclusivement le changelog
- **THEN** il ne crée pas de nouvelle entrée obligatoire

#### Scenario: Suppression des entrées historiques

- **WHEN** une maintenance retire un SHA documenté ou altère l'archive
- **THEN** le commit perd l'exemption et l'historique doit être rétabli

### Requirement: Valider le changelog détaillé et ses références

La CLI MUST valider les titres qualifiés, catégories, scopes multiples,
qualifications multiples, SHA complets et abrégés, l'ordre et les liens locaux.

#### Scenario: Transition de version du produit

- **WHEN** la version du produit change entre un commit et son premier parent
- **THEN** son entrée porte un séparateur et jusqu'à cinq points de résumé
- **AND** le prompt calcule les bornes de la période entière

#### Scenario: Projet enfant déjà personnalisé

- **WHEN** Copier actualise un projet avec son changelog et sa politique Git
- **THEN** ces fichiers restent sous la propriété du projet

### Requirement: Bloquer une release dont la couverture est incomplète

Le contrôle de release MUST bloquer la validation quand un commit couvert
est absent ou incohérent dans le changelog.

#### Scenario: Préparation d'une release

- **WHEN** l'opérateur demande une vérification de release sans couverture complète
- **THEN** la commande signale l'échec et ne crée aucun tag

### Requirement: Rattacher un changement de version à un audit

Le contrôle MUST exiger un audit indépendant suivi dans Git, relatif à la
version cible et au SHA candidat, et une décision humaine explicite.

#### Scenario: Anomalies bloquantes

- **WHEN** le candidat possède des anomalies P0 ou P1 ouvertes
- **THEN** la release reste bloquée jusqu'à un contre-audit indépendant
- **AND** les rapports originaux sont conservés

#### Scenario: Source changée après audit

- **WHEN** la révision candidate reçoit un changement de code après l'audit
- **THEN** le contrôle invalide la preuve pour la révision finale

#### Scenario: Synchronisation de la version autorisée

- **WHEN** le commit de version modifie exclusivement les valeurs déclarées
- **THEN** le contrôle peut rattacher la release au candidat audité avant le commit
