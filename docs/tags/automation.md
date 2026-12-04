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
<!-- blueprint:generated sha256=6e8beed381c35d676df089e9aa57f0c6c6dc282b8fd23c7dabffd4e8aa15d866 -->

## Documents associés

### Design

- [DES-001 — Roadmap globale de DevBlueprint](../design/roadmap.md)
  Vision, générations M001 à M008 et correspondance avec les cycles historiques.
- [DES-002 — Architecture cible des extensions](../design/des-002-architecture-cible-des-extensions.md)
  Contrats proposés pour les modules, les agents, les workflows et la
  maintenance.
- [DES-003 — Espaces de développement distants](../design/des-003-espaces-developpement-distants.md)
  Exécution des opérations de développement par MCP dans un conteneur Docker
  dédié.
- [DES-109 — Moteur universel de tests](../design/des-109-moteur-universel-de-tests.md)
  Architecture et qualification du futur module testing.
- [DES-110 — Cycle de développement natif](../design/des-110-cycle-de-d-veloppement-natif.md)
  Dossiers de fonctionnalité, reprise et transition hors OpenSpec.

### Décisions

- [DEC-005 — Déléguer les opérations déterministes aux outils](../decisions/deterministic-automation.md)
  Réserver l’inférence aux décisions sémantiques et réduire le contexte chargé
  par les agents.
- [DEC-007 — Reuse-first](../decisions/dec-007-reuse-first.md)
  Évaluer les outils existants avant de développer une solution interne.
- [DEC-009 — Capability-adaptive](../decisions/dec-009-capability-adaptive.md)
  Ajuster les modes et le contexte aux capacités vérifiées et au risque.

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
- [GUIDE-012 — Créer et valider un premier projet](../guides/guide-012-premier-projet.md)
  Installer la CLI, générer un projet et réussir sa première validation.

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

<!-- blueprint:tag-index:end -->
