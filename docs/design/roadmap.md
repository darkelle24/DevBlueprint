---
schema_version: 1
id: DES-001
type: design
title: Roadmap globale de DevBlueprint
status: proposed
summary: Clôture de la V0.1, dépendances des versions suivantes et critères de passage vers la V1.0.
tags: [automation, documentation, ai-agents, release]
relations:
  - {type: depends_on, target: DEC-005}
  - {type: relates_to, target: DISC-001}
  - {type: relates_to, target: ARC-001}
  - {type: relates_to, target: REF-002}
  - {type: relates_to, target: DES-002}
  - {type: relates_to, target: DES-003}
  - {type: relates_to, target: DEC-002}
  - {type: relates_to, target: DEC-003}
  - {type: relates_to, target: DEC-004}
---

# Roadmap globale de DevBlueprint

DevBlueprint vise un socle modulaire et auto-hébergé, utilisable pour créer et
maintenir des projets indépendants sur plusieurs plateformes. DISC-001 décrit
la vision et les cinq principes fondateurs. ARC-001 décrit
l’existant, DES-002 les contrats cibles et REF-002 l’état des preuves, les
écarts et les travaux de clôture de la V0.1. Les placements à partir de la
V0.2 et les priorités des intégrations restent proposés.

## Gouvernance des jalons

L’avancement d’un chantier peut être envisagé, planifié, en cours, bloqué
ou reporté. REF-002 rend compte des capacités livrées et de leurs écarts.
L’implémentation, les tests, l’audit et la validation humaine requièrent
chacun une preuve. Les statuts officiels du front matter restent
`draft`, `proposed`, `approved`, `implemented`, `superseded` et `archived`.
Toute approbation doit désigner son périmètre et ses preuves.

Les identifiants de jalon ci-dessous restent stables. Les spécifications et
les changements portent les exigences détaillées et les tâches quand OpenSpec
est adopté. Les notes REV, le changelog et Git portent les preuves. REF-002
relie les chantiers aux spécifications et aux revues existantes. [OpenSpec](../../openspec/README.md) ·
[Changelog](../../CHANGELOG.md)

Avant tout passage, vérifier les objectifs, les tâches obligatoires, les
fonctionnalités, les tests sur les cibles déclarées, la documentation et la
couverture du changelog. Auditer le candidat avant de changer sa version.
Les P0 et P1 ouverts bloquent. Documenter l’arbitrage des P2. Un P3 peut être
reporté si les objectifs restent atteignables. Après correction, obtenir un
contre-audit si le jalon ou la politique l’exige, puis l’accord humain sur les
preuves. Le changement de version et la publication suivent des autorisations
distinctes. Le guide GUIDE-004 décrit le contrôle de release.

## V0.1 — Fondations et stabilisation

**Jalon `v0-1` · Priorité indispensable · En cours.** Disposer d’un socle
testable et distribuable. La série 0.1 est utilisable, avec version produit
et socle installé à `0.1.2`. La clôture reste ouverte.

- **Périmètre.** CLI Python et SDK, contrats et verrou, Copier et propriété,
  bootstrap, plateformes, OpenSpec, Markdownlint, Lychee, documentation,
  Gitmoji, changelog, audit et contrôle de release. Distribuer les cinq
  principes, les Skills et workflows fondamentaux, les contrats de profils
  et de capacités, trois modes et une préparation déterministe du contexte.
  Vérifier les intégrations minimales Codex et Hermes. Le module optionnel
  d'espace distant est suivi dans le changement OpenSpec
  [add-remote-workspace](../../openspec/changes/add-remote-workspace/proposal.md).
  Des essais Docker, SSH et clients sont requis pour qualifier le déploiement.
- **Dépendances et risques.** Revalider la roue et la mise à jour du socle
  installé depuis le candidat. Vérifier la préservation des personnalisations,
  les chemins Windows et Linux, la protection des données et les intégrations
  externes. La révision du template diffère de l’installation racine.
- **Acceptation et passage.** Démontrer création, mise à jour, réparation,
  `setup`, `status`, `doctor` et `validate`, avec un projet existant de test et
  les contrôles natifs Windows, Linux et Docker pertinents. Vérifier la Skill
  dans les agents ciblés, les tâches VS Code, Copilot et les workflows GitHub.
  Soumettre le candidat identifié à un audit indépendant global, corriger les
  anomalies bloquantes, effectuer un contre-audit indépendant et faire valider
  les résultats humainement avant d’engager `v0-2`. Voir REF-002, DEC-002 à
  DEC-005 et REV-002 à REV-005.

### 📦 Série 0.1.x

La gestion SemVer, le changelog structuré et les contrôles de préparation
font partie du travail de clôture de `v0-1`. Le suivi technique se trouve
dans [OpenSpec](../../openspec/changes/release-management/tasks.md).
Le registre rattache le travail à la cible locale 0.1.2 en développement.
GUIDE-010 décrit les preuves requises et les commandes de préparation.

## V0.2 — Écosystème de modules

**Jalon `v0-2` · Priorité importante · En cours.** Le cycle est ouvert depuis le
1er décembre 2026. Graphify est le premier module en qualification dans le
[changement OpenSpec](../../openspec/changes/integrate-graphify/tasks.md). Les mesures
et les limites figurent dans [REV-010](../reviews/rev-010-qualification-du-module-graphify.md).
Élargir le catalogue en
réutilisant Graphify et Obsidian selon leurs dépendances, puis RTK et ccusage
après preuve de compatibilité. L’activation de RTK par défaut dépend de ces
preuves. DES-002 décrit les critères d’intégration.

- **Ordre proposé.** Qualifier d’abord la mise à jour Copier et les verrous
  sur le candidat de clôture V0.1. Établir ensuite les formats et les limites
  de données pour Graphify et Obsidian. Après validation des formats et des
  capacités des agents ciblés, qualifier RTK et ccusage. Ouvrir un changement
  OpenSpec par intégration retenue après validation de son périmètre.
- **Tâches ouvertes.** Clore les tâches de qualification de
  [release-management](../../openspec/changes/release-management/tasks.md)
  avant la bascule. Décider avant le changement de version si les essais
  Linux, persistance Docker, SSH avec Codex et Hermes et déploiement TrueNAS du
  [workspace distant](../../openspec/changes/add-remote-workspace/tasks.md)
  conditionnent la clôture ou peuvent être reportés. Consigner ce classement
  et sa justification dans le registre des releases et le changement OpenSpec.
- **Dépendances et risques.** `v0-1` validé, protection du registre partagé,
  verrous et plateformes éprouvés. Le réseau documentaire sert Obsidian et
  Graphify lorsque leurs formats le permettent. RTK et ccusage dépendent des
  formats et des capacités effectivement observés pour chaque agent.
- **Acceptation et passage.** Pour chaque module retenu, démontrer sur un
  enfant son installation, sa configuration, son diagnostic, sa mise à jour,
  sa désactivation et son retrait selon les capacités annoncées. Vérifier le
  respect de la propriété, les dépendances, les données sensibles et la
  conservation d’un outil partagé encore utilisé. Auditer la distribution et
  les permissions, puis faire approuver les compatibilités avant `v0-3`.
  Références DEC-001, REF-001 et DES-002.

## V0.3 — Profils et intégrations des agents

**Jalon `v0-3` · Priorité importante · Proposé.** Étendre Codex et Hermes,
intégrer Ollama, approfondir les profils et la préparation du contexte,
vérifier les limites effectives et le lancement de sessions. Mesurer les
capacités et la productivité sur des configurations identifiées.

- **Dépendances et risques.** `v0-2` validé, contrat de Skills éprouvé par
  au moins une contribution de module et format de tâche stable. Mesurer la
  parité et le chargement réel dans chaque environnement autorisé.
- **Acceptation et passage.** Sur chaque agent, montrer la résolution du
  profil et des Skills, les autorisations effectives, le diagnostic des
  incompatibilités et les contrôles de fin. Auditer les permissions et la
  reproductibilité de la sélection puis valider la matrice avant `v0-4`.
  Références ARC-001, DEC-005 et DES-002.

## V0.4 — Événements, workflows et revues IA

**Jalon `v0-4` · Priorité importante · Proposé.** Transformer le catalogue
d’événements déclaré en déclencheurs configurables et ajouter des revues
indépendantes via Elephant Goldfish lorsque la compatibilité est prouvée.

- **Dépendances et risques.** `v0-3` validé, registre des événements et modes
  de politique stabilisés, autorisations et contextes indépendants vérifiables.
  Prévenir les relances en boucle et les délégations au-delà des limites.
- **Acceptation et passage.** Démontrer un contrôle déterministe hors ligne,
  les modes manuels et requis, les limites, les échecs et la traçabilité
  d’une revue sur une révision précise. Auditer les déclencheurs et les preuves
  d’indépendance, puis faire valider les parcours par agent avant `v0-5`.
  Références DEC-003, REF-001 et DES-002.

## V0.5 — Industrialisation et maintenance

**Jalon `v0-5` · Priorité indispensable pour l’adoption · Proposé.** Renforcer
installation, verrouillage, mises à jour, migrations, compatibilité de schémas
et de modules, diagnostics, réparation et sécurité de distribution. Consolider
Docker avec des recettes de module et des cibles propres aux projets.

- **Dépendances et risques.** `v0-4` validé pour les workflows de maintenance.
  Les parcours de mise à jour, le verrou et les fondations Docker viennent
  de `v0-1`. Les procédures doivent borner les pertes après conflit ou
  interruption et préserver la configuration et les données.
- **Acceptation et passage.** Prouver simulation, sauvegarde, reprise, tests
  de défaillance et compatibilité entre versions sur des copies représentatives.
  Vérifier Docker et Dev Containers dans leurs cibles, puis Windows natif
  distinctement. Auditer provenance, intégrité, données et récupération avant
  d’autoriser les pilotes `v0-6`. Références DEC-002, GUIDE-002 et DES-002.

## V0.6 — Adoption dans les projets réels

**Jalon `v0-6` · Priorité indispensable pour la V1.0 · Proposé.** Migrer
Resolver, puis HexGameGodot. Pour Resolver, inventorier l’organisation,
les documents, OpenSpec, Graphify, les scripts, tests, instructions IA,
intégrations Git et changelog. Pour HexGameGodot, couvrir Godot et C#,
architecture, game design, discussions, décisions, tâches, roadmap,
relations, Obsidian, Graphify et outils existants. Préserver la logique
métier et les connaissances historiques des deux projets.

- **Dépendances et risques.** `v0-5` validé, accès et migration autorisés
  séparément pour chaque dépôt. Le pilote Resolver informe le plan
  HexGameGodot. Les risques incluent la perte de personnalisation, de tests
  propres au projet et de justifications documentaires.
- **Acceptation et passage.** Pour chaque dépôt, audit préalable, plan,
  risques, migration autorisée, contrôle de préservation, tests, vérification
  des modules et des instructions et audit après migration. Consigner les
  difficultés, valider les résultats avec les responsables, puis arbitrer
  `v0-7-0-9` avec les retours terrain. Références DISC-001 et GUIDE-002.

## V0.7 à V0.9 — Consolidation

**Jalon `v0-7-0-9` · Priorité à arbitrer · Envisagé.** Réserver les jalons
intermédiaires aux écarts confirmés par les usages, les migrations, les audits
et la maintenance. Les pistes couvrent performance, contexte, contrats,
simplicité, sécurité, plateformes, documentation, modules, migrations,
interfaces, tests et retrait de fonctions inutiles.

- **Dépendances et risques.** Retours et preuves de `v0-6`. Un calendrier
  prématuré détournerait l’effort des écarts réels.
- **Acceptation et passage.** Fixer chaque sous-jalon si son périmètre est
  justifié, mesurer les corrections et vérifier les régressions sur les
  projets pilotes. Auditer les changements selon le risque, puis approuver
  les interfaces et écarts résiduels avant `v1-0`. Références DES-002 et REF-002.

## V1.0 — Premier socle stable

**Jalon `v1-0` · Priorité indispensable · Cible.** Recommander le socle pour
créer et maintenir des projets indépendants sur les plateformes déclarées.
La date dépend des preuves de stabilité.

- **Dépendances et risques.** Adoptions `v0-6` validées et consolidation des
  écarts pertinents de `v0-7-0-9`. Les contrats publics, migrations, adaptateurs
  et personnalisations existantes doivent résister aux mises à jour.
- **Acceptation et passage.** Architecture et contrats documentés, CLI et
  distribution fiables, migrations testées, modules maintenables, guides et
  Skills utilisables, profils éprouvés, intégrations Codex et Hermes vérifiées
  selon leurs capacités, contrôles Git et automatisations reproductibles,
  audits exploitables et tests sur les environnements ciblés. Les deux
  migrations doivent être acceptées avec leurs preuves de préservation. Un
  audit global indépendant, un contre-audit et la validation humaine sont
  requis. Les P0 et P1 doivent être clos. Références DISC-001, ARC-001 et DES-002.

## Après V1.0 — Évolutions possibles

**Jalon `post-v1-0` · Priorité exploratoire · Envisagé.** Étudier DevBlueprint
Studio, une API et un serveur MCP, un catalogue de modules et Skills de tiers,
une intégration avec AI-Control-Center et le contexte avancé. DES-002 décrit
les usages et les limites de ces études.

- **Dépendances et risques.** Contrats stables de `v1-0`, réutilisation des
  services Python, données et permissions des projets. Tout choix de backend,
  d’interface ou de centralisation demande une décision propre.
- **Acceptation et passage.** Justifier un besoin par des usages et estimer
  les coûts. Pour chaque idée retenue, vérifier via une étude d’architecture
  et de sécurité les données exposées, les droits et le coût opérationnel
  avant engagement. Références DISC-001, DEC-005 et DES-002.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=ba06bc257638a2007800a5a60f1800174469c063644ce3ee9f576840cd106e81 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Dépend de | [DEC-005 — Déléguer les opérations déterministes aux outils](../decisions/deterministic-automation.md) |
| Associé à | [DISC-001 — Vision produit de DevBlueprint](../discussions/disc-001-vision-produit-de-devblueprint.md) |
| Associé à | [ARC-001 — Architecture de DevBlueprint V0.1](../architecture/architecture.md) |
| Associé à | [REF-002 — État et clôture de la V0.1](../reference/ref-002-cloture-de-la-v0-1.md) |
| Associé à | [DES-002 — Architecture cible des extensions](des-002-architecture-cible-des-extensions.md) |
| Associé à | [DES-003 — Espaces de développement distants](des-003-espaces-developpement-distants.md) |
| Associé à | [DEC-002 — Développer DevBlueprint sur un socle installé et versionné](../decisions/self-hosting.md) |
| Associé à | [DEC-003 — Standard Git Gitmoji et changelog de premier parent](../decisions/git-standard.md) |
| Associé à | [DEC-004 — Réseau documentaire Markdown de DevBlueprint V0.1](../decisions/documentation.md) |

<!-- blueprint:relations:end -->

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=a7308d3aa0c2f2b2fc72a891a7115132216169730cb5e3ec213a4810a3a677aa -->

## Tags

- [Automation](../tags/automation.md)
- [Documentation](../tags/documentation.md)
- [Ai Agents](../tags/ai-agents.md)
- [Release](../tags/release.md)

<!-- blueprint:tags:end -->
