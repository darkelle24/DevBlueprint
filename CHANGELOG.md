# Journal des changements

<!-- markdownlint-disable MD024 -->

<!-- markdownlint-disable-next-line MD036 -->
**Version actuelle : [V1.0.0](#version-100)** · [← Version précédente : V0.1.2](#version-012)

## Sommaire des versions

- [V1.0.0](#version-100)
- [V0.1.2](#version-012)

---

<!-- blueprint:commit 0e1537f4ac40d87ecb32f6e474e2d718035c1983 -->
## 💥 feat(roadmap,modules)!: adopter le cycle natif sans OpenSpec

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`0e1537f4ac40`](https://github.com/darkelle24/DevBlueprint/commit/0e1537f4ac40d87ecb32f6e474e2d718035c1983)

### Résumé

Adopte une roadmap documentaire canonique et retire OpenSpec après archivage vérifié des sources et de leurs références.

### 💥 Ruptures de compatibilité

- 💥 feat(roadmap, modules)!: Retirer le module, ses commandes et ses contrôles OpenSpec du socle et du template distribués.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Porter les définitions de jalon, fonctionnalité et sous-tâche dans la documentation, enregistrer les demandes originales et retrouver leurs preuves par périmètre.

### 🐛 Corrections

- 🐛 fix(roadmap, distribution): Vérifier et restaurer les écritures de migration, préserver les fichiers gérés par les projets enfants et conserver les octets et les liens des archives.
- 🐛 fix(release, changelog): Résoudre les identifiants historiques, préserver les références publiées et exiger les preuves et l’acceptation pour la livraison native.
- 🐛 fix(documentation): Contrôler les documents Markdown tout en préservant les demandes originales et les imports dont l’empreinte est attestée.

### ✅ Tests

- ✅ test(roadmap, distribution, release): Rejouer les migrations depuis la CLI 0.1.2 et couvrir le retour arrière, les liens, l’intégrité des imports Git et la qualification des releases.

### 📝 Documentation

- 📝 docs(roadmap, modules): Actualiser la roadmap du projet, les guides, les workflows et la procédure de retrait d’OpenSpec.

### Compatibilité et migration

**BREAKING CHANGE**

> Les commandes DevBlueprint dédiées au module OpenSpec sont retirées. Les consultations et les vérifications de publication continuent à résoudre les anciens identifiants de roadmap.
> Prévisualiser la migration de structure et le retrait des sources. Le plan Copier annonce les archives à créer et le commit de sauvegarde. Les projets qui gèrent OpenSpec séparément utilisent la migration explicite.

### Références et traçabilité

**🚀 Fonctionnalités :**

- [M005-F011.md](<docs/roadmap/M005/F011/M005-F011.md>)
- [M005-F012.md](<docs/roadmap/M005/F012/M005-F012.md>)

**🏗️ Conception et architecture :**

- [des-110-cycle-de-d-veloppement-natif.md](<docs/design/des-110-cycle-de-d-veloppement-natif.md>)

**📚 Documentation :**

- [bootstrap.md](<docs/guides/bootstrap.md>)

<!-- blueprint:commit fb1f5a1ce3e4829e65a68cc5723df459df903be6 -->
## ✨ feat(changelog): tracer les validations publiées et normaliser la navigation

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`fb1f5a1ce3e4`](https://github.com/darkelle24/DevBlueprint/commit/fb1f5a1ce3e4829e65a68cc5723df459df903be6)

### Résumé

Normalise la navigation du journal et rattache aux publications les jalons et fonctionnalités dont la validation est attestée par Git.

### ✨ Fonctionnalités

- ✨ feat(changelog): Générer le sommaire et les liens de version à partir des ancres Markdown natives, en conservant les anciens alias.
- ✨ feat(changelog): Figer les validations et revalidations au tag dans le registre existant et exposer leur traçabilité dans l’index JSON.
- ✨ feat(changelog): Normaliser le journal historique de façon idempotente et ne rediriger les liens supprimés qu’après vérification de leur provenance.

### ✅ Tests

- ✅ test(changelog): Couvrir les collisions d’ancres, les importations natives et les preuves de validation dans des projets jetables.

### 📝 Documentation

- 📝 docs(changelog): Mettre à jour les guides, les instructions et les compétences distribués, et consigner les vérifications et leurs limites.

### Références et traçabilité

**🔍 Audits et revues :**

- [AUD-E15F03F65838481A.md](<docs/roadmap/M004/F010/audits/M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee.md>)

**🧪 Tests et rapports de tests :**

- [TEST-E5A82D2E50D64A17.md](<docs/roadmap/M004/F010/tests/M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee.md>)

**📚 Documentation :**

- [REQ-D43156434C214411.md](<docs/roadmap/M004/F010/prompts/M004-F010-P003-navigation-markdown-et-validations-publiees.md>)

<!-- blueprint:commit b449df5aa03d275a5498b31679d673b74e61e58a -->
## ✨ feat(changelog): classer et migrer les références documentaires

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`b449df5aa03d`](https://github.com/darkelle24/DevBlueprint/commit/b449df5aa03d275a5498b31679d673b74e61e58a)

### Résumé

Classe les liens documentaires du changelog et fournit une migration reproductible du journal historique.

### ✨ Fonctionnalités

- ✨ feat(changelog): Résoudre les noms, catégories et identifiants documentaires, distinguer les fichiers homonymes et exposer les références structurées par SHA.
- ✨ feat(changelog): Prévisualiser et appliquer une normalisation idempotente qui préserve les destinations, les intitulés personnalisés et les preuves de provenance.

### 📝 Documentation

- 📝 docs(changelog): Documenter la commande et consigner le prompt, les résultats des tests et l’auto-relecture de la migration des 46 références historiques.

### ✅ Tests

- ✅ test(changelog): Vérifier la saisie, le merge et la publication, ainsi que l’installation du schéma dans un projet Copier jetable.

### Références et traçabilité

**🚀 Fonctionnalités :**

- [F10.md](<docs/roadmap/M004/F010/M004-F010.md>)

**🔍 Audits et revues :**

- [AUD-D189337DBD2D4986.md](<docs/roadmap/M004/F010/audits/M004-F010-A001-auto-relecture-des-references-du-changelog.md>)

**🧪 Tests et rapports de tests :**

- [TEST-09733E4660944063.md](<docs/roadmap/M004/F010/tests/M004-F010-T001-verifications-des-references-du-changelog.md>)

**📚 Documentation :**

- [git-standard.md](<docs/guides/git-standard.md#classer-et-migrer-les-références>)

<!-- blueprint:commit c0dedc9dabd9761aa1015b8bcbcfa29195ce2b57 -->
## ✨ feat(roadmap): structurer les documents du cycle natif

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`c0dedc9dabd9`](https://github.com/darkelle24/DevBlueprint/commit/c0dedc9dabd9761aa1015b8bcbcfa29195ce2b57)

### Résumé

Structure les documents du cycle natif dans la roadmap et prépare le retrait progressif d’OpenSpec.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Créer, résoudre, mettre à jour et exporter les documents du cycle avec des identifiants, des modèles et des schémas versionnés.
- ✨ feat(roadmap): Inventorier les sources OpenSpec historiques et prévisualiser leur import explicite en conservant les originaux.
- ✨ feat(roadmap): Valider les catégories, les composants et les dépendances des documents natifs dans le réseau documentaire.

### 📝 Documentation

- 📝 docs(roadmap): Mettre à jour le design, les jalons et les consignes distribuées pour le parcours natif.

### ✅ Tests

- ✅ test(roadmap): Couvrir les opérations documentaires, les contrats et la préservation des sources lors de l’import.

### Références et traçabilité

**🎯 Jalons :**

- [m02.md](<docs/roadmap/M002/M002.md>)
- [m05.md](<docs/roadmap/M005/M005.md>)

**🧪 Tests et rapports de tests :**

- [test\_lifecycle.py](<code/tests/integration/test_lifecycle.py>)

**🏗️ Conception et architecture :**

- [des-110-cycle-de-d-veloppement-natif.md](<docs/design/des-110-cycle-de-d-veloppement-natif.md>)

<!-- blueprint:commit ed410df9ff42908fb973d921c9b0035b6ad8d901 -->
## ✨ feat(roadmap): introduire le contexte natif de développement

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`ed410df9ff42`](https://github.com/darkelle24/DevBlueprint/commit/ed410df9ff42908fb973d921c9b0035b6ad8d901)

### Résumé

La roadmap prépare le cycle de développement natif et la CLI fournit un premier contexte ciblé sans lancer OpenSpec.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Lire les documents utiles au démarrage ou à la reprise et signaler les fichiers absents et les textes tronqués.

### 📝 Documentation

- 📝 docs(roadmap): Planifier des dossiers natifs, la reprise et une transition non destructive qui préserve les contrôles OpenSpec jusqu’à qualification.

### ✅ Tests

- ✅ test(roadmap): Vérifier la résolution des identifiants, les limites UTF-8 et la conservation des prompts des projets enfants lors d’une mise à jour Copier.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [des-110-cycle-de-d-veloppement-natif.md](<docs/design/des-110-cycle-de-d-veloppement-natif.md>)

<!-- blueprint:commit bfb30d565b6490984d5fe0fd41015cbfb9b7123b -->
## 📝 docs(roadmap): planifier le moteur universel de tests

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`bfb30d565b64`](https://github.com/darkelle24/DevBlueprint/commit/bfb30d565b6490984d5fe0fd41015cbfb9b7123b)

### Résumé

La roadmap planifie un moteur universel de tests sans modifier le périmètre M01 ni implémenter le module.

### 📝 Documentation

- 📝 docs(roadmap): Planifier de M02 à M08 les intégrations locales, la sélection, la réutilisation des environnements, la parallélisation et la qualification.
- 📝 docs(roadmap): Décrire les risques, les preuves attendues et les critères de conformité dans DES-109 et OpenSpec.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [des-109-moteur-universel-de-tests.md](<docs/design/des-109-moteur-universel-de-tests.md>)

**📋 Spécifications :**

- [proposal.md](<docs/roadmap/archive/PROJECT-legacy-proposal-11bf5c03966f15c0.md>)

<!-- blueprint:commit 3385d3fc2e0b5a44429a6cf09932288da8ddf1da -->
## ✨ feat(changelog): automatiser la saisie et la navigation entre versions

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`3385d3fc2e0b`](https://github.com/darkelle24/DevBlueprint/commit/3385d3fc2e0b5a44429a6cf09932288da8ddf1da)

### Résumé

Le journal continu se renseigne depuis un JSON sémantique et relie les versions réellement déclarées dans Git.

### ✨ Fonctionnalités

- ✨ feat(changelog): Enregistrer un commit en un appel avec ses métadonnées dérivées et une confirmation compacte.
- ✨ feat(changelog): Relier les entrées et périodes aux versions historiques, indépendamment de la publication.

### 🐛 Corrections

- 🐛 fix(changelog): Refuser une consolidation qui altère le registre cible ou dont le contenu ne correspond pas aux parents documentés.
- 🐛 fix(changelog): Adopter le schéma Copier préinstallé uniquement lorsque le contenu géré est identique.

### ✅ Tests

- ✅ test(changelog): Couvrir la reprise, les merges, les ancres et les mises à jour des projets enfants.

### Références et traçabilité

**📋 Spécifications :**

- [spec.md](<docs/roadmap/M001/F006/archive/M001-F006-legacy-spec-9e938066ff53e653.md>)

**📚 Documentation :**

- [git-standard.md](<docs/guides/git-standard.md#rattrapage-revue-et-traçabilité>)

<!-- blueprint:commit a67d2bbad010f1eb753711bd0b392758e4f1d4cf -->
## ✨ feat(changelog): introduire le journal continu par branche

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`a67d2bbad010`](https://github.com/darkelle24/DevBlueprint/commit/a67d2bbad010f1eb753711bd0b392758e4f1d4cf)

### Résumé

Le journal devient un historique continu par branche, indépendant de la qualification et de la publication des releases.

### ✨ Fonctionnalités

- ✨ feat(changelog): Afficher la version déclarée et conserver les entrées par SHA dans l’ordre du premier parent.
- ✨ feat(git, changelog): Prévisualiser et consolider les vrais merges en rattachant chaque ligne à ses commits d’origine.

### ✅ Tests

- ✅ test(integration): Vérifier la consolidation imbriquée et la préservation des personnalisations Copier.

### Compatibilité et migration

> Le format continu est adopté explicitement dans les projets enfants.
> Le contre-audit du commit a signalé des blocages de sûreté ; ne pas assimiler ce commit à un candidat qualifié.

### Références et traçabilité

**📚 Documentation :**

- [git-standard.md](<docs/guides/git-standard.md#intégrer-une-branche-documentée>)

<!-- blueprint:commit c970275ddefd84d2379b1b7656e4dc982bca85e5 -->
## 🐛 fix(release, changelog): Réconcilier le cycle des versions

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`c970275ddefd`](https://github.com/darkelle24/DevBlueprint/commit/c970275ddefd84d2379b1b7656e4dc982bca85e5)

### Résumé

Le déploiement auto-hébergé de la 1.0.0 est enregistré sans lui
attribuer de qualification ni de publication.

### 🐛 Corrections

- 🐛 fix(release, changelog): Vérifier la qualification au tag,
  conserver les bornes Git des releases et isoler les changements non publiés.
- 🐛 fix(ci, copier): Contrôler la cohérence en CI et préserver le
  registre et les personnalisations des projets enfants.

### Références et traçabilité

**📚 Documentation :**

- [Guide de gestion des versions](docs/guides/guide-010-gestion-des-versions.md)

<!-- blueprint:commit 53ff4cf205411fd71b059801669c25e81b029d9c -->
## 📝 docs(guides): Améliorer le parcours de démarrage

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`53ff4cf20541`](https://github.com/darkelle24/DevBlueprint/commit/53ff4cf205411fd71b059801669c25e81b029d9c)

### Résumé

Le README oriente vers les tutoriels et les guides de référence couvrent
l’installation, la documentation et les workflows de maintenance.
Sujet Git d’origine : `📖 docs(guides): améliorer le parcours de démarrage`.

### 📝 Guides et documentation

- 📝 docs(guides): Ajouter un tutoriel de premier projet et des étapes
  pour créer, relier et valider des documents.
- 📝 docs(guides): Clarifier l’installation, la mise à jour et les outils
  de validation dans les guides utilisateur et bootstrap.
- 📝 docs(readme): Réorganiser les liens vers les guides de démarrage,
  de contribution et de maintenance.

### Références et traçabilité

**📚 Documentation :**

- [Tutoriel documentaire](docs/guides/documentation.md#ajouter-et-relier-un-document)
- [Guide du premier projet](docs/guides/guide-012-premier-projet.md)

<!-- blueprint:commit 845a2c783c221909301ac91832d233e19940da7e -->
## 📝 docs(migration): Rattacher la preuve de reprise à main

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`845a2c783c22`](https://github.com/darkelle24/DevBlueprint/commit/845a2c783c221909301ac91832d233e19940da7e)

### Résumé

La preuve de reprise ne dépend plus de l’ancienne branche candidate.

### 📝 Documentation

- 📝 docs(migration): Consigner l’essai rejoué sous Windows à partir
  du commit de migration conservé dans l’historique de `main`.

### Références et traçabilité

**📚 Documentation :**

- [Guide de bootstrap](docs/guides/bootstrap.md#vérifications-sous-windows)

<!-- blueprint:commit e51d8d77ee58d415db9a981792152c339315c45b -->
## 🐛 fix(socle, ci): Adopter le socle 1.0.0 et rétablir les contrôles

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`e51d8d77ee58`](https://github.com/darkelle24/DevBlueprint/commit/e51d8d77ee58d415db9a981792152c339315c45b)

### Résumé

Le dépôt auto-hébergé utilise le socle 1.0.0 et la CI valide
l’historique du candidat avec la CLI correspondante.

### 🐛 Socle et validation

- 🐛 fix(socle): Migrer le verrou, les schémas et les Skills avec Copier
  tout en préservant les réglages VS Code et les workflows personnalisés.
- 🐛 fix(ci): Valider la chaîne de premiers parents du candidat sans
  modifier l’arbre de fusion testé dans une pull request.

### ✅ Tests

- ✅ test(integration): Vérifier la préservation des personnalisations,
  la compatibilité des modules et le clone superficiel sous Windows.

### 📝 Documentation

- 📝 docs(migration): Décrire la reprise depuis le commit de sauvegarde
  et préciser le chemin du template pour un projet enfant.

### Références et traçabilité

**📚 Documentation :**

- [Guide de bootstrap](docs/guides/bootstrap.md)

<!-- blueprint:commit fa9fdd2d1cdcd927271a34328c92777667a2a03a -->
## 🔧 chore(git): Ignorer les worktrees de développement

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`fa9fdd2d1cdc`](https://github.com/darkelle24/DevBlueprint/commit/fa9fdd2d1cdcd927271a34328c92777667a2a03a)

### Résumé

Les copies de travail locales ne polluent plus le statut du dépôt.

### 🔧 Configuration Git

- 🔧 chore(git): Ajouter `.worktrees` à la liste des chemins ignorés.

<!-- blueprint:commit 3102175e092a2ecda37bdead43962639fd3670bf -->
## 📝 docs(audit): Consigner le contre-audit Elephant Goldfish de la 1.0.0

Date : 2026-12-01 · Version : [V1.0.0](#version-100)
Commit : [`3102175e092a`](https://github.com/darkelle24/DevBlueprint/commit/3102175e092a2ecda37bdead43962639fd3670bf)

### Résumé

REV-010 conserve le verdict bloqué de la revue du candidat et ses preuves.

### 📝 Documentation

- 📝 docs(audit): Ajouter les blocages de CI, de migration et de qualification
  de M01, puis relier le rapport à la documentation de release.

### Références et traçabilité

**🔍 Audits et revues :**

- [Contre-audit REV-010](docs/reviews/rev-010-contre-audit-devblueprint-1-0-0.md)

<!-- blueprint:commit 2d6387e9875b742f630fb89bfccc395da5c376c1 -->
---

<!-- markdownlint-disable-next-line MD033 -->
<a id="version-1.0.0"></a>

## Version 1.0.0

[← Version précédente : V0.1.2](#version-012) · **Version actuelle**

Date : 2026-12-01 · Version : [V1.0.0](#version-100)
Commit : [`2d6387e9875b`](https://github.com/darkelle24/DevBlueprint/commit/2d6387e9875b742f630fb89bfccc395da5c376c1)

<!-- markdownlint-disable-next-line MD036 -->
**Changement de version : 0.1.2 → 1.0.0**

### Résumé de la version

- 💥 feat(socle)!: Consolider la distribution Copier, les modules verrouillés
  et la documentation de la première génération.
- 💥 feat(release)!: Rattacher la roadmap, OpenSpec et les preuves
  de compatibilité à la préparation des versions.
- 💥 feat(version)!: Déclarer 1.0.0 comme candidat de M01 et préparer
  la migration obligatoire du socle 0.1.2.

#### Résumé

La métadonnée du paquet Python déclare le candidat 1.0.0.

#### 💥 Version du produit

- 💥 feat(version)!: Passer le numéro du paquet Python à 1.0.0.

#### Compatibilité et migration

Le **BREAKING CHANGE** concerne les opérations de la CLI sur un verrou
de socle 0.1.2. Utiliser le parcours Copier de transition.

#### Références et traçabilité

**📚 Documentation :**

- [Guide de migration](docs/guides/bootstrap.md#transition-du-socle-012-vers-100)

<!-- blueprint:commit b4588297ba7da1cc0d223ec095ee8ef14f739ae5 -->
## 💥 feat(roadmap, release)!: Intégrer le versionnement par générations

Date : 2026-12-01 · Version : [V0.1.2](#version-012)
Commit : [`b4588297ba7d`](https://github.com/darkelle24/DevBlueprint/commit/b4588297ba7da1cc0d223ec095ee8ef14f739ae5)

### Résumé

Les jalons, OpenSpec et les preuves de livraison structurent la planification
et la préparation des releases. Le template distribue les nouveaux contrôles.

### 💥 Roadmap, release et distribution

- 💥 feat(roadmap)!: Définir M01 à M08 et calculer les vues documentaires,
  les dépendances et la prochaine livraison sans préattribuer de mineure.
- 💥 feat(release)!: Vérifier les préversions, les preuves Git de publication,
  la compatibilité, les migrations et les références OpenSpec.
- 💥 feat(template)!: Distribuer les schémas, consignes et Skills et préparer
  la migration Copier du socle 0.1.2 sur les projets existants.
- 💥 feat(tests)!: Couvrir les préversions, les archives OpenSpec,
  la réservation de versions et la migration Copier sous Windows.

### Compatibilité et migration

Le **BREAKING CHANGE** concerne la plage de CLI du verrou distribué.
Après migration du socle, utiliser une CLI 1.x.

### Références et traçabilité

**📚 Documentation :**

- [Transition Copier](docs/guides/bootstrap.md#transition-du-socle-012-vers-100)

**🔗 Autres références :**

- [Manifeste de la roadmap](config/roadmap.yml)

<!-- blueprint:commit c2114c0bafb5c84ade2198b055a4d4c6d97a4aaf -->
## 📝 docs(changelog): Consigner l’ouverture du cycle V0.2

Date : 2026-12-01 · Version : [V0.1.2](#version-012)
Commit : [`c2114c0bafb5`](https://github.com/darkelle24/DevBlueprint/commit/c2114c0bafb5c84ade2198b055a4d4c6d97a4aaf)

### Résumé

Le changelog situe la clôture éditoriale de la V0.1 et l’ouverture de
la V0.2 au 1er décembre 2026.

### 📝 Documentation

- 📝 docs(changelog): Ajouter les sections de cycle et expliquer le
  périmètre des étapes de qualification et de publication.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [Roadmap](docs/design/roadmap.md)

<!-- blueprint:commit 2f81d4ec5773fd59c53cbfa5987198d8661d8f89 -->
## 📝 docs(release): Intégrer la revue locale au dossier de clôture V0.1

Date : 2026-12-01 · Version : [V0.1.2](#version-012)
Commit : [`2f81d4ec5773`](https://github.com/darkelle24/DevBlueprint/commit/2f81d4ec5773fd59c53cbfa5987198d8661d8f89)

### Résumé

REV-009 distingue les observations locales des vérifications du clone
Linux. La roadmap précise comment justifier le report d’un essai.

### 📝 Documentation

- 📝 docs(audit): Rassembler les contrôles des contrats dans REV-009.
- 📝 docs(roadmap): Consigner le classement des essais avant le changement
  de version, dans le registre des releases et le changement OpenSpec.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-009 — Audit de clôture V0.1](docs/reviews/rev-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md)

**🏗️ Conception et architecture :**

- [Roadmap](docs/design/roadmap.md)

<!-- blueprint:commit ca12111ac49ce44b49fd78d343d0832b6db747cf -->
## 🐛 fix(markdownlint): Rendre le montage temporaire lisible dans Docker

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`ca12111ac49c`](https://github.com/darkelle24/DevBlueprint/commit/ca12111ac49ce44b49fd78d343d0832b6db747cf)

### Résumé

L’utilisateur non privilégié du conteneur peut lire les copies de travail
et la configuration Markdownlint dans le montage en lecture seule.

### 🐛 Corrections

- 🐛 fix(markdownlint): Créer un sous-répertoire montable et lisible dans
  le répertoire temporaire privé de l’hôte.

### ✅ Tests

- ✅ test(markdownlint): Vérifier les permissions POSIX des copies, de la
  configuration et du répertoire parent avant l’appel Docker.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-009 — Audit de clôture V0.1](docs/reviews/rev-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md)

<!-- blueprint:commit 032edd2dd5e5ac6bfb24cb3e1087aea692c6f705 -->
## 📝 docs(release): Consigner les preuves de clôture de la V0.1

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`032edd2dd5e5`](https://github.com/darkelle24/DevBlueprint/commit/032edd2dd5e5ac6bfb24cb3e1087aea692c6f705)

### Résumé

REV-009 consigne la qualification disponible et les conditions du passage
à 0.2.0. Le jalon V0.2 reste proposé.

### 📝 Documentation

- 📝 docs(audit,release): Documenter les résultats Linux, la migration
  synthétique et les blocages de qualification.
- 📝 docs(roadmap,openspec): Préciser l’ordre des intégrations V0.2,
  les tâches de clôture et les décisions à valider.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-009 — Audit de clôture V0.1](docs/reviews/rev-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md)

**🏗️ Conception et architecture :**

- [Roadmap](docs/design/roadmap.md)

**📋 Spécifications :**

- [Tâches OpenSpec de qualification](<docs/roadmap/M001/F005/archive/M001-F005-legacy-tasks-476c576129798c61.md>)

<!-- blueprint:commit de912163eb8be38626646d309a59b903e7b204f5 -->
## ⚡️ perf(copier): Éviter les appels Git inutiles sous Windows

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`de912163eb8be`](https://github.com/darkelle24/DevBlueprint/commit/de912163eb8be38626646d309a59b903e7b204f5)

### Résumé

Le rendu Copier sous Windows omet la synchronisation du bit exécutable
dans l’index Git de la zone temporaire de rendu.

### ⚡️ Performances

- ⚡️ perf(copier): Éviter un appel Git par fichier rendu dans une zone
  temporaire sans fichiers suivis, y compris à l’intérieur d’un dépôt.

### ✅ Tests

- ✅ test(copier): Couvrir le rendu temporaire dans un dépôt Git.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [Architecture de la distribution](docs/architecture/architecture.md)

**📋 Spécifications :**

- [Spécification OpenSpec d’auto-hébergement](<docs/roadmap/archive/PROJECT-legacy-spec-01f23ee578c06b2f.md>)

<!-- blueprint:commit 884b59c1f19d1f35aed51e39b1ed540288b6fe19 -->
## 🐛 fix(remote-workspace): Transmettre ProgramFiles à Docker sous Windows

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`884b59c1f19d`](https://github.com/darkelle24/DevBlueprint/commit/884b59c1f19d1f35aed51e39b1ed540288b6fe19)

### Résumé

L’entrée MCP générée pour Codex transmet `ProgramFiles` à Docker Desktop.

### 🐛 Corrections

- 🐛 fix(remote-workspace): Appliquer le réglage pour Codex sous Windows
  avec le transport Docker et le documenter dans le guide.

### ✅ Tests

- ✅ test(remote-workspace): Couvrir la configuration générée et adapter
  le scénario Docker à l’environnement du processus.

### Références et traçabilité

**📋 Spécifications :**

- [Tâches OpenSpec du workspace distant](<docs/roadmap/M001/F007/archive/M001-F007-legacy-tasks-9350c9707ba011dd.md>)

**📚 Documentation :**

- [Guide du workspace distant](docs/guides/guide-011-espace-developpement-distant.md)

<!-- blueprint:commit 7e39420e5742a95e0b53d43b6d99243908c34b47 -->
## ✨ feat(audit): Ajouter l’audit global pour DevBlueprint 0.1.2

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`7e39420e5742`](https://github.com/darkelle24/DevBlueprint/commit/7e39420e5742a95e0b53d43b6d99243908c34b47)

### Résumé

REV-008 rassemble les preuves disponibles pour le candidat `f5674b8`.

### 📝 Documentation

- 📝 docs(audit): Consigner la couverture du changelog, les résultats Windows
  et les preuves de compatibilité, de migration et de revue indépendante
  requises pour la clôture.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-008 — Audit global DevBlueprint 0.1.2](docs/reviews/rev-008-audit-global-devblueprint-0-1-2.md)

**📋 Spécifications :**

- [Tâches OpenSpec de qualification](<docs/roadmap/M001/F005/archive/M001-F005-legacy-tasks-476c576129798c61.md>)

<!-- blueprint:commit 71dfc7849aaddce5fddd715b5e57f31e4417777b -->
## 🔀 merge(remote-workspace): Intégrer les espaces de développement distants

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`71dfc7849aad`](https://github.com/darkelle24/DevBlueprint/commit/71dfc7849aaddce5fddd715b5e57f31e4417777b)

### Résumé

Un module optionnel distribué par Copier donne à Codex et Hermes un accès MCP
à un projet Docker persistant. La connexion au fournisseur IA reste sur le poste.

### ✨ Fonctionnalités

- ✨ feat(modules,remote-workspace): Générer un espace Docker isolé, importer un
  projet depuis un bundle Git et relier les clients locaux via Docker ou SSH.
- ✨ feat(agents): Exposer les opérations fichier, les commandes, Git et les
  instructions du projet par MCP. Préserver les réglages clients existants.

### 📝 Documentation

- 📝 docs(architecture,roadmap): Documenter les choix d'isolation, l'usage
  sous Windows et Linux, le parcours TrueNAS et les contrôles encore ouverts.

### ✅ Tests

- ✅ test(remote-workspace): Contrôler la génération et la mise à jour Copier,
  les réglages clients, le protocole stdio et l'inventaire de la roue. Préparer
  le scénario Docker qui vérifie la persistance après reconnexion.

### Références et traçabilité

**🔍 Audits et revues :**

- [Revue indépendante](docs/reviews/rev-007-espaces-developpement-distants.md)

**📋 Spécifications :**

- [Changement OpenSpec](<docs/roadmap/M001/F007/archive/M001-F007-legacy-proposal-30b8c61dc20868cf.md>)

**📚 Documentation :**

- [Guide](docs/guides/guide-011-espace-developpement-distant.md)

**🔗 Autres références :**

- [Commit d’implémentation sur la branche distante](https://github.com/darkelle24/DevBlueprint/commit/9e46b0313eb023fdfbd1d6a997f48523f95463a0)

<!-- blueprint:commit 7f53ede235051128dc7d0b58c577b06abe498be9 -->
## 🐛 fix(changelog): Afficher les commits les plus récents en premier

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`7f53ede23505`](https://github.com/darkelle24/DevBlueprint/commit/7f53ede235051128dc7d0b58c577b06abe498be9)

### Résumé

Le journal généré suit l’ordre du premier parent du plus récent au plus ancien.

### 🐛 Corrections

- 🐛 fix(changelog): Afficher les entrées dans l’ordre décroissant au sein
  de chaque groupe de version, y compris la section non publiée.

### ✅ Tests

- ✅ test(changelog): Vérifier l’ordre de deux commits après la migration.

<!-- blueprint:commit 9d0deef3676ddc81db050b82729d3f5cf1b28bf8 -->
## ✨ feat(release-management): Introduire la gestion des versions et des releases

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`9d0deef3676d`](https://github.com/darkelle24/DevBlueprint/commit/9d0deef3676ddc81db050b82729d3f5cf1b28bf8)

### Résumé

DevBlueprint distingue la version déclarée, la cible en préparation et les
releases attestées par Git. Le journal et les notes de release sont générés
depuis un registre YAML qui conserve les entrées et les archives éditoriales.

### ✨ Fonctionnalités

- ✨ feat(changelog): Migrer le journal, le régénérer et interroger les
  changements par version, type ou association OpenSpec.
- ✨ feat(release): Inventorier les versions et leurs tags, suggérer une
  cible et simuler sa préparation. Vérifier la compatibilité des modules,
  les tâches OpenSpec et les rapports d’audit avant la finalisation locale.
- ✨ feat(modules, distribution): Partager les comparaisons SemVer entre
  le produit, les modules et les mises à jour Copier. Préserver les
  journaux et les registres de release des projets enfants.

### 👷 Intégration continue

- 👷 ci(git, release): Rendre la couverture du journal bloquante au push
  et vérifier la compatibilité des modules et du verrou avant la release.

### 🔧 Configuration

- 🔧 chore(vscode, distribution): Distribuer la politique et le schéma du
  registre, ainsi que les tâches VS Code de génération et de vérification.

### 📝 Documentation

- 📝 docs(release): Décrire le rattrapage, les preuves attendues et les
  conditions de clôture de la V0.1. La cible `0.1.2` reste en développement.

### ✅ Tests

- ✅ test(git, release, distribution): Couvrir la migration du journal,
  les scénarios SemVer, les blocages de release et la préservation du
  registre pendant une mise à jour Copier.

### Références et traçabilité

**📋 Spécifications :**

- [OpenSpec — Gestion des releases](<docs/roadmap/M001/F005/archive/M001-F005-legacy-spec-f51ed1aae894a89f.md>)

**📚 Documentation :**

- [GUIDE-010 — Gestion des versions et des releases](docs/guides/guide-010-gestion-des-versions.md)
- [REF-003 — Bilan de la gestion des releases](docs/reference/ref-003-bilan-gestion-des-versions.md)

<!-- blueprint:commit ee3d74d101dbf300d72fe865f11a2ac17188e253 -->
## ✨ feat(socle): Intégrer les fondations adaptatives V0.1

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`ee3d74d101db`](https://github.com/darkelle24/DevBlueprint/commit/ee3d74d101dbf300d72fe865f11a2ac17188e253)

### Résumé

Le socle réunit les validateurs verrouillés et prépare les workflows, les
profils et le contexte des agents à partir des données locales du projet.

### ✨ Fonctionnalités

- ✨ feat(modules): Exiger OpenSpec, Markdownlint et Lychee pour le développement
  et la CI. Vérifier les liens et fragments locaux hors ligne et conserver
  un contrôle Internet configurable.
- ✨ feat(agents): Distribuer dix Skills et sept workflows, puis résoudre les
  modes autonome, guidé et encadré. Réutiliser les Skills officielles OpenSpec
  pour Codex et Hermes.
- ✨ feat(distribution): Mettre à jour le socle installé via Copier et préserver
  les fichiers personnalisés ainsi que les spécifications OpenSpec existantes.

### 👷 Intégration continue

- 👷 ci(validation): Installer les outils verrouillés avant la validation CI
  et ajouter des tâches VS Code pour les Skills, les workflows et le contexte.

### 📝 Documentation

- 📝 docs(architecture, roadmap): Consigner les principes fondateurs, les
  exigences OpenSpec, le parcours de migration et les limites des runtimes.

### ✅ Tests

- ✅ test(socle): Vérifier le rendu et la mise à jour Copier, les contrôles
  Windows et Linux, l’installation Docker de Markdownlint et la distribution
  de la roue Python.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-006 — Validation des fondations adaptatives V0.1](docs/reviews/rev-006-validation-des-fondations-adaptatives-v0-1.md)

**📋 Spécifications :**

- [Spécification des fondations adaptatives](<docs/roadmap/archive/PROJECT-legacy-spec-73bf90fed577ef13.md>)

<!-- blueprint:commit 6bba5311b5d2bb5986fa9b7bc6cc90435b3a42c6 -->
## 📝 docs(roadmap): Consolider les jalons et la clôture V0.1

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`6bba5311b5d2`](https://github.com/darkelle24/DevBlueprint/commit/6bba5311b5d2bb5986fa9b7bc6cc90435b3a42c6)

### Résumé

La roadmap relie les jalons aux spécifications, aux preuves existantes et
aux validations requises avant de clôturer la V0.1.

### 📝 Documentation

- 📝 docs(roadmap): Décrire les dépendances et critères de passage des
  versions, puis consigner l'état du socle et les chantiers de clôture.
- 📝 docs(architecture): Relier la vision, les extensions proposées,
  la documentation de l'architecture et les spécifications OpenSpec.

<!-- blueprint:commit 89ca474cc6b872b61b5e0fa9fecf71d88e73533b -->
## ✨ feat(documentation): Stabiliser le réseau documentaire V0.1

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`89ca474cc6b8`](https://github.com/darkelle24/DevBlueprint/commit/89ca474cc6b872b61b5e0fa9fecf71d88e73533b)

### Résumé

Le moteur Python synchronise les fiches de tags, les liens par identifiant
et les artefacts JSON à partir du Markdown. La CLI permet de rechercher
les documents et de parcourir leurs relations sans appel à un fournisseur IA.

### ✨ Fonctionnalités

- ✨ feat(documentation): Résoudre les relations locales et externes,
  calculer les backlinks et produire des résultats bornés par recherche,
  tag ou parcours du graphe.
- ✨ feat(documentation): Protéger les sections générées, planifier les
  écritures et ajouter les modes de contrôle, de simulation et de
  synchronisation incrémentale.

### 🔧 Configuration

- 🔧 chore(distribution, vscode): Distribuer les schémas, le modèle de fiche,
  une Skill commune à Codex et Hermes et huit tâches documentaires. La
  fusion VS Code préserve les tâches locales.

### 👷 Intégration continue

- 👷 ci(documentation): Exécuter la validation et le contrôle des dérives
  documentaires en lecture seule.

### 📝 Documentation

- 📝 docs(architecture): Officialiser le recours aux outils déterministes
  et documenter la gestion de Windows, Docker et des ressources temporaires.
- 📝 docs(documentation): Appliquer le moteur au dépôt, documenter la CLI
  et consigner les mesures, limites et résultats de validation.

### ✅ Tests

- ✅ test(documentation, distribution): Vérifier les déménagements de notes,
  l’équivalence de la synchronisation incrémentale, la protection du texte
  manuel et la conservation des personnalisations lors d’une mise à jour Copier.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-005 — Validation du réseau documentaire](docs/reviews/documentation-network.md)

**📋 Spécifications :**

- [OpenSpec — Réseau documentaire](<docs/roadmap/archive/PROJECT-legacy-spec-b83137699a8230e2.md>)

**📐 Décisions techniques :**

- [DEC-005 — Automatisation déterministe](docs/decisions/deterministic-automation.md)

<!-- blueprint:commit 44b023a42780ad6ffff1d07d4cd11397e4162880 -->
## ✨ feat(git, release): Stabiliser le changelog et la préparation des releases

Date : 2026-11-30 · Version : [V0.1.2](#version-012)
Commit : [`44b023a42780`](https://github.com/darkelle24/DevBlueprint/commit/44b023a42780ad6ffff1d07d4cd11397e4162880)

### Résumé

Les projets peuvent relier chaque changement au premier parent Git et
vérifier avant une release que l'audit indépendant couvre le candidat.
Les prompts aident à rattraper et à revoir le changelog depuis les diffs.

### ✨ Fonctionnalités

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

### 👷 Intégration continue

- 👷 ci(git, release): Ajouter un déclenchement manuel au contrôle Git et
  un workflow de préparation de release qui produit un rapport JSON.

### 🔧 Configuration

- 🔧 chore(distribution, vscode): Distribuer les nouveaux contrats et
  intégrer les tâches VS Code avec une fusion qui préserve les paramètres
  personnalisés. Les projets existants peuvent migrer leur journal à leur rythme.

### ✅ Tests

- ✅ test(git, release): Vérifier les historiques Git réels, la préservation
  par Copier et les conditions d'approbation à l'aide de rapports d'audit
  synthétiques. Le rapport de validation consigne les exécutions locales.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-004 — Validation de la stabilisation](docs/reviews/git-standard-stabilization.md)

**📋 Spécifications :**

- [OpenSpec — Standard Git](<docs/roadmap/archive/PROJECT-legacy-spec-d6a1b67dd61ec8a4.md>)

**📐 Décisions techniques :**

- [DEC-003 — Décisions techniques](docs/decisions/git-standard.md)

<!-- markdownlint-disable-next-line MD033 -->
<a id="version-0.1.2"></a>

## Version 0.1.2

[Version suivante : V1.0.0 →](#version-100)

<!-- blueprint:commit f024c2e79448ec8fbac615a02743e4bca6db13d7 -->
## ✨ feat(blueprint): Premier socle DevBlueprint auto-hébergé

Date : 2026-11-29 · Version : [V0.1.2](#version-012)
Commit : [`f024c2e79448`](https://github.com/darkelle24/DevBlueprint/commit/f024c2e79448ec8fbac615a02743e4bca6db13d7)

### Résumé

Le premier commit fournit le socle 0.1.2 et l'utilise dans le dépôt qui le
développe. Les projets enfants peuvent appliquer les mêmes contrôles avec la
CLI et leurs propres configurations.

### ✨ Fonctionnalités

- ✨ feat(cli, distribution): La CLI Python crée des dépôts autonomes avec
  Copier, valide leurs contrats et prépare les mises à jour à partir de Git en
  protégeant les fichiers du projet et le changelog personnalisé.
- ✨ feat(modules): Le module Markdownlint verrouille ses dépendances et gère les
  installations mutualisées, isolées et Docker.
- ✨ feat(git, changelog): Le standard Git valide les messages Gitmoji, suit la
  couverture sur le premier parent et vérifie les conditions d'une release.

### 🏗️ Architecture

- 🏗️ refactor(distribution): Le dépôt développe son template sous `code/template/`
  et utilise le socle installé sous `.blueprint/`. Les sources permettent de
  reconstruire le package même si le socle installé est indisponible.

### 👷 Intégration continue

- 👷 ci(workflows): Les workflows couvrent validation Git, tests et images
  Docker. La publication GHCR requiert une activation explicite.

### 🔧 Configuration

- 🔧 chore(vscode): Les tâches partagées exposent la validation et les opérations
  locales du socle dans l'éditeur.

### ✅ Tests

- ✅ test(git, distribution): Les suites couvrent les hooks Git réels, les
  scénarios de changelog et la préservation lors des mises à jour Copier.

### Références et traçabilité

**🔍 Audits et revues :**

- [REV-003 — Validation de l'implémentation initiale](docs/reviews/git-standard.md)

**🏗️ Conception et architecture :**

- [ARC-001 — Architecture](docs/architecture/architecture.md)

**📋 Spécifications :**

- [OpenSpec — Standard Git](<docs/roadmap/archive/PROJECT-legacy-spec-d6a1b67dd61ec8a4.md>)

<!-- blueprint:end -->

---

## Archives éditoriales

<!-- markdownlint-disable MD024 -->

## 📦 V0.1 — Cycle de développement clos le 2026-12-01

### Bilan de la V0.1

- La CLI Python et le template Copier créent et mettent à jour des dépôts autonomes.
- Le socle réunit les validateurs, le réseau documentaire et les workflows des agents.
- Le module optionnel de workspace distant relie Codex et Hermes à un projet Docker persistant.
- Le registre de releases relie le changelog à Git ; [REV-009](docs/reviews/rev-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md) distingue les vérifications réalisées de celles encore ouvertes.

La clôture du cycle ne vaut pas publication de `0.1.2` et ne change pas le statut
des [tâches de qualification](<docs/roadmap/M001/F005/archive/M001-F005-legacy-tasks-476c576129798c61.md>).

## 0.1.1

- Dépôt principal auto-hébergé sur le socle stable 0.1.0.
- Sources, outils, tests et template déplacés sous `code/`.
- Récupération de la CLI et auto-mise à jour testées sur des copies jetables.

## 0.1.0

- CLI Python et template Copier autonome.
- Catalogue Markdownlint, configuration par clone et installations verrouillées.
- Contrats JSON Schema, documents normalisés et mises à jour protégées par Git.
- Plans et prompts Docker, intégrations déclaratives et modèle GHCR facultatif.
