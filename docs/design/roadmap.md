---
schema_version: 1
id: DES-001
type: design
title: Périmètre des prochaines versions
status: proposed
summary: Extensions envisagées après la V0.1.
tags: []
relations:
  - {type: depends_on, target: DEC-005}
---

# Périmètre des prochaines versions

- Stabiliser le standard Git, changelog et release dans la série V0.1.
  Vérifier le parcours V0.1 sur des projets existants, la génération
  Copilot en IDE et les workflows sur GitHub. Soumettre le candidat à un
  audit indépendant, corriger les anomalies puis obtenir un contre-audit
  et un accord humain avant d'engager la V0.2.
- Stabiliser dans la V0.1 les tags Markdown, les relations par ID, la
  navigation bornée et la synchronisation du réseau documentaire. Vérifier
  la distribution et la protection du texte manuel avant l'audit global.
  Les modules Obsidian et Graphify restent des évolutions ultérieures.
- Évaluer la navigation du réseau dans DevBlueprint Studio, la recherche
  avancée, les déclencheurs et la réduction mesurée du contexte. Réutiliser
  la CLI dans les futures Skills Git, changelog, release, audit, Docker,
  modules et migration. Consigner les opérations répétitives candidates
  selon DEC-005.
- OpenSpec est le premier candidat suivant pour gérer exigences, changements
  et tâches. Tester ses skills, les cibles d'agents et ses recettes Docker.
- Évaluer Graphify, Lychee, RTK, Obsidian et ccusage ainsi que les modules Codex
  et Hermes. Aucun de ces candidats ne fait partie du catalogue installable.
- Évaluer Elephant Goldfish avec l'intégration officielle Codex. Concevoir
  l'adaptateur Hermes et le tester avant de déclarer sa compatibilité.
- Reporter DevBlueprint Studio, Angular, API et base centralisées, serveur MCP,
  AI-Control-Center, orchestration multi-IA, gestion des conversations Hermes,
  marketplace, index avancé, moteur d'événements et migrations de Resolver
  et HexGameGodot.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=45d6460494445a6fdc9101457338af6e008c21e3508fdba8400cdee57f72ace1 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Dépend de | [DEC-005 — Déléguer les opérations déterministes aux outils](../decisions/deterministic-automation.md) |

<!-- blueprint:relations:end -->
