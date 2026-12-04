# Intégrations d'agents

Les cibles se déclarent dans `project.yml`. Affichez les instructions adaptées
à la tâche avec `blueprint agent instructions --agent codex` ou `--agent hermes`.
Les instructions d'un module sont sélectionnées à partir des modules actifs.

Les Skills DevBlueprint sont déclarées dans le catalogue installé.
Utilisez `blueprint skill list` et `blueprint workflow list` depuis le
projet pour choisir une compétence ou un workflow.

Codex découvre les Skills du dépôt dans `.agents/skills`. Dans Hermes,
ajoutez ce répertoire à `skills.external_dirs` selon la politique de votre
profil. Autorisez la découverte de `.hermes/skills` si vous utilisez cette intégration.
