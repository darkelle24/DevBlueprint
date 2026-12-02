---
schema_version: 1
id: TAG-automation
type: tag
name: automation
title: Automation
summary: ''
---

# Automation

## Description

Opérations fiables confiées aux commandes et scripts DevBlueprint.

<!-- blueprint:tag-index:start -->
<!-- blueprint:generated sha256=444469c081ccc9d6f4432c9a435a9d1c0174d44b1feab028883fd660dc38694d -->

## Documents associés

### Design

- [DES-001 — Roadmap globale de DevBlueprint](../design/roadmap.md)
  Clôture de la V0.1, dépendances des versions suivantes et critères de passage
  vers la V1.0.
- [DES-002 — Architecture cible des extensions](../design/des-002-architecture-cible-des-extensions.md)
  Contrats proposés pour les modules, les agents, les workflows et la
  maintenance.
- [DES-003 — Espaces de développement distants](../design/des-003-espaces-developpement-distants.md)
  Exécution des opérations de développement par MCP dans un conteneur Docker
  dédié.

### Décisions

- [DEC-005 — Déléguer les opérations déterministes aux outils](../decisions/deterministic-automation.md)
  Réserver l’inférence aux décisions sémantiques et réduire le contexte chargé
  par les agents.
- [DEC-007 — Reuse-first](../decisions/dec-007-reuse-first.md)
  Évaluer les outils existants avant de développer une solution interne.
- [DEC-009 — Capability-adaptive](../decisions/dec-009-capability-adaptive.md)
  Ajuster les modes et le contexte aux capacités vérifiées et au risque.
- [DEC-010 — Séparer le graphe de code et le réseau documentaire](../decisions/dec-010-s-parer-le-graphe-de-code-et-le-r-seau-documentaire.md)
  Confier les symboles dérivés à Graphify et préserver les relations
  documentaires déclarées dans le YAML.

### Discussions

- [DISC-001 — Vision produit de DevBlueprint](../discussions/disc-001-vision-produit-de-devblueprint.md)
  Finalité, principes et limites du socle DevBlueprint.

### Guides

- [GUIDE-008 — Migrer vers les fondations V0.1](../guides/guide-008-migrer-vers-les-fondations-v0-1.md)
  Vérifier le plan Copier, les outils verrouillés et les personnalisations.
- [GUIDE-009 — Sécurité du contexte et des permissions](../guides/guide-009-securite-du-contexte-et-des-permissions.md)
  Préparer des références bornées et contrôler les permissions effectives.
- [GUIDE-011 — Utiliser un espace de développement Docker](../guides/guide-011-espace-developpement-distant.md)
  Déploiement, connexion, diagnostic et récupération d'un espace Docker pour
  Codex et Hermes.
- [GUIDE-012 — Naviguer dans le code avec Graphify](../guides/guide-012-naviguer-dans-le-code-avec-graphify.md)
  Installer Graphify, choisir les sources, actualiser le graphe et vérifier une
  relation dans le code.

### Références

- [REF-002 — État et clôture de la V0.1](../reference/ref-002-cloture-de-la-v0-1.md)
  Preuves, écarts et travaux de clôture des fondations DevBlueprint.

### Audits et revues

- [REV-005 — Validation du réseau documentaire V0.1](../reviews/documentation-network.md)
  Revue locale du moteur Markdown, des intégrations et des performances sur
  Windows.
- [REV-006 — Validation des fondations adaptatives V0.1](../reviews/rev-006-validation-des-fondations-adaptatives-v0-1.md)
  Consigner l’implémentation, ses preuves et les vérifications restantes.
- [REV-007 — Revue indépendante des espaces de développement Docker](../reviews/rev-007-espaces-developpement-distants.md)
  Constats et preuves de qualification du module remote-workspace avant
  intégration.
- [REV-010 — Qualification du module Graphify](../reviews/rev-010-qualification-du-module-graphify.md)
  Mesures Windows, qualification Copier, constats de la revue indépendante et
  contrôles ouverts.

<!-- blueprint:tag-index:end -->
