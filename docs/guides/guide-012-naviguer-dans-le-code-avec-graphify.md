---
schema_version: 1
id: GUIDE-012
type: guide
title: Naviguer dans le code avec Graphify
status: implemented
summary: Installer Graphify, choisir les sources, actualiser le graphe et vérifier une relation dans le code.
tags: [automation, ai-agents]
relations:
  - {type: relates_to, target: DEC-010}
  - {type: relates_to, target: DES-001}
created_on: '2026-12-01'
---

# Naviguer dans le code avec Graphify

## Installer dans un projet enfant

Graphify est facultatif. Sur une cible de développement ou de CI, utiliser Git
et Python 3.11.5 à 3.14 avec des roues disponibles pour la plateforme.

~~~shell
blueprint module enable graphify
blueprint module install graphify
blueprint module configure graphify
blueprint graphify doctor
blueprint graphify build
blueprint graphify query "ModuleContext"
blueprint graphify explain "ModuleContext"
blueprint graphify path "ModuleContext" "Project"
~~~

Le registre partage les installations compatibles. L'option `--mode project`
de la commande d'activation place l'environnement dans le projet. Le SDK
vérifie les roues de `graphifyy==0.9.124` et leurs dépendances avec pip,
puis conserve les empreintes des fichiers installés dans le registre utilisateur.
Le diagnostic contrôle cet inventaire et la version de la CLI. Les caches
de bytecode Python sont exclus de l'inventaire. Protéger en écriture le
registre, les environnements et les artefacts comme le reste du compte.

`blueprint module update graphify` répare ou réutilise la version verrouillée.
`blueprint module disable graphify` retire la Skill générée.
`blueprint module uninstall graphify` détache le projet du registre. Le SDK
préserve une installation partagée et les configurations rédigées à la main.
Une Skill personnalisée doit être mise à l'abri avant son retrait.

## Choisir les sources

Le fichier `config/modules/graphify.yml` appartient au projet. Les champs
suivants sont interprétés par DevBlueprint.

~~~yaml
schema_version: 1
values:
  include: [code/src]
  exclude: ["code/src/internal/*"]
  refresh: manual
  semantic: false
  max_results: 40
  max_depth: 2
  token_budget: 2000
~~~

Par défaut, le module utilise le répertoire logique `code` de `project.yml`.
Dans DevBlueprint, `code/src` limite le graphe au produit Python. Ajouter un
répertoire de sources dans `include` pour élargir explicitement l'analyse.
Git fournit les fichiers suivis et les fichiers nouveaux non ignorés. Les
règles d'exclusion s'appliquent aussi aux fichiers suivis désormais ignorés.
Le filtre conserve les extensions de code autorisées et exclut dossiers
cachés, dépendances, sorties de build, configuration et artefacts du projet.
Il écarte les liens symboliques, jonctions Windows, liens physiques multiples,
fichiers binaires, noms sensibles et certaines signatures de clés et jetons.

Un secret intégré à du code sous un nom ordinaire peut échapper aux filtres.
Réserver le périmètre à des sources adaptées au public du graphe. Les limites
sont de 8 Mio par fichier, 128 Mio de sources et 10 000 fichiers. Une erreur
de taille invite à réduire le périmètre.

## Construire et interroger

| Commande `blueprint graphify` | Effet |
| --- | --- |
| `status` | Indique l'état désactivé, absent, obsolète ou frais. |
| `doctor` | Vérifie l'installation utilisée par le projet. |
| `build`, `update` | Produit le premier graphe ou met à jour une génération devenue obsolète. |
| `rebuild` | Reconstruit depuis une copie filtrée des sources. |
| `query "termes"` | Cherche des relations avec `--depth`, `--budget` et `--limit`. |
| `explain "symbole"` | Décrit le symbole et ses relations. |
| `path "A" "B"` | Recherche un chemin entre deux symboles. |
| `open`, `report` | Ouvre le HTML local ou le rapport Markdown avec l'application associée. |

Le fichier `current.json` sous le chemin logique `artifacts/graphify` désigne
la génération publiée. Son dossier contient le JSON, le rapport, le HTML,
le manifeste, le cache amont et les métadonnées DevBlueprint. Le rendu Canvas
officiel fonctionne avec un fichier local. Chaque génération complète remplace
la précédente sous verrou. Une génération modifiée sur disque est préservée.
La vue HTML et le rapport peuvent contenir des chemins et des noms métier.

Une requête renvoie le texte de Graphify, le chemin du graphe et l'identifiant
de génération. La limite porte sur les lignes et la taille du texte. Le
budget natif de `query` est complété par un plafond de quatre caractères par
unité. Ce plafond ne mesure pas les tokens d'un modèle. Si `truncated` est
vrai, affiner la question. Lire le fichier et la ligne indiqués avant de
conclure. Une arête `EXTRACTED` et une arête `INFERRED` ont des provenances
différentes. Un nom ambigu demande une requête plus précise.

## Actualisation, éditeur et agents

Le mode initial est `manual`. En mode `on-demand`, une interrogation peut
actualiser le graphe. En mode `after-task`, le workflow appelle explicitement
`blueprint graphify after-task`. En mode `git-hook`, l'opérateur peut ajouter
`blueprint graphify git-hook` à son hook post-checkout existant et retirer cette
ligne pour désactiver le déclenchement. Ces points d'entrée analysent le code
localement. Ils ne nécessitent aucun processus permanent.

Exécuter `blueprint vscode export` et ouvrir le workspace produit sous
`.local/generated` pour utiliser les tâches Graphify. Le workspace exporté
préserve les tâches personnalisées du dépôt. Codex découvre la Skill
`blueprint-graphify` après configuration. Hermes peut charger le même dossier
de Skills du projet via `skills.external_dirs` dans le profil choisi.
L'adaptation sélectionne la référence de navigation de la roue officielle.
La configuration globale des agents relève de l'opérateur.

Commencer par `blueprint doc search` pour retrouver une décision ou une
spécification, puis interroger Graphify pour retrouver les symboles impliqués.
La recherche textuelle reste adaptée aux chaînes exactes. Les requêtes
bornées et la sortie `--json` conviennent aux profils guidés ou contraints.

## Analyse sémantique facultative

Avec `semantic: true`, réexécuter `blueprint module install graphify` pour
installer le client Ollama verrouillé dans un environnement distinct. La
commande suivante sélectionne un seul Markdown du répertoire documentaire.

~~~shell
blueprint graphify semantic docs/README.md --model MODELE_LOCAL
~~~

Le service Ollama doit déjà écouter sur la boucle locale au port 11434 et
disposer du modèle choisi. La commande produit une génération sémantique
séparée. Aucun modèle n'est téléchargé par DevBlueprint. Vérifier la
configuration du service et la destination réelle de ses modèles. Le parcours
avec un modèle en exécution reste à qualifier.

## Langages, Docker et dépannage

L'essai sur deux fichiers réels vérifie des symboles Python et C#, une classe
dérivée et des relations extraites. La résolution dynamique, la réflexion,
les appels virtuels et le code généré demandent une vérification dans les
sources. GDScript est exclu du périmètre de cette version. Les autres
extensions acceptées n'ont pas fait l'objet de la même qualification.

La recette `docker/Dockerfile` du module utilise l'installateur Python
verrouillé dans une image de développement ou de CI. Le plan de production
exclut Graphify. La variable `DEVBLUEPRINT_GRAPHIFY_WHEELS` permet de fournir
un répertoire local de roues pour des installations hors ligne.

Si le graphe est obsolète, exécuter `update`. Si l'installation échoue,
vérifier la version Python, l'accès à PyPI et les roues de la plateforme.
Si aucun fichier ne passe le filtre, examiner les chemins et les règles Git.
Pour contrôler le projet, utiliser `blueprint validate` et le test réel
`code/tests/modules/test_graphify.py`.

[Graphify CLI](https://docs.graphify.com/) · [Distribution verrouillée](https://pypi.org/project/graphifyy/0.9.124/)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=4a8374e6e4fbfeaf095c33ecf9b75f436b33ed965a2cc8cf7ba5d4ccb60eb979 -->

## Tags

- [Automation](../tags/automation.md)
- [Ai Agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=3e70e39f9e6f4bbfaae462c7aa5df2a9ce097388f358d8432c607f631436750d -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-010 — Séparer le graphe de code et le réseau documentaire](../decisions/dec-010-s-parer-le-graphe-de-code-et-le-r-seau-documentaire.md) |
| Associé à | [DES-001 — Roadmap globale de DevBlueprint](../design/roadmap.md) |

<!-- blueprint:relations:end -->
