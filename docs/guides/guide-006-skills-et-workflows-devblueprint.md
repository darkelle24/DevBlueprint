---
schema_version: 1
id: GUIDE-006
type: guide
title: Skills et workflows DevBlueprint
status: implemented
summary: Créer une Skill, l’enregistrer et composer des étapes validables.
tags:
- ai-agents
relations:
- type: relates_to
  target: DEC-006
- type: relates_to
  target: DEC-007
created_on: '2026-11-30'
---

# Skills et workflows DevBlueprint

## Définir et composer une Skill

Créer `.agents/skills/<id>/SKILL.md` avec `name` et `description` en
front matter. Décrire un besoin concret, les commandes, les références
et le résultat à valider. Les Skills de projet sont découvertes
localement. Déclarer leurs dépendances et leurs références dans
`config/agents.yml` pour une composition contrôlée. Le contrat installé
est `.blueprint/schemas/agent-catalog.schema.json`.

~~~shell
blueprint skill list
blueprint skill show blueprint-documentation
blueprint skill status --runtime codex
blueprint skill validate
blueprint workflow list
blueprint workflow plan feature --step verify
~~~

Un workflow déclare les Skills à précharger et les Skills requises ou
facultatives par étape. Les étapes indiquent leur condition et leurs
validations. Les sections de contenu sont lues par le runtime à la demande.
Tester un workflow en inspectant le plan et les commandes de validation.

`blueprint setup` génère le profil officiel Core d’OpenSpec pour les
runtimes activés. Les noms `openspec` et `openspec-*` appartiennent à
cet outil. Utiliser son cycle de proposition, application, validation
et archivage. Après l’archivage d’une nouvelle spécification, renseigner
son `Purpose` si OpenSpec y a laissé un emplacement réservé.
Après `blueprint setup`, ajoutez le champ `path` de la sortie JSON au PATH de
la session. Retirez cette modification en fermant le terminal.

Sous Windows (PowerShell) :

~~~powershell
$openspecBin = (blueprint module path openspec --json | ConvertFrom-Json).path
if ($LASTEXITCODE -eq 0 -and $openspecBin) {
    $env:PATH = "$openspecBin;$env:PATH"
    openspec.cmd --version
}
~~~

Sous Linux, relevez la valeur de `path` avec
`blueprint module path openspec --json`, puis ajoutez-la au PATH avec
`export PATH="/chemin/retourné:$PATH"` et lancez `openspec --version`.

[CLI OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/v2.2.0/docs/cli.md)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=713f1542e3aca1cced16315432c72d3cf58a926e9f9f86486460c4c4a554c122 -->

## Tags

- [Ai Agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=8ba5e74a023b2bd37e00c13e82f9c6ea6065a76697551ead3bdaf0031eb034fd -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-006 — Skills-first](../decisions/dec-006-skills-first.md) |
| Associé à | [DEC-007 — Reuse-first](../decisions/dec-007-reuse-first.md) |

<!-- blueprint:relations:end -->
