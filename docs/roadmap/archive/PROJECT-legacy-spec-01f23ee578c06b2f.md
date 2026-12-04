---
schema_version: 1
id: PROJECT:SPEC-01F23EE578C06B2F
owner: PROJECT
type: specification
title: Auto-hébergement de DevBlueprint
summary: Auto-hébergement de DevBlueprint
status: archived
tags: []
relations: []
legacy_source:
  path: openspec/specs/self-hosting/spec.md
  sha256: 759e4aa72b412b2829c17d0fd6fdc17a82f47714f0d845c36edfaeef967a9ed2
  byte_length: 2026
  mapped_title: Auto-hébergement de DevBlueprint
---

# Auto-hébergement de DevBlueprint

## Purpose

Définir la séparation entre le socle installé, le code du produit et le
template distribué, ainsi que les garanties de réparation et de mise à jour.

## Requirements

### Requirement: Isoler les fichiers distribués

La génération d'un projet MUST limiter le contenu source à `code/template/`
pour un commit du dépôt auto-hébergé.

#### Scenario: Génération depuis un commit du dépôt

- **WHEN** on génère un enfant depuis un commit contenant le socle installé et le code du produit
- **THEN** l'enfant reçoit la version portée par le template de ce commit
- **AND** `code/` dans l'enfant contient uniquement les fichiers de démarrage du template
- **AND** les instructions internes, les tests et le template imbriqué sont absents

### Requirement: Préserver le code pendant l'auto-mise à jour

Une mise à jour du socle racine MUST préserver les octets des fichiers
appartenant au projet sous `code/`.

#### Scenario: Application d'un plan approuvé

- **WHEN** un opérateur applique une mise à jour depuis un commit approuvé sur une copie Git propre
- **THEN** le socle installé évolue vers la version du template sélectionné
- **AND** les fichiers sous `code/`, y compris le template, restent identiques

#### Scenario: Arbre de travail modifié

- **WHEN** le dépôt contient une modification Git locale
- **THEN** la planification refuse la mise à jour sans écrire de fichier du socle

### Requirement: Reconstruire la CLI indépendamment du socle

Le build de la CLI MUST rester possible depuis un checkout et un
environnement Python lorsque le socle racine ou la CLI installée est indisponible.

#### Scenario: Version du socle corrompue

- **WHEN** le fichier de version du socle installé est invalide et ses schémas sont absents
- **THEN** le build Python produit un sdist et une roue depuis les sources
- **AND** la CLI reconstruite génère un enfant avec le template candidat
- **AND** le build laisse le socle racine intact
