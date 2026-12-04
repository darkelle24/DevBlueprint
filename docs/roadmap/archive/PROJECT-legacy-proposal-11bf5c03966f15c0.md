---
schema_version: 1
id: PROJECT:SPEC-11BF5C03966F15C0
owner: PROJECT
type: specification
title: 'Proposition : moteur universel de tests'
summary: 'Proposition : moteur universel de tests'
status: archived
tags: []
relations:
- type: relates_to
  target: M002-F007
- type: relates_to
  target: M002-F008
- type: relates_to
  target: M002-F009
- type: relates_to
  target: M002-F010
- type: relates_to
  target: M002-F011
- type: relates_to
  target: M002-F012
- type: relates_to
  target: M002-F013
- type: relates_to
  target: M002-F014
- type: relates_to
  target: M002-F015
- type: relates_to
  target: M002-F016
- type: relates_to
  target: M003-F009
- type: relates_to
  target: M004-F008
- type: relates_to
  target: M005-F010
- type: relates_to
  target: M006-F007
- type: relates_to
  target: M007-F010
- type: relates_to
  target: M008-F010
legacy_source:
  path: openspec/changes/universal-testing/proposal.md
  sha256: 00be5c814011050575f4700f5cfff84c91100bcea6c2773d29bfdfb87b51f1ba
  byte_length: 1309
  mapped_title: 'Proposition : moteur universel de tests'
---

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

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=5d731d663b93dbf6c479bf3b08d976660f4ab20fe75eeba876c82809dfaad2c3 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M002-F007 — Noyau Python et SDK de tests](../M002/F007/M002-F007.md) |
| Associé à | [M002-F008 — Contrat et conformité des intégrations locales](../M002/F008/M002-F008.md) |
| Associé à | [M002-F009 — CLI universelle et qualification locale](../M002/F009/M002-F009.md) |
| Associé à | [M002-F010 — Catalogue et provenance Git des tests](../M002/F010/M002-F010.md) |
| Associé à | [M002-F011 — Sélection et analyse d’impact initiale](../M002/F011/M002-F011.md) |
| Associé à | [M002-F012 — Environnements persistants et dépendances mutualisées](../M002/F012/M002-F012.md) |
| Associé à | [M002-F013 — Pool de workers et workspaces isolés](../M002/F013/M002-F013.md) |
| Associé à | [M002-F014 — Ordonnancement et parallélisation initiale](../M002/F014/M002-F014.md) |
| Associé à | [M002-F015 — Historique, preuves et rapports compacts](../M002/F015/M002-F015.md) |
| Associé à | [M002-F016 — Skills universels de test](../M002/F016/M002-F016.md) |
| Associé à | [M003-F009 — Tests mutualisés entre agents et runtimes](../M003/F009/M003-F009.md) |
| Associé à | [M004-F008 — Politiques et preuves de validation des tests](../M004/F008/M004-F008.md) |
| Associé à | [M005-F010 — Industrialisation des environnements de test](../M005/F010/M005-F010.md) |
| Associé à | [M006-F007 — Qualification des tests sur les projets pilotes](../M006/F007/M006-F007.md) |
| Associé à | [M007-F010 — Supervision des tests dans Studio](../M007/F010/M007-F010.md) |
| Associé à | [M008-F010 — Interopérabilité externe des services de test](../M008/F010/M008-F010.md) |

<!-- blueprint:relations:end -->
