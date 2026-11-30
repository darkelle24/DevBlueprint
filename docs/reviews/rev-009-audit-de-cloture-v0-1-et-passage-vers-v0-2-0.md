---
schema_version: 1
id: REV-009
type: review
title: Audit de clôture V0.1 et passage vers V0.2.0
status: draft
summary: Preuves de qualification du dernier candidat V0.1 et conditions du passage au cycle V0.2.
tags: []
relations:
  - {type: relates_to, target: REV-008}
  - {type: relates_to, target: REF-002}
  - {type: relates_to, target: DES-001}
  - {type: relates_to, target: GUIDE-010}
evidence:
  - CHANGELOG.md
  - config/releases.yml
  - .github/workflows/ci.yml
  - openspec/changes/release-management/tasks.md
  - openspec/changes/add-remote-workspace/tasks.md
created_on: '2026-11-30'
---

# Audit de clôture V0.1 et passage vers V0.2.0

## Périmètre

Le contrôle du 30 novembre 2026 porte sur le candidat
`de912163eb8be38626646d309a59b903e7b204f5`. Le clone Linux a confirmé
ce SHA sur `origin/main` et une liste de tags distants vide.

Les consignes Elephant Goldfish ont été consultées. Le module du projet est
au catalogue à l’état `planned` et demeure inactif dans le verrou. La revue
indépendante de remplacement a examiné le SHA exact, le contrôle du commit
de version et les verrous Copier. Ses constats ciblés figurent ci-dessous.
La qualification globale et le contre-audit restent ouverts.

## Bilan du cycle V0.1

- CLI Python et SDK, socle auto-hébergé et distribution Copier avec règles de propriété.
- Catalogue et registre local, verrouillage des validateurs et diagnostics par plateforme.
- Réseau documentaire, relations, index et liens contrôlés par la CLI et la CI.
- Skills et workflows déterministes, préparation du contexte Codex et Hermes et tâches VS Code.
- Standard Git, changelog structuré, contrôles SemVer et module optionnel de workspace distant.

## Écarts et décisions

| Priorité | Écart | État |
| --- | --- | --- |
| P1 | Migration avec la CLI 0.2.0 | `distribution.updates` vérifie le verrou source via `modules.read_lock`. Le verrou 0.1.2 exclut la CLI 0.2.0. Sur Linux, la CLI 0.1.2 a migré un enfant vers un template synthétique doté d’une plage commune. Le code et le changelog enfant ont été préservés. Valider ce parcours sur le futur candidat et choisir la plage du verrou. |
| P1 | Commit de version et conservation de l’audit | `config/git.yml` déclare `pyproject.toml` seul. `release.release` et `audit.candidate_state` exigent l’ensemble exact des sources déclarées. `audit.only_version_edit` accepte une seule substitution d’octets par fichier. Les verrous, les tags Docker répétés et les empreintes Copier demandent un parcours approuvé qui conserve le lien au SHA audité. |
| P1 | Preuves globales et accord de clôture | La revue ciblée relève des bloqueurs. REV-008 était un brouillon sur `f5674b8`. Finaliser les preuves Windows, Linux et Docker applicables, le contrôle de migration, les tâches OpenSpec et la revue globale. |
| P2 | Frontière du changelog en l’absence de publication 0.1.2 | Le registre affecte les entrées à une section de version par la borne `through` des versions `published`. Les sections `historical` viennent de l’archive éditoriale. Définir comment clôturer la série et ouvrir la suivante si 0.1.2 reste sans publication attestée. |
| P2 | Qualification du workspace distant | Le template distribue le module optionnel. Sa qualification Linux, persistance Docker, SSH avec Codex et Hermes et déploiement TrueNAS reste ouverte. Valider son périmètre et ses éventuels reports avant le bump. |
| P2 | Couverture du changelog | Corrigé. Le journal couvre les trois entrées manquantes, `7e39420`, `884b59c` et `de91216`. La fusion `71dfc78` référence ses deux SHA intégrés et le filtre par module la retrouve. Cinq commits de maintenance documentaire sont exemptés par la convention. |

[Tâches de release](../../openspec/changes/release-management/tasks.md) ·
[Tâches du workspace](../../openspec/changes/add-remote-workspace/tasks.md) ·
[Changelog](../../CHANGELOG.md)

## Preuves de qualification

| Domaine | Résultat et limite |
| --- | --- |
| Linux x64, Python 3.12 | Suite hors Docker avec les tests réseau activés. 129 réussites, 1 test Windows ignoré, 2 tests Docker exclus. La roue et l’archive source 0.1.2 ont été construites. L’inventaire contient 109 fichiers embarqués et correspond à la frontière du template. |
| Création et mise à jour Copier | Création d’un enfant Linux avec la roue installée, installation des outils et validation. Mise à jour vers le SHA du dépôt avec préservation d’un fichier de code. Le scénario de transition synthétique a aussi vérifié le refus de la CLI 0.2.0 simulée sur le verrou source et la mise à jour via la CLI 0.1.2. |
| Manifestes, modules et verrous | `blueprint validate` et `blueprint module compatibility` passent pour le socle 0.1.2. Les modules actifs déclarent 0.1.0, avec Lychee 0.23.0, Markdownlint 0.24.2 et OpenSpec 2.2.0. Le module remote-workspace du template déclare 0.1.0. |
| Windows x64, Python 3.12 | `blueprint validate` et l’inventaire de la roue passent. La suite lancée a remonté des échecs et erreurs avant la perte de l’environnement. Son bilan complet reste à récupérer ou à rejouer. |
| Linux et Docker | La configuration de CI déclare la matrice Windows/Linux et des jobs Docker. Docker Desktop a refusé la connexion sous Windows et le clone Linux ne dispose pas de moteur. Les essais Docker restent à exécuter. |
| Codex, Hermes et VS Code | Vérification des points d’entrée de la CLI et des fichiers distribués. Codex est actif sur le projet racine et Hermes est désactivé. Les connexions réelles et la qualification SSH sont ouvertes. |
| Sécurité et CI | Lecture statique de la configuration du workspace et des workflows. Le conteneur généré déclare un UID non privilégié, un système de fichiers en lecture seule et la suppression des capacités. `actionlint` passe sous Windows. Les exécutions CI distantes du candidat restent à attester. |

## Suite du jalon

Le produit, le template et le socle installé déclarent `0.1.2`. La source
produit est `pyproject.toml`. Le template porte sa version dans
`.blueprint/VERSION`, le manifeste et le verrou. Le socle racine suit la
procédure Copier et sa base d’empreintes. `config/docker.yml` référence les
images et `config/releases.yml` porte la cible éditoriale. Les modules ont
leurs propres versions.

Le passage reste bloqué. La simulation `release prepare` pour 0.2.0 renvoie
`ready: false`. Qualifier le parcours de migration et le contrôle post-bump,
arbitrer le workspace distant et la frontière éditoriale, puis obtenir la
revue globale et l’accord humain sur les preuves. Le tag et la publication
suivent leurs autorisations propres. La roadmap propose Graphify et
Obsidian, puis RTK et ccusage selon les compatibilités observées.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=a9b55e9fc9113958550bcd59afdc51cd3c31b59889cd583274682df6ac43ef89 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [REV-008 — Audit global DevBlueprint 0.1.2](rev-008-audit-global-devblueprint-0-1-2.md) |
| Associé à | [REF-002 — État et clôture de la V0.1](../reference/ref-002-cloture-de-la-v0-1.md) |
| Associé à | [DES-001 — Roadmap globale de DevBlueprint](../design/roadmap.md) |
| Associé à | [GUIDE-010 — Gestion des versions, du changelog et des releases](../guides/guide-010-gestion-des-versions.md) |

<!-- blueprint:relations:end -->
