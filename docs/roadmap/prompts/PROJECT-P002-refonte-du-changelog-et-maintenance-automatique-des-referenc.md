---
status: draft
tags: []
relations: []
schema_version: 1
id: PRM-34314E857D93E50BA5C3DD3DBA64208CC0A52370862168DAC1755CED656DCF5B
type: prompt
owner: PROJECT
title: Refonte du changelog et maintenance automatique des références
summary: Refonte du changelog et maintenance automatique des références
created_on: '2026-12-05'
sequence: 2
prompt_role: original
source_sha256: 5695b222bdada0edf64725e152c0fda2490bd94a5d6c3f7c3f8738eea204e519
origin: user
scopes:
- M001-F003
- M001-F006
- M004-F010
---

# DevBlueprint — Refonte du changelog et moteur unifié de maintenance automatique des références

# PARTIE A — OBJECTIFS ET PRINCIPES

## 1. Objectifs généraux

Faire évoluer les systèmes existants de gestion du changelog, de gestion des versions et de maintenance documentaire de DevBlueprint afin de :

- Améliorer la lisibilité des références documentaires.
- Utiliser les véritables noms des fichiers comme intitulés des références.
- Réduire la taille du changelog principal.
- Archiver automatiquement les anciennes versions majeures.
- Maintenir la navigation entre les versions, même lorsqu'elles se trouvent dans différents fichiers.
- Détecter automatiquement les renommages, déplacements, suppressions et modifications de fichiers.
- Réparer les références dans la documentation, les configurations et le code source.
- Intégrer une réparation incrémentale avant chaque commit.
- Permettre de réparer les références affectées par un commit déjà réalisé.
- Permettre une réparation globale des anciennes références à partir de l'historique Git.
- Distribuer une Skill commune aux agents IA.
- Réduire au maximum les appels aux outils et la consommation de tokens.
- Éviter la duplication des données déjà disponibles dans Git.
- Garantir de bonnes performances sur les projets volumineux.

## 2. Principes fondamentaux

Respecter la philosophie de DevBlueprint :

- Toute opération réalisable de manière déterministe doit être confiée au programme plutôt qu'à une IA.
- Une IA doit pouvoir déclencher une opération complète avec le moins d'appels possible.
- Le programme doit retourner uniquement les informations utiles à la poursuite du travail.
- Privilégier la simplicité, la réutilisation des composants existants et les performances.
- Ne pas introduire de base de données obligatoire lorsque les fichiers actuels et Git suffisent.
- Ne pas dupliquer inutilement les données historiques.
- Ne jamais corriger arbitrairement une référence dont la destination est incertaine.

## 3. Analyse préalable

Avant toute implémentation :

- Analyser les systèmes existants de changelog, de gestion des versions, de documentation et de résolution des références.
- Identifier les registres, index, schémas, commandes, Skills et workflows existants.
- Identifier les mécanismes de validation Git, Markdown et de vérification des liens.
- Identifier les mécanismes de préparation des commits.
- Réutiliser et étendre les composants existants plutôt que créer des systèmes concurrents.
- Vérifier les contraintes liées aux merges, à Copier, aux projets enfants et à la compatibilité ascendante.
- Identifier les documents et archives dont le contenu doit être conservé à l'identique.
- Rattacher cette évolution aux fonctionnalités existantes de la roadmap ou créer les fonctionnalités nécessaires selon le système natif M/F/ST.

Ne pas réintroduire OpenSpec.

Ne pas créer une architecture parallèle lorsqu'un composant existant peut être étendu.

---

# PARTIE B — ÉVOLUTION DU CHANGELOG

## 4. Simplification des intitulés des références

Modifier le générateur des références documentaires du changelog.

Par défaut, l'intitulé d'une référence documentaire interne générée automatiquement doit correspondre exactement au nom réel du fichier cible, sans son extension.

### Exemple avant modification

```markdown
- [AUD-E15F03F65838481A.md](docs/roadmap/M004/F010/audits/M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee.md)
```

### Exemple après modification

```markdown
- [M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee](docs/roadmap/M004/F010/audits/M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee.md)
```

Autres exemples :

| Ancien intitulé | Nouvel intitulé |
|---|---|
| AUD-E15F03F65838481A.md | M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee |
| TEST-E5A82D2E50D64A17.md | M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee |
| REQ-D43156434C214411.md | M004-F010-P003-navigation-markdown-et-validations-publiees |
| F10.md | M004-F010 |
| m02.md | M002 |
| git-standard.md | git-standard |
| test_lifecycle.py | test_lifecycle |

### Règles

- Conserver les identifiants documentaires internes dans les données structurées.
- Ne plus utiliser ces identifiants comme intitulés générés lorsqu'un véritable nom de fichier est disponible.
- Ne pas reformuler, traduire ou résumer les noms de fichiers.
- Ne pas demander à l'IA de générer les intitulés.
- Préserver les ancres et les paramètres des liens.
- Dédupliquer les références identiques.
- Actualiser les intitulés générés lorsque les fichiers cibles sont renommés.
- Préserver les intitulés intentionnellement personnalisés dans les documents rédigés manuellement.
- Ne pas appliquer cette règle aux intitulés des liens externes ordinaires.

En cas d'homonymie, ajouter uniquement si nécessaire une indication du dossier permettant de distinguer les fichiers.

Appliquer cette normalisation au changelog actuel et aux anciennes entrées générées.

## 5. Catégorisation des références

Conserver et améliorer la classification automatique des références.

Prévoir notamment les catégories suivantes :

- 🎯 Jalons
- 🚀 Fonctionnalités
- 🧩 Sous-tâches
- 💬 Prompts et demandes
- 🔍 Audits et revues
- 🧪 Tests et rapports de tests
- 🏗️ Conception et architecture
- 📐 Décisions techniques
- 📋 Spécifications
- 📚 Documentation
- 📦 Migrations
- 🔗 Autres références

Déterminer les catégories en priorité à partir des métadonnées documentaires existantes, puis des conventions de nommage et de structure.

Ne pas afficher les catégories vides.

Ne pas classer les prompts dans la documentation générale lorsqu'ils peuvent être identifiés comme des prompts.

Ne pas demander à l'IA de réaliser cette classification lorsque le programme dispose des informations nécessaires.

## 6. Archivage du changelog par version majeure

Le fichier `CHANGELOG.md` situé à la racine doit uniquement contenir les changements appartenant à la version majeure actuelle.

Les anciennes versions majeures doivent être archivées dans un dossier `changelog/`.

### Structure cible

```text
DevBlueprint/
├── CHANGELOG.md
├── changelog/
│   ├── CHANGELOG-V0.md
│   ├── CHANGELOG-V1.md
│   ├── CHANGELOG-V2.md
│   └── index.json
├── code/
├── docs/
└── .blueprint/
```

Exemple lorsque la version actuelle est la V3.2.1 :

- `CHANGELOG.md` contient tous les changements de la V3.
- `CHANGELOG-V0.md` contient tous les changements de la V0.
- `CHANGELOG-V1.md` contient tous les changements de la V1.
- `CHANGELOG-V2.md` contient tous les changements de la V2.

Ne créer les fichiers d'archive que lorsqu'ils deviennent nécessaires.

Ne pas créer de fichiers séparés pour chaque version mineure ou corrective.

### Déclenchement de l'archivage

Lors d'une transition de version majeure validée sur la branche principale :

1. Identifier la version majeure précédente.
2. Générer son fichier d'archive.
3. Conserver l'ensemble de ses commits, résumés, références et informations historiques.
4. Régénérer le changelog principal pour la nouvelle version majeure.
5. Actualiser les chemins relatifs.
6. Actualiser les liens entre les versions.
7. Actualiser les références provenant des autres documents.
8. Actualiser les index concernés.
9. Vérifier l'intégrité de l'ensemble.

L'archivage ne doit pas signifier automatiquement que la version précédente a été officiellement qualifiée ou publiée.

Respecter les distinctions existantes entre version déclarée, développement, qualification et publication.

## 7. Conservation de la présentation actuelle

**Ne pas regrouper les commits sous des sections parentes correspondant à leurs versions.**

Conserver le fonctionnement chronologique actuel :

- Commits les plus récents en premier.
- Entrées individuelles par commit ou merge.
- Conservation de l'ordre établi par l'historique Git et les règles existantes.
- Conservation des SHA et des liens Git.
- Conservation des catégories de modifications.
- Conservation des Gitmojis, types et scopes.
- Conservation des séparateurs lors des changements de version.
- Conservation des résumés de changement de version de cinq lignes maximum.
- Conservation des informations de compatibilité et de migration.
- Conservation des références et de leur traçabilité.

Continuer à détailler les merges en conservant toutes les modifications significatives, leurs catégories et leur association aux commits d'origine lorsque celle-ci est disponible.

**Ne générer aucun sommaire des versions dans les fichiers Markdown.**

Supprimer les sommaires des versions actuellement générés.

Conserver l'indication de la version actuelle en haut du changelog principal ainsi que les liens de navigation entre versions.

L'archivage ne doit entraîner aucune réduction du niveau de détail du changelog.

## 8. Navigation entre les versions

Conserver les flèches permettant d'accéder à la version précédente et à la version suivante.

Le programme doit déterminer automatiquement le fichier contenant la version ciblée.

### Navigation dans le même fichier

```markdown
[← Version précédente : V2.4.2](#version-242)
```

### Navigation depuis le changelog principal vers une archive

```markdown
[← Version précédente : V2.4.3](changelog/CHANGELOG-V2.md#version-243)
```

### Navigation entre deux archives

```markdown
[← Version précédente : V1.8.2](CHANGELOG-V1.md#version-182)
```

### Navigation depuis une archive vers le changelog principal

```markdown
[Version suivante : V3.0.0 →](../CHANGELOG.md#version-300)
```

Lorsqu'une nouvelle version majeure est créée, actualiser automatiquement les liens concernés dans les anciennes archives.

Par exemple, lorsque la V3 devient une archive, un ancien lien pointant vers :

```text
../CHANGELOG.md#version-300
```

devra désormais pointer vers :

```text
CHANGELOG-V3.md#version-300
```

Préserver les conventions d'ancres existantes et leurs alias historiques lorsqu'ils sont compatibles.

Garantir l'unicité des ancres, notamment lorsque plusieurs numéros de version pourraient produire la même ancre Markdown.

Ne pas générer de liens vers des versions inexistantes ou simplement planifiées.

Rechercher également les documents du projet contenant des liens vers les anciennes sections du changelog principal et actualiser leurs destinations.

## 9. Recalcul des chemins après archivage

Lorsqu'un changelog est déplacé dans le dossier `changelog/`, recalculer automatiquement ses liens relatifs.

Avant archivage :

```markdown
[M004-F010](docs/roadmap/M004/F010/M004-F010.md)
```

Après archivage :

```markdown
[M004-F010](../docs/roadmap/M004/F010/M004-F010.md)
```

Le changement d'emplacement du changelog ne doit jamais provoquer une perte de références.

Utiliser le moteur central de maintenance des références pour ces opérations.

## 10. Registre canonique et index JSON

Conserver une seule source de vérité pour les données du changelog.

Réutiliser le registre canonique existant pour générer :

- Le changelog principal.
- Les changelogs archivés.
- Les index JSON.
- Les notes de release.
- Les informations de navigation.

Ne pas créer un deuxième registre contenant les mêmes informations.

L'index JSON des changelogs doit rester léger et principalement permettre de retrouver les versions, leurs emplacements, leurs ancres et leurs statuts.

Exemple indicatif :

```json
{
  "current_version": "3.2.1",
  "current_major": 3,
  "generations": {
    "0": {
      "file": "changelog/CHANGELOG-V0.md",
      "archived": true
    },
    "1": {
      "file": "changelog/CHANGELOG-V1.md",
      "archived": true
    },
    "2": {
      "file": "changelog/CHANGELOG-V2.md",
      "archived": true
    },
    "3": {
      "file": "CHANGELOG.md",
      "archived": false
    }
  }
}
```

Étendre les index existants plutôt que multiplier inutilement les fichiers JSON.

Ne pas stocker l'intégralité de l'historique des renommages Git dans un fichier JSON versionné.

---

# PARTIE C — MOTEUR CENTRAL DE MAINTENANCE DES RÉFÉRENCES

## 11. Architecture générale

Créer ou étendre un moteur central capable de vérifier, résoudre et réparer les références dans l'ensemble du projet.

Ce moteur ne doit pas être spécifique au changelog.

Il doit être utilisable par tous les modules DevBlueprint.

Distinguer les modes suivants :

| Mode | Utilisation principale |
|---|---|
| Changed | Réparation incrémentale des modifications actuelles |
| Commit | Réparation incrémentale à partir d'un commit existant |
| Move | Réparation explicite d'un déplacement ou renommage |
| Delete | Réparation explicite d'une suppression |
| Batch | Traitement groupé d'opérations explicites |
| All | Maintenance globale et historique |
| Check | Validation sans modification |

Tous ces modes doivent partager les mêmes composants internes de recherche, résolution, planification, réparation et validation.

Ne pas développer un moteur différent pour chaque commande.

La principale différence entre les modes doit être la manière dont les modifications et les références à traiter sont identifiées.

## 12. Périmètre des références

Rechercher les références dans l'ensemble des fichiers actuels du projet, et pas uniquement dans les fichiers Markdown.

Prendre notamment en charge :

- Markdown.
- Liens Markdown classiques et de référence.
- Liens relatifs.
- Ancres Markdown.
- Images et pièces jointes locales.
- Liens Obsidian.
- Références documentaires par identifiant.
- Front matters YAML.
- Fichiers YAML, JSON et TOML.
- README.
- Changelogs et archives.
- Configurations.
- Workflows CI/CD.
- Scripts.
- Tests.
- Code source.
- Templates.
- Skills.
- Instructions des agents.
- Configurations VS Code.
- Références Git vers des fichiers et des commits.

Utiliser les parseurs, adaptateurs et schémas existants pour reconnaître les références.

Dans le code source, distinguer les véritables références de chemins des simples occurrences textuelles.

Ne pas remplacer arbitrairement toutes les occurrences du nom d'un fichier.

Lorsqu'une référence potentielle ne peut pas être corrigée de manière fiable, la signaler sans la modifier.

Protéger les exemples de code, chaînes historiques, commandes documentées et autres contenus dont la modification serait incorrecte.

Exclure par défaut :

- Les fichiers binaires non pertinents.
- Les dépendances installées.
- Les environnements virtuels.
- Les caches.
- Les répertoires Git.
- Les artefacts temporaires.
- Les fichiers générés non concernés.

Respecter les exclusions configurées par le projet.

Ne pas modifier de fichiers situés en dehors du périmètre autorisé.

## 13. Pipeline de réparation commun

Construire un pipeline commun composé des étapes suivantes :

1. Identifier l'origine des changements à traiter.
2. Détecter ou recevoir les opérations de création, modification, déplacement, renommage et suppression.
3. Normaliser ces opérations dans une représentation interne commune.
4. Identifier les anciens et nouveaux chemins.
5. Identifier les identifiants et ancres affectés.
6. Présélectionner les fichiers susceptibles de contenir des références concernées.
7. Analyser précisément ces références.
8. Déterminer leurs nouvelles destinations.
9. Vérifier les preuves et la validité des destinations.
10. Construire un plan de correction.
11. Appliquer les corrections certaines.
12. Actualiser les index documentaires concernés.
13. Vérifier les références corrigées.
14. Retourner un résultat synthétique.

Les modes `--changed`, `--commit`, `--move`, `--delete` et `--all` doivent réutiliser ce pipeline.

Ne pas imposer de base de données intermédiaire persistante pour transmettre les opérations entre les composants.

---

# PARTIE D — RÉPARATION INCRÉMENTALE DES MODIFICATIONS ACTUELLES

## 14. Mode principal : changed

Créer ou étendre la commande suivante :

```bash
blueprint docs links repair --changed --apply
```

Cette commande doit être le principal point d'entrée utilisé par les agents IA.

L'agent ne doit pas avoir à fournir manuellement chaque ancien et nouveau chemin.

Le programme doit analyser automatiquement les modifications intervenues depuis le dernier commit et déterminer les références susceptibles d'être affectées.

### Changements à détecter

- Fichiers renommés.
- Fichiers déplacés.
- Dossiers déplacés.
- Fichiers supprimés.
- Fichiers ajoutés.
- Fichiers modifiés.
- Titres Markdown renommés.
- Ancres modifiées.
- Identifiants documentaires modifiés.
- Changements indexés.
- Changements non indexés.
- Nouveaux fichiers non suivis.

Comparer l'état de référence Git avec l'état actuel du projet.

Utiliser les informations du diff Git, de l'index, du worktree et des métadonnées documentaires disponibles.

Prendre en compte les renommages vers des fichiers non encore suivis lorsque leur continuité peut être établie.

Ne pas effectuer une recherche exhaustive dans l'historique Git lorsque les modifications actuelles permettent déjà de résoudre les références.

## 15. Recherche des références affectées

Ne pas limiter la recherche aux seuls fichiers présents dans le diff Git.

Un fichier non modifié peut contenir une référence vers un fichier déplacé ou renommé.

Le moteur doit rechercher les références entrantes dans l'ensemble du projet actuel.

Il doit également recalculer les références sortantes des documents déplacés lorsque leur nouveau dossier modifie la résolution de leurs chemins relatifs.

Prendre en charge les références vers des fichiers déplacés simultanément.

Vérifier également les nouveaux liens introduits par les modifications actuelles.

Effectuer une seule recherche groupée pour l'ensemble des chemins et identifiants concernés.

## 16. Exemple de fonctionnement

Une IA réalise les opérations suivantes :

```text
Renomme :
docs/architecture.md
→ docs/architecture-generale.md

Déplace :
docs/guides/install.md
→ docs/guides/installation/install.md

Supprime :
docs/old-guide.md

Modifie :
docs/roadmap/M004/F010/M004-F010.md
```

L'IA ne doit pas appeler quatre commandes de réparation.

Elle continue son développement normalement, puis exécute une seule fois :

```bash
blueprint docs links repair --changed --apply
```

Le programme détecte et traite automatiquement les différentes opérations.

Si les modifications actuelles suffisent à résoudre les références, ne pas consulter SQLite ni l'historique Git ancien.

---

# PARTIE E — RÉPARATION À PARTIR D'UN COMMIT EXISTANT

## 17. Mode commit

Ajouter la possibilité de réparer les références affectées par un commit déjà réalisé.

Cette fonctionnalité doit notamment permettre de rattraper un oubli lorsqu'un agent ou un développeur a effectué un commit sans exécuter la réparation incrémentale.

### Dernier commit

```bash
blueprint docs links repair --commit HEAD --apply
```

### Commit précis

```bash
blueprint docs links repair --commit a1b2c3d --apply
```

### Prévisualisation

```bash
blueprint docs links repair --commit a1b2c3d --dry-run
```

### Vérification sans modification

```bash
blueprint docs links check --commit a1b2c3d
```

Accepter les références Git permettant de désigner un commit de manière non ambiguë, notamment les SHA complets, les SHA abrégés, HEAD et les tags résolvant vers un commit.

## 18. Réutilisation du moteur incrémental

Ne pas créer un deuxième moteur de réparation.

Les modes `--changed` et `--commit` doivent utiliser les mêmes algorithmes.

Seule la source des modifications à analyser doit être différente.

| Mode | État de référence | État comparé | Destination des corrections |
|---|---|---|---|
| changed | HEAD | Worktree et index actuels | Worktree actuel |
| commit | Parent du commit sélectionné | Commit sélectionné | Worktree actuel |
| move/delete | Opérations explicitement transmises | Destinations actuelles | Worktree actuel |
| all | Références actuelles et historique si nécessaire | État actuel | Worktree actuel |

Factoriser la récupération des changements afin que le moteur de réparation puisse recevoir une liste normalisée des opérations détectées, indépendamment de leur origine.

## 19. Analyse ciblée d'un commit

Lorsqu'un commit est fourni :

1. Résoudre et vérifier son identifiant.
2. Identifier son commit parent.
3. Comparer directement les deux états Git.
4. Détecter les changements introduits.
5. Construire les correspondances entre anciens et nouveaux chemins.
6. Identifier les ancres et identifiants affectés.
7. Rechercher les références concernées dans les fichiers actuels du projet.
8. Vérifier la validité actuelle des destinations.
9. Appliquer les corrections certaines.
10. Actualiser les index concernés.
11. Vérifier les références corrigées.
12. Retourner un résultat synthétique.

Détecter les mêmes catégories de changements que dans le mode `--changed`.

Utiliser directement les différences entre le commit sélectionné et son parent.

Ne pas parcourir individuellement tous les commits précédents.

Ne pas consulter SQLite lorsque les informations disponibles suffisent.

## 20. Exemple de rattrapage après commit

Historique Git :

```text
Commit A
│
├── docs/architecture.md
├── docs/guide.md
│
▼
Commit B
│
├── docs/architecture-generale.md
├── docs/guide.md
│
▼
Commit C — HEAD
```

Le commit B a renommé `docs/architecture.md` en `docs/architecture-generale.md`, mais les références n'ont pas été actualisées.

L'utilisateur exécute :

```bash
blueprint docs links repair --commit B --apply
```

Le programme compare les états des commits A et B et détecte le renommage.

Il recherche ensuite, dans les fichiers actuels du projet, les références vers :

```text
docs/architecture.md
```

Puis les actualise vers :

```text
docs/architecture-generale.md
```

Il ne doit pas avoir besoin de parcourir les commits antérieurs à A.

## 21. Gestion des commits anciens

Un commit sélectionné peut être antérieur de plusieurs commits à HEAD.

Exemple :

```text
Commit A : création de guide.md
Commit B : guide.md → guide-installation.md
Commit C : guide-installation.md → installation.md
Commit D : HEAD
```

Si l'utilisateur demande une réparation à partir du commit B, ne pas générer de référence vers `guide-installation.md` si ce fichier n'existe plus ou correspond désormais à un autre document.

Vérifier systématiquement les destinations dans l'état actuel du projet.

Si nécessaire :

- Comparer directement les états du commit sélectionné et de HEAD.
- Examiner les modifications locales.
- Consulter les identifiants documentaires.
- Consulter les métadonnées existantes.
- Utiliser les correspondances explicites déjà connues.

Déterminer si la destination actuelle est devenue :

```text
installation.md
```

Ne pas effectuer de parcours exhaustif de l'historique Git dans le mode `--commit`.

Si la continuité du document ne peut pas être établie avec les informations ciblées, signaler le problème et proposer le mode `--all`.

Ne pas lancer automatiquement une réparation globale coûteuse.

Ne jamais remplacer une référence correcte et actuelle par une référence historique obsolète.

Prendre également en compte les fichiers sources qui auraient eux-mêmes été déplacés depuis le commit sélectionné.

Lorsque le contexte historique nécessaire à la réparation de leurs chemins relatifs ne peut pas être établi, signaler l'ambiguïté.

## 22. Gestion des commits de merge

Prendre en charge les commits possédant plusieurs parents.

Par défaut, comparer le commit de merge avec son premier parent, conformément au fonctionnement du journal Git de DevBlueprint.

Permettre de sélectionner explicitement un autre parent lorsque nécessaire.

Exemple :

```bash
blueprint docs links repair --commit HEAD --parent 2 --apply
```

Ne pas analyser plusieurs fois les mêmes modifications.

Vérifier que le parent demandé existe.

Prendre également en charge le premier commit du dépôt en utilisant un état de référence vide.

Si le parent nécessaire n'est pas disponible, notamment dans un clone superficiel, retourner une erreur explicite.

Ne pas télécharger automatiquement l'intégralité de l'historique Git.

Par défaut, vérifier que le commit sélectionné appartient à l'historique accessible de HEAD afin d'éviter d'appliquer les déplacements d'une autre branche au mauvais projet.

## 23. Préservation de l'état Git

Le mode `--commit` doit toujours appliquer les corrections dans le worktree actuel.

Ne jamais :

- Restaurer automatiquement un ancien commit.
- Changer de branche.
- Réinitialiser le dépôt.
- Réécrire l'historique Git.
- Modifier le commit sélectionné.
- Effectuer automatiquement un amend.
- Créer automatiquement un nouveau commit.
- Modifier silencieusement l'index Git.

Les réparations doivent constituer des modifications locales pouvant être intégrées à un nouveau commit.

Préserver les modifications non commitées et indexées.

La commande doit être idempotente.

Son exécution répétée sur un même commit ne doit pas produire de nouvelles modifications lorsque toutes les références sont déjà correctes.

## 24. Résultat du mode commit

Retourner un résultat compact.

Exemple :

```json
{
  "status": "success",
  "commit": "a1b2c3d",
  "parent": "f4e5d6c",
  "changes_detected": 8,
  "files_updated": 5,
  "links_repaired": 17,
  "unresolved": 0
}
```

Signaler les fichiers modifiés afin que l'agent puisse les intégrer correctement à un nouveau commit.

Ne pas retourner systématiquement le diff Git complet ni l'ensemble des références analysées.

---

# PARTIE F — RÉPARATIONS EXPLICITES FACULTATIVES

## 25. Renommage ou déplacement explicite

Conserver une commande permettant de transmettre directement une opération au moteur.

```bash
blueprint docs links repair --move "<ancien-chemin>" "<nouveau-chemin>" --apply
```

Un renommage et un déplacement doivent utiliser le même mécanisme interne.

Le programme doit :

- Vérifier les chemins transmis.
- Vérifier la nouvelle destination.
- Rechercher les références vers l'ancien chemin dans les fichiers actuels.
- Actualiser les chemins relatifs.
- Actualiser les intitulés générés.
- Préserver les ancres valides.
- Recalculer les liens sortants du document déplacé.
- Vérifier les corrections.

Ne pas consulter l'historique Git ni SQLite lorsque les informations transmises suffisent à établir la correction.

Cette commande doit rester facultative pour les agents IA.

Ne pas imposer son utilisation après chaque déplacement ou renommage.

## 26. Suppression explicite

```bash
blueprint docs links repair --delete "<ancien-chemin>" --apply
```

Rechercher les références vers le fichier supprimé.

Permettre également d'indiquer explicitement un fichier de remplacement :

```bash
blueprint docs links repair --delete "<ancien-chemin>" --replacement "<nouveau-chemin>" --apply
```

Vérifier la validité du remplacement avant de modifier les références.

En l'absence de remplacement, appliquer les règles de conservation des références historiques.

Ne jamais supprimer arbitrairement une référence ou une preuve de traçabilité.

## 27. Déplacement de dossier

Prendre également en charge les déplacements de dossiers complets.

```bash
blueprint docs links repair --move "docs/old/" "docs/new/" --apply
```

Calculer automatiquement les correspondances entre les fichiers contenus dans les dossiers concernés.

Utiliser des comparaisons de chemins correctes afin de ne pas confondre des dossiers portant des noms similaires.

Rechercher les références entrantes et recalculer les références sortantes des documents déplacés.

## 28. Opérations groupées

Permettre de transmettre plusieurs opérations dans une seule commande ou un document JSON temporaire.

Exemple :

```json
{
  "operations": [
    {
      "type": "move",
      "from": "docs/architecture.md",
      "to": "docs/architecture-generale.md"
    },
    {
      "type": "move",
      "from": "docs/old/",
      "to": "docs/new/"
    },
    {
      "type": "delete",
      "path": "docs/obsolete.md"
    }
  ]
}
```

Ne pas imposer la conservation de ce fichier dans le dépôt.

Mutualiser les recherches et éviter de parcourir l'ensemble du projet séparément pour chaque opération.

Résoudre les chaînes de déplacements, les opérations successives et les collisions de chemins avant d'appliquer les corrections.

---

# PARTIE G — RÉPARATION GLOBALE ET HISTORIQUE

## 29. Mode all

Conserver une commande de maintenance complète :

```bash
blueprint docs links repair --all --apply
```

Cette commande doit vérifier l'ensemble des références reconnues dans le projet, indépendamment des changements actuellement présents.

Elle doit notamment permettre de réparer des liens cassés depuis plusieurs commits, mois ou versions.

Utiliser progressivement :

1. Les destinations actuelles.
2. Les identifiants documentaires.
3. Les correspondances explicites déjà connues.
4. Les changements actuels.
5. Le cache local, s'il existe.
6. L'historique Git.

Ne consulter l'historique Git ancien que lorsque les méthodes plus simples ne permettent pas de résoudre une référence.

Ne pas effectuer automatiquement une réparation globale avant chaque commit.

Réserver ce mode aux opérations de maintenance générale, aux audits, aux migrations et aux demandes explicites.

## 30. Résolution historique à partir de Git

Lorsqu'un lien cassé ne peut pas être résolu à partir des fichiers et des changements actuels, rechercher son historique Git.

Exemple :

```text
Commit A :
docs/design/git-standard.md

Commit B :
docs/design/DES-105-git-standard.md

Commit C :
docs/architecture/DES-105-gestion-git.md
```

Une référence vers le premier chemin doit pouvoir être actualisée vers le troisième chemin si la continuité du document est établie.

Le moteur doit prendre en charge :

- Les renommages successifs.
- Les déplacements successifs.
- Les suppressions.
- Les fichiers archivés.
- Les changements intervenus dans des merges.
- Les chemins réutilisés.
- Les modifications importantes du contenu.

Utiliser les mécanismes de détection des renommages de Git ainsi que les identifiants documentaires et les preuves de provenance disponibles.

Ne pas considérer une simple similarité de nom ou de contenu comme une preuve suffisante lorsqu'il existe une ambiguïté.

Un chemin existant ne garantit pas que le fichier correspond toujours au document initialement référencé.

Lorsque l'identité attendue est connue, vérifier également cette identité.

Si les preuves disponibles ne permettent pas de déterminer une destination fiable, conserver la référence et signaler le problème.

## 31. Gestion des suppressions

Ne jamais supprimer automatiquement une référence historique simplement parce que sa destination a disparu.

| Situation | Comportement |
|---|---|
| Fichier renommé | Actualiser le lien |
| Fichier déplacé | Actualiser le chemin |
| Plusieurs renommages | Retrouver la destination finale |
| Fichier archivé | Pointer vers l'archive |
| Fichier remplacé | Pointer vers le remplaçant si la succession est attestée |
| Fichier supprimé | Rechercher sa dernière version disponible dans Git |
| Fichier divisé | Signaler les destinations possibles |
| Historique incomplet | Signaler le manque de preuves |
| Destination ambiguë | Ne pas effectuer de correction arbitraire |

Pour un fichier définitivement supprimé, permettre de générer une référence documentaire vers une révision historique du dépôt.

Utiliser un SHA dans lequel le fichier existe réellement, et non le commit de suppression.

Déterminer le format des liens historiques à partir de la configuration réelle du dépôt et de son hébergeur Git.

Si le fichier supprimé n'a jamais été commité et qu'aucune archive ou correspondance fiable n'existe, signaler l'impossibilité de retrouver sa destination.

Ne pas inventer de lien historique.

Préserver les références Git explicitement destinées à une ancienne révision.

### Cas particulier du code source

Ne jamais remplacer une référence fonctionnelle nécessaire à l'exécution du programme par une URL Git historique.

Par exemple :

```python
config_path = "config/settings.yml"
```

Si ce fichier est supprimé sans remplacement, signaler une référence fonctionnelle cassée.

Les archives Git sont principalement destinées à préserver la traçabilité documentaire, et non à remplacer les dépendances d'exécution.

## 32. Gestion des ancres

Vérifier les fragments des liens documentaires.

Exemple :

```markdown
[Installation](guide.md#installation)
```

Si le titre `Installation` devient `Installation du socle`, rechercher les éléments permettant d'établir la correspondance avec sa nouvelle ancre.

Privilégier les modifications actuelles et le diff Git avant de consulter l'historique ancien.

Prendre en charge :

- Les titres renommés.
- Les titres homonymes.
- Les ancres explicites.
- Les conventions Markdown utilisées par le projet.
- Les ancres Obsidian.
- Les anciennes ancres de version du changelog.

Corriger automatiquement une ancre uniquement si sa nouvelle destination est suffisamment établie.

Ne pas supprimer silencieusement une ancre cassée pour rediriger le lecteur vers le début du document.

## 33. Protection des documents historiques

Identifier les documents qui doivent rester immuables, notamment :

- Les prompts originaux dont l'intégrité doit être préservée.
- Les archives historiques protégées.
- Les rapports d'audit associés à une empreinte.
- Les preuves de publication.
- Les documents dont le contenu exact constitue une preuve.

Ne pas modifier silencieusement ces fichiers.

Si un lien contenu dans un document protégé devient obsolète, conserver le contenu original et enregistrer, lorsque cela est possible, sa résolution dans les mécanismes documentaires existants.

Distinguer les changelogs générés, dont la présentation et les chemins peuvent évoluer, des documents historiques dont les octets doivent rester identiques.

Ne pas désactiver les contrôles d'intégrité afin de permettre une réparation.

---

# PARTIE H — PERFORMANCES ET STOCKAGE

## 34. Ne pas imposer de base de données des références

Le fonctionnement normal du moteur doit reposer principalement sur :

- Les fichiers actuels du projet.
- Les modifications détectées par Git.
- Les métadonnées documentaires existantes.
- Les recherches textuelles rapides.
- Les parseurs des formats reconnus.

Ne pas rendre obligatoire la création d'une base de données contenant toutes les références du projet.

Pour une réparation incrémentale, explicite ou à partir d'un commit, rechercher directement les références dans les fichiers actuels lorsque cette méthode suffit.

Réutiliser les index documentaires existants lorsqu'ils sont disponibles et pertinents.

Ne pas imposer leur utilisation pour les opérations simples.

## 35. Cache historique SQLite facultatif

Ne pas créer de fichier JSON versionné contenant l'intégralité de l'historique des fichiers.

Git doit rester la source de vérité historique.

Mettre en place, uniquement lorsque cela apporte un bénéfice, un cache SQLite local, facultatif et reconstructible, en utilisant la bibliothèque standard Python.

Emplacement indicatif :

```text
.blueprint/cache/documentation.sqlite
```

Réutiliser les conventions de cache existantes si elles sont adaptées.

Le cache doit être exclu de Git et ne doit pas être distribué comme une donnée métier par Copier.

### Principes

- Ne créer le cache que lorsqu'il devient utile.
- Ne pas indexer systématiquement tout l'historique Git.
- Ne pas enregistrer systématiquement chaque renommage.
- Mettre en cache principalement les recherches historiques coûteuses.
- Mutualiser les recherches concernant plusieurs références vers le même fichier.
- Ne pas charger l'intégralité du cache en mémoire.
- Permettre une reconstruction complète facultative.
- Prévoir une limite de taille ou une politique de nettoyage configurable.

Un projet contenant plusieurs dizaines de milliers de commits mais aucun lien cassé ne doit pas nécessiter une analyse exhaustive de son historique.

Les réparations `--changed`, `--commit`, `--move` et `--delete` doivent fonctionner sans SQLite lorsque les informations disponibles suffisent.

### Validité du cache

Prendre en charge :

- Les nouveaux commits.
- Les merges.
- Les changements de branche.
- Les rebases.
- Les resets.
- Les clones superficiels.
- Les worktrees parallèles.
- Les exécutions concurrentes.
- Les caches corrompus ou supprimés.

Isoler les données dépendantes de la branche et du worktree.

Ne pas réutiliser aveuglément une résolution entre deux historiques divergents.

Le cache doit pouvoir être supprimé sans aucune perte de données métier.

Les résolutions manuelles d'ambiguïtés devant être conservées par les membres du projet peuvent être enregistrées dans la configuration documentaire versionnée existante.

## 36. Optimisation des recherches

Optimiser particulièrement les commandes `--changed` et `--commit`.

Privilégier :

- Un seul parcours du projet pour plusieurs chemins concernés.
- Les recherches textuelles rapides pour identifier les fichiers candidats.
- L'analyse structurée uniquement lorsque nécessaire.
- La mutualisation des appels Git.
- La réutilisation des résultats au sein d'une même exécution.
- Les traitements groupés.
- Les écritures limitées aux fichiers réellement concernés.
- La parallélisation lorsque son bénéfice est mesurable.

La présélection textuelle ne doit pas ignorer les références utilisant des chemins relatifs, des identifiants documentaires, des encodages ou des formes équivalentes reconnues.

Ne pas lancer une recherche complète pour chaque fichier renommé.

Ne pas imposer de nouvelle dépendance lourde lorsque les outils et bibliothèques existants suffisent.

Ne pas introduire de service permanent, de serveur de base de données ou de processus résident pour cette fonctionnalité.

## 37. Exécution en arrière-plan

Permettre l'exécution des réparations en arrière-plan lorsque l'environnement de développement le permet.

Cela doit rester une possibilité et non une obligation imposée aux agents.

L'agent peut poursuivre une tâche indépendante pendant une réparation, à condition de ne pas utiliser des résultats documentaires encore en cours de modification.

Si plusieurs réparations sont demandées simultanément :

- Mutualiser les recherches lorsque cela est possible.
- Éviter les écritures concurrentes sur un même fichier.
- Détecter les modifications intervenues pendant l'analyse.
- Recalculer les corrections devenues obsolètes.
- Préserver les changements réalisés simultanément par les agents ou les utilisateurs.

Prévoir un mécanisme léger permettant de connaître l'état d'une réparation.

Toute réparation encore en cours doit être terminée avant la validation finale du commit.

Ne pas demander aux agents d'interroger continuellement l'état d'une opération en arrière-plan.

---

# PARTIE I — COMMANDES CLI

## 38. Commandes de réparation

Étendre la CLI existante de DevBlueprint pour proposer des opérations équivalentes aux commandes suivantes.

Les noms sont à adapter aux conventions réelles du projet.

### Réparation incrémentale standard

```bash
blueprint docs links repair --changed --apply
```

### Prévisualisation des modifications actuelles

```bash
blueprint docs links repair --changed --dry-run
```

### Réparation du dernier commit

```bash
blueprint docs links repair --commit HEAD --apply
```

### Réparation d'un commit précis

```bash
blueprint docs links repair --commit "<SHA>" --apply
```

### Prévisualisation d'un commit

```bash
blueprint docs links repair --commit "<SHA>" --dry-run
```

### Réparation d'un merge avec sélection du parent

```bash
blueprint docs links repair --commit "<SHA>" --parent 2 --apply
```

### Réparation globale

```bash
blueprint docs links repair --all --apply
```

### Prévisualisation globale

```bash
blueprint docs links repair --all --dry-run
```

### Réparation explicite après déplacement

```bash
blueprint docs links repair --move "<old>" "<new>" --apply
```

### Réparation explicite après suppression

```bash
blueprint docs links repair --delete "<path>" --apply
```

### Réparation avec remplacement explicite

```bash
blueprint docs links repair --delete "<old>" --replacement "<new>" --apply
```

### Réparation groupée

```bash
blueprint docs links repair --batch "<operations.json>" --apply
```

### Analyse historique approfondie

```bash
blueprint docs links repair --all --full --dry-run
```

## 39. Commandes de vérification

### Vérification globale

```bash
blueprint docs links check
```

### Vérification des modifications actuelles

```bash
blueprint docs links check --changed
```

### Vérification des références affectées par un commit

```bash
blueprint docs links check --commit "<SHA>"
```

### Vérification des liens externes

```bash
blueprint docs links check --external
```

### Consultation de l'historique d'un document

```bash
blueprint docs links history "<path>"
```

## 40. Gestion du cache

```bash
blueprint docs links cache status
blueprint docs links cache clear
blueprint docs links cache rebuild
```

### Fonctionnement sans cache

```bash
blueprint docs links repair --all --apply --no-cache
```

## 41. Règles communes des commandes

- Rendre les modes principaux mutuellement exclusifs.
- Autoriser les combinaisons d'options uniquement lorsqu'elles ont un sens.
- Toute opération de réparation sans autorisation explicite d'écriture doit rester non destructive.
- Le fonctionnement normal doit pouvoir être réalisé hors ligne.
- La vérification des liens Internet doit rester facultative.
- Ne pas modifier automatiquement les branches ou l'historique Git.
- Prévoir des codes de sortie cohérents permettant de distinguer un succès, des références non résolues et une erreur d'exécution.
- Fournir une aide claire.
- Permettre des sorties structurées avec une option `--json`.
- Permettre des rapports détaillés uniquement sur demande.

---

# PARTIE J — OPTIMISATION POUR LES AGENTS IA

## 42. Sorties compactes

Le résultat par défaut doit être particulièrement compact.

### Exemple de succès

```json
{
  "status": "success",
  "changes_detected": 12,
  "files_updated": 8,
  "links_repaired": 24,
  "unresolved": 0
}
```

### Exemple sans modification nécessaire

```json
{
  "status": "success",
  "links_repaired": 0,
  "unresolved": 0
}
```

### Exemple de résultat partiel

```json
{
  "status": "partial",
  "files_updated": 8,
  "links_repaired": 24,
  "ambiguous": 1,
  "unresolved": 1
}
```

Le programme doit permettre de retrouver les fichiers modifiés afin de les inclure correctement dans le commit.

Retourner leur liste de manière compacte ou fournir un rapport ciblé lorsque leur nombre est important.

Ne pas retourner systématiquement :

- La liste de tous les liens vérifiés.
- Les fichiers analysés qui n'ont pas nécessité de correction.
- Le changelog complet.
- L'intégralité des documents concernés.
- Le diff Git complet.
- L'historique Git complet.
- Le contenu du cache.
- Les détails internes de l'algorithme.

Lorsque des problèmes subsistent, retourner uniquement les informations nécessaires à leur résolution :

- Fichier source.
- Position de la référence.
- Destination actuelle.
- Destinations candidates.
- Preuves disponibles.
- Motif de l'ambiguïté.
- Action recommandée.

Prévoir des sorties détaillées et des rapports complets uniquement sur demande.

Les rapports volumineux doivent être placés dans les emplacements temporaires ou de cache existants.

## 43. Skill commune documentation-links

Créer ou étendre une Skill commune dédiée à la maintenance des références.

Nom recommandé :

```text
documentation-links
```

Si une Skill existante couvre déjà ce périmètre, l'étendre plutôt que créer une Skill redondante.

Distribuer cette Skill via les mécanismes existants de DevBlueprint, notamment pour Codex et Hermes.

La Skill doit rester courte, ciblée et optimisée pour la consommation de tokens.

Elle ne doit contenir aucun algorithme complexe de réparation : ces opérations appartiennent au moteur Python.

### Comportement standard des agents

Les agents doivent réaliser normalement leurs tâches de développement.

Ils ne doivent pas appeler une commande de réparation après chaque fichier renommé, déplacé ou supprimé.

Lorsqu'un agent termine ses modifications et prépare un commit, il doit simplement exécuter :

```bash
blueprint docs links repair --changed --apply
```

Le programme se charge de détecter automatiquement les opérations effectuées.

L'agent peut également utiliser cette commande lors d'une étape intermédiaire importante si les références corrigées sont nécessaires à la poursuite du développement.

Ne pas imposer d'appels intermédiaires lorsqu'ils ne sont pas nécessaires.

### Rattrapage après commit

Si l'agent constate qu'un commit a déjà été réalisé sans réparation préalable, utiliser :

```bash
blueprint docs links repair --commit HEAD --apply
```

Si le commit concerné est plus ancien :

```bash
blueprint docs links repair --commit "<SHA>" --apply
```

Ne pas lancer une réparation globale lorsqu'un commit précis suffit.

### Utilisation des autres modes

Les commandes `--move` et `--delete` doivent rester disponibles, mais leur utilisation doit être exceptionnelle pour les agents.

La commande `--all` doit être réservée aux audits, aux migrations, à la maintenance générale ou aux problèmes historiques ne pouvant pas être résolus avec les modes ciblés.

### Interprétation du résultat

- En cas de succès, poursuivre directement le workflow de développement ou de commit.
- Ne pas lancer une deuxième vérification identique si la réparation a déjà réalisé la validation attendue.
- En cas d'ambiguïté, analyser uniquement les références non résolues.
- En cas d'erreur, traiter uniquement les informations nécessaires.
- Ne pas inventer de destination.
- Ne pas contourner les protections des documents historiques.
- Ne pas effectuer manuellement les recherches Git déjà prises en charge par le programme.

## 44. Exemple indicatif du contenu de la Skill

```markdown
---
name: documentation-links
description: Maintain DevBlueprint references before
  commits, repair references affected by existing
  commits, and perform targeted or historical
  documentation maintenance using the deterministic
  link repair engine.
---

# Documentation links

## Normal workflow

Before preparing a commit, run:

blueprint docs links repair --changed --apply

Do not run link repair after every individual file
rename, move or deletion.

The command detects current changes, repairs
affected references and validates the results.

On success, continue the normal commit workflow.

## Forgotten repair

If the affected changes were already committed, run:

blueprint docs links repair --commit HEAD --apply

Use a specific commit reference when necessary.

Do not rewrite Git history.

## Other operations

Use explicit move/delete repair only when required.

Use global repair for audits or historical issues
that cannot be resolved by targeted commands.

Review only unresolved or ambiguous references.

Never guess a destination.

Never modify protected historical evidence.

Do not load complete changelogs, Git history
or caches.
```

Adapter le contenu final de la Skill aux véritables commandes implémentées.

Mettre également à jour les instructions globales des agents, les Skills relatives à Git et les workflows concernés.

Ne pas simplement distribuer une Skill sans l'intégrer au cycle de développement.

---

# PARTIE K — INTÉGRATION AU CYCLE DE DÉVELOPPEMENT

## 45. Préparation des commits

Intégrer la réparation incrémentale au workflow standard de préparation des commits DevBlueprint.

Ordre attendu :

1. Terminer les modifications fonctionnelles.
2. Attendre la fin des éventuelles réparations en arrière-plan.
3. Exécuter `blueprint docs links repair --changed --apply`.
4. Examiner uniquement les corrections et problèmes nécessitant une attention.
5. Préparer les fichiers à inclure dans le commit.
6. Générer ou actualiser les informations du changelog selon le workflow existant.
7. Exécuter les validations habituelles sur l'état réellement destiné au commit.
8. Réaliser le commit.

Ne pas répéter inutilement la réparation lorsque les fichiers et les références n'ont pas changé depuis son dernier résultat valide.

Si la génération du changelog ou une autre opération introduit ensuite de nouvelles références, vérifier également ces références avant le commit.

### Optimisation importante

Si DevBlueprint possède déjà une commande ou un programme de préparation des commits, intégrer directement l'appel au moteur de réparation dans ce composant lorsque cela est possible.

Dans ce cas, l'agent ne devrait même plus avoir besoin d'appeler séparément la commande de réparation.

Le programme doit enchaîner les opérations nécessaires et retourner un résultat global compact.

## 46. Gestion des commits partiels

Ne pas ajouter automatiquement à l'index Git les modifications locales sans rapport avec le commit.

Prendre en charge :

- Les commits partiels.
- Les fichiers contenant simultanément des modifications indexées et non indexées.
- Les modifications provenant d'autres agents.
- Les changements locaux indépendants.

Les hooks Git doivent vérifier que les références de l'état réellement destiné au commit sont cohérentes.

Une référence vers un fichier présent uniquement dans le worktree ne doit pas être considérée comme valide pour un commit si ce fichier n'est pas inclus dans son état Git.

Privilégier des hooks de validation en lecture seule et effectuer les réparations dans les workflows autorisés à modifier les fichiers.

Ne pas modifier silencieusement l'index Git.

## 47. Intégration aux autres workflows

| Événement | Action |
|---|---|
| Développement courant | Aucune réparation obligatoire après chaque fichier |
| Étape intermédiaire importante | Réparation incrémentale si nécessaire |
| Préparation du commit | Réparation incrémentale |
| Oubli après commit | Réparation ciblée à partir du commit |
| Hook Git | Validation en lecture seule |
| Merge | Actualisation des références affectées |
| Push ou pull request | Validation selon les règles CI existantes |
| Changement de version majeure | Archivage et recalcul des références |
| Mise à jour Copier | Vérification des références concernées |
| Audit documentaire | Vérification globale |
| Maintenance historique | Réparation globale explicite |

Réutiliser les validateurs Markdown et de liens déjà intégrés au projet lorsqu'ils sont adaptés.

Ne pas désactiver les vérifications existantes pour contourner des erreurs historiques.

## 48. Intégration VS Code

Ajouter ou compléter les tâches VS Code distribuées par DevBlueprint pour permettre :

- Réparation incrémentale.
- Réparation du dernier commit.
- Réparation à partir d'un commit sélectionné.
- Réparation globale.
- Prévisualisation des corrections.
- Vérification documentaire globale.
- Vérification documentaire ciblée.
- Consultation de l'état du cache.
- Nettoyage du cache.

Respecter les tâches et personnalisations existantes des projets enfants.

---

# PARTIE L — SÉCURITÉ ET INTÉGRITÉ

## 49. Sécurité des opérations

Les opérations doivent être :

- Déterministes.
- Idempotentes.
- Prévisualisables.
- Reproductibles.
- Non destructives en cas d'incertitude.
- Compatibles Windows et Linux.
- Compatibles avec les worktrees et les environnements Docker.

Préparer et valider un plan de modification avant les écritures.

Vérifier que les fichiers n'ont pas changé entre la préparation du plan et son application.

Utiliser des écritures atomiques lorsque cela est possible.

Prévoir un mécanisme de récupération en cas d'échec partiel d'une opération portant sur plusieurs fichiers.

Préserver les encodages et les fins de ligne.

Prendre en compte les différences de sensibilité à la casse entre les systèmes de fichiers.

Ne pas écraser les modifications locales non liées à l'opération.

Ne pas modifier les fichiers protégés.

Ne pas suivre de liens symboliques permettant d'écrire en dehors du périmètre autorisé.

Ne pas créer automatiquement de commits, de tags ou de publications lors d'une simple réparation documentaire.

En cas de correction incertaine, privilégier la conservation du contenu et le signalement du problème.

## 50. Gestion des références ambiguës

Une référence ne doit être corrigée automatiquement que lorsque sa destination est suffisamment établie.

En cas d'ambiguïté :

- Conserver la référence actuelle.
- Retourner les destinations candidates.
- Fournir les éléments de preuve disponibles.
- Expliquer brièvement le motif de l'ambiguïté.
- Permettre une résolution explicite.
- Réutiliser les résolutions manuelles versionnées lorsqu'elles sont toujours valides.

Ne pas obliger l'IA à relire l'ensemble du projet pour résoudre un seul problème.

Ne jamais masquer une référence non résolue afin de retourner artificiellement un succès.

---

# PARTIE M — MIGRATION ET COMPATIBILITÉ

## 51. Migration de l'existant

Fournir une migration permettant de faire évoluer les projets DevBlueprint existants.

La migration doit notamment :

1. Inventorier les entrées historiques.
2. Identifier les versions majeures.
3. Préparer les fichiers d'archive nécessaires.
4. Supprimer les sommaires Markdown des versions.
5. Conserver la présentation chronologique actuelle.
6. Normaliser les intitulés des références générées.
7. Corriger les catégories documentaires.
8. Recalculer les chemins relatifs.
9. Actualiser les liens entre versions.
10. Rechercher les références vers les sections déplacées du changelog.
11. Vérifier et réparer les liens historiques.
12. Actualiser les index et registres concernés.
13. Vérifier l'intégrité finale.

Dans le projet DevBlueprint actuel, si la version majeure déclarée est toujours la V1, archiver les changements appartenant à la V0 dans :

```text
changelog/CHANGELOG-V0.md
```

Conserver uniquement les changements appartenant à la V1 dans le fichier principal.

Préserver les éventuelles archives éditoriales et leur association aux versions historiques.

Vérifier avant et après migration :

- Le nombre de commits enregistrés.
- Les SHA.
- Les modifications sémantiques.
- Les références.
- Les preuves de provenance.
- Les résumés de version.
- Les informations de migration.
- Les statuts de qualification et de publication.

La migration ne doit perdre aucune information ni créer de doublons.

Fournir une prévisualisation et garantir l'idempotence de la migration.

## 52. Compatibilité avec les merges et Copier

Vérifier que le nouveau fonctionnement reste compatible avec :

- Le développement sur plusieurs branches.
- La consolidation des changelogs lors des merges.
- Les merges imbriqués.
- Les branches créées avant une transition majeure.
- Les références vers des commits de branches supprimées.
- Les projets enfants.
- La distribution par Copier.
- Les migrations depuis les anciennes versions du socle.
- Les worktrees parallèles.
- Les agents travaillant simultanément.

Éviter que plusieurs branches puissent archiver indépendamment les mêmes entrées et produire des doublons lors d'un merge.

La répartition entre changelog principal et archives doit être dérivée du registre canonique et de l'état Git pertinent.

Préserver les données et personnalisations propres aux projets enfants.

Ne pas distribuer les caches historiques locaux.

---

# PARTIE N — TESTS ET PERFORMANCES

## 53. Tests du changelog

Ajouter des tests couvrant :

- Normalisation des intitulés.
- Conservation des intitulés manuels.
- Catégorisation des prompts, audits et tests.
- Gestion des fichiers homonymes.
- Archivage d'une version majeure.
- Plusieurs transitions majeures successives.
- Conservation de l'ordre chronologique.
- Absence de regroupement des commits par version.
- Absence de sommaire des versions.
- Navigation dans un même fichier.
- Navigation entre deux archives.
- Navigation entre une archive et le fichier principal.
- Actualisation des références provenant des autres documents après archivage.
- Conservation des entrées historiques.
- Merges traversant une transition majeure.
- Migration idempotente.

## 54. Tests du mode changed

Couvrir :

- Détection automatique des fichiers renommés.
- Détection automatique des fichiers déplacés.
- Détection automatique des suppressions.
- Détection des modifications d'ancres.
- Changements indexés et non indexés.
- Nouveaux fichiers non suivis.
- Déplacements groupés.
- Déplacements de dossiers.
- Plusieurs opérations traitées en un seul appel.
- Références provenant de fichiers non modifiés.
- Recalcul des références sortantes.
- Réparation sans SQLite.
- Réparation sans recherche historique exhaustive.
- Réparation avant commit.
- Commits partiels.
- Préservation des modifications locales.
- Absence de correction lorsqu'aucune modification ne l'exige.

## 55. Tests du mode commit

Couvrir :

- Réparation du dernier commit.
- Réparation à partir d'un SHA complet.
- Réparation à partir d'un SHA abrégé.
- Réparation à partir d'un tag.
- Réparation d'un ancien commit.
- Fichiers renommés dans le commit sélectionné.
- Fichiers renommés de nouveau après le commit sélectionné.
- Fichiers déplacés après le commit sélectionné.
- Fichiers sources déplacés après le commit sélectionné.
- Fichiers supprimés dans le commit sélectionné.
- Modification des ancres.
- Références introduites ultérieurement.
- Références déjà correctes.
- Références provenant de fichiers non modifiés par le commit.
- Réutilisation d'anciens chemins.
- Commits de merge.
- Sélection explicite d'un parent.
- Premier commit du dépôt.
- Commit inexistant.
- Commit ambigu.
- Parent inexistant.
- Clone superficiel.
- Commit appartenant à une autre branche.
- Préservation des changements locaux.
- Absence de réécriture de l'historique Git.
- Absence de modification silencieuse de l'index Git.
- Exécution répétée idempotente.
- Fonctionnement sans SQLite.
- Absence de parcours exhaustif des commits.

Vérifier que le mode `--commit` ne déclenche pas automatiquement une réparation globale.

## 56. Tests des réparations explicites

Couvrir :

- Ancien et nouveau chemin explicites.
- Suppression explicite.
- Remplacement explicite.
- Déplacement de dossier.
- Opérations groupées.
- Chaînes de renommages.
- Collisions de chemins.
- Réparation sans cache historique.
- Absence de consultation Git historique lorsque les informations explicites suffisent.

## 57. Tests de la réparation globale

Couvrir :

- Plusieurs renommages successifs dans Git.
- Fichiers déplacés plusieurs commits auparavant.
- Fichiers supprimés.
- Archives Git valides.
- Fichiers remplacés.
- Réutilisation d'anciens chemins.
- Destinations ambiguës.
- Ancres historiques renommées.
- Historique Git incomplet.
- Clones superficiels.
- Merges.
- Documents protégés.

## 58. Tests des formats et de la sécurité

Couvrir :

- Liens Markdown et Obsidian.
- Références dans les fichiers structurés.
- Références dans les configurations et le code.
- Références dans les workflows.
- Protection des exemples de code.
- Chemins contenant des espaces et des caractères Unicode.
- Renommages modifiant uniquement la casse.
- Protection des fichiers situés en dehors du projet.
- Liens symboliques.
- Préservation des documents historiques.
- Modifications simultanées par plusieurs agents.
- Réparations en arrière-plan.
- Conflits d'écriture.
- Récupération après échec partiel.
- Préservation des encodages et fins de ligne.

## 59. Tests du cache

Couvrir :

- Fonctionnement sans cache.
- Création à la demande.
- Reconstruction après suppression.
- Cache corrompu.
- Actualisation incrémentale.
- Changement de branche.
- Rebase et reset.
- Worktrees parallèles.
- Accès concurrents.
- Mutualisation des recherches.
- Nettoyage du cache.
- Absence d'indexation historique exhaustive lorsqu'elle n'est pas nécessaire.

## 60. Tests de distribution

Couvrir :

- Installation d'un nouveau projet.
- Migration d'un projet existant.
- Préservation des personnalisations Copier.
- Distribution de la Skill.
- Intégration aux instructions des agents.
- Intégration au workflow de commit.
- Intégration aux tâches VS Code.
- Vérifications Windows et Linux.

Utiliser des dépôts Git de test réels et temporaires pour les scénarios historiques.

Ne pas se limiter à des tests simulant artificiellement les réponses de Git.

Réutiliser les mécanismes et environnements de tests existants de DevBlueprint.

## 61. Mesures de performances

Mesurer les performances du moteur sur plusieurs volumes représentatifs de documentation.

Comparer notamment :

- Réparation incrémentale sans cache.
- Réparation incrémentale avec cache lorsqu'il est utile.
- Réparation du dernier commit.
- Réparation d'un ancien commit.
- Réparation explicite d'un fichier.
- Réparation groupée de plusieurs fichiers.
- Réparation globale.
- Recherche historique à la demande.
- Réutilisation des résolutions historiques.

Mesurer lorsque possible :

- Durée d'exécution.
- Nombre de fichiers parcourus.
- Nombre de fichiers analysés en profondeur.
- Nombre d'appels Git.
- Nombre de comparaisons historiques.
- Nombre d'écritures.
- Consommation mémoire.
- Taille du cache.
- Volume des résultats retournés aux agents.

Vérifier explicitement qu'une réparation incrémentale disposant de toutes les informations nécessaires ne déclenche aucune recherche historique inutile.

Vérifier également que plusieurs renommages peuvent être traités sans répéter un parcours complet du projet pour chaque renommage.

Le coût du mode `--commit` ne doit pas dépendre inutilement de l'ancienneté du dépôt ou du nombre total de commits historiques.

Ne pas ajouter d'optimisations complexes sans bénéfice mesurable.

---

# PARTIE O — DOCUMENTATION ET LIVRAISON

## 62. Documentation et traçabilité du développement

Respecter le système documentaire natif de DevBlueprint.

Enregistrer au bon emplacement :

- Le prompt de développement.
- Les décisions techniques.
- Les fonctionnalités et sous-tâches concernées.
- Les résultats de tests.
- Les audits.
- Les éventuels problèmes rencontrés.
- Les procédures de migration.
- Les mesures de performances.

Mettre à jour :

- La roadmap.
- Les documents de conception.
- Les guides utilisateurs.
- La documentation CLI.
- Les Skills.
- Les instructions des agents.
- Les workflows Git.
- Les tâches VS Code.
- Les références d'architecture.

Respecter les conventions M/F/ST et les conventions de nommage des documents.

Mettre à jour le changelog en utilisant les mécanismes existants du projet.

Privilégier les opérations programmatiques pour la génération des entrées et des références.

## 63. Critères d'acceptation

Cette évolution sera considérée comme terminée lorsque :

### Changelog

- Les références générées utilisent les véritables noms de fichiers sans extension.
- Le changelog principal contient uniquement la version majeure actuelle.
- Les anciennes versions majeures possèdent leurs propres fichiers.
- Aucun sommaire de versions n'est généré dans les changelogs Markdown.
- Les commits conservent leur présentation chronologique actuelle.
- Les flèches entre versions fonctionnent, même entre plusieurs fichiers.
- Les anciens liens vers le changelog sont actualisés après archivage.

### Réparation incrémentale

- Les changements actuels sont détectés automatiquement.
- Les références entrantes et sortantes sont correctement actualisées.
- Les références peuvent être recherchées dans la documentation, les configurations et le code.
- Une seule commande permet à l'agent de traiter l'ensemble de ses changements avant le commit.
- L'agent n'a pas besoin de lancer une commande après chaque fichier renommé, déplacé ou supprimé.

### Réparation à partir d'un commit

- Il est possible de réparer les références affectées par le dernier commit.
- Il est possible de cibler un commit précis.
- Le programme compare directement le commit et son parent.
- Le programme recherche les références dans les fichiers actuels.
- Le programme n'a pas besoin de parcourir tout l'historique Git.
- Les commits anciens et les merges sont correctement pris en charge.
- Les destinations obsolètes ne sont pas réintroduites.
- Les modifications locales sont préservées.
- L'historique Git n'est jamais réécrit automatiquement.

### Réparation explicite et globale

- Les commandes explicites de déplacement et de suppression restent disponibles.
- Les opérations explicites peuvent être groupées.
- La réparation globale peut traiter les anciens liens cassés.
- Les renommages successifs peuvent être résolus à partir de Git.
- Les suppressions ne provoquent pas de perte silencieuse de traçabilité.
- Les destinations ambiguës ne sont jamais corrigées arbitrairement.

### Performances

- Aucun historique Git volumineux n'est dupliqué dans un JSON versionné.
- Le cache SQLite reste facultatif, local et reconstructible.
- Les réparations simples fonctionnent sans base de données historique.
- Les recherches sont mutualisées.
- Les agents reçoivent uniquement les résultats utiles.

### Intégration

- La Skill privilégie la réparation incrémentale.
- La Skill sait rattraper un oubli après commit.
- Le moteur est intégré au workflow de préparation des commits.
- Les hooks et la CI effectuent des validations non destructives.
- Les documents historiques protégés conservent leur intégrité.
- Les merges, Copier et les projets enfants restent compatibles.
- Les tests et validations obligatoires passent.

## 64. Rapport final

À la fin de l'implémentation, fournir un rapport synthétique indiquant :

- Les fonctionnalités implémentées.
- Les composants existants réutilisés.
- Les commandes CLI disponibles.
- La Skill créée ou modifiée.
- Les workflows modifiés.
- Les migrations effectuées.
- Le nombre de références corrigées.
- Les éventuelles références non résolues.
- Les résultats des tests.
- Les mesures de performances.
- Les limitations restantes.
- Les liens vers les documents, audits et rapports de tests.

Ne pas déclarer une fonctionnalité terminée si ses critères d'acceptation ne sont pas satisfaits.

---

# PRINCIPE FINAL

L'agent IA doit pouvoir développer normalement, modifier autant de fichiers que nécessaire, puis déclencher la maintenance de l'ensemble des références avec une seule commande :

```bash
blueprint docs links repair --changed --apply
```

S'il a oublié cette opération avant de commiter, il doit pouvoir utiliser :

```bash
blueprint docs links repair --commit HEAD --apply
```

Si le problème provient d'un ancien commit identifié :

```bash
blueprint docs links repair --commit "<SHA>" --apply
```

Si le problème ne peut pas être rattaché à un commit précis ou nécessite une recherche historique approfondie :

```bash
blueprint docs links repair --all --apply
```

DevBlueprint doit prendre en charge automatiquement la détection des changements, la recherche des références, leur réparation et leur validation.

Git doit rester la source de vérité historique. SQLite ne doit constituer qu'une optimisation facultative pour les recherches coûteuses.

Le moteur doit privilégier systématiquement la source d'information la plus simple, la plus rapide et la plus fiable permettant de résoudre le problème.

L'objectif final est de réduire simultanément la consommation de tokens, le nombre d'appels aux outils, le temps de développement, la duplication des données et les erreurs documentaires.