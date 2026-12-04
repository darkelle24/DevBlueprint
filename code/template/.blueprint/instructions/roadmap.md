# Consulter et faire évoluer la roadmap

Le chemin par défaut est `config/roadmap.yml`, sous le dossier de
configuration de `project.yml`. Pour adopter la roadmap, copiez le
[modèle YAML](../templates/roadmap.yml) dans ce dossier. Le fichier
appartient au projet et son adoption est facultative. Une ancienne
roadmap Markdown reste une source documentaire. Reprenez ses identifiants
conditionnés par les schémas ou gardez leur correspondance dans le document.

## Identifiants et versions

Les jalons utilisent `M01` et les fonctionnalités `M01-F01` par exemple.
Gardez `targets: []` pour les futures livraisons mineures et patchs.
Conservez l’identifiant, l’objectif, le périmètre, la priorité, les critères,
les dépendances, les références OpenSpec et l’état. Pour subdiviser, ajoutez
des fonctionnalités avec `derived_from`. Utilisez `depends_on` pour les
prérequis. Une cible majeure reste possible au niveau du jalon. Pour un
candidat déjà numéroté, le contrôle continue à lire les cibles déclarées.
Pour afficher le détail d’un jalon dans la documentation, choisissez
un Markdown indexé et déclarez son chemin dans `overview` et
`documents`. `blueprint doc sync` calcule les vues et les liens OpenSpec.

Les champs `changes` reçoivent les identifiants de changements OpenSpec.
Gardez ce nom lors de l’archivage officiel. Le préfixe de date du dossier
d’archive est résolu automatiquement, y compris si l’identifiant est
déjà daté. Un dossier compatible avec deux identifiants référencés est
ambigu. Une référence introuvable ou ambiguë échoue à la validation. Le registre de releases associe les
fonctionnalités livrées à une publication attestée. Les états de la roadmap
expriment l’intention et l’avancement avec des preuves. OpenSpec tient les
tâches, et une archive seule n’atteste aucune publication.

## Commandes

- `blueprint roadmap list` et `blueprint roadmap versions` listent les jalons et cibles.
- `blueprint roadmap status` et `blueprint roadmap next` donnent le jalon, le travail prêt et le classement.
- `blueprint roadmap show <ID>` et `blueprint roadmap dependencies <ID>` présentent le périmètre et les prérequis.
- `blueprint roadmap changes <ID>` retrouve les changements par fonctionnalité.
- `blueprint roadmap prompt <ID> --mode guided` prépare un contexte ciblé.
- `blueprint roadmap context <ID> --purpose start|resume --json` lit les
  documents natifs sélectionnés dans `roadmap/Mxx/Fyy/` sous le chemin
  documentaire. `start` lit `Fyy.md` et `PROMPT.md`, `resume` lit `PROMPT.md`
  et `PROGRESS.md`. Chaque texte est limité à 8 192 octets UTF-8 ; la réponse
  signale les fichiers absents et la troncature sans créer de fichier.
- `blueprint roadmap validate` contrôle les identifiants, dépendances et références.

## Documents du cycle de développement

`blueprint roadmap create prompt --owner M01-F01 --title "Développement"`
prévisualise la création ; ajoutez `--apply` après revue. Le propriétaire
doit exister dans la roadmap. `blueprint roadmap schema prompt --json`
donne le contrat à appliquer. Les modèles ne créent pas de fichiers annexes.
Les corps Markdown restent éditables ; `blueprint roadmap set <ID> '<objet JSON>'`
prévisualise une modification de métadonnées, `--apply` l’écrit sans toucher
au corps. N’incluez ni secrets ni données personnelles dans les demandes
versionnées. Un brouillon n’atteste ni exécution ni validation.

`blueprint roadmap get <ID> --json` résout un document, même déplacé dans
la documentation ; ajoutez `--body` pour inclure son texte.
`blueprint roadmap export --type tests --owner M01-F01 --json` exporte les
campagnes sans leur corps ; `--status`, `--category` et les options `--field`
répétées affinent le résultat. Utilisez `blueprint doc search` pour la recherche
et `blueprint doc sync` pour les vues et index du projet.

Déclarez les catégories supplémentaires et les composants dans
`config/lifecycle.yml` (sous le chemin de configuration du projet) avec
`schema_version: 1` et les listes `categories` et `components`. Les valeurs
structurées sont des identifiants en kebab-case. Les tags restent libres.

## Import hérité

`blueprint roadmap migration --json` établit un inventaire et propose des
correspondances sans écrire. Pour autoriser un import, fournissez un fichier
YAML de projet associant chaque chemin choisi à un type, un propriétaire et
un titre. Par exemple :

~~~yaml
openspec/changes/previous-change/proposal.md:
  type: request
  owner: M01-F01
  title: Proposition historique
~~~

Simulez avec `blueprint roadmap migration --mapping config/migration.yml --json`.
N’ajoutez `--apply` qu’après revue des données à versionner. L’import préserve
l’original et vérifie les octets importés, indépendamment des sections
générées à la suite. Il refuse d’écraser un contenu modifié ou de réinterpréter
une correspondance déjà appliquée. Les chemins non associés ne sont pas
importés. Les liens relatifs, le sens des deltas et
l’état de clôture nécessitent une revue avant toute suppression manuelle.
L’import seul ne désinstalle aucun module et ne retire aucun fichier distribué.

## Politique de release

Le registre `releases.yml` peut partir du
[modèle de registre](../templates/releases.yml) ou de
`blueprint changelog migrate` pour un changelog existant. Prévisualisez
le résultat avant l’application. Le champ `policy.versioning`
sélectionne `semver_strict` ou `product_evolution`. Proposez un numéro
avec `blueprint release suggest` ou `blueprint release suggest --kind major`.
Le numéro et les cibles restent inchangés durant ces consultations.

Pour une fonctionnalité sans numéro, vérifiez l’acceptation, les preuves,
les dépendances et les tâches OpenSpec. Après audit du candidat commité,
`blueprint release suggest --feature <ID>` propose la prochaine version.
Répétez `--feature` pour un lot cohérent du même jalon, et ajoutez
`--kind patch` pour une maintenance compatible. La préparation réserve
le lot avec les mêmes identifiants, `--apply` et `--ack approval`.

Pour une cible déjà déclarée dans le manifeste, renseignez les
fonctionnalités effectivement livrées dans le registre. Les fonctionnalités
essentielles de cette cible doivent y figurer. Les dépendances de version doivent être publiées et
les dépendances de fonctionnalité et de jalon achevées. Une livraison
intermédiaire peut être en cours. L’état achevé et les tâches OpenSpec
associées sont vérifiés à la dernière cible. Une préversion hérite des
tâches de sa cible finale.

Sans manifeste, un projet peut conserver son chemin Markdown
`release.roadmap`. Un projet qui n’adopte aucune roadmap peut
toujours préparer une release avec ses autres contrôles.
[Contrôles de release](git/release.md)

Une mise à jour Copier préserve les fichiers du projet, dont la roadmap et
le registre. Utilisez `blueprint update --plan` pour examiner la mise à
jour avant son application explicite. Comparez les références OpenSpec et
les fichiers personnalisés dans un enfant jetable.
