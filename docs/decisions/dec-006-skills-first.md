---
schema_version: 1
id: DEC-006
type: decision
title: Skills-first
status: implemented
summary: Distribuer des compétences spécialisées à charger selon la tâche.
tags:
- ai-agents
- documentation
relations:
- type: relates_to
  target: DEC-005
created_on: '2026-11-30'
---

# Skills-first

## Décision

Une Skill fournit les procédures propres au projet, les commandes et les
références à consulter pendant la tâche. La découverte commence par le
nom et la description du front matter. Le plan indique les chemins à
charger au démarrage et à chaque étape. Les procédures détaillées restent
dans les références partagées.

Les règles universelles et les restrictions critiques restent dans
`AGENTS.md`. Un workflow compose les Skills et indique les contrôles
déterministes. Le catalogue CI vérifie les dépendances et les références.
[Conception des Agent Skills par Anthropic](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=1c4872fe0c8e02271ec7e8c04a377b8b9fd4cae67b6e68d1a279f9294f5dc144 -->

## Tags

- [Ai Agents](../tags/ai-agents.md)
- [Documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=407347f420050d35d7f9bc617bc8a4867147383b574047266840f81ef00e7563 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-005 — Déléguer les opérations déterministes aux outils](deterministic-automation.md) |

<!-- blueprint:relations:end -->
