---
name: blueprint-feature
description: Implémenter une fonctionnalité de la roadmap et consigner ses preuves.
---

# Implémenter une fonctionnalité de la roadmap

Avant toute modification, identifiez le périmètre et enregistrez le texte
original expurgé via `blueprint roadmap record-prompt --input <fichier>
--title <titre> --scope <ID> --apply --json`. Vérifiez la réussite de la
commande. Répétez `--scope` pour plusieurs F ; ne découpez pas la demande.
Ne créez pas de prompt ST sans demande explicite ou délégation dédiée.

Consultez `blueprint workflow plan feature`, puis
`blueprint roadmap context <ID> --purpose start` ou `--purpose resume`.
Dérivez les tests des critères et consignez les preuves réellement produites.
Ne déduisez pas une validation ou une publication de la présence d’un fichier.
