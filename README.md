# DevBlueprint

DevBlueprint crée des dépôts autonomes avec Copier et fournit une CLI Python pour
contrôler leurs contrats, leurs outils et l'évolution de leurs fichiers communs.

Le dépôt utilise une installation stable du socle sous `.blueprint/` et
développe la version suivante sous `code/`. La source des fichiers distribués
se trouve dans `code/template/`.

Installez Python 3.11 à 3.14 et Git. Depuis un checkout de DevBlueprint :

~~~shell
python -m venv .venv
~~~

Sous Windows, utilisez ensuite `.venv\Scripts\python.exe -m pip install .` et
`.venv\Scripts\blueprint.exe --version`. Sous Linux, utilisez
`.venv/bin/python -m pip install .` et `.venv/bin/blueprint --version`.
Activez l'environnement ou utilisez le chemin complet de l'exécutable.

~~~shell
blueprint init ExampleProject
cd ExampleProject
blueprint module list
blueprint module enable markdownlint
blueprint setup
blueprint module doctor markdownlint
blueprint validate
blueprint docker plan
blueprint docker prompt
blueprint status
~~~

Markdownlint demande un couple Node.js/npm compatible, indiqué par
`blueprint module doctor markdownlint`. Docker intervient uniquement pour la
construction et le test d'images. Git sert de sauvegarde lors des mises à jour.

- [Guide utilisateur](docs/guides/using.md)
- [Bootstrap et auto-mise à jour](docs/guides/bootstrap.md)
- [Commits, changelog et releases](docs/guides/git-standard.md)
- [Réseau documentaire, tags et contexte](docs/guides/documentation.md)
- [Architecture](docs/architecture/architecture.md)
- [Décisions](docs/decisions/decisions.md)
- [Roadmap](docs/design/roadmap.md)
- [Validation](docs/reviews/validation.md)
