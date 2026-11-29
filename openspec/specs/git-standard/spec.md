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

### Requirement: Bloquer une release dont la couverture est incomplète

Le contrôle de release MUST bloquer la validation quand un commit couvert
est absent ou incohérent dans le changelog.

#### Scenario: Préparation d'une release

- **WHEN** l'opérateur demande une vérification de release sans couverture complète
- **THEN** la commande signale l'échec et ne crée aucun tag
