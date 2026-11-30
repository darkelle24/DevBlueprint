# Intégrations d'agents

Les cibles se déclarent dans `project.yml`. Affichez les instructions adaptées
à la tâche avec `blueprint agent instructions --agent codex` ou `--agent hermes`.
Les instructions d'un module sont sélectionnées à partir des modules actifs.

Codex et Hermes utilisent la même Skill de projet dans
[`skills/blueprint-documentation/`](skills/blueprint-documentation/SKILL.md).
Démarrez l’agent depuis le projet. Dans Hermes, approuvez le projet pour
autoriser le chargement de ses Skills locales.
