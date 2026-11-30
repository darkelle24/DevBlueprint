---
schema_version: 1
id: DEC-007
type: decision
title: Reuse-first
status: implemented
summary: Évaluer les outils existants avant de développer une solution interne.
tags:
- automation
relations:
- type: relates_to
  target: DEC-005
created_on: '2026-11-30'
---

# Reuse-first

## Décision

Examiner les services existants de DevBlueprint, son catalogue et les outils
standards, puis les solutions externes. Pour un outil externe, vérifier la
licence, la provenance, le maintien, la sécurité et les cibles. Écrire un
adaptateur interne lorsqu’il faut relier l’outil au verrou, au registre ou aux
conventions du projet.

OpenSpec porte les exigences et changements. Markdownlint applique les règles
Markdown. Lychee vérifie les destinations. Le moteur documentaire résout les
identifiants, construit les relations et génère les liens.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=e609fffa1a45ff0c0308b35ce905ff1f83833f28a3c94333c001b2c871c3689e -->

## Tags

- [Automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=407347f420050d35d7f9bc617bc8a4867147383b574047266840f81ef00e7563 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-005 — Déléguer les opérations déterministes aux outils](deterministic-automation.md) |

<!-- blueprint:relations:end -->
