---
schema_version: 1
id: TAG-ai-agents
type: tag
name: ai-agents
title: Ai Agents
summary: ''
---

# Ai Agents

## Description

Intégration des agents IA, choix des outils et gestion de leur contexte.

<!-- blueprint:tag-index:start -->
<!-- blueprint:generated sha256=44195665d652c94e9d5ef2fd680eaf541792c2e8d71b0804e3b4b22f19b977f4 -->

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
- [DEC-006 — Skills-first](../decisions/dec-006-skills-first.md)
  Distribuer des compétences spécialisées à charger selon la tâche.
- [DEC-008 — Generalist-first](../decisions/dec-008-generalist-first.md)
  Privilégier une session généraliste et justifier les séparations de travail.
- [DEC-009 — Capability-adaptive](../decisions/dec-009-capability-adaptive.md)
  Ajuster les modes et le contexte aux capacités vérifiées et au risque.

### Discussions

- [DISC-001 — Vision produit de DevBlueprint](../discussions/disc-001-vision-produit-de-devblueprint.md)
  Finalité, principes et limites du socle DevBlueprint.

### Guides

- [GUIDE-005 — Tags, relations et navigation documentaire](../guides/documentation.md)
  Rechercher les documents, entretenir les pages thématiques et vérifier la
  synchronisation.
- [GUIDE-006 — Skills et workflows DevBlueprint](../guides/guide-006-skills-et-workflows-devblueprint.md)
  Créer une Skill, l’enregistrer et composer des étapes validables.
- [GUIDE-007 — Préparer une session Codex Hermes ou locale](../guides/guide-007-preparer-une-session-codex-hermes-ou-locale.md)
  Choisir un mode, un profil et des références avec les commandes locales.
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

- [REV-006 — Validation des fondations adaptatives V0.1](../reviews/rev-006-validation-des-fondations-adaptatives-v0-1.md)
  Consigner l’implémentation, ses preuves et les vérifications restantes.
- [REV-007 — Revue indépendante des espaces de développement Docker](../reviews/rev-007-espaces-developpement-distants.md)
  Constats et preuves de qualification du module remote-workspace avant
  intégration.
- [REV-010 — Qualification du module Graphify](../reviews/rev-010-qualification-du-module-graphify.md)
  Mesures Windows, qualification Copier, constats de la revue indépendante et
  contrôles ouverts.

<!-- blueprint:tag-index:end -->
