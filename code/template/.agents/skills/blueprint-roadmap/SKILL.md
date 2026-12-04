---
name: blueprint-roadmap
description: Consulter la roadmap et tenir les documents du cycle de développement.
---

# Feuille de route et cycle de développement

Utilisez `blueprint roadmap next` pour voir les cibles et les blocages,
puis `blueprint roadmap show <ID>`.
Préparez le contexte avec `blueprint roadmap prompt <ID> --mode guided`.
Ajustez le mode aux capacités du runtime et à l’accord de l’opérateur.

Pour un dossier natif, utilisez `blueprint roadmap context <ID> --purpose
start --json` ou `--purpose resume`. Consultez `missing` et `truncated` avant
d’inférer l’état du travail ; la commande n’écrit ni ne synchronise rien.

Lors d’un report ou d’une subdivision, gardez l’identifiant d’origine
et validez les dépendances. Créez uniquement le document nécessaire avec
`blueprint roadmap create <type> --owner <ID> --title <titre>` ; examinez
la simulation avant `--apply`. Consultez `blueprint roadmap schema <type>`
avant de modifier des métadonnées via `blueprint roadmap set`.
Reliez les preuves de livraison au registre de releases.
Consultez `blueprint roadmap versions` pour distinguer cible, déploiement et
publication. Ne déduisez pas une livraison de l’état documentaire.
Exécutez `blueprint roadmap validate` et les vérifications du projet.
Consultez [le guide](../../../.blueprint/instructions/roadmap.md).

Garde les identifiants indépendants de la version. Laisse `targets: []`
pour les mineures et patchs futurs. Utilise la suggestion de release par
fonctionnalité après qualification et audit du candidat.
