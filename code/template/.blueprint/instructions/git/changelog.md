# Changelog DevBlueprint

Conserve les entrées structurées du premier parent dans l’ordre décroissant
et l’historique éditorial après le marqueur de fin. Pour chaque entrée, place
le marqueur de SHA complet avant le titre, puis la date Git et le SHA abrégé
en code avec le lien canonique disponible. Décris tous les changements
significatifs du diff et leurs effets, y compris les tests et la configuration.
Les titres et points sont rédigés selon la politique Git du projet.

Adopter le journal continu en prévisualisant `blueprint changelog migrate
--timeline`, puis répéter avec `--apply`. Le registre est conservé. Le journal
affiche la version déclarée du dernier commit sans dépendre des releases.
Les ancres des périodes et les versions aux dates sont calculées depuis Git.
Après le commit, `blueprint changelog record --input <fichier.json> --json`
documente `HEAD` par défaut ; `--input -` lit stdin. Le
[schéma d’entrée](../../schemas/changelog-record.schema.json) exige `summary`
et `changes`. Les références sont relatives à la racine du projet. Fournir
`compatibility` pour une rupture et un `version_summary` d’un à cinq points
pour une transition. `--dry-run` montre l’entrée sans écrire ; `--details`
indique si les fichiers ont changé. En cas d’interruption, relancer avec
`--commit <SHA>` et le même JSON, sans amendement. Une entrée déjà différente
n’est pas remplacée. Sans JSON, `missing`, `draft` et `validate` restent des
outils de diagnostic, notamment pour le format historique.

Pour `references` et `migrations`, fournir les chemins et les ancres utiles.
Encoder `#` en `%23` lorsqu’il appartient au nom du fichier. La CLI résout
les métadonnées, valide les liens, déduplique et affiche les noms de fichier
par catégorie. `blueprint changelog index --json` expose les données
structurées dans `reference_details`, indexées par SHA.

Pour les anciens blocs, utiliser `blueprint changelog normalize-references
--dry-run --details --json`, examiner le diff et les exceptions, puis relancer
avec `--apply`. La commande sans `--details` retourne les compteurs et les
emplacements des exceptions. Les intitulés personnalisés et les destinations
sont conservés. Une rubrique ambiguë ou contenant un lien cassé est signalée
et reste intacte. Lorsque le projet utilise le registre, celui-ci garde la
présentation normalisée et les preuves de publication dans leurs champs
respectifs. Dans un journal Markdown sans registre, suivre la convention
`Changelog-Correction` pour enregistrer la migration dans Git.

Rattacher le registre et sa vue générée dans un commit
`docs(changelog)` réservé aux fichiers du journal. Le crochet de message
ne connaît pas le SHA avant la création du commit ; CI contrôle la couverture.

Avant intégration, prévisualiser `blueprint changelog merge --source
<branche> --target <cible>` et traiter les entrées manquantes. Préférer un
vrai merge `--no-ff`. Si le Markdown généré est en conflit, garder la version
cible ; traiter séparément les conflits YAML qui touchent les releases.
Après le merge, `blueprint changelog merge --commit <SHA> --apply --compact
--json` rattache les entrées des parents, sans créer de commit ni de ref.
Commiter ensemble le YAML et le Markdown. Le même flux fonctionne pour un merge distant
déjà effectué ; un hook local ne s’exécute pas sur la forge.

Un fast-forward conserve les entrées individuelles. Après squash, rebase
ou cherry-pick, documenter les SHA résultants et citer la PR si elle est
connue. Ne pas inventer d’équivalence entre SHA. Les reverts sont conservés.
Pour Forgejo, déclarer l’hôte de `origin` avec `git config --local
devblueprint.forgejoHost <hôte>`. Sans forge reconnue, afficher le SHA seul.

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
