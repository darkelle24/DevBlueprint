---
schema_version: 1
id: DES-001
type: design
title: Roadmap globale de DevBlueprint
status: proposed
summary: Vision, générations M01 à M08 et correspondance avec les cycles historiques.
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
  - {type: relates_to, target: DEC-010}
---

# Roadmap globale de DevBlueprint

DevBlueprint fournit un socle modulaire et auto-hébergé pour des projets
indépendants. Les [cinq principes de la vision produit](../discussions/disc-001-vision-produit-de-devblueprint.md)
guident les choix techniques et la préparation du contexte.

## Générations

| Jalon | Cible majeure | Capacité attendue |
| --- | --- | --- |
| [M01](../roadmap/m01.md) | 1.0.0 | Socle stable, distribution et récupération |
| [M02](../roadmap/m02.md) | 2.0.0 | Contexte entre outils et fondations des tests universels |
| [M03](../roadmap/m03.md) | 3.0.0 | Environnement IA isolé et adaptatif par projet |
| [M04](../roadmap/m04.md) | 4.0.0 | Parcours de développement et de revue contrôlé |
| [M05](../roadmap/m05.md) | 5.0.0 | Maintenance et migrations industrialisées |
| [M06](../roadmap/m06.md) | 6.0.0 | Gestion multiprojet éprouvée avec des pilotes |
| [M07](../roadmap/m07.md) | 7.0.0 | DevBlueprint Studio intégré |
| [M08](../roadmap/m08.md) | 8.0.0 | Interfaces publiques et extensions tierces |

Le [manifeste](../../config/roadmap.yml) porte les cibles majeures, les
identifiants, les critères d’acceptation, les dépendances, les états, les
priorités et les références OpenSpec. Les mineures et patchs suivent l’ordre
effectif des livraisons. Une fois les fonctionnalités qualifiées et auditées,
le registre consigne le numéro proposé par la CLI et approuvé par un humain. Avec la CLI
construite depuis le checkout candidat, consulter `blueprint roadmap versions`,
`blueprint roadmap next` ou `blueprint roadmap show M02-F01`.
[Guide de bootstrap](../guides/bootstrap.md)

Le [moteur universel de tests](des-109-moteur-universel-de-tests.md) commence
en M02 avec la réutilisation des environnements et la parallélisation. Il ne
modifie pas les critères de qualification de M01.

Le [cycle de développement natif](des-110-cycle-de-d-veloppement-natif.md)
commence en M02 par les dossiers et le contexte ciblé. La transition hors
OpenSpec vise son retrait complet, conditionné à la migration, au
remplacement des contrôles actifs et à leur qualification en M05.

## État et cibles proches

Le produit et le template déclarent `1.0.0`. Le socle `1.0.0` a été
adopté dans le dépôt auto-hébergé au commit `e51d8d7`. Cela atteste
l’adoption sur `main`, pas la qualification complète ni la publication
officielle. Le cycle V0.1 est clos ; la cible `0.2.0` est abandonnée.
La prochaine livraison après `1.0.0` n’est pas numérotée.

M01 reste actif pendant la qualification de la première majeure.
M01-F05 porte la migration et l’audit du candidat. M01-F08 porte la
qualification des interfaces stables. M01-F07 suit les essais du
workspace distant hors du périmètre de la release candidate.
REV-009 conserve les constats et preuves du cycle précédent.
[REV-009](../reviews/rev-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md)

OpenSpec conserve les spécifications et les tâches. La roadmap relie les
changements par leur identifiant. Le registre de releases et Git attestent
les livraisons. Les preuves existantes restent consultables après archivage.
[OpenSpec](../../openspec/README.md) · [Changelog](../../CHANGELOG.md)

## Correspondance historique

| Ancien jalon | Nouvelle planification |
| --- | --- |
| `v0-1` · Fondations | M01 |
| `v0-2` · Modules | M02, premières livraisons envisagées en 1.x |
| `v0-3` · Profils et agents | M03 |
| `v0-4` · Workflows et revues | M04 |
| `v0-5` · Maintenance | M05 |
| `v0-6` · Adoption | M06 |
| `v0-7-0-9` · Consolidation | M01 pour les écarts bloquants, M05 et M06 pour la maintenance et les retours terrain |
| `v1-0` · Premier socle stable | M01 |
| `post-v1-0` · Évolutions possibles | M07 et M08, contexte avancé dans M02 et M03 |

L’ancien jalon de stabilisation incluait deux migrations pilotes. Les
essais représentatifs sur des enfants jetables deviennent un critère M01.
Resolver et HexGameGodot restent des pilotes M06 avec autorisations
distinctes. La correspondance concerne les intentions de planification.
Les versions historiques gardent leurs références.

## Clôture et évolution

Maintenant, qualifier le socle et ses outils. Ensuite, préparer les
changements OpenSpec des prochaines fonctionnalités. Les jalons lointains
conservent leurs objectifs et dépendances jusqu’aux décisions de périmètre.

La clôture d’un jalon dépend de sa valeur intégrée, des preuves de qualité,
de la compatibilité, des corrections P0 et P1, de l’arbitrage des P2 et de
l’accord humain. Les risques de sécurité, migration et préservation
des données se traitent à chaque génération. Pour une majeure, documenter
le bilan de génération et les nouveautés propres à la release, puis
obtenir un audit indépendant avec Elephant Goldfish.
[Politique de versionnement](../decisions/dec-010-versionnement-produit.md)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=a7308d3aa0c2f2b2fc72a891a7115132216169730cb5e3ec213a4810a3a677aa -->

## Tags

- [Automation](../tags/automation.md)
- [Documentation](../tags/documentation.md)
- [Ai Agents](../tags/ai-agents.md)
- [Release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=75bdde496ee05e960615b9f136c3e20edeb7386631feffe4c4892d119360e857 -->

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
| Associé à | [DEC-010 — Versionner DevBlueprint par générations fonctionnelles](../decisions/dec-010-versionnement-produit.md) |

<!-- blueprint:relations:end -->
