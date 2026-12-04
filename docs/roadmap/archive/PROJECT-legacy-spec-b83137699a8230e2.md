---
schema_version: 1
id: PROJECT:SPEC-B83137699A8230E2
owner: PROJECT
type: specification
title: Réseau documentaire
summary: Réseau documentaire
status: archived
tags: []
relations: []
legacy_source:
  path: openspec/specs/documentation-network/spec.md
  sha256: 7f33cf5118e541327efa27b221127266af081721e9842cf6f860eac1933f506e
  byte_length: 2701
  mapped_title: Réseau documentaire
---

# Réseau documentaire

## Purpose

Définir le contrat du réseau Markdown, des tags, des relations et de la
recherche documentaire locale de DevBlueprint V0.1.

## Requirements

### Requirement: Markdown documentaire et métadonnées

Le moteur SHALL utiliser la racine documentaire de `project.yml` et
résoudre les documents par identifiant stable. Les fiches SHALL utiliser
le contrat `tag` dans `tags/<nom>.md`.

#### Scenario: Document déplacé

- **WHEN** un document change de chemin en conservant son identifiant
- **THEN** la synchronisation régénère les liens qui pointent vers lui
- **AND** la consultation des relations inverses conserve les sources

#### Scenario: Relation externe

- **WHEN** une relation indique un projet externe
- **THEN** la validation la signale comme non résolue
- **AND** le lien Markdown local est omis

#### Scenario: Relation externe déclarée

- **WHEN** le projet déclare une URL HTTPS pour le couple projet et ID
- **THEN** la CLI associe le lien déclaré à la relation
- **AND** la résolution s’effectue sans accès réseau

### Requirement: Synchronisation explicite

La CLI SHALL générer les fiches requises, les blocs de navigation et les
artefacts de façon déterministe. Elle SHALL préserver le texte manuel.

#### Scenario: Nouveau tag

- **WHEN** une synchronisation voit un tag valide utilisé sans fiche
- **THEN** elle crée une fiche depuis le modèle distribué
- **AND** le document et la fiche se référencent par des liens relatifs

#### Scenario: Bloc généré ambigu

- **WHEN** une paire de marqueurs est corrompue ou un bloc édité sans cohérence
- **THEN** la validation échoue et la synchronisation n'écrit aucun document

#### Scenario: CI en lecture seule

- **WHEN** un contrôle détecte une fiche manquante, un lien ou un index périmé
- **THEN** la CLI renvoie un code non nul et un diagnostic exploitable
- **AND** les fichiers de projet restent inchangés

#### Scenario: Synchronisation incrémentale après déplacement

- **WHEN** un document est déplacé et une synchronisation incrémentale est demandée
- **THEN** les sections qui en dépendent sont régénérées
- **AND** les fichiers Markdown et JSON obtenus sont ceux d’une synchronisation complète

### Requirement: Lecture ciblée

La CLI SHALL fournir une sélection de documents par identifiant, tag et
mot-clé. Elle SHALL borner les parcours et indiquer leurs raisons.

#### Scenario: Exploration circulaire

- **WHEN** un contexte est demandé dans un graphe qui contient un cycle
- **THEN** chaque document sélectionné apparaît au plus une fois
- **AND** la sortie respecte la profondeur et le nombre de résultats demandés
