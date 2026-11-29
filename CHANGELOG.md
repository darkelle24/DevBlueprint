# Journal des changements

## À paraître

<!-- markdownlint-disable MD036 -->

<!-- blueprint:commit f024c2e79448ec8fbac615a02743e4bca6db13d7 -->
### ✨ Premier socle DevBlueprint auto-hébergé

Date : 2026-11-29
Commit : [`f024c2e79448`](https://github.com/darkelle24/DevBlueprint/commit/f024c2e79448ec8fbac615a02743e4bca6db13d7)

**Added**

- La CLI Python crée des dépôts autonomes avec Copier, valide leurs contrats et
  prépare les mises à jour à partir de Git en protégeant les fichiers du projet.
- Le module Markdownlint verrouille ses dépendances et prend en charge les
  installations mutualisées, isolées et Docker.
- Le standard Git valide les messages Gitmoji, suit la couverture du changelog
  sur le premier parent et vérifie les conditions de préparation d'une release.

**Infrastructure**

- Le dépôt développe son template sous `code/template/` et utilise son propre
  socle sous `.blueprint/`. Le package se reconstruit depuis les sources.
- Les workflows CI, les recettes Docker et les tâches VS Code accompagnent
  le socle. La publication GHCR est désactivée par défaut.

**Impact**

Un projet peut adopter les mêmes contrôles de développement et de release
sans dépendre du code de DevBlueprint dans son dépôt enfant. Les mises à jour
de Copier préservent le code et le changelog personnalisés.

**Tests**

- Les suites consignées dans le [rapport de validation](docs/reviews/git-standard.md)
  couvrent les hooks Git réels, la distribution, la préservation à la mise à jour
  et les scénarios de changelog sous Windows et Linux.

<!-- blueprint:end -->

<!-- markdownlint-enable MD036 -->

## 0.1.1

- Dépôt principal auto-hébergé sur le socle stable 0.1.0.
- Sources, outils, tests et template déplacés sous `code/`.
- Récupération de la CLI et auto-mise à jour testées sur des copies jetables.

## 0.1.0

- CLI Python et template Copier autonome.
- Catalogue Markdownlint, configuration par clone et installations verrouillées.
- Contrats JSON Schema, documents normalisés et mises à jour protégées par Git.
- Plans et prompts Docker, intégrations déclaratives et modèle GHCR facultatif.
