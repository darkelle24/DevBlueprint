# Intégrer le module facultatif Graphify

## Why

Le cycle V0.2 est ouvert. Le catalogue contient un emplacement Graphify planifié.
Les agents ont besoin de retrouver des symboles et leurs dépendances dans le
code sans charger tout le dépôt.

## What Changes

- Activer le cycle de vie du module facultatif avec le registre et le verrou existants.
- Construire un graphe local à partir d'une sélection de sources explicite.
- Interroger les artefacts officiels avec des limites de taille et de fraîcheur.
- Distribuer les points d'entrée agents, Docker et VS Code selon l'activation.

## Capabilities

### New Capabilities

- `graphify` décrit l'installation, la navigation et la préservation des sources.

### Modified Capabilities

Aucune.

## Impact

CLI Python, catalogue Copier, projet auto-hébergé et documentation. Les
relations YAML continuent de relever du moteur documentaire.
