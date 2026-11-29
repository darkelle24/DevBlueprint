# Changelog DevBlueprint

Conserve les entrées structurées du premier parent dans l’ordre décroissant
et l’historique éditorial après le marqueur de fin. Pour chaque entrée, place
le marqueur de SHA complet avant le titre, puis la date Git et le SHA abrégé
en code avec le lien canonique disponible. Décris tous les changements
significatifs du diff et leurs effets, y compris les tests et la configuration.
Les titres et points sont rédigés selon la politique Git du projet.

Le format détaillé utilise un titre Gitmoji, type et scope, une rubrique
`#### Résumé` et des catégories `#### <gitmoji> <libellé>` contenant des points
qualifiés. Une qualification est `<gitmoji> <type>(<scope>)`. Plusieurs scopes
sont séparés par des virgules. Plusieurs qualifications pour un changement
indissociable sont séparées par une virgule et une espace. Une seule
description suit les qualifications. Ajoute la rubrique
`#### Références et traçabilité` lorsqu'elle contient des liens vérifiés.

Avec un changement de version du produit, ajoute la règle Markdown `---`
avant `## 🔖 VERSION X`, la métadonnée `**Changement de version : A → X**`
et `### Résumé de la version` avec un à cinq points qualifiés couvrant la
période complète. Décris aussi le commit de version lui-même.

Pour les projets existants utilisant le format legacy, conserve le titre
historique, une catégorie en gras et la rubrique `**Impact**`. Passe au format
détaillé avec une migration revue qui préserve les entrées et références.
