---
schema_version: 1
id: REV-010
type: review
title: Qualification du module Graphify
status: implemented
summary: Mesures Windows, qualification Copier, constats de la revue indépendante et contrôles ouverts.
tags: [automation, ai-agents]
relations:
  - {type: validates, target: DEC-010}
  - {type: relates_to, target: GUIDE-012}
evidence:
  - code/tests/modules/test_graphify.py
  - code/template/.blueprint/modules/graphify/requirements.lock
  - openspec/changes/integrate-graphify/tasks.md
created_on: '2026-12-01'
---

# Qualification du module Graphify

## Périmètre et méthode

Essais Windows x64, Python 3.11.5, `graphifyy==0.9.124`, dépôt au
commit de base `c2114c0` avec le chantier local. Git 2.56 a servi aux essais
Copier. Git 2.22, premier exécutable du PATH de ce poste, ne comprend pas
l'option d'initialisation utilisée par Copier via DevBlueprint.

Le catalogue et le verrou proviennent du rendu Copier. Le projet racine
active l'installation privée et indexe `code/src`. Les enfants conservent
la politique facultative. Le package, le template et le socle déclarent 0.1.2.

## Fichiers et décisions du chantier

| Emplacement | Changement |
| --- | --- |
| `code/template/.blueprint/modules/graphify/` | Manifeste du module, paramètres, schéma, installateur, verrous standard et sémantique, recette Docker, adaptation de Skill et export HTML local. |
| `.blueprint/modules/graphify/`, `.blueprint/base.json` | Copie auto-hébergée issue du rendu et empreintes des fichiers gérés. |
| `project.yml`, `blueprint.lock.yml`, `config/modules/graphify.yml` | Activation privée, versions et périmètre du produit. |
| `code/src/devblueprint/` | Nouveaux services `graphify.py`, `graphify_integrity.py` et `graphify_skills.py`. Branchement dans `cli.py`, `modules.py`, `external_tools.py`, `agent_catalog.py` et `environment.py`. |
| `distribution.yml` et fichiers `.gitignore` | Catalogue obligatoire dans la distribution et exclusions des fichiers de Skill générés. |
| `code/tests/` | Essais du module et de la recette Docker, mise à jour du cas de module planifié dans `integration/test_cli.py`. |
| `openspec/changes/integrate-graphify/`, `docs/` | Proposition, design, exigences, tâches, roadmap, décision, guide, revue et pages de tags synchronisées. |

Les choix d'implémentation portent sur la version 0.9.124, le périmètre
`code/src` du dépôt principal, le rendu Canvas amont et la conservation des
générations modifiées manuellement. Aucun changement de version produit ni
publication distante ne fait partie de ce chantier.

## Mesures sur le produit

Une reconstruction a traité 26 fichiers, produit 513 nœuds, 2 553 relations,
888 305 octets de JSON et 5 846 octets de rapport. Le temps écoulé était de
23,63 s via le point d'entrée de la CLI, dont 18,00 s pour la génération.
Après modification d'un fichier, l'actualisation a pris 17,26 s, dont
12,11 s pour la génération. Le journal de Graphify confirme une seule source
réanalysée. Le JSON actualisé pesait 888 115 octets et le rapport 6 260.

| Recherche de ModuleContext | Durée | Octets de sortie |
| --- | ---: | ---: |
| `rg -n --fixed-strings` | 0,055 s | 2 255 |
| Graphify, budget 100, plafond 4 lignes | 5,27 s | 740 |
| Graphify, budget 500, plafond 15 lignes | 5,66 s | 1 978 |
| Graphify, budget 2 000, plafond 40 lignes | 7,65 s | 4 109 |

Chaque valeur correspond à une exécution locale. Les octets de Graphify
incluent l'enveloppe JSON. Le temps comprend la vérification de l'installation.
Ces mesures sont des observations de développement sous charge.

Vérifications dans les sources au moment de la mesure :

| Recherche | Source retrouvée |
| --- | --- |
| `parser` | `cli.py`, ligne 21 |
| `ModuleContext` | `modules.py`, ligne 415 |
| `effective` | `modules.py`, ligne 294 |
| `assert_trusted_assets` | `modules.py`, ligne 245 |
| `Network` | `doc_network.py`, ligne 42 |
| `Catalog` | `agent_catalog.py`, ligne 45 |
| `render` | Trois définitions candidates dans la distribution, les sections documentaires et le registre de releases. |

La dernière génération de qualification contient 26 fichiers, 513 nœuds et
2 561 relations. Après une interrogation, une actualisation supplémentaire a
réanalysé un fichier en 13,17 s de génération. Le cache amont contient un
horodatage de consultation qui peut varier sans invalider les données AST.
La requête qualifiée sur le symbole de distribution a
confirmé la définition dans `distribution.py`, ligne 218.

## Projet enfant et sécurité

Le test réel crée deux enfants Copier et un registre temporaire. Il vérifie
l'absence de binaire et de Skill avant activation, l'installation hors ligne
à partir des roues verrouillées, la configuration, le diagnostic, le partage
et le détachement des références. Il contrôle la préservation des sources
manuelles, de `AGENTS.md` et de la configuration lors d'une mise à jour Copier.

Les fichiers Python et C# d'essai contiennent de vraies classes. La suite
vérifie les chemins sources, les arêtes extraites, un parcours, un symbole
inconnu et la limitation des sorties. Elle exerce les ajouts, modifications,
renommages, suppressions, changements de branche et de configuration.
La jonction Windows et le lien physique dirigés vers une source extérieure
sont exclus, ainsi que les fichiers ignorés, les noms sensibles et une clé
privée de test. L'échec injecté d'une extraction préserve le graphe publié.

## Revue Elephant Goldfish

Un relecteur indépendant en contexte neuf a comparé la spécification au code
en lecture seule. La revue a relevé deux écarts bloquants et cinq majeurs.

| Constat | Traitement |
| --- | --- |
| Réutilisation validée par la seule version de la CLI | Inventaire SHA-256 des fichiers installés conservé dans le registre. Le test modifie un fichier du package et vérifie la réparation. |
| Garantie d'exclusion des secrets trop large | Spécification bornée aux filtres observables. Les exclusions Git et projet s'appliquent aussi au document sémantique. |
| Graphe tronqué déclaré frais | Vérification des empreintes du JSON, du rapport et du HTML. Test de corruption du JSON. |
| Provenance perdue lors de la troncature | La réponse identifie la génération, le graphe et la première source reconnue quand l'amont la fournit. |
| Commandes de la référence amont visant un autre dossier | La Skill réutilise la partie compatible de la référence officielle et fournit les commandes DevBlueprint. |
| Volume d'entrée et rétention illimités | Plafonds explicites et retrait de la génération remplacée lorsque son inventaire reste intact. |
| Alternatives peu explicites | DEC-010 et le design OpenSpec décrivent les compromis entre recherche textuelle, analyse directe et copie filtrée. |

## Limites de qualification

Firefox a chargé la visualisation en mode headless, avec les accès HTTP et
HTTPS dirigés vers un proxy hors ligne. Le canvas a terminé son initialisation
et la recherche puis la sélection du nœud `ModuleContext` ont fonctionné.
L'essai de configuration d'un enfant Hermes seul vérifie la référence amont
et la découverte de la Skill par DevBlueprint. Une installation temporaire du
profil sémantique a accepté les roues verrouillées et chargé le client
Graphify pour Ollama avec son adresse de boucle locale. La roue de distribution
contient 118 fichiers du template et de ses contrats.

Le test Docker est livré pour le job Linux de la CI. Le binaire Docker est
absent de ce poste. Les sessions Hermes, l'ouverture graphique dans VS Code
et l'inférence avec un modèle Ollama chargé restent à qualifier. Les tâches
et les fichiers de configuration peuvent être vérifiés indépendamment.
Aucun serveur, modèle, compte distant ou graphe publié n'a été créé.

La suite Windows `pytest code/tests -m "not docker"` avec les tests réseau
activés compte 126 réussites, 4 tests ignorés et 3 échecs. Les trois tests
Docker sont hors de cette sélection. Les deux tests Graphify sur le projet
enfant et la mise à jour auto-hébergée passent. Le changement OpenSpec a été
validé en mode strict. Le contrôle du changelog signale un écart déjà présent
sur le commit de départ entre le journal et le registre de releases.

Trois tests hors Graphify échouent aussi sur une copie du commit de départ :
le hook Git en présence d'un dollar dans le chemin Python, le contrôle du
Gitmoji de `c2114c0` et le rejet du chemin SSH du workspace distant. Le
changement OpenSpec reste ouvert pour les qualifications restantes.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=4a8374e6e4fbfeaf095c33ecf9b75f436b33ed965a2cc8cf7ba5d4ccb60eb979 -->

## Tags

- [Automation](../tags/automation.md)
- [Ai Agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=743a306c598c1e835b2084802af42a3654b4ce297a16957d150322f007b38b73 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [DEC-010 — Séparer le graphe de code et le réseau documentaire](../decisions/dec-010-s-parer-le-graphe-de-code-et-le-r-seau-documentaire.md) |
| Associé à | [GUIDE-012 — Naviguer dans le code avec Graphify](../guides/guide-012-naviguer-dans-le-code-avec-graphify.md) |

<!-- blueprint:relations:end -->
