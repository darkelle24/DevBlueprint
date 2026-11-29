# Journal des changements

## À paraître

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
