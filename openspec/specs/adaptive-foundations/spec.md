# Fondations des agents adaptatifs

## Purpose

Décrire la distribution des compétences et les validations obligatoires du
socle DevBlueprint V0.1. Les commandes de préparation restent utilisables
dans un projet sans runtime IA.

## Requirements

### Requirement: Verrouiller les outils obligatoires

Le socle MUST activer OpenSpec, Markdownlint et Lychee pour les projets
déclarant une cible de développement ou de CI. Les vérifications MUST
réutiliser les installations compatibles et le verrou du projet.

#### Scenario: Contrôler un projet de développement sans outil installé

- **WHEN** l’opérateur exécute `blueprint validate`
- **THEN** le rapport signale les outils indisponibles
- **AND** la commande ne télécharge aucun outil

#### Scenario: Distribuer le catalogue complet

- **WHEN** Copier génère un projet enfant
- **THEN** le catalogue inclut les outils facultatifs planifiés
- **AND** les outils désactivés ne sont ni installés ni exposés aux agents

### Requirement: Vérifier les liens locaux hors ligne

DevBlueprint MUST exécuter Lychee pour les liens locaux et fragments des
documents couverts. Le passage Internet MUST être configurable.

#### Scenario: Un document référence une destination locale inexistante

- **WHEN** le réseau Internet est désactivé et la validation s’exécute
- **THEN** Lychee signale la source et la validation échoue

### Requirement: Réutiliser les Skills officielles OpenSpec

La configuration MUST utiliser OpenSpec pour générer ses propres Skills
selon les runtimes actifs. Elle MUST préserver les spécifications, changements
et fichiers personnalisés.

#### Scenario: Relancer la configuration sur un projet existant

- **WHEN** une configuration et un changement OpenSpec existent
- **THEN** les fichiers existants sont préservés
- **AND** la CLI officielle valide les exigences et tâches

### Requirement: Composer les Skills à la demande

Le catalogue MUST valider les références et cycles avant de préparer un
workflow. Le plan MUST distinguer le préchargement et les Skills des étapes.

#### Scenario: Sélectionner une étape d’un workflow généraliste

- **WHEN** le projet demande une étape précise du workflow `feature`
- **THEN** le plan contient les Skills de démarrage et l’étape demandée
- **AND** la planification ne déclenche aucun appel à un modèle

### Requirement: Adapter la préparation au profil et au modèle

La planification MUST distinguer modèle, runtime, profil et mode. Le mode
`constrained` MUST exiger un profil et annoncer les limites déclaratives.
Le mode `autonomous` pour un modèle identifié MUST vérifier ses capacités.

#### Scenario: Sélectionner un profil encadré

- **WHEN** l’utilisateur prépare le contexte du profil `classifier`
- **THEN** le plan fournit au plus un document sous forme de références
- **AND** aucune session de modèle, délégation ou publication n’est lancée
