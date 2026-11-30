---
schema_version: 1
id: REF-001
type: reference
title: Contrats V0.1 et extensions prévues
status: implemented
summary: Sources de vérité et contrats complémentaires.
tags: []
relations: []
---

# Contrats V0.1 et extensions prévues

Le contrat `git.schema.json` valide les surcharges du projet dans
`config/git.yml`. `.blueprint/git/defaults.yml` porte les comportements par
défaut, notamment le début de couverture et l'exemption fondée sur le diff.
Les marqueurs SHA, les qualifications et les séparateurs Markdown du
changelog sont contrôlés par le lecteur structuré. Les documents REV
emploient `document.schema.json` pour l'en-tête et
`audit.schema.json` pour `extensions.audit`. La CLI rattache l'audit à un
SHA complet et vérifie les relations, les anomalies et les verdicts.
Le rapport d'audit réutilise `validation-report.schema.json` pour le
résultat de validation et ajoute les données de préparation de release.
[Guide Git](../guides/git-standard.md)

Les contrats candidats résident sous `.blueprint/schemas/` dans le
template. Les schémas
du package vérifient les données des projets avec Draft 2020-12. Les
`extensions` du projet, des documents et des cibles Docker permettent d'ajouter
du contexte, selon leurs contrats respectifs. Les paramètres de module sont
validés par le schéma embarqué dans le package. Le lockfile versionné encode des
empreintes SHA-256 de fichiers texte, et npm vérifie les empreintes SHA-512 des
archives verrouillées.

`document.schema.json` garde les sept types métier et les cinq relations.
`tag.schema.json` valide les fiches thématiques, dont l'ID suit
`TAG-<nom>`. `documentation-index.schema.json` décrit la projection
des documents et tags, les chemins relatifs, l'archivage et les relations
orientées. `validation-report.schema.json` couvre le rapport en JSON.
La section optionnelle `documentation` du projet règle les résumés, la
taille des index de tags, les backlinks Markdown et les cibles HTTPS
externes. Les valeurs exportables, dont titres et résumés, sont publiques
pour les consommateurs de l’index et doivent être exemptes de secrets.
Les dates métier, les preuves, les extensions et le corps des documents
restent dans les sources. Les titres et résumés sont des champs destinés
à la consultation et à l'export.
[Guide du réseau documentaire](../guides/documentation.md)

Le contrat `agent-catalog.schema.json` définit les Skills, workflows,
profils et capacités de modèle. Le catalogue livré et `config/agents.yml`
utilisent les mêmes définitions. Les contrôles Python valident les
références, l’activation, les cycles et la compatibilité.
Le contrat `module.schema.json` définit les politiques `required`,
`default_enabled` et `optional`, les usages et les architectures.
`event.schema.json`, `trigger.schema.json` et `policy.schema.json`
pourront séparer événements, conditions, modes et exigences de preuve.
`migration.schema.json`, `publication.schema.json` et `roadmap.schema.json`
pourront préciser les sources, les validations et les règles d'intégration.

## Elephant Goldfish

Une intégration future déclare la compatibilité agent dans le manifeste
`module`, inscrit les événements pris en charge et les active au niveau du
projet. Elle devra définir des profils et laisser le projet ajuster le périmètre
des revues, en particulier pour les corrections mineures. Pour une revue
requise, une preuve devra faire référence au jeu de fichiers ou à l'empreinte
de la révision effectivement examinée. Codex utilisera l'intégration officielle
si la version et le contexte sont compatibles. L'adaptateur Hermes est à
concevoir et à tester. La V0.1 expose le catalogue et la simulation de politique.
