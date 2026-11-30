---
schema_version: 1
id: DEC-004
type: decision
title: Réseau documentaire Markdown de DevBlueprint V0.1
status: implemented
summary: Contrat distinct pour les fiches de tags, résolution locale par ID et artefacts dérivés.
tags: [documentation]
relations:
  - {type: relates_to, target: DEC-001}
---

# Réseau documentaire Markdown de DevBlueprint V0.1

Une fiche de tag est un nœud Markdown mais suit un schéma distinct. Son ID
`TAG-<nom>` dérive de son nom canonique. Les documents métier conservent
leurs ID, types, statuts et cibles de relation existants. La séparation
permet aux fiches d'avoir un résumé provisoirement vide et aux
commandes métier de garder leurs règles d'allocation et de validation.

Le YAML fait foi. La CLI résout les relations locales par ID, calcule les
relations inverses et génère les vues Markdown et JSON à la demande. Les
relations externes utilisent le couple projet et ID. Le projet peut
déclarer une URL HTTPS exacte pour une destination connue. Une destination
sans URL déclenche un avertissement ou une erreur selon la politique.

Les zones générées portent une empreinte du texte produit. Elle distingue
une vue périmée d'une modification directe de la vue. La synchronisation
prépare toutes les écritures avant application, conserve les octets
manuels et signale les conflits. Pour les nouveaux besoins, la V0.1
privilégie les tags plats. Les tags hiérarchiques et les migrations
automatiques de tags suivront un contrat de chemins et de traçabilité.

L'index réunit documents, fiches, appartenances et relations dans deux
collections. Il s'accompagne du rapport de validation existant. Cela
permet aux consommateurs de charger un seul graphe et aux agents de
parcourir le YAML courant lors d'une recherche locale.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=b259bc6de962b3c47af28c34cb7fbb935bbb09ad61206d22f9f8d6e43531b944 -->

## Tags

- [Documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=fd48e51a6960fbea0679b649646c96e0af616c37803eba4e970d48cbfc9b48b0 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-001 — Choix techniques de la V0.1](decisions.md) |

<!-- blueprint:relations:end -->
