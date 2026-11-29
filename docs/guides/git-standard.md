---
schema_version: 1
id: GUIDE-004
type: guide
title: Commits Gitmoji, changelog et préparation des releases
status: implemented
summary: Validation locale et CI, rattrapage du changelog et contrôle des releases.
tags: []
relations:
  - type: relates_to
    target: DEC-003
---

# Commits Gitmoji, changelog et préparation des releases

## Commit et configuration

Le format DevBlueprint est `<gitmoji> <type>(<scope>): <description>`.
L'emoji est un caractère Unicode. Le projet peut rendre le scope obligatoire.
Pour une rupture, utilisez `!` après le type ou le scope, ou un pied
`BREAKING CHANGE: ...` séparé du corps par une ligne vide. Si le projet le
demande, ajoutez un pied `OpenSpec: identifiant-du-changement`. La langue
configurée guide la rédaction et la revue humaine.

Les règles effectives associent `.blueprint/git/defaults.yml` et les valeurs
de `config/git.yml`, validées par `.blueprint/schemas/git.schema.json`.
La propriété `types` remplace le mapping complet. Les associations de types et le catalogue officiel
distribué constituent la référence des Gitmojis autorisés. 🐳 est l'extension
DevBlueprint prévue pour `build`. Les exceptions
automatiques prennent un couple auteur Git et titre exact. Définissez-les
uniquement dans un dépôt où les auteurs autorisés sont contrôlés. L'adresse
enregistrée par Git est déclarative et peut être usurpée. La liste est vide
par défaut. Un merge
natif autorisé est reconnu d'après ses parents ou le contexte du hook.

```shell
blueprint git commit-message --type feat --scope cli --description "Add a status check"
blueprint git validate --message-file message.txt
blueprint git validate --base SHA_AVANT --head SHA_APRES
blueprint git hooks install --plan
blueprint git hooks install
blueprint git hooks uninstall
```

Activez l'environnement qui fournit `blueprint` avant d'utiliser le hook.
Ajoutez `--conventional` à `git commit-message` pour exporter le format
utilisable par les outils Conventional Commits.
Un hook ou un `core.hooksPath` existant reste sous la responsabilité du projet.
Pour une installation personnalisée, appelez
`blueprint git validate --hook --message-file "$1"` depuis le hook existant.
Les worktrees d'un même dépôt partagent le répertoire d'administration Git.
Le hook observe le nettoyage Git configuré et le contexte d'édition.
Une option `--cleanup` ponctuelle reste à vérifier dans le commit final en CI.

## VS Code, Codex et Hermes

Pour intégrer les contributions après la mise à jour d'un projet existant,
préservez ses fichiers partagés si Copier signale un conflit, puis utilisez
`blueprint vscode git --plan` et `blueprint vscode git`. L'ajout est ciblé sur
les listes Git de VS Code et conserve les autres réglages, tâches et
commentaires JSONC. Si une tâche personnalisée porte déjà un libellé réservé,
la fusion signale le conflit avant toute écriture. Pour préserver un conflit
Copier, ajoutez par exemple `--preserve .vscode/settings.json` à la mise à jour.

La clé expérimentale
`github.copilot.chat.commitMessageGeneration.instructions` pointe vers
`.blueprint/instructions/git/commit.md`, partagée avec les agents. Pour
vérifier le générateur, ouvrez le dossier dans VS Code avec Copilot connecté,
indexez un changement jetable, déclenchez la génération depuis le panneau Git
puis vérifiez l'emoji, le type et le scope avec la CLI. Le test automatisé porte
sur la configuration et sa fusion. La réponse d'un modèle peut varier.
[Référence officielle VS Code](https://code.visualstudio.com/docs/agents/reference/ai-settings)

## Couverture et rattrapage

Les entrées structurées suivent le premier parent de la branche principale,
de la plus récente à la plus ancienne. Le début de couverture est explicite
avec `changelog.start_after`, un SHA complet exclu du contrôle du changelog
et des messages Git sur main. Conservez le
contenu historique en dehors de la zone structurée. La date est celle du
commit Git et les événements GitHub fournissent les bornes du push.
Un clone shallow doit être complété avec `git fetch --unshallow`. En cas de
divergence, examinez les références avant de définir un nouveau périmètre.

```shell
blueprint changelog status --json
blueprint changelog scan --json
blueprint changelog diff SHA
blueprint changelog prompt --limit 10
blueprint changelog validate
```

Pour chaque SHA manquant, utilisez les commandes de comparaison du prompt.
Après avoir examiné le diff, rédigez une entrée de ce format avant
`<!-- blueprint:end -->`. Si le marqueur manque, placez-le avant l'historique
éditorial existant.

```markdown
<!-- blueprint:commit SHA_COMPLET -->
### ✨ Titre descriptif

Date : 2026-11-29
Commit : `a8f42d1`

**Added**

- Décrire le comportement introduit.

**Impact**

Expliquer pour qui le comportement change.
```

Avec une origine GitHub reconnue, liez le SHA abrégé à l'URL canonique du
commit. Ajoutez les sections pertinentes parmi Added, Changed, Deprecated,
Removed, Fixed, Security, Performance, Tests, Documentation, Infrastructure
et Compatibility. Expliquez les ruptures dans une section **Breaking** ou
**Compatibility**, avec la migration si nécessaire. Ne donnez des résultats
de tests que si vous disposez de preuves.

Un changement de version du produit utilise `## 🔖 VERSION X` comme titre,
et `**Changement de version : A → X**` dans ce même bloc. Le SHA complet et
les sections descriptives restent obligatoires. Un changement du socle
DevBlueprint à version du produit identique reste un changement ordinaire.

Une maintenance `docs(changelog)` est exemptée si son diff touche
exclusivement le changelog. Un merge autorisé limité au changelog suit la même
règle. Les commits mêlant code et changelog restent à documenter.

## CI et releases

Pour un enfant, configurez la variable GitHub `DEVBLUEPRINT_REQUIREMENT`
avec une roue de confiance ou une dépendance épinglée accessible au runner.
Le dépôt DevBlueprint peut construire son propre package depuis le checkout.
Pour une pull request visant la branche configurée, la CLI et la politique
proviennent du commit de base. Le job vérifie les commits propres à la tête
de la PR et, avec `validate_pr_title`, son titre pour le squash. Protégez aussi
le workflow lui-même par les règles de revue du dépôt.
Le contrôle du titre porte sur le sujet. Si un pied OpenSpec est obligatoire,
incluez-le dans le corps du message de squash effectivement intégré.

Le push utilise `before` exclu et `after` inclus. La couverture lit le
changelog de `after` en CI et le fichier de travail pour les commandes
locales. Le job publie uniquement le JSON généré et le lot de rattrapage.
Le statut incomplet est signalé
sans bloquer le rattrapage. Activez `changelog.blocking_push` pour faire
échouer le job en cas de couverture incomplète. `release check` échoue dans
ce cas, et `release plan` indique `ready: false`. Le workflow facultatif
de publication conserve sa propre politique.

Configurez `version` avec `format`, un `path` et un `key` pour TOML ou JSON.
Les formats texte, TOML, JSON et csproj sont pris en charge. Pour csproj,
l'élément par défaut est `Version`. Les versions sont lues dans les arbres Git.
Une valeur illisible, absente ou ambiguë parmi les commits couverts bloque
le contrôle de release. Une transition décroissante est également bloquée
par défaut. Pour adopter le standard avec un ancien historique, choisissez
et documentez une borne de couverture.

```shell
blueprint release plan
blueprint release check --ack tests --ack migrations --ack notes --ack approval
```

Exécutez les tests et vérifiez les migrations, les notes et l'accord humain
avant de les attester. Ajoutez `--ack roadmap` si une roadmap est configurée.
La CLI contrôle aussi les tâches OpenSpec actives, la branche, l'état Git,
la version et la disponibilité locale du tag suggéré. La création du tag et
la publication relèvent d'une décision distincte.
