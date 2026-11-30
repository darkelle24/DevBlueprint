---
schema_version: 1
id: DEC-009
type: decision
title: Capability-adaptive
status: implemented
summary: Ajuster les modes et le contexte aux capacités vérifiées et au risque.
tags:
- ai-agents
- automation
relations:
- type: relates_to
  target: DEC-008
created_on: '2026-11-30'
---

# Capability-adaptive

## Décision

Résoudre séparément le runtime, le modèle, le mode, le profil et le workflow.
Un modèle identifié peut demander le mode autonome avec une révision, une
preuve locale et des capacités vérifiées. Pour une configuration non évaluée,
le plan utilise par défaut le mode guidé. Le mode encadré exige un profil
et limite les références, les étapes prévues et les itérations déclarées.

Un modèle est évalué dans une configuration précise avec des tâches
représentatives. Les limites effectives relèvent du runtime et du système.
Les plans V0.1 restent inspectables localement et indiquent l’absence
d’application des restrictions par le runtime.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=435b99530836971fca76e7adeb83143a6904a2efbfa0bb8c257faafbb09a5231 -->

## Tags

- [Ai Agents](../tags/ai-agents.md)
- [Automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=73c1c90038b18010f92d472849821bb3db2efde8769891417c3c42c8b94dfbb7 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-008 — Generalist-first](dec-008-generalist-first.md) |

<!-- blueprint:relations:end -->
