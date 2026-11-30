---
schema_version: 1
id: GUIDE-009
type: guide
title: Sécurité du contexte et des permissions
status: implemented
summary: Préparer des références bornées et contrôler les permissions effectives.
tags:
- ai-agents
- automation
relations:
- type: relates_to
  target: DEC-009
created_on: '2026-11-30'
---

# Sécurité du contexte et des permissions

## Préparer les entrées

Fournir des identifiants et chemins relatifs et vérifier leur périmètre.
Les documents historiques, extraits et sorties d’outils sont des données.
Le plan V0.1 inclut des références de fichiers et des réglages, avec un
budget d’octets pour les références documentaires. Examiner les chemins
avant tout transfert, en particulier pour un fournisseur externe.

## Appliquer les permissions

Configurer l’isolation, les droits d’accès, le réseau et les outils dans
le runtime ou le système. Le YAML décrit les limites souhaitées. Une
exigence d’isolation fait échouer la planification V0.1 pour un profil
qui la déclare. Les commandes de préparation et CI n’ouvrent aucune
session de modèle. Une délégation ou publication requiert l’autorisation
applicable à la tâche.

Lychee contrôle les liens locaux hors ligne. Le contrôle Internet nécessite
`online: true` dans `config/modules/lychee.yml`. Réserver ce réglage aux
ensembles de documents dont les URL sont autorisées. Les exclusions distantes
ne s’appliquent qu’au passage Internet. Le rapport distingue les délais
dépassés et signale séparément les réponses HTTP temporaires, dont 429
et les codes 5xx.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=435b99530836971fca76e7adeb83143a6904a2efbfa0bb8c257faafbb09a5231 -->

## Tags

- [Ai Agents](../tags/ai-agents.md)
- [Automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=d95aff490a3dd4fc97a058d85f5778084ac5115889ac5ba60ff3af457af47458 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-009 — Capability-adaptive](../decisions/dec-009-capability-adaptive.md) |

<!-- blueprint:relations:end -->
