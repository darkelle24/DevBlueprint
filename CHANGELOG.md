# Journal des changements

<!-- markdownlint-disable MD024 -->

## À paraître

<!-- blueprint:commit 89ca474cc6b872b61b5e0fa9fecf71d88e73533b -->
### ✨ feat(documentation): Stabiliser le réseau documentaire V0.1

Date : 2026-11-30
Commit : [`89ca474cc6b8`](https://github.com/darkelle24/DevBlueprint/commit/89ca474cc6b872b61b5e0fa9fecf71d88e73533b)

#### Résumé

Le moteur Python synchronise les fiches de tags, les liens par identifiant
et les artefacts JSON à partir du Markdown. La CLI permet de rechercher
les documents et de parcourir leurs relations sans appel à un fournisseur IA.

#### ✨ Fonctionnalités

- ✨ feat(documentation): Résoudre les relations locales et externes,
  calculer les backlinks et produire des résultats bornés par recherche,
  tag ou parcours du graphe.
- ✨ feat(documentation): Protéger les sections générées, planifier les
  écritures et ajouter les modes de contrôle, de simulation et de
  synchronisation incrémentale.

#### 🔧 Configuration

- 🔧 chore(distribution, vscode): Distribuer les schémas, le modèle de fiche,
  une Skill commune à Codex et Hermes et huit tâches documentaires. La
  fusion VS Code préserve les tâches locales.

#### 👷 Intégration continue

- 👷 ci(documentation): Exécuter la validation et le contrôle des dérives
  documentaires en lecture seule.

#### 📝 Documentation

- 📝 docs(architecture): Officialiser le recours aux outils déterministes
  et documenter la gestion de Windows, Docker et des ressources temporaires.
- 📝 docs(documentation): Appliquer le moteur au dépôt, documenter la CLI
  et consigner les mesures, limites et résultats de validation.

#### ✅ Tests

- ✅ test(documentation, distribution): Vérifier les déménagements de notes,
  l’équivalence de la synchronisation incrémentale, la protection du texte
  manuel et la conservation des personnalisations lors d’une mise à jour Copier.

#### Références et traçabilité

- [REV-005 — Validation du réseau documentaire](docs/reviews/documentation-network.md)
- [DEC-005 — Automatisation déterministe](docs/decisions/deterministic-automation.md)
- [OpenSpec — Réseau documentaire](openspec/specs/documentation-network/spec.md)

<!-- blueprint:commit 44b023a42780ad6ffff1d07d4cd11397e4162880 -->
### ✨ feat(git, release): Stabiliser le changelog et la préparation des releases

Date : 2026-11-30
Commit : [`44b023a42780`](https://github.com/darkelle24/DevBlueprint/commit/44b023a42780ad6ffff1d07d4cd11397e4162880)

#### Résumé

Les projets peuvent relier chaque changement au premier parent Git et
vérifier avant une release que l'audit indépendant couvre le candidat.
Les prompts aident à rattraper et à revoir le changelog depuis les diffs.

#### ✨ Fonctionnalités

- ✨ feat(changelog): Vérifier les entrées qualifiées, les SHA abrégés,
  les références locales et les résumés de version. Calculer les bornes
  de chaque période depuis les versions déclarées dans Git.
- ✨ feat(git): Étendre les associations Gitmoji et permettre aux projets
  d'autoriser plusieurs scopes dans un titre de commit.
- ✨ feat(audit, release): Exiger un rapport REV suivi dans Git, vérifier
  les contre-audits et bloquer les P0 et P1 non résolus. Contrôler l'état
  audité et vérifier que les sources de version déclarées sont synchronisées.
- ✨ feat(agents): Produire des prompts de rattrapage, de revue, d'audit et de
  release pour Codex et Hermes à partir des références du projet.

#### 👷 Intégration continue

- 👷 ci(git, release): Ajouter un déclenchement manuel au contrôle Git et
  un workflow de préparation de release qui produit un rapport JSON.

#### 🔧 Configuration

- 🔧 chore(distribution, vscode): Distribuer les nouveaux contrats et
  intégrer les tâches VS Code avec une fusion qui préserve les paramètres
  personnalisés. Les projets existants peuvent migrer leur journal à leur rythme.

#### ✅ Tests

- ✅ test(git, release): Vérifier les historiques Git réels, la préservation
  par Copier et les conditions d'approbation à l'aide de rapports d'audit
  synthétiques. Le rapport de validation consigne les exécutions locales.

#### Références et traçabilité

- [REV-004 — Validation de la stabilisation](docs/reviews/git-standard-stabilization.md)
- [DEC-003 — Décisions techniques](docs/decisions/git-standard.md)
- [OpenSpec — Standard Git](openspec/specs/git-standard/spec.md)

<!-- blueprint:commit f024c2e79448ec8fbac615a02743e4bca6db13d7 -->
### ✨ feat(blueprint): Premier socle DevBlueprint auto-hébergé

Date : 2026-11-29
Commit : [`f024c2e79448`](https://github.com/darkelle24/DevBlueprint/commit/f024c2e79448ec8fbac615a02743e4bca6db13d7)

#### Résumé

Le premier commit fournit le socle 0.1.2 et l'utilise dans le dépôt qui le
développe. Les projets enfants peuvent appliquer les mêmes contrôles avec la
CLI et leurs propres configurations.

#### ✨ Fonctionnalités

- ✨ feat(cli, distribution): La CLI Python crée des dépôts autonomes avec
  Copier, valide leurs contrats et prépare les mises à jour à partir de Git en
  protégeant les fichiers du projet et le changelog personnalisé.
- ✨ feat(modules): Le module Markdownlint verrouille ses dépendances et gère les
  installations mutualisées, isolées et Docker.
- ✨ feat(git, changelog): Le standard Git valide les messages Gitmoji, suit la
  couverture sur le premier parent et vérifie les conditions d'une release.

#### 🏗️ Architecture

- 🏗️ refactor(distribution): Le dépôt développe son template sous `code/template/`
  et utilise le socle installé sous `.blueprint/`. Les sources permettent de
  reconstruire le package même si le socle installé est indisponible.

#### 👷 Intégration continue

- 👷 ci(workflows): Les workflows couvrent validation Git, tests et images
  Docker. La publication GHCR requiert une activation explicite.

#### 🔧 Configuration

- 🔧 chore(vscode): Les tâches partagées exposent la validation et les opérations
  locales du socle dans l'éditeur.

#### ✅ Tests

- ✅ test(git, distribution): Les suites couvrent les hooks Git réels, les
  scénarios de changelog et la préservation lors des mises à jour Copier.

#### Références et traçabilité

- [REV-003 — Validation de l'implémentation initiale](docs/reviews/git-standard.md)
- [ARC-001 — Architecture](docs/architecture/architecture.md)
- [OpenSpec — Standard Git](openspec/specs/git-standard/spec.md)

<!-- blueprint:end -->

## 0.1.1

- Dépôt principal auto-hébergé sur le socle stable 0.1.0.
- Sources, outils, tests et template déplacés sous `code/`.
- Récupération de la CLI et auto-mise à jour testées sur des copies jetables.

## 0.1.0

- CLI Python et template Copier autonome.
- Catalogue Markdownlint, configuration par clone et installations verrouillées.
- Contrats JSON Schema, documents normalisés et mises à jour protégées par Git.
- Plans et prompts Docker, intégrations déclaratives et modèle GHCR facultatif.
