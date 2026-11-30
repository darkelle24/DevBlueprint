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
