---
schema_version: 1
id: DEC-003
type: decision
title: Standard Git Gitmoji et changelog de premier parent
status: implemented
summary: Choix de contrat, validation, couverture et préparation des releases.
tags: []
relations:
  - type: relates_to
    target: DEC-002
---

# Standard Git Gitmoji et changelog de premier parent

- Le format combine le catalogue officiel Unicode et Conventional Commits.
  Le mapping est défini dans `.blueprint/git/defaults.yml`. Le schéma
  autorise des valeurs par projet. Le symbole Docker 🐳 demandé par le
  cahier des charges est une extension DevBlueprint. Il est absent de
  l'instantané officiel retenu. [Catalogue Gitmoji](https://github.com/carloscuesta/gitmoji/blob/5b1f5f5c1042437127cacd1f6777aa2c10306972/packages/gitmojis/src/gitmojis.json) ·
  [Conventional Commits](https://www.conventionalcommits.org/en/)
- Python et Git assurent le contrôle local et la CI. Commitlint accepte des
  préréglages de parseur, mais il faudrait y maintenir l'adaptateur Gitmoji
  et introduire Node pour la seule validation Git. pre-commit peut lancer les
  contrôles du projet, mais ce socle utilise le hook Git natif comme option
  explicite. [Commitlint](https://commitlint.js.org/reference/configuration.html) ·
  [pre-commit](https://pre-commit.com/) · [Hooks Git](https://git-scm.com/docs/githooks)
- Le changelog reprend les sections éditoriales de Keep a Changelog et les
  associe au premier parent Git. Une contribution au changelog décrit le
  diff et son impact. Les parseurs et modèles de git-cliff conviennent à
  un brouillon facultatif. Release Please ouvre des PR de release et demande
  une politique d'autorisation distincte avant toute adoption.
  [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) ·
  [git-cliff](https://git-cliff.org/docs/configuration/git/) · [Release Please](https://github.com/googleapis/release-please/blob/main/docs/design.md)
- Par défaut, un manque de couverture déclenche un avertissement après push.
  Le contrôle de release l'interdit. La version du produit est distincte
  du socle, et la CLI n'effectue aucune incrémentation ou publication.
  [Semantic Versioning](https://semver.org/)
- Le format SHA, l'ordre décroissant, la portée de l'exemption, le choix
  Python et le passage manuel au candidat de stabilisation 0.1.2 sont des
  décisions d'implémentation prises sans approbation humaine distincte.

Les événements `commit.before`, `commit.after`, `push.completed`,
`merge.completed`, `changelog.before_update`, `changelog.completed`,
`release.before`, `release.approved` et `release.completed` sont disponibles
dans le catalogue déclaratif. Ils permettent de préparer des intégrations
futures, par exemple une revue Elephant Goldfish avant une release.
