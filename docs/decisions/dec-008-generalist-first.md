---
schema_version: 1
id: DEC-008
type: decision
title: Generalist-first
status: implemented
summary: Privilégier une session généraliste et justifier les séparations de travail.
tags:
- ai-agents
relations:
- type: relates_to
  target: DEC-006
created_on: '2026-11-30'
---

# Generalist-first

## Décision

Un agent capable conserve la tâche et combine les Skills de conception,
développement, test et documentation dans une session. Une revue indépendante,
une isolation requise, des permissions distinctes ou un découpage réellement
parallèle peuvent justifier une autre session. Consigner le motif, le périmètre
et les preuves nécessaires au transfert.

Le modèle retenu dépend de la tâche et des résultats observés. La composition
progressive proposée par Anthropic justifie la réutilisation des procédures.
La qualité et le coût restent à mesurer pour chaque configuration.
[Présentation par l’équipe Anthropic](https://www.youtube.com/watch?v=CEvIs9y1uog)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=713f1542e3aca1cced16315432c72d3cf58a926e9f9f86486460c4c4a554c122 -->

## Tags

- [Ai Agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=2bdecdfa1d67f517e822082b303d27f81a079789628ec4835e3f5ea22dfac518 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-006 — Skills-first](dec-006-skills-first.md) |

<!-- blueprint:relations:end -->
