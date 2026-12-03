# Préparation d'une release

1. Exécuter `blueprint release versions --json` et `blueprint release suggest --json`.
2. Confirmer la cible et la compatibilité. Associer le jalon, les migrations,
   les modules et les changements OpenSpec dans la source de releases du projet.
3. Simuler avec `blueprint release prepare --version <version> --dry-run`.
   Produire les notes avec `blueprint release notes <version> --consolidated`.
4. Exécuter les contrôles listés et joindre les preuves au candidat exact.
   Les anomalies P0 et P1 exigent des corrections et un contre-audit. Appliquer
   la règle P2 du projet et signaler les outils d'audit indisponibles.
5. Demander l'accord humain avant un changement de version. Synchroniser
   les sources déclarées, documenter la transition et revérifier avec
   `blueprint release check` et les attestations obtenues.
6. Une autorisation distincte est nécessaire pour chaque commit, tag, push
   et publication. `blueprint release finalize` vérifie le candidat local.
   Avec autorisation, `--create-tag` crée le tag local sur le SHA contrôlé.
   `blueprint release verify --version <version>` contrôle le tag.

Adopter le journal structuré avec `blueprint changelog migrate`, puis
`blueprint changelog migrate --apply` après revue de la simulation. Éditer
la source de releases du projet et lancer `blueprint changelog generate --apply`.
Les projets existants gardent leurs données et leur politique Git lors de
la mise à jour Copier. Le guide du projet précise leurs sources de version.

## Politique produit et preuves

Choisir `product_evolution` ou `semver_strict` dans la politique du
registre. Le format et le tri restent SemVer. Dans la politique orientée
produit, chaque majeure exige `major_justification`, `generation_changes`
et `release_changes`. Une rupture publique stable exige une majeure.
La release, le socle installé, le template, les schémas et les dépendances
suivent leurs références propres.

Vérifier la roadmap et l’impact. Une majeure requiert un rapport global
indépendant avec `framework: elephant-goldfish`. Si le plugin est utilisé
hors DevBlueprint, consigner le candidat et les preuves de la revue dans
le REV. Les P0 et P1 bloquent. Motiver tout arbitrage P2 sous `p2_decisions` dans le dossier
de release. Tester les procédures de migration représentatives et
vérifier les risques résiduels avant de demander l’accord humain.

## Numéro attribué après qualification

Laisser les fonctionnalités sans cible mineure ou patch jusqu’à la fin du
travail. Vérifier leurs états, dépendances, critères, tests, documentation
et tâches OpenSpec. Faire auditer le candidat commité sans numéro, avec
`target_version: null`, et résoudre les blocages. Proposer le numéro avec
`blueprint release suggest --feature <ID>`, avec une option par fonctionnalité
du lot. Après validation humaine, utiliser `blueprint release prepare
--version <version> --feature <ID> --apply --ack approval`. Le calcul est
rejoué sous verrou, puis la disponibilité est vérifiée à la finalisation.
Auditer le candidat numéroté avant de modifier la version produit.

Pour une migration, vérifier le fichier de preuve versionné, les résultats
pour les personnalisations et la récupération, et le risque résiduel.
Les consignes de saisie figurent dans le [changelog](changelog.md).
