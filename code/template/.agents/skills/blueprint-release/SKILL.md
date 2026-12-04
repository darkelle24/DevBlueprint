---
name: blueprint-release
description: Préparer une release DevBlueprint à partir du changelog et des preuves d’audit.
---

# Préparer une release DevBlueprint

Lancez `blueprint release reconcile --json`, `blueprint release suggest --json`
et `blueprint workflow plan release`. Vérifiez la cible, les changements
de la roadmap, les modules et les migrations. Consultez les
[instructions](../../../.blueprint/instructions/git/release.md).

Pour une cible approuvée, lancez `blueprint release prepare --version <version> --dry-run`.
Le rapport indique les contrôles et le niveau d’audit. Si des commits sont
manquants, appliquez la [Skill changelog](../blueprint-changelog/SKILL.md).
Le changement de version et la couverture Git ne prouvent pas la publication.

Enregistrez les preuves exactes dans les rapports REV. Vérifiez la version,
le candidat et les notes avec `blueprint release check`. Le commit de
release, le tag, le push et la publication demandent des accords distincts.
Enregistrez un déploiement avec `blueprint release record-deployment`.
Après publication officielle, utilisez `blueprint release record-publication`
avec la preuve vérifiée et les attestations du candidat. Simulez avant
`--apply`. La commande ne publie pas et ne pousse aucun tag.
Elle fige les validations attestées par la roadmap au tag des majeures et
mineures. Consultez `blueprint changelog index --json`. Ne déduisez pas
d’association d’un titre de commit ou de la roadmap actuelle.

Consultez `blueprint roadmap versions`, vérifiez la politique du registre, la valeur de génération et les preuves de migration.

Pour les fonctionnalités sans numéro, utilisez `blueprint release suggest
--feature <ID>` après l’audit du candidat et la résolution des blocages.
Répétez l’option pour un lot cohérent, puis enregistrez le lot avec
`--apply --ack approval` après accord humain. Revalidez le candidat numéroté.
