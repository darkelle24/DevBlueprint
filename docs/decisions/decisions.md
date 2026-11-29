---
schema_version: 1
id: DEC-001
type: decision
title: Choix techniques de la V0.1
status: implemented
summary: Choix d'implémentation adoptés pour le prototype.
tags: []
relations: []
---

# Choix techniques de la V0.1

- Hatchling embarque la racine Copier dans la roue et alimente le sdist depuis la
  même source. Argparse fournit l'interface sans bibliothèque de CLI additionnelle.
- Copier rend des versions distinctes dans des répertoires temporaires. Une
  comparaison par fichier applique la propriété des chemins et signale les
  modifications concurrentes. Git fournit le point de sauvegarde réversible et
  une option explicite accepte une résolution manuelle des fichiers partagés.
  [Documentation Copier](https://copier.readthedocs.io/en/stable/reference/settings/)
- PyYAML lit et écrit les configurations UTF-8. JSON Schema Draft 2020-12 valide
  les contrats. FileLock sérialise les mutations du projet et du registre.
- Markdownlint CLI2 fournit un CLI maintenu et une intégration VS Code. Le
  manifeste npm et son lockfile intégral fixent les transitives et leurs empreintes.
  La recette de référence utilise l'image Node officielle épinglée par digest.
  [Markdownlint CLI2](https://github.com/DavidAnson/markdownlint-cli2) ·
  [Image Node officielle](https://hub.docker.com/_/node)
- Les contributions VS Code sont des fragments identifiés dans les métadonnées
  des modules. L'intégration V0.1 expose les fragments actifs et génère sur
  demande un espace de travail local. Les fichiers JSONC du projet sont préservés.
- L'arborescence Python reste modulaire au niveau des fichiers. Elle regroupe le
  SDK et le registre dans `modules.py`, les intégrations dans `environment.py`,
  et le rendu et les migrations mécaniques dans `distribution.py`. Les contrats
  ont une seule source dans le template livré. Le placement et le cycle
  d'évolution sont précisés par la [décision d'auto-hébergement](self-hosting.md).

Le cahier des charges valide la distribution de tout le catalogue fonctionnel.
Les autres choix de cette page sont des décisions d'implémentation prises pour
la V0.1, sans approbation humaine distincte.
