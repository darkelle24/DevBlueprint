---
status: draft
tags: []
relations: []
schema_version: 1
id: PRM-4F021A5EF061BB7D4C5671CD70C068EC72DBED9DD353554F9B3BCAABB676AE21
type: prompt
owner: PROJECT
title: Migration globale de la roadmap et traçabilité documentaire
summary: Migration globale de la roadmap et traçabilité documentaire
created_on: '2026-12-04'
sequence: 1
prompt_role: original
source_sha256: 8ed2fc8ee4de4777e43ce4b90c12260275efec89a0b02e99da09c5178759ef93
origin: user
scopes:
- M001-F006
- M002-F018
- M004-F010
- M007-F004
---

# DevBlueprint — Suppression définitive d'OpenSpec, migration globale de la roadmap et infrastructure de traçabilité documentaire

## 1. Constat

La précédente intervention n'a pas complètement répondu aux exigences.

OpenSpec est encore présent dans DevBlueprint, notamment sous la forme de son module, de ses composants, fichiers, dépendances ou références.

De plus, la nouvelle infrastructure documentaire de la roadmap semble avoir été appliquée uniquement à une partie du projet, alors qu'elle doit être généralisée à l'ensemble des jalons, fonctionnalités et sous-tâches.

Il ne s'agit pas d'ajouter un système documentaire supplémentaire, mais de remplacer intégralement l'ancien système par le nouveau.

Cette intervention doit également compléter la nouvelle infrastructure afin de conserver, identifier, organiser et relier l'ensemble des prompts, rapports de tests, audits, modifications et décisions associés au développement.

## 2. Objectifs obligatoires

- Supprimer complètement OpenSpec de DevBlueprint.
- Supprimer son module, ses dépendances et son intégration dans le socle.
- Migrer toutes les données documentaires pertinentes.
- Appliquer la nouvelle architecture à l'intégralité des jalons M, fonctionnalités F et sous-tâches.
- Généraliser la numérotation des identifiants sur trois chiffres.
- Mettre en place une convention de nommage documentaire explicite et hiérarchique.
- Mettre en place une infrastructure commune de gestion des prompts, tests et audits.
- Conserver l'historique de chaque type de document.
- Relier automatiquement les documents entre eux.
- Imposer aux agents l'enregistrement des prompts avant leur implémentation.
- Permettre le découpage des prompts concernant plusieurs fonctionnalités.
- Ne pas découper automatiquement les prompts au niveau des sous-tâches.
- Adapter l'ensemble des processus de développement.
- Adapter le moteur de changelog et les mécanismes de publication.
- Mettre à jour le template distribué aux projets enfants.
- Préserver les informations historiques disponibles.
- Préparer une future fonctionnalité indépendante de synthèse des prompts.
- Permettre l'exploitation ultérieure des données par des logiciels et interfaces web.
- Automatiser au maximum les opérations déterministes.

Cette intervention constitue une migration globale de DevBlueprint et non une démonstration limitée à quelques fonctionnalités.

## 3. Principes fondamentaux

Respecter les principes existants de DevBlueprint.

Toute opération pouvant être réalisée de manière fiable par un algorithme doit être effectuée par le programme plutôt que par une IA.

L'IA doit principalement intervenir pour les opérations nécessitant une compréhension sémantique, une réflexion, une analyse qualitative ou une prise de décision.

Ne pas demander à l'IA de réaliser manuellement des opérations de classement, de numérotation, de déplacement, de formatage ou de génération de liens pouvant être automatisées.

Ne pas créer plusieurs systèmes concurrents pour gérer les mêmes informations.

Réutiliser et compléter les composants existants avant d'en créer de nouveaux.

Ne pas effectuer de refactorisation sans rapport avec les objectifs de cette intervention.

Limiter la consommation de tokens et les informations transmises aux agents.

## 4. Audit préalable complet

Avant toute modification, analyser l'intégralité du dépôt.

Identifier notamment :

- Les fichiers et dossiers OpenSpec.
- Le module OpenSpec et son manifeste.
- Les dépendances directes et indirectes.
- Les scripts d'installation et de désinstallation.
- Les commandes CLI.
- Les configurations globales, locales et spécifiques aux projets.
- Les fichiers de verrouillage.
- Les templates Copier.
- Les mécanismes de distribution des modules.
- Les instructions destinées aux agents IA.
- Les Skills.
- Les prompts.
- Les workflows CI/CD.
- Les mécanismes de gestion des commits, merges et publications.
- Le moteur de changelog.
- Les mécanismes de tests et d'audit.
- La documentation.
- Les références et liens vers OpenSpec.
- Les anciennes conventions de nommage et de numérotation.
- Les composants de la nouvelle infrastructure qui ne sont pas encore généralisés.

Établir un inventaire exhaustif des jalons M, fonctionnalités F et sous-tâches existants.

Identifier les éléments déjà migrés, partiellement migrés et non migrés.

Identifier également les prompts, audits, résultats de tests et autres documents historiques susceptibles d'être intégrés à la nouvelle infrastructure.

Ne pas limiter l'analyse aux fichiers modifiés lors de la précédente intervention.

## 5. Suppression complète d'OpenSpec

Supprimer OpenSpec en tant que fonctionnalité, dépendance et module de DevBlueprint.

Cela comprend notamment, lorsqu'ils existent :

- Le dossier du module OpenSpec.
- Son manifeste.
- Ses scripts d'installation et de désinstallation spécifiques.
- Ses configurations.
- Ses dépendances.
- Ses commandes CLI.
- Ses templates.
- Ses instructions spécifiques.
- Ses Skills exclusivement destinés à OpenSpec.
- Ses entrées dans le catalogue des modules.
- Ses entrées dans les configurations et fichiers de verrouillage.
- Ses intégrations dans les workflows.
- Ses tests devenus obsolètes.
- Ses mécanismes de distribution dans les projets enfants.
- Ses références dans les processus de développement actifs.

Ne pas simplement désactiver le module.

Ne pas conserver OpenSpec comme solution alternative, optionnelle ou expérimentale.

Ne pas créer de couche de compatibilité permanente dépendant d'OpenSpec.

Les mécanismes de migration des anciennes versions de DevBlueprint peuvent néanmoins reconnaître les anciennes configurations OpenSpec afin de permettre leur suppression propre.

Avant de supprimer les anciens documents, vérifier que les informations pertinentes ont effectivement été migrées.

Les mentions historiques dans les anciens commits ou changelogs peuvent être conservées lorsqu'elles décrivent des événements ayant réellement eu lieu.

Elles ne doivent cependant plus constituer des dépendances ou des instructions actives.

Ne pas réécrire l'historique Git pour supprimer ces mentions.

## 6. Migration des données OpenSpec

Analyser chaque document OpenSpec existant afin de déterminer sa destination dans la nouvelle architecture.

Migrer notamment :

- Les propositions de changements.
- Les spécifications.
- Les documents de conception.
- Les listes de tâches.
- Les exigences fonctionnelles.
- Les critères d'acceptation.
- Les décisions techniques.
- Les informations relatives à la validation.
- Les documents archivés.
- Les relations entre changements.
- Les éventuels prompts, audits et rapports de tests.

Associer chaque document au M, F ou à la sous-tâche correspondante lorsque cette association peut être établie de manière fiable.

Fusionner les informations pertinentes avec les documents existants sans perdre leur contenu.

Détecter et traiter les doublons.

Si un document ne peut pas être associé avec certitude à un M ou à un F, le conserver dans un emplacement documentaire approprié et signaler cette exception dans le rapport de migration.

Ne pas supprimer une information simplement parce qu'elle ne correspond pas immédiatement à la nouvelle structure.

Conserver une table de correspondance entre les anciens chemins et les nouvelles destinations afin de permettre la correction automatique des liens.

Vérifier la préservation des données avant de supprimer définitivement les anciens fichiers.

## 7. Nouvelle convention de numérotation

Uniformiser la représentation des identifiants documentaires sur trois chiffres.

Utiliser notamment :

- `M001` à `M999` pour les jalons.
- `F001` à `F999` pour les fonctionnalités.
- `ST001` à `ST999` pour les sous-tâches.
- `P001` à `P999` pour les prompts.
- `T001` à `T999` pour les rapports de tests.
- `A001` à `A999` pour les rapports d'audit.

Prévoir une architecture permettant d'étendre ultérieurement la capacité de numérotation sans refactorisation importante.

Migrer notamment les anciens identifiants :

- `M01` devient `M001`.
- `M04` devient `M004`.
- `M12` devient `M012`.

Cette opération constitue une normalisation du format et non une renumérotation fonctionnelle.

Ne pas modifier la valeur numérique des identifiants existants.

Préserver les associations historiques, les relations, les dépendances, les états et les références aux versions.

Mettre à jour automatiquement les références utilisant les anciens identifiants lorsque cela est possible.

Prévoir une correspondance permettant de résoudre les anciens identifiants historiques sans conserver deux formats concurrents dans les processus actifs.

Ne pas réutiliser arbitrairement un identifiant ayant déjà été attribué à un élément supprimé ou archivé.

Respecter les règles existantes d'unicité des fonctionnalités.

## 8. Nouvelle convention de nommage des fichiers

Chaque fichier documentaire doit pouvoir être identifié sans avoir besoin de connaître son dossier parent.

Utiliser une convention de nommage composée des identifiants hiérarchiques, du type documentaire et d'un intitulé court.

### Fichiers de définition

- Jalon : `M004.md`
- Fonctionnalité : `M004-F021.md`
- Sous-tâche : `M004-F021-ST001.md`

### Prompts

- Prompt de jalon : `M004-P001-initial.md`
- Prompt de fonctionnalité : `M004-F021-P002-complement.md`
- Prompt de sous-tâche : `M004-F021-P003-ST001-correction.md`

### Rapports de tests

- Test de jalon : `M004-T001-validation.md`
- Test de fonctionnalité : `M004-F021-T001-integration.md`
- Test de sous-tâche : `M004-F021-T002-ST001-regression.md`

### Rapports d'audit

- Audit de jalon : `M004-A001-validation.md`
- Audit de fonctionnalité : `M004-F021-A001-securite.md`
- Audit de sous-tâche : `M004-F021-A002-ST001-validation.md`

Respecter l'ordre suivant pour les prompts, tests et audits :

`M-F-TYPE-ST-intitule.md`

Les éléments F et ST sont facultatifs selon le périmètre du document.

Le segment ST doit apparaître après l'identifiant du document lorsque celui-ci concerne explicitement une sous-tâche.

Étendre cette logique aux autres types de documents lorsque cela est pertinent, en utilisant des conventions centralisées.

Les noms doivent être :

- Lisibles.
- Déterministes.
- Compatibles avec Windows et Linux.
- Compatibles avec Git et les liens Markdown.
- Dépourvus de caractères problématiques.
- Générés automatiquement par le programme.

L'IA peut fournir un titre court décrivant le document.

Le programme doit se charger de normaliser ce titre, de générer son nom de fichier et de déterminer son emplacement.

Ne pas demander à l'IA de calculer manuellement le prochain identifiant.

Les identifiants techniques doivent rester stables même lorsqu'un titre ou un chemin évolue.

Le futur fichier de synthèse `prompt.md` constitue une exception volontaire à cette convention de nommage.

## 9. Migration de l'ensemble de la roadmap

Appliquer la nouvelle infrastructure documentaire et les nouvelles conventions à l'intégralité de la roadmap.

Cela concerne tous les jalons, fonctionnalités et sous-tâches, sans exception liée à leur état :

- Planifiés.
- En attente.
- En cours de développement.
- En cours de validation.
- Terminés.
- Publiés.
- Bloqués.
- Archivés.
- Annulés, lorsqu'ils sont conservés dans l'historique.

Ne pas limiter la migration aux fonctionnalités récemment ajoutées.

Les anciennes fonctionnalités doivent bénéficier de la même structure documentaire que les nouvelles.

Préserver leurs titres, descriptions, dépendances, critères d'acceptation, états, relations, versions associées et historiques.

Ne jamais fabriquer de données historiques manquantes.

## 10. Architecture documentaire commune

Chaque jalon doit disposer de son propre dossier contenant son fichier de définition et les documents associés.

Chaque fonctionnalité doit disposer de son propre dossier à l'intérieur du jalon correspondant.

Chaque sous-tâche documentée doit pouvoir disposer de sa propre infrastructure documentaire.

Exemple d'architecture cible :

```text
roadmap/
├── M004/
│   ├── M004.md
│   ├── prompts/
│   │   └── M004-P001-initial.md
│   ├── tests/
│   │   └── M004-T001-validation.md
│   ├── audits/
│   │   └── M004-A001-validation.md
│   ├── F021/
│   │   ├── M004-F021.md
│   │   ├── M004-F021-progress.md
│   │   ├── prompts/
│   │   │   ├── M004-F021-P001-initial.md
│   │   │   ├── M004-F021-P002-complement.md
│   │   │   └── M004-F021-P004-correction.md
│   │   ├── tests/
│   │   │   ├── M004-F021-T001-integration.md
│   │   │   └── M004-F021-T003-regression.md
│   │   ├── audits/
│   │   │   ├── M004-F021-A001-initial.md
│   │   │   └── M004-F021-A003-validation.md
│   │   └── subtasks/
│   │       └── ST001/
│   │           ├── M004-F021-ST001.md
│   │           ├── prompts/
│   │           │   └── M004-F021-P003-ST001-delegation.md
│   │           ├── tests/
│   │           │   └── M004-F021-T002-ST001-regression.md
│   │           └── audits/
│   │               └── M004-F021-A002-ST001-validation.md
│   └── F022/
│       ├── M004-F022.md
│       ├── prompts/
│       ├── tests/
│       └── audits/
└── M005/
    └── ...
```

Cette arborescence illustre les conventions attendues.

Réutiliser les mécanismes existants et les adapter à cette organisation.

Prévoir également les emplacements nécessaires aux documents de conception, décisions techniques, instructions de migration et autres documents associés.

Les dossiers vides doivent pouvoir être recréés automatiquement lorsque Git ne les conserve pas.

Ne pas générer de faux rapports ou de faux prompts simplement pour remplir les dossiers.

Un futur fichier facultatif `prompt.md` pourra être placé à la racine d'un M, F ou d'une sous-tâche pour contenir une synthèse de ses prompts.

Ce fichier ne doit pas être créé automatiquement pendant le développement normal.

## 11. Source de vérité documentaire unique

Le nouveau système de roadmap doit devenir la source de vérité pour :

- Les jalons.
- Les fonctionnalités.
- Les sous-tâches.
- Leurs états.
- Leurs dépendances.
- Leurs critères de validation.
- Les prompts.
- Les audits.
- Les résultats de tests.
- Les problèmes détectés.
- Les corrections réalisées.
- Les décisions techniques.
- Les associations avec les commits.
- Les associations avec les versions publiées.

Aucun processus de développement ne doit encore dépendre d'OpenSpec.

Éviter de conserver des copies concurrentes des mêmes informations.

Les index, vues synthétiques et relations inverses doivent être générés automatiquement à partir des sources de vérité existantes.

Les éventuelles synthèses produites ultérieurement doivent être considérées comme des documents dérivés et non comme un remplacement des documents originaux.

## 12. Métadonnées structurées et templates

Tous les documents doivent rester consultables au format Markdown dans VS Code, GitHub et les autres lecteurs Markdown.

Toutefois, les informations destinées aux programmes doivent être accessibles de manière structurée.

Utiliser les conventions de métadonnées déjà définies par DevBlueprint, ou les compléter si nécessaire.

Prévoir notamment :

- Un identifiant stable.
- Un type de document.
- Un titre.
- Une date de création.
- Une date de modification lorsque pertinente.
- Un identifiant M.
- Un identifiant F lorsque pertinent.
- Un identifiant ST lorsque pertinent.
- Un état lorsque pertinent.
- Les relations avec les autres documents.
- Les références Git.
- Les versions associées.
- Les informations spécifiques au type documentaire.

Créer ou compléter les templates pour les différents types de documents :

- Jalons.
- Fonctionnalités.
- Sous-tâches.
- Prompts originaux.
- Fragments de prompts.
- Rapports de tests.
- Rapports d'audit.
- Problèmes détectés.
- Décisions techniques.
- Suivi d'avancement.
- Documents de conception.
- Rapports de migration.
- Futures synthèses de prompts.

Ne pas obliger les programmes à interpréter du texte libre, des emojis, des titres Markdown ou uniquement les noms de fichiers pour récupérer les informations structurées.

Le nom du fichier facilite la lecture humaine, tandis que les métadonnées structurées permettent son exploitation programmatique.

Centraliser la lecture, la validation et la modification des métadonnées.

Prévoir une évolution versionnée des schémas lorsque nécessaire.

## 13. Gestion et conservation des prompts

Chaque M, F et sous-tâche doit pouvoir disposer d'un dossier `prompts/`.

Conserver séparément chaque demande significative de l'utilisateur.

Enregistrer notamment :

- Le prompt initial.
- Les demandes complémentaires.
- Les rectifications.
- Les changements d'exigences.
- Les demandes de correction.
- Les prompts de délégation.
- Les instructions relatives aux sous-tâches.

Chaque prompt doit disposer de son propre fichier Markdown et d'un identifiant stable.

Prévoir les métadonnées suivantes lorsque pertinentes :

- Identifiant du prompt.
- Titre.
- Date de création.
- Origine de la demande.
- M, F ou sous-tâche concernée.
- Identifiant du prompt original en cas de découpage.
- Ordre des fragments.
- Prompts précédents associés.
- Exigences complétées, remplacées ou annulées.
- Rapports de tests ayant motivé la demande.
- Audits ayant motivé la demande.
- Problèmes auxquels la demande répond.
- Commits associés à son implémentation.

Conserver les demandes originales de l'utilisateur sans les réécrire, à l'exception des informations sensibles qui doivent être exclues.

Ne jamais écraser une ancienne demande simplement parce qu'une nouvelle instruction la remplace.

Ne pas enregistrer les échanges sans rapport avec le développement, les mots de passe, les clés API ou les informations confidentielles inutiles à la traçabilité.

## 14. Traitement obligatoire des prompts reçus par les agents

Lorsqu'un agent reçoit une demande significative de développement ou de modification, sa première étape documentaire doit être d'identifier son périmètre.

Cette étape doit intervenir avant l'implémentation.

L'agent doit déterminer si le prompt concerne :

- Le projet dans son ensemble.
- Un jalon M.
- Une seule fonctionnalité F.
- Plusieurs fonctionnalités F.
- Plusieurs jalons M.
- Une sous-tâche explicitement identifiée.
- Une mission de délégation dédiée.

Le programme doit fournir les informations nécessaires pour identifier les éléments existants de la roadmap.

Ne pas transmettre systématiquement l'intégralité de la roadmap à l'agent.

Prévoir des commandes permettant de rechercher ou de récupérer uniquement les M et F pertinents.

Une fois le périmètre identifié, l'agent doit utiliser les commandes documentaires pour enregistrer le prompt dans les dossiers appropriés.

Le programme doit gérer automatiquement :

- La résolution des identifiants.
- La création des dossiers nécessaires.
- L'attribution des identifiants de prompts.
- La génération des noms de fichiers.
- L'enregistrement des métadonnées.
- La génération des liens.
- Les relations avec les demandes précédentes.

L'utilisateur ne doit pas être obligé de demander explicitement l'enregistrement documentaire à chaque nouvelle demande de développement.

## 15. Enregistrement d'un prompt concernant une seule fonctionnalité

Lorsqu'un prompt concerne une seule F, l'enregistrer intégralement dans le dossier `prompts/` de cette fonctionnalité.

Ne pas découper artificiellement le prompt en plusieurs fichiers.

Cette règle s'applique même lorsque le prompt :

- Est particulièrement long.
- Contient plusieurs sections.
- Décrit plusieurs opérations.
- Contient plusieurs exigences.
- Concerne plusieurs composants techniques.
- Pourrait être divisé en plusieurs sous-tâches.

Exemple :

L'utilisateur fournit un prompt de développement concernant uniquement F021, contenant des instructions relatives à Docker, aux tests, à la documentation et à l'optimisation.

Le programme doit enregistrer un seul fichier, par exemple :

`M004/F021/prompts/M004-F021-P001-initial.md`

L'agent peut ensuite organiser son travail en sous-tâches si cela est nécessaire.

Cette organisation interne ne doit pas entraîner un découpage automatique du prompt original.

## 16. Découpage d'un prompt concernant plusieurs fonctionnalités

Lorsqu'un prompt concerne plusieurs F, l'agent doit identifier les passages correspondant à chaque fonctionnalité et les répartir dans les dossiers documentaires appropriés.

Cette opération constitue un découpage documentaire, et non une synthèse.

### 16.1. Conservation du prompt original

Conserver une version intégrale du prompt original dans un emplacement canonique approprié.

Si toutes les fonctionnalités appartiennent au même jalon, privilégier le dossier `prompts/` du jalon commun.

Si le prompt concerne plusieurs jalons, utiliser le périmètre documentaire commun approprié au niveau du projet.

Réutiliser les mécanismes documentaires existants pour ce périmètre.

Ne pas créer un second système documentaire indépendant.

Le prompt original doit disposer d'un identifiant stable.

Tous les fragments doivent référencer ce prompt original.

### 16.2. Découpage par fonctionnalité

L'agent doit :

1. Identifier les fonctionnalités concernées.
2. Identifier les passages appartenant à chaque fonctionnalité.
3. Préserver les exigences et formulations originales.
4. Identifier les contraintes communes.
5. Identifier les dépendances entre les différentes parties.
6. Fournir au programme le découpage et les associations.
7. Utiliser le programme pour créer les fichiers dans les dossiers F concernés.

Privilégier la conservation des passages originaux plutôt que leur reformulation.

Ne pas supprimer une exigence pour simplifier le découpage.

Ne pas remplacer le prompt original par les fragments.

### 16.3. Contraintes communes

Certaines instructions peuvent concerner plusieurs fonctionnalités simultanément.

Par exemple :

- Les contraintes de sécurité.
- Les conventions de développement.
- Les dépendances techniques.
- Les critères de performance.
- Les exigences de compatibilité.
- Les conditions de validation.

Ces contraintes doivent rester accessibles depuis chacune des fonctionnalités auxquelles elles s'appliquent.

Utiliser des relations documentaires, des références à des sections du document original ou un mécanisme équivalent.

Éviter de créer plusieurs copies indépendantes d'une même exigence susceptibles de diverger.

### 16.4. Exemple de découpage

Un prompt utilisateur concerne :

- F021 : moteur universel de tests.
- F022 : parallélisation des tests.
- F023 : réutilisation des environnements.

Les trois fonctionnalités appartiennent au jalon M004.

Le résultat pourrait être :

```text
M004/
├── prompts/
│   └── M004-P003-prompt-multi-fonctionnalites.md
├── F021/
│   └── prompts/
│       └── M004-F021-P002-moteur-universel.md
├── F022/
│   └── prompts/
│       └── M004-F022-P001-parallelisation.md
└── F023/
    └── prompts/
        └── M004-F023-P001-reutilisation-environnements.md
```

Les trois fragments référencent le même prompt original `M004-P003`.

Le programme doit permettre de retrouver depuis chaque fragment :

- Le document original.
- Les autres fragments associés.
- Les contraintes communes applicables.
- Les fonctionnalités concernées.
- Les relations et dépendances éventuelles.

Il doit également être possible de retrouver tous les fragments depuis le document original.

### 16.5. Demandes concernant des fonctionnalités inexistantes

Ne pas rattacher arbitrairement une demande à une fonctionnalité sans rapport.

Si une demande implique une nouvelle fonctionnalité, utiliser les mécanismes existants de gestion et d'évolution de la roadmap.

Créer un nouveau M ou F uniquement lorsque les instructions de l'utilisateur et les règles de gouvernance existantes l'autorisent.

Dans les autres cas, conserver la demande et signaler que son association définitive doit être résolue.

Ne jamais perdre une partie du prompt parce qu'aucune fonctionnalité correspondante n'existe encore.

## 17. Limitation du découpage automatique au niveau F

Le niveau maximal de découpage automatique des prompts utilisateur doit être la fonctionnalité F.

Ne pas découper automatiquement un prompt utilisateur en prompts distincts pour chaque sous-tâche.

Le fait qu'une fonctionnalité comporte plusieurs sous-tâches ne justifie pas la division de son prompt initial.

Les sous-tâches peuvent référencer les prompts de leur fonctionnalité parente sans recopier leur contenu.

Créer un prompt directement associé à une ST uniquement dans les cas suivants :

- L'utilisateur demande explicitement une modification concernant cette sous-tâche.
- L'utilisateur fournit un prompt spécifiquement destiné à cette sous-tâche.
- Un agent reçoit une mission de délégation dédiée à cette sous-tâche.
- Une instruction distincte doit être enregistrée dans le cadre d'un processus de délégation existant.

Un prompt de délégation doit être distingué d'un prompt original de l'utilisateur.

Il doit référencer les prompts et exigences dont il découle.

Ne pas attribuer à l'utilisateur une instruction générée par un agent.

La création de sous-tâches pour organiser l'implémentation ne doit pas modifier la structure des prompts utilisateur déjà enregistrés.

## 18. Gestion des demandes complémentaires et rectifications

Lorsqu'un utilisateur fournit une nouvelle demande après le commencement du développement, enregistrer cette demande comme un nouveau document.

Appliquer les mêmes règles de périmètre et de découpage que pour un prompt initial.

Si la demande concerne une seule F, conserver le prompt complet dans cette F.

Si elle concerne plusieurs F, conserver l'original et répartir les fragments pertinents.

Si elle concerne explicitement une sous-tâche, utiliser son dossier documentaire.

Identifier les éventuelles relations avec les demandes précédentes :

- Complète.
- Remplace.
- Annule.
- Corrige.
- Précise.
- Répond à un problème détecté.

L'IA doit fournir les relations sémantiques qu'elle peut établir de manière fiable.

Le programme doit enregistrer et valider ces relations.

Ne pas réécrire les anciennes demandes.

Ne pas effectuer une consolidation complète à chaque rectification.

Préserver l'ordre chronologique des demandes et permettre aux agents de retrouver les dernières instructions applicables.

## 19. Absence de consolidation automatique

Ne pas maintenir automatiquement un fichier `current.md` ou un prompt consolidé à chaque nouvelle demande.

Ne pas obliger l'IA à relire l'ensemble des anciens prompts pour enregistrer une nouvelle instruction.

L'enregistrement normal des prompts doit rester une opération légère.

Le découpage d'un prompt entre plusieurs F est autorisé et nécessaire lorsqu'il concerne plusieurs fonctionnalités.

Ce découpage ne doit pas être confondu avec la synthèse de plusieurs prompts historiques.

Le programme doit permettre de retrouver les prompts existants, leur ordre chronologique et leurs relations.

La synthèse sémantique complète doit rester une opération distincte, facultative et réalisée ultérieurement par un agent spécialisé sur demande explicite.

## 20. Gestion et conservation des tests

Appliquer aux tests le même principe de conservation historique que pour les prompts.

Chaque M, F et sous-tâche doit pouvoir disposer d'un dossier `tests/`.

Distinguer clairement :

- Le code des tests automatisés.
- Les définitions et plans de tests.
- Les rapports d'exécution.
- Les logs et artefacts associés.

Ne pas déplacer inutilement le code des tests applicatifs dans la roadmap.

Le dossier documentaire doit principalement contenir les rapports, les preuves et les références nécessaires à la traçabilité.

Chaque exécution significative doit pouvoir produire son propre rapport.

Ne pas écraser les résultats d'une ancienne exécution lorsqu'une nouvelle exécution est réalisée.

Chaque rapport doit contenir, lorsque les informations sont disponibles :

- Identifiant stable de l'exécution.
- Date de début et de fin.
- M, F ou sous-tâches concernés.
- Prompts et exigences couverts.
- Fragments de prompts couverts lorsque pertinent.
- Commit ou état exact du code testé.
- Identification des modifications locales non commitées, si applicable.
- Environnement d'exécution.
- Versions des outils utilisés.
- Commandes exécutées.
- Types de tests.
- Nombre de tests réussis, échoués, ignorés et non exécutés.
- Durée d'exécution.
- Erreurs détectées.
- Résultat global.
- Liens vers les logs et artefacts utiles.
- Références aux précédentes exécutions pertinentes.

Respecter les nouvelles conventions de nommage.

Privilégier la génération automatique des rapports à partir du moteur universel de tests de DevBlueprint.

Ne pas demander à l'IA de recopier manuellement les résultats déjà accessibles au programme.

Lorsqu'une exécution couvre plusieurs fonctionnalités, conserver un rapport canonique et créer les relations nécessaires plutôt que de dupliquer intégralement le même rapport.

Préserver les rapports des tests échoués, même lorsqu'une exécution ultérieure réussit.

Ne jamais présenter comme réussi un test qui n'a pas été exécuté.

Éviter de stocker inutilement des logs volumineux directement dans les documents Markdown.

Les références vers des artefacts externes ou temporaires doivent indiquer leurs éventuelles limites de conservation.

## 21. Gestion et conservation des audits

Chaque M, F et sous-tâche doit pouvoir disposer d'un dossier `audits/`.

Chaque audit significatif doit disposer de son propre document.

Prévoir différents types d'audits selon les mécanismes existants :

- Audit de conception.
- Audit d'architecture.
- Audit de code.
- Audit de sécurité.
- Audit de conformité.
- Audit des tests.
- Audit d'une fonctionnalité.
- Audit d'un jalon.
- Audit préalable à une publication.
- Audit de correction.
- Audit final de validation.

Chaque rapport doit notamment identifier :

- Son identifiant stable.
- Sa date.
- Son type.
- Son périmètre.
- Les M, F ou sous-tâches concernés.
- Les prompts et exigences évalués.
- Les fragments de prompts évalués.
- Les commits ou états du code audités.
- Les rapports de tests utilisés comme preuves.
- Les documents analysés.
- Les contrôles réalisés.
- Les problèmes détectés.
- Leur niveau de gravité.
- Les recommandations.
- Les limitations de l'audit.
- Le résultat de validation.
- Les audits précédents associés.
- Les corrections évaluées.

Respecter les nouvelles conventions de nommage.

Lorsqu'un audit couvre plusieurs fonctionnalités, conserver un rapport canonique et créer les relations correspondantes.

Conserver les audits défavorables et les problèmes détectés.

Lorsqu'un problème est corrigé, créer une nouvelle validation ou un nouvel audit associé au précédent.

Ne pas modifier rétroactivement les conclusions d'un ancien audit pour faire disparaître un problème historique.

Le programme doit automatiser la création, le formatage, les métadonnées, le classement et les relations documentaires.

L'IA doit uniquement produire les analyses et conclusions nécessitant réellement une intervention qualitative.

## 22. Relations entre les documents

Mettre en place des relations structurées entre :

- Jalons.
- Fonctionnalités.
- Sous-tâches.
- Prompts originaux.
- Fragments de prompts.
- Prompts de délégation.
- Tests.
- Audits.
- Problèmes.
- Corrections.
- Commits.
- Versions.
- Documents de conception.
- Décisions techniques.
- Futures synthèses de prompts.

Le système doit notamment permettre de retrouver :

- Les fragments associés à un prompt original.
- Le prompt original associé à un fragment.
- Les contraintes communes à plusieurs fonctionnalités.
- Les sous-tâches utilisant un prompt de fonctionnalité.
- Les tests couvrant un prompt.
- Les prompts couverts par un test.
- Les audits utilisant un rapport de tests.
- Les exigences vérifiées par un audit.
- Les commits associés à une demande.
- Les problèmes détectés lors d'un audit.
- Les prompts de correction associés à ces problèmes.
- Les nouvelles exécutions de tests après correction.
- Les audits confirmant la résolution d'un problème.
- Les versions ayant livré les modifications concernées.

Permettre les relations multiples.

Un prompt peut être couvert par plusieurs tests.

Un test peut couvrir plusieurs prompts.

Un audit peut utiliser plusieurs rapports de tests et concerner plusieurs exigences.

Un commit peut implémenter plusieurs demandes.

Une demande peut nécessiter plusieurs commits.

Les relations doivent être enregistrées à partir d'identifiants stables et non exclusivement à partir des chemins de fichiers.

Les liens Markdown doivent être générés automatiquement à partir de ces relations.

Le programme doit pouvoir calculer automatiquement les relations inverses.

Éviter de maintenir manuellement les mêmes associations dans plusieurs documents.

Le programme doit vérifier l'existence des documents référencés, mais ne doit pas inventer une relation sémantique simplement parce que deux documents appartiennent à la même fonctionnalité.

## 23. Gestion des problèmes et cycles de correction

Permettre la traçabilité complète des problèmes détectés et de leur résolution.

Exemple de cycle :

1. Enregistrement du prompt initial.
2. Implémentation de la demande.
3. Enregistrement des commits concernés.
4. Exécution des tests.
5. Génération des rapports de tests.
6. Réalisation d'un audit.
7. Détection d'un problème.
8. Enregistrement d'une demande de correction.
9. Implémentation de la correction.
10. Nouvelle exécution des tests.
11. Nouvel audit de validation.
12. Clôture du problème.

Chaque problème significatif doit pouvoir être identifié de manière stable et référencé par les prompts, tests, audits et commits concernés.

Prévoir la possibilité de retrouver son état actuel, les tentatives de correction précédentes et les preuves de résolution.

Ne pas confondre la réussite d'un nouveau test avec la disparition automatique d'un problème d'audit.

La clôture doit suivre les règles de validation applicables.

Préserver les échecs et les corrections successives dans l'historique documentaire.

## 24. Gestion des sous-tâches et délégations

Permettre aux fonctionnalités et jalons de disposer de sous-tâches documentées.

Réutiliser les mécanismes existants de découpage des tâches.

Chaque sous-tâche significative doit pouvoir disposer :

- D'un identifiant stable.
- D'une définition.
- De son objectif.
- De ses contraintes.
- De ses critères d'acceptation.
- De son état.
- De ses références aux prompts parents.
- De son éventuel historique de prompts spécifiques.
- De ses rapports de tests.
- De ses rapports d'audit.
- De ses références Git.
- De ses relations avec les autres sous-tâches.

Les prompts de délégation doivent être enregistrés dans le périmètre de la sous-tâche correspondante.

Ils doivent indiquer leur origine et les instructions de la fonctionnalité parente dont ils découlent.

Un agent chargé d'une sous-tâche doit pouvoir récupérer uniquement les informations nécessaires à sa mission.

Ne pas lui transmettre systématiquement l'ensemble de la roadmap, des prompts ou des audits du projet.

Les résultats des sous-tâches doivent pouvoir être exploités par le programme et reliés à leur fonctionnalité ou jalon parent.

Ne pas dupliquer intégralement les documents d'une sous-tâche dans les dossiers parents.

Ne pas imposer la création de prompts propres à chaque sous-tâche lorsque les références aux prompts parents sont suffisantes.

## 25. Reprise d'un développement

Prévoir un mécanisme permettant à un agent de reprendre une tâche commencée précédemment.

L'agent doit pouvoir récupérer :

- La définition de la tâche.
- Son état d'avancement.
- Les contraintes applicables.
- Les prompts pertinents.
- Les dernières rectifications.
- Les exigences communes provenant de prompts couvrant plusieurs fonctionnalités.
- Les exigences restantes.
- Les derniers résultats de tests pertinents.
- Les problèmes d'audit non résolus.
- Les références Git nécessaires.
- Les éventuelles sous-tâches.
- Les éventuelles synthèses déjà disponibles.

Prévoir un mécanisme de suivi de l'avancement réutilisant les structures existantes.

L'agent doit enregistrer les informations utiles à la reprise lors des étapes significatives du développement.

Ne pas transformer le suivi d'avancement en journal détaillé de chaque opération mineure.

Lorsque les documents et modifications ont été enregistrés et synchronisés dans Git, la reprise doit fonctionner depuis une autre machine, un autre compte ou un autre agent IA.

Ne pas dépendre de l'historique des conversations de Codex ou Hermes.

Ne pas déclencher automatiquement une synthèse des prompts lors de la reprise.

En l'absence de synthèse, le programme doit permettre de récupérer les demandes originales pertinentes.

## 26. Préparation d'un futur Skill spécialisé de synthèse des prompts

Ajouter à la roadmap une fonctionnalité indépendante destinée à la création ultérieure d'un Skill spécialisé dans la consolidation des prompts.

Nom indicatif : `prompt-consolidation`.

Cette fonctionnalité ne constitue pas un prérequis à la migration actuelle.

Préparer dès maintenant les structures documentaires, templates et métadonnées nécessaires à son intégration future.

Ne pas implémenter le Skill complet dans le cadre de la présente intervention.

Ne pas déclencher automatiquement de synthèse.

### 26.1. Fonctionnement futur

Le Skill doit permettre à une IA spécialisée de recevoir un identifiant M, F ou de sous-tâche et de consolider les prompts appartenant au périmètre demandé.

L'IA spécialisée doit :

- Lire les prompts originaux concernés.
- Lire les fragments pertinents.
- Retrouver les contraintes communes applicables.
- Respecter leur ordre chronologique.
- Identifier les demandes complémentaires.
- Identifier les rectifications.
- Supprimer les répétitions dans la synthèse.
- Identifier les exigences remplacées ou annulées.
- Prendre en compte les dernières instructions applicables.
- Conserver les contraintes importantes.
- Conserver les critères d'acceptation.
- Préserver les décisions de l'utilisateur.
- Signaler les contradictions non résolues.
- Produire un prompt consolidé directement exploitable par une IA de développement.

Le résultat doit être enregistré dans un fichier `prompt.md` situé à la racine du dossier M, F ou de la sous-tâche concernée.

Exemple :

```text
F021/
├── M004-F021.md
├── prompt.md
├── prompts/
│   ├── M004-F021-P001-initial.md
│   ├── M004-F021-P002-complement.md
│   └── M004-F021-P003-correction.md
├── tests/
└── audits/
```

Le fichier `prompt.md` constitue une synthèse des demandes et non une nouvelle source d'exigences indépendante.

Ne pas supprimer, déplacer ou modifier les prompts originaux du dossier `prompts/`.

Ne pas fusionner automatiquement les prompts appartenant à des tâches différentes.

Les références aux contraintes parentes ou communes doivent être prises en compte uniquement lorsqu'elles s'appliquent au périmètre demandé.

Ne pas introduire d'exigences qui ne proviennent pas des sources.

La synthèse doit conserver suffisamment d'informations pour permettre une reprise efficace du développement.

### 26.2. Déclenchement exclusivement explicite

La synthèse doit être exécutée uniquement lorsque l'utilisateur demande explicitement cette opération et la confie à l'agent spécialisé.

Ne jamais déclencher automatiquement cette IA :

- Lors de l'ajout d'un prompt.
- Lors du découpage d'un prompt.
- Lors de la création d'une sous-tâche.
- Lors d'un commit.
- Lors d'un merge.
- Lors d'un audit.
- Lors d'une exécution de tests.
- Lors d'une reprise de tâche.
- Lors d'une validation.
- Lors d'une publication.
- Lors d'une synchronisation de la roadmap.
- Lors d'une migration documentaire.

Ne pas imposer cette synthèse comme prérequis pour développer, auditer, tester ou terminer une fonctionnalité.

Ne pas ajouter d'appel automatique à un modèle IA dans les commandes documentaires ordinaires.

### 26.3. Traçabilité de la synthèse

Le fichier `prompt.md` doit contenir des métadonnées permettant d'identifier :

- Le périmètre de la synthèse.
- Sa date de génération.
- Les identifiants des prompts sources.
- Les éventuels fragments sources.
- Les révisions ou empreintes des sources utilisées.
- L'agent ayant produit la synthèse.
- La version du Skill utilisé.
- Les éventuelles contradictions non résolues.

Préserver la possibilité de retrouver les demandes originales ayant conduit à chaque exigence importante de la synthèse.

Les anciennes synthèses doivent rester accessibles dans l'historique Git.

### 26.4. Détection des synthèses obsolètes

Le programme doit pouvoir déterminer automatiquement si une synthèse est toujours à jour.

Utiliser notamment les identifiants, révisions et empreintes des sources.

Lorsqu'un nouveau prompt est enregistré ou qu'une source évolue, le programme doit pouvoir signaler que la synthèse est obsolète.

Prendre également en compte les modifications des sources communes applicables au périmètre.

Il ne doit pas déclencher de nouvelle synthèse.

Si une synthèse obsolète est utilisée pour reprendre une tâche, fournir également les demandes ajoutées ou modifiées depuis sa génération.

La présence d'une synthèse obsolète ne doit pas empêcher la poursuite du développement.

## 27. Automatisation par le programme

Créer ou étendre les mécanismes CLI existants afin d'automatiser :

- L'inventaire des M, F et sous-tâches.
- La résolution des identifiants.
- La recherche des fonctionnalités pertinentes.
- La normalisation des anciens identifiants.
- La création des dossiers.
- La création des documents.
- La numérotation.
- La génération des noms de fichiers.
- La génération des métadonnées.
- L'enregistrement des prompts originaux.
- L'enregistrement des fragments fournis par les agents.
- L'enregistrement des rapports de tests.
- L'enregistrement des audits.
- La création des relations.
- La résolution des relations inverses.
- La génération des liens Markdown.
- La génération des index.
- La recherche documentaire.
- La récupération des informations pertinentes.
- La préparation du contexte de reprise.
- La migration des anciens documents.
- La normalisation des métadonnées.
- La mise à jour des références.
- La détection des incohérences.
- La détection des documents manquants.
- La détection des synthèses obsolètes.
- La production des rapports de migration.

Prévoir des commandes adaptées aux conventions CLI déjà existantes.

Ne pas introduire arbitrairement un second CLI.

Les commandes doivent pouvoir être utilisées facilement par Codex, Hermes, d'autres agents et de futurs programmes.

Prévoir des sorties synthétiques par défaut, des sorties structurées pour les programmes et des sorties détaillées sur demande.

Ne pas transmettre inutilement l'intégralité des documents aux agents.

Le programme ne doit pas appeler automatiquement une IA pour découper un prompt.

L'agent qui a reçu la demande possède déjà son contenu et doit fournir directement au programme les associations et passages nécessaires.

Éviter les appels supplémentaires à un modèle lorsque l'agent principal peut effectuer cette opération dans le contexte déjà disponible.

## 28. Gestion des identifiants et écritures concurrentes

Prévoir le fonctionnement avec plusieurs agents travaillant simultanément sur différentes fonctionnalités ou sous-tâches.

Prendre également en compte le cas de plusieurs agents intervenant sur une même fonctionnalité.

Éviter :

- Les collisions d'identifiants.
- Les collisions de noms de fichiers.
- L'écrasement de prompts.
- L'écrasement de rapports de tests.
- L'écrasement d'audits.
- La perte de fragments.
- La perte de relations.
- Les modifications concurrentes incohérentes.
- Les conflits inutiles lors des merges Git.

Définir clairement le périmètre d'unicité des identifiants.

Pour les documents appartenant à une F, privilégier une numérotation commune par type documentaire entre la fonctionnalité et ses sous-tâches.

Ainsi, un prompt P003 peut appartenir à ST001 tandis que P004 appartient directement à la fonctionnalité.

Le nom complet et les métadonnées doivent permettre d'identifier le document sans ambiguïté.

Utiliser des mécanismes adaptés à l'architecture existante pour garantir l'unicité des identifiants et la sûreté des écritures.

Ne pas supposer qu'un verrou local protège des agents travaillant sur plusieurs machines ou branches Git.

Si nécessaire, distinguer l'identifiant technique stable de la numérotation destinée à la lecture humaine.

Prévoir la détection et la résolution déterministe des collisions lors des merges, avec mise à jour des références si nécessaire.

Ne jamais supprimer silencieusement un document ou une relation pour résoudre un conflit.

L'enregistrement d'un prompt original et de ses fragments doit être conçu pour éviter les migrations ou écritures partiellement effectuées.

Prévoir un mécanisme permettant de détecter et reprendre une opération interrompue sans créer de doublons.

## 29. Mise à jour des instructions et Skills des agents

Adapter les instructions et les Skills existants de Codex, Hermes et des autres agents compatibles.

Les agents de développement doivent :

- Identifier le périmètre de toute nouvelle demande significative.
- Enregistrer le prompt avant son implémentation.
- Conserver intégralement un prompt concernant une seule F.
- Découper par F un prompt concernant plusieurs fonctionnalités.
- Conserver le prompt original lors d'un découpage.
- Préserver les contraintes communes.
- Ne pas découper automatiquement au niveau ST.
- Enregistrer les demandes complémentaires et rectifications.
- Associer les modifications aux prompts pertinents.
- Mettre à jour l'état d'avancement.
- Utiliser les commandes documentaires existantes.
- Respecter les conventions de nommage.

Les agents exécutant des tests doivent :

- Utiliser les mécanismes de tests existants.
- Générer ou enregistrer automatiquement les rapports.
- Référencer les exigences réellement couvertes.
- Préserver les résultats précédents.

Les agents réalisant des audits doivent :

- Enregistrer leurs conclusions.
- Référencer les documents et preuves réellement utilisés.
- Identifier les problèmes détectés.
- Relier les corrections et validations successives.

Les agents reprenant une tâche doivent utiliser les mécanismes de récupération de contexte.

Les agents ordinaires ne doivent pas synthétiser automatiquement l'ensemble des prompts.

Le futur agent spécialisé dans la synthèse des prompts doit constituer un rôle distinct.

Ne pas obliger l'utilisateur à rappeler manuellement à chaque agent qu'il doit enregistrer ses demandes, tests et audits.

## 30. Adaptation de l'ensemble des processus DevBlueprint

Adapter tous les mécanismes utilisant précédemment OpenSpec ou l'ancienne infrastructure documentaire.

Vérifier notamment :

- La création d'un jalon.
- La création d'une fonctionnalité.
- La création d'une sous-tâche.
- La modification de la roadmap.
- La gestion des identifiants.
- L'enregistrement des prompts.
- Le découpage des prompts multi-fonctionnalités.
- La délégation de tâches.
- La reprise d'un développement.
- L'exécution des tests.
- La génération des rapports.
- La réalisation des audits.
- Le suivi des problèmes.
- La validation d'une fonctionnalité.
- La validation d'un jalon.
- La réouverture d'une fonctionnalité.
- Les commits.
- Les merges.
- La génération du changelog.
- Les publications de versions.
- La distribution et la mise à jour des projets enfants.

Tous ces processus doivent fonctionner exclusivement avec la nouvelle infrastructure documentaire.

Préserver les règles de validation et de publication existantes.

## 31. Intégration au changelog

Intégrer la migration à l'ensemble des améliorations précédemment demandées concernant le changelog.

Le programme doit notamment :

- Remplacer les intitulés génériques des références par les véritables noms des fichiers.
- Classifier automatiquement les références par type documentaire.
- Corriger les anciens liens OpenSpec lorsque leur nouvelle destination est connue.
- Mettre à jour les références utilisant les anciens identifiants M.
- Mettre à jour les références vers les fichiers renommés.
- Préserver les références historiques pertinentes.
- Corriger les ancres Markdown pour GitHub et VS Code.
- Générer les liens vers les versions précédentes et suivantes.
- Associer les versions mineures et majeures aux M et F réellement validés.
- Générer les liens vers leurs fichiers de définition.
- Préserver les associations historiques déjà enregistrées.
- Associer les commits aux prompts, tests et audits pertinents.
- Exploiter les relations du nouveau système documentaire.

Prévoir notamment les catégories suivantes :

- Jalons.
- Fonctionnalités.
- Sous-tâches.
- Prompts.
- Tests.
- Audits.
- Conception et architecture.
- Décisions techniques.
- Documentation.
- Migration.
- Autres références.

Ne pas afficher les catégories vides.

Les nouvelles conventions de nommage doivent faciliter l'identification des documents directement depuis le changelog.

Si plusieurs documents portent malgré tout le même nom, ajouter suffisamment d'informations sur leur dossier parent pour les différencier.

Ne pas ajouter systématiquement l'intégralité de l'historique documentaire d'une fonctionnalité à chaque commit.

Associer uniquement les références réellement pertinentes.

Réutiliser la commande de normalisation du changelog prévue précédemment.

Prévoir la migration automatique de l'intégralité du changelog historique lorsque les informations disponibles le permettent.

Ne pas demander à l'IA de réécrire manuellement l'ensemble du changelog.

Préserver les dates, versions, identifiants Git, descriptions et résumés historiques.

Maintenir les conventions Gitmoji, les liens vers les commits et les règles existantes de gestion des merges.

Lors d'un changement de version, respecter le résumé de publication de cinq lignes maximum et les mécanismes d'audit préalable.

Ne pas imposer de correspondance artificielle entre une version mineure et une F, ou entre une version majeure et un M.

Les associations historiques entre les versions et les M/F doivent être établies à partir de preuves historiques fiables et non uniquement à partir de l'état actuel de la roadmap.

## 32. Adaptation du template et des projets enfants

La suppression d'OpenSpec et la nouvelle infrastructure doivent également être appliquées aux projets enfants.

Vérifier l'intégralité du dossier `template/` ainsi que les mécanismes Copier.

Un nouveau projet généré à partir de DevBlueprint doit :

- Ne contenir aucune installation ou intégration active d'OpenSpec.
- Utiliser la nouvelle infrastructure documentaire.
- Utiliser les nouvelles conventions de numérotation.
- Utiliser les nouvelles conventions de nommage.
- Disposer des templates nécessaires.
- Disposer des commandes documentaires nécessaires.
- Disposer des instructions destinées aux agents.
- Pouvoir créer ses propres M, F et sous-tâches.
- Pouvoir enregistrer ses prompts, tests et audits.
- Pouvoir enregistrer et découper les prompts multi-fonctionnalités.
- Pouvoir exploiter les relations documentaires.
- Pouvoir utiliser les mécanismes de reprise.

Prévoir également la migration des projets enfants existants lors de leur mise à jour.

Cette migration doit :

- Détecter les anciennes installations d'OpenSpec.
- Préserver leurs données documentaires.
- Migrer les informations disponibles.
- Supprimer les anciennes intégrations devenues inutiles.
- Normaliser les identifiants.
- Renommer les documents concernés.
- Mettre à jour leurs références.
- Respecter les personnalisations locales.
- Préserver le code applicatif du projet enfant.
- Respecter les configurations spécifiques.
- Ne pas supprimer arbitrairement des fichiers appartenant au projet enfant.

Respecter les mécanismes existants de distribution des modules, de séparation des configurations et de gestion des versions.

Ne pas intervenir directement sur des dépôts enfants externes sans autorisation.

Implémenter et tester leur mécanisme de migration dans DevBlueprint.

## 33. Exploitation future par des logiciels et interfaces web

L'infrastructure doit être conçue afin de permettre son exploitation ultérieure par des logiciels, des API et des interfaces web.

Un futur programme doit pouvoir récupérer de manière structurée :

- La liste des jalons.
- La liste des fonctionnalités.
- Les sous-tâches.
- Les états d'avancement.
- Les dépendances.
- Les prompts successifs.
- Les prompts originaux.
- Les fragments de prompts.
- Les contraintes communes.
- Les rectifications.
- Les synthèses disponibles.
- L'état de fraîcheur des synthèses.
- Les exécutions de tests.
- L'évolution des résultats.
- Les audits successifs.
- Les problèmes détectés.
- Les corrections réalisées.
- Les commits associés.
- Les versions publiées.
- Les relations entre tous ces éléments.

Il doit être possible de naviguer dans les relations dans les deux sens.

Exemples :

- Depuis un prompt original, retrouver les fonctionnalités concernées.
- Depuis un fragment, retrouver le prompt original.
- Depuis une fonctionnalité, retrouver ses demandes et contraintes communes.
- Depuis un prompt, retrouver les commits, tests et audits associés.
- Depuis un audit, retrouver les problèmes détectés et les corrections réalisées.
- Depuis un test, retrouver les exigences couvertes.
- Depuis une version, retrouver les M et F validés.
- Depuis une fonctionnalité, retrouver l'ensemble de son historique.
- Depuis une sous-tâche, retrouver les demandes et preuves de validation correspondantes.

Ne pas imposer aux futurs programmes d'analyser visuellement le Markdown pour reconstruire ces relations.

Ne pas créer de site web ou de nouvelle base de données dans le cadre de cette intervention si cela n'est pas nécessaire.

Préparer les contrats documentaires et interfaces programmatiques nécessaires à une future intégration.

## 34. Migration automatisée et préservation de l'historique

Créer ou compléter les mécanismes de migration existants.

Automatiser notamment :

- L'inventaire des documents.
- La création des structures manquantes.
- La migration des fichiers.
- La normalisation des identifiants.
- Le renommage des dossiers.
- Le renommage des documents.
- La normalisation des métadonnées.
- La mise à jour des références.
- La migration du changelog.
- La suppression des configurations obsolètes.
- La génération des index.
- La validation des relations.
- La production des rapports.

Prévoir un mode de simulation avant application.

Garantir l'idempotence de la migration.

Préserver les modifications utilisateur existantes.

Ne pas supprimer les données avant d'avoir vérifié leur migration.

Privilégier une migration automatisée à une intervention manuelle de l'IA.

Réserver les interventions sémantiques aux documents dont l'association ou le contenu nécessite réellement une interprétation.

Pour les documents historiques dont les informations ne sont pas disponibles, ne pas inventer de contenu.

Lorsqu'un document obligatoire ne peut pas être reconstitué, utiliser un état explicite indiquant l'indisponibilité des informations, conformément au schéma existant.

Ne jamais fabriquer :

- Un prompt historique.
- Un fragment historique.
- Un rapport d'audit.
- Un résultat de test.
- Une preuve de validation.
- Une date.
- Une association documentaire.
- Une référence Git.
- Une association à une version.

Une fonctionnalité historiquement terminée ne doit pas être déclarée non terminée uniquement parce qu'un ancien rapport de test est indisponible.

Distinguer la conformité structurelle de la disponibilité des preuves historiques.

## 35. Validation exhaustive de la couverture

Ajouter ou compléter un mécanisme permanent de validation permettant de vérifier que l'ensemble de la roadmap respecte la nouvelle infrastructure.

Pour chaque M, F et sous-tâche, vérifier notamment :

- L'existence du dossier attendu.
- L'existence du fichier de définition.
- La validité des métadonnées.
- La conformité du format de l'identifiant.
- La conformité du nom de fichier.
- La cohérence entre le nom et les métadonnées.
- La relation avec le parent.
- L'absence de doublons.
- La cohérence des dépendances.
- La validité des liens documentaires.
- La présence des structures documentaires attendues.
- La présence des documents obligatoires en fonction de l'état.
- La cohérence des relations entre prompts, tests et audits.
- L'existence des prompts originaux associés aux fragments.
- La cohérence des relations entre fragments.
- La cohérence avec les commits associés.
- La cohérence avec les versions publiées.

Les dossiers documentaires peuvent être vides lorsqu'aucun document réel n'existe encore.

Ne pas imposer de créer artificiellement un prompt, un test ou un audit pour une fonctionnalité qui n'a pas encore été développée.

Le programme doit produire des compteurs globaux :

- Nombre total de jalons.
- Nombre de jalons conformes.
- Nombre total de fonctionnalités.
- Nombre de fonctionnalités conformes.
- Nombre total de sous-tâches documentées.
- Nombre de sous-tâches conformes.
- Nombre de prompts.
- Nombre de prompts originaux multi-fonctionnalités.
- Nombre de fragments.
- Nombre de rapports de tests.
- Nombre de rapports d'audit.
- Nombre de relations documentaires.
- Nombre de documents migrés.
- Nombre de documents renommés.
- Nombre d'identifiants normalisés.
- Nombre de références corrigées.
- Nombre de références cassées.
- Nombre d'incohérences restantes.
- Nombre de dépendances actives à OpenSpec restantes.
- Nombre de modules OpenSpec restants.

L'objectif est d'obtenir une couverture structurelle de 100 % des éléments de la roadmap et aucune dépendance active à OpenSpec.

## 36. Tests automatisés et prévention des régressions

Ajouter ou adapter les tests automatisés afin de vérifier les points suivants.

### Suppression d'OpenSpec

- Suppression du module.
- Absence de dépendances actives.
- Absence d'intégration dans les nouveaux projets.
- Migration des anciennes installations.
- Préservation des données historiques.
- Suppression des configurations obsolètes.

### Numérotation et nommage

- Génération des identifiants sur trois chiffres.
- Migration de M01 vers M001.
- Conservation de la valeur numérique des identifiants.
- Génération des noms de fichiers.
- Nommage des documents de jalons.
- Nommage des documents de fonctionnalités.
- Nommage des documents de sous-tâches.
- Ordre correct des segments M, F, type documentaire et ST.
- Compatibilité Windows et Linux.
- Gestion des caractères spéciaux.
- Détection des collisions.
- Mise à jour des références après renommage.

### Infrastructure documentaire

- Conformité de tous les M et F existants.
- Création d'un nouveau M.
- Création d'une nouvelle F.
- Création d'une sous-tâche.
- Génération et lecture des métadonnées.
- Génération automatique des liens.
- Validation des identifiants.
- Détection des doublons.

### Réception et découpage des prompts

- Enregistrement d'un prompt avant implémentation dans les workflows des agents.
- Enregistrement intégral d'un prompt concernant une seule F.
- Absence de découpage d'un prompt long concernant une seule F.
- Découpage d'un prompt concernant plusieurs F.
- Découpage d'un prompt concernant plusieurs M.
- Conservation du prompt original.
- Association des fragments au prompt original.
- Conservation des contraintes communes.
- Gestion des dépendances entre fragments.
- Gestion des demandes sans fonctionnalité existante.
- Absence de découpage automatique au niveau ST.
- Enregistrement d'une demande explicitement destinée à une ST.
- Enregistrement d'un prompt de délégation.
- Distinction entre les demandes de l'utilisateur et celles générées par les agents.
- Reprise d'un enregistrement interrompu.

Les tests déterministes doivent contrôler la conservation des sources, les fragments fournis, les métadonnées, les associations et les destinations.

Les scénarios nécessitant une compréhension sémantique par un agent doivent être évalués séparément, sans prétendre qu'un test purement algorithmique peut garantir la compréhension correcte de toutes les demandes utilisateur.

### Historique des prompts

- Enregistrement du prompt initial.
- Enregistrement de plusieurs demandes complémentaires.
- Conservation des rectifications.
- Préservation des demandes originales.
- Relations entre prompts.
- Association aux commits.
- Absence de consolidation automatique.

### Tests

- Génération des rapports.
- Conservation des exécutions précédentes.
- Conservation des tests échoués.
- Distinction entre tests réussis, ignorés et non exécutés.
- Association aux exigences et commits.
- Association aux prompts et fragments.
- Association aux audits.
- Compatibilité avec le moteur universel de tests.

### Audits

- Enregistrement des audits.
- Conservation des conclusions défavorables.
- Association aux prompts.
- Association aux tests.
- Identification des problèmes.
- Association aux corrections.
- Conservation des validations successives.

### Relations documentaires

- Relations multiples.
- Relations inverses.
- Détection des relations cassées.
- Déplacement de documents.
- Conservation des identifiants.
- Cycles de correction.
- Cohérence des relations hiérarchiques.
- Navigation entre prompts originaux et fragments.

### Gestion des agents

- Reprise d'une tâche par un autre agent.
- Récupération du contexte pertinent.
- Délégation de sous-tâches.
- Limitation des informations transmises.
- Écritures concurrentes.
- Détection des conflits.
- Conservation des documents lors des merges.
- Absence de déclenchement automatique d'un agent de synthèse.

### Changelog et publication

- Classification des références.
- Génération des noms de fichiers.
- Correction des anciennes références OpenSpec.
- Correction des références vers les documents renommés.
- Liens entre versions.
- Compatibilité des ancres Markdown.
- Association des versions aux M et F.
- Conservation des informations historiques.
- Intégration des prompts, tests et audits.
- Compatibilité avec les commits, merges et publications.

### Migration et distribution

- Migration de l'ensemble de la roadmap.
- Migration des documents historiques.
- Migration des anciens projets enfants.
- Génération d'un nouveau projet.
- Préservation des personnalisations.
- Préservation du code applicatif.
- Idempotence de la migration.

Pour les structures préparant le futur Skill de synthèse, vérifier que leur présence n'entraîne aucun appel automatique à une IA.

Inscrire dans les critères d'acceptation de la future fonctionnalité les tests relatifs à la préservation des sources, à l'isolation des tâches, aux contradictions et à la détection des synthèses obsolètes.

Ajouter un contrôle automatisé empêchant la réintroduction accidentelle d'une dépendance active à OpenSpec ou de l'ancienne structure documentaire.

Ce contrôle ne doit pas confondre une mention historique légitime avec une dépendance active.

Exécuter également les tests existants afin de détecter les régressions.

## 37. Ordre de réalisation

Organiser l'intervention selon un ordre cohérent :

1. Audit global du dépôt.
2. Inventaire de l'ancienne infrastructure et des données.
3. Analyse et finalisation des contrats documentaires.
4. Implémentation des nouvelles conventions de numérotation.
5. Implémentation des nouvelles conventions de nommage.
6. Complément des templates et métadonnées.
7. Implémentation de la gestion des prompts originaux et fragments.
8. Implémentation ou adaptation des mécanismes de gestion des tests et audits.
9. Implémentation des relations documentaires.
10. Implémentation des mécanismes de migration et de validation.
11. Simulation de la migration complète.
12. Migration des données et de l'ensemble de la roadmap.
13. Vérification de la préservation des informations.
14. Suppression des composants OpenSpec devenus inutiles.
15. Adaptation des processus de développement.
16. Adaptation du changelog et des publications.
17. Adaptation des instructions et Skills des agents.
18. Adaptation du template et des projets enfants.
19. Inscription du futur Skill de synthèse dans la roadmap.
20. Exécution des tests.
21. Validation exhaustive de la couverture.
22. Audit final.
23. Mise à jour de la documentation et du changelog.

Adapter cet ordre lorsque des dépendances techniques le nécessitent.

Ne pas considérer qu'une étape est terminée uniquement parce que son architecture a été documentée.

## 38. Critères d'acceptation obligatoires

Ne pas considérer cette intervention comme terminée tant que les conditions suivantes ne sont pas remplies :

- Le module OpenSpec a été supprimé.
- OpenSpec n'est plus installable via le catalogue DevBlueprint.
- Aucun processus actif ne dépend d'OpenSpec.
- Aucun nouveau projet ne reçoit OpenSpec.
- Les mécanismes de migration des anciens projets sont disponibles et testés.
- Tous les jalons existants respectent la nouvelle architecture.
- Toutes les fonctionnalités existantes respectent la nouvelle architecture.
- Toutes les sous-tâches documentées respectent la nouvelle architecture.
- Tous les identifiants concernés respectent les nouvelles conventions.
- Tous les fichiers concernés respectent les nouvelles conventions de nommage.
- Les anciennes informations pertinentes ont été préservées.
- Les prompts disposent d'une infrastructure historique commune.
- Les agents enregistrent les demandes avant leur implémentation.
- Les prompts concernant une seule F restent intacts.
- Les prompts concernant plusieurs F sont répartis dans les bons dossiers.
- Les prompts originaux sont conservés.
- Les fragments référencent leur document original.
- Les contraintes communes restent accessibles.
- Aucun découpage automatique au niveau ST n'est effectué.
- Les prompts explicitement destinés à une ST peuvent être enregistrés.
- Les rapports de tests disposent d'une infrastructure historique commune.
- Les audits disposent d'une infrastructure historique commune.
- Les relations documentaires sont exploitables par le programme.
- Les rapports successifs ne s'écrasent pas.
- Les agents peuvent enregistrer automatiquement les documents concernés.
- Les tâches peuvent être reprises indépendamment de l'historique des conversations.
- Les opérations déterministes sont automatisées.
- Les instructions destinées aux agents sont mises à jour.
- Le changelog utilise la nouvelle infrastructure.
- Les mécanismes de publication utilisent la nouvelle infrastructure.
- Le template distribué est mis à jour.
- La validation couvre l'intégralité de la roadmap.
- Les tests applicables ont été exécutés.
- Un audit final a été réalisé.
- Le futur Skill de synthèse a été inscrit dans la roadmap.
- Aucune synthèse sémantique automatique des prompts n'est déclenchée.

Une implémentation limitée à un seul jalon, à quelques fonctionnalités ou à quelques exemples ne constitue pas un résultat acceptable.

En cas de blocage réel, documenter précisément les éléments non terminés plutôt que de déclarer artificiellement la migration complète.

## 39. Rapport final

Fournir un rapport d'audit détaillé indiquant :

- Les composants OpenSpec supprimés.
- Les dépendances supprimées.
- Les fichiers migrés.
- Les fichiers renommés.
- Les identifiants normalisés.
- Les données préservées.
- Les éventuelles informations historiques indisponibles.
- Les modifications apportées aux processus de développement.
- Les modifications apportées au template.
- Les commandes CLI ajoutées ou modifiées.
- Les conventions de nommage retenues.
- Les mécanismes de gestion des prompts.
- Les mécanismes de découpage multi-fonctionnalités.
- Les mécanismes de conservation des prompts originaux.
- Les mécanismes de gestion des tests.
- Les mécanismes de gestion des audits.
- Les mécanismes de relations documentaires.
- Les mécanismes de reprise.
- Les modifications apportées au changelog.
- La fonctionnalité future de synthèse inscrite dans la roadmap.
- Les résultats des tests.
- Les résultats de la validation globale.
- Les éventuelles limitations restantes.

Présenter un tableau de conformité couvrant tous les jalons, fonctionnalités et sous-tâches documentées, et pas uniquement ceux modifiés lors de cette intervention.

Présenter les compteurs globaux obtenus avant et après migration.

Distinguer clairement les tests réellement exécutés des tests non exécutés.

Enregistrer le présent prompt, les rapports d'audit et les résultats des tests dans la nouvelle infrastructure documentaire.

Respecter les conventions Git, Gitmoji, changelog, roadmap, distribution et publication déjà définies dans DevBlueprint.

Ne pas se contenter de proposer un plan de migration.

Réaliser effectivement la migration globale, adapter les composants concernés, préserver les données existantes et vérifier le résultat.

Ne pas réintroduire OpenSpec ni créer de système documentaire concurrent.

Ne pas implémenter automatiquement le futur Skill de synthèse des prompts : préparer son infrastructure et l'inscrire comme fonctionnalité indépendante dans la roadmap.


# Modification de la stratégie de gestion des prompts DevBlueprint

Remplacer les précédentes exigences relatives au découpage automatique des prompts multi-fonctionnalités par les règles suivantes.

## 1. Principe général

La réception et l'enregistrement d'un prompt doivent rester des opérations aussi légères que possible.

L'agent de développement qui reçoit une demande doit identifier son périmètre et transmettre au programme les identifiants des éléments de la roadmap concernés.

Il ne doit pas effectuer de découpage sémantique, de reformulation, de résumé ou de consolidation systématique.

L'objectif est de minimiser la consommation de tokens de l'agent principal et de préserver intégralement les demandes originales.

## 2. Enregistrement selon le périmètre

Lorsqu'un prompt concerne une seule fonctionnalité F, enregistrer son contenu intégral dans le dossier `prompts/` de cette fonctionnalité.

Lorsqu'un prompt concerne plusieurs F appartenant au même jalon M :

- Enregistrer le prompt original intégral dans le dossier `prompts/` du jalon.
- Générer automatiquement un document de référence dans le dossier `prompts/` de chaque F concernée.
- Relier chaque document de référence au prompt original.

Lorsqu'un prompt concerne plusieurs jalons, utiliser le périmètre documentaire commun approprié au niveau du projet et générer les références nécessaires.

Lorsqu'un prompt concerne explicitement une sous-tâche ST, l'enregistrer dans le dossier de cette sous-tâche.

Ne pas créer automatiquement de prompts ou de références pour chaque sous-tâche d'une fonctionnalité.

Les sous-tâches doivent pouvoir accéder aux prompts applicables de leur fonctionnalité parente.

## 3. Documents de référence

Introduire un type documentaire structuré permettant de représenter une référence vers un prompt original.

Un document de référence doit notamment contenir :

- Son identifiant stable.
- Son périmètre M, F ou ST.
- L'identifiant du prompt original.
- Un lien Markdown vers le prompt original.
- Sa date de création.
- Les éventuelles relations documentaires complémentaires.

Respecter les conventions de nommage précédemment définies.

Exemple : `M004-F021-P002-reference.md`.

Ne pas recopier le contenu intégral du prompt original dans chaque fichier de référence.

Ne pas demander à l'IA de générer manuellement les documents de référence.

Le programme doit gérer leur création, leur nommage, leurs métadonnées et leurs liens.

## 4. Source originale unique

Chaque demande utilisateur doit disposer d'une source originale canonique.

Les documents de référence, fragments et synthèses éventuels doivent être reliés à cette source.

Le programme doit pouvoir retrouver automatiquement :

- Le prompt original depuis une référence.
- Toutes les références associées à un prompt original.
- Les M et F concernés.
- Les tests et audits associés.
- Les commits associés.
- Les éventuels fragments et synthèses dérivés.

Une modification du chemin du document original ne doit pas entraîner la perte de ses relations.

Utiliser les identifiants stables pour résoudre les liens.

## 5. Responsabilités de l'agent principal

Lorsqu'un agent reçoit une nouvelle demande significative, il doit :

1. Identifier les M, F ou ST concernés.
2. Transmettre le prompt original et les identifiants concernés au programme.
3. Vérifier que l'enregistrement a réussi.
4. Poursuivre le développement.

L'agent ne doit pas relire l'ensemble de la roadmap ou des anciens prompts lorsque cela n'est pas nécessaire.

Le programme doit fournir des mécanismes de recherche ciblée pour retrouver les fonctionnalités pertinentes.

Si une association est incertaine, conserver le prompt original et signaler l'association à résoudre plutôt que d'inventer une destination.

Ne pas effectuer d'appel supplémentaire à un modèle IA pour le classement ordinaire.

## 6. Future fonctionnalité de découpage spécialisé

Ajouter à la roadmap une fonctionnalité indépendante destinée à la création d'un Skill spécialisé dans le découpage des prompts.

Nom indicatif : `prompt-split`.

Ce Skill doit être utilisé par une IA spécialisée, uniquement lorsque l'utilisateur demande explicitement cette opération.

Son fonctionnement futur doit permettre :

- D'analyser un prompt original concernant plusieurs fonctionnalités.
- D'identifier les exigences applicables à chacune.
- D'extraire les passages pertinents.
- De préserver les contraintes communes.
- De préserver les dépendances entre fonctionnalités.
- De générer des fragments documentaires associés aux F concernées.
- De relier les fragments au document original.

Le découpage doit s'arrêter par défaut au niveau F.

Un découpage au niveau des sous-tâches ne doit être réalisé que sur demande explicite.

Ne jamais supprimer ou écraser le prompt original.

Les fichiers de référence existants doivent rester exploitables et pouvoir être associés aux fragments générés.

Préparer dès maintenant les métadonnées et relations nécessaires, mais ne pas implémenter le Skill complet dans le cadre de la migration actuelle.

## 7. Future fonctionnalité de synthèse spécialisée

Conserver la fonctionnalité indépendante `prompt-consolidation` précédemment définie.

Elle doit permettre à une IA spécialisée de consolider les prompts, références et éventuels fragments applicables à une même tâche.

Le résultat doit être enregistré dans un fichier `prompt.md` à la racine du dossier concerné.

La synthèse doit prendre en compte les rectifications, contradictions, exigences remplacées et contraintes encore applicables.

Préserver tous les documents sources.

Le programme doit détecter automatiquement lorsqu'une synthèse devient obsolète, sans déclencher sa régénération.

Le découpage et la consolidation constituent deux opérations distinctes.

L'utilisateur doit pouvoir demander l'une sans déclencher automatiquement l'autre.

## 8. Absence d'exécution automatique des Skills spécialisés

Ne jamais déclencher automatiquement le découpage ou la consolidation sémantique :

- Lors de la réception d'un prompt.
- Lors de l'enregistrement d'une demande.
- Lors de la création d'une fonctionnalité.
- Lors d'un commit ou d'un merge.
- Lors d'une exécution de tests.
- Lors d'un audit.
- Lors d'une reprise de tâche.
- Lors d'une publication.
- Lors d'une migration documentaire.

Ces opérations doivent rester facultatives.

Elles ne doivent pas constituer des prérequis à la réalisation ou à la validation d'une fonctionnalité.

## 9. Intégration avec les tests, audits et changelog

Les documents de référence doivent pouvoir être utilisés dans les relations entre prompts, tests, audits, commits et versions.

Le programme doit pouvoir remonter d'une référence vers le prompt original lorsque nécessaire.

Préserver la distinction entre une demande originale, une référence, un fragment et une synthèse.

Adapter les mécanismes de génération du changelog afin qu'ils affichent les références documentaires pertinentes sans multiplier inutilement les liens identiques.

## 10. Migration et validation

Appliquer ces règles à l'ensemble des M, F et sous-tâches existants.

Préserver les éventuels fragments historiques déjà disponibles.

Ne pas déclencher de nouveau découpage pendant la migration.

Ajouter les tests automatisés permettant de vérifier :

- L'enregistrement intégral d'un prompt concernant une seule F.
- L'enregistrement d'un prompt concernant plusieurs F.
- La création automatique des fichiers de référence.
- La conservation d'une source originale unique.
- La résolution des liens.
- La navigation inverse entre documents.
- Les relations avec les tests et audits.
- La conservation des références après renommage ou déplacement.
- L'absence de découpage automatique.
- L'absence de consolidation automatique.
- L'absence d'appels automatiques à une IA spécialisée.

Conserver toutes les autres exigences du prompt précédent, notamment la suppression définitive d'OpenSpec, la migration globale de la roadmap, les conventions de nommage, la conservation de l'historique et l'adaptation des projets enfants.