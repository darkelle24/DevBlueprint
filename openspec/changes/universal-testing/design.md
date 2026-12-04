# Conception du module de tests

## Context

[DES-109](../../../docs/design/des-109-moteur-universel-de-tests.md) est la référence d’architecture, d’état des lieux et de qualification. Le manifeste fait autorité pour les lots et dépendances.

## Goals / Non-Goals

Qualifier en M02 une interface commune hors ligne, l’isolation, la réutilisation et le parallélisme borné. Ne pas modifier M01 ni maintenir de catalogue d’adaptateurs. Ni développement ni activation dans cette proposition.

## Decisions

- Contrat indépendant du framework : déclaration d’abord, script local ensuite, adaptateur local seulement si nécessaire.
- Distinguer identité d’environnement, workspace, code, exécution et preuve : réutiliser les dépendances sans confondre deux candidats.
- Dégrader vers un périmètre plus large si l’impact ou la granularité ne peut pas être prouvé ; comparer aux suites complètes périodiques.
- Ne pas créer un second moteur d’événements. Qualification de publication et dérogations demeurent dans Release Management.

## Risks / Trade-offs

Le coût des workspaces propres est comparé aux risques de contamination. Un environnement persistant ne constitue pas un bac à sable pour du code non fiable. Le détail des protections et arbitrages figure dans DES-109.

## Migration Plan

Adoption facultative et progressive : inventorier les commandes existantes, ajouter les intégrations locales sans supprimer le chemin natif de repli, comparer leurs résultats, vérifier la conservation Copier. Aucune transformation des fichiers des enfants sans autorisation.

## Open Questions

Formats et compatibilité du protocole, deuxième framework, stockage et rétention des preuves, stratégie de snapshot et démarrage du pool. Trancher après les prototypes de qualification.
