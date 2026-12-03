# Changelog DevBlueprint

Conserve les entrées structurées du premier parent dans l’ordre décroissant
et l’historique éditorial après le marqueur de fin. Pour chaque entrée, place
le marqueur de SHA complet avant le titre, puis la date Git et le SHA abrégé
en code avec le lien canonique disponible. Décris tous les changements
significatifs du diff et leurs effets, y compris les tests et la configuration.
Les titres et points sont rédigés selon la politique Git du projet.

Pour un journal structuré, vérifier `blueprint release reconcile`. Seul
un enregistrement de publication cohérent borne les changements livrés.
Le générateur réserve `UNRELEASED` au travail non publié et conserve les
cycles clos et les déploiements sans publication dans des sections séparées.
Modifier la source projet, pas le journal, puis exécuter
`blueprint changelog generate --apply` et `blueprint changelog validate`.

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

## Compatibilité et migrations

Dans une entrée incompatible, employer 💥, le marqueur `!` et la mention
visible **BREAKING CHANGE**. À proximité du résumé d’une release, signaler
les ruptures et interventions requises. Les conventions DevBlueprint
utilisent 🛠️ pour une migration, 🗑️ pour une dépréciation, 🦖 pour un ajout
ou retour de rétrocompatibilité et 📖 pour un guide. Indiquer si la
migration est obligatoire ou facultative.

Dans `migration_details`, préciser versions, composants, effets en
l’absence de migration, mode, prérequis, commande ou guide, référence
aux tests exécutés et risques résiduels. Pour une rupture sans action
de migration, justifier `migration_exemption`. Rattacher les entrées
au changement OpenSpec et aux identifiants de fonctionnalités connus.

Utiliser `compatibility_notes` pour les changements de contrat, les actions
manuelles, les dépréciations et les garanties de rétrocompatibilité. Dans
chaque note, renseigner `kind` (`contract`, `manual_action`, `deprecation`
ou `backward_compatibility`), `description` et les `references` utiles.
Les liens sont interprétés depuis le changelog.

Pour une migration obligatoire ou une commande proposée, `validation`
désigne un fichier commité décrivant les tests réellement lancés. Dans
`verification`, indiquer `tools` (`existing`, `adapted`, `created` ou
`manual-reviewed`) et confirmer `tests_passed`,
`customizations_preserved` et `recovery_verified`. Tester la commande et
le retour arrière sur un projet représentatif. Pour un outil externe, les
preuves et l’audit attestent l’existence et le comportement de la commande.
