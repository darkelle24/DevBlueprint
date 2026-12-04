# Proposition : moteur universel de tests

## Why

DevBlueprint ne dispose pas d’une interface commune pour choisir les tests, réutiliser les environnements compatibles et rattacher les résultats au code réellement testé. Les projets enfants ne doivent pas dépendre du framework utilisé par DevBlueprint.

## What Changes

- Planifier le module facultatif `testing`, son SDK, le contrat d’intégration locale et les preuves d’exécution.
- Qualifier dès M02 la réutilisation des environnements, les workspaces isolés et la parallélisation, puis étendre l’exploitation dans M03 à M08.
- Laisser M01 intact. Ce changement ne publie rien et ne crée ni moteur, ni catalogue d’adaptateurs distribués.

## Capabilities

### New Capabilities

- `universal-testing`: découverte, sélection, exécution isolée et preuves normalisées pour plusieurs frameworks.

### Modified Capabilities

Aucune dans cette proposition ; l’intégration des politiques d’événements et de release est planifiée en M04.

## Impact

La feuille de route et [DES-109](../../../docs/design/des-109-moteur-universel-de-tests.md) décrivent les futures interfaces CLI, SDK, CI et Studio. Les intégrations concrètes restent la propriété des projets. Aucun changement de comportement des commandes actuelles.
