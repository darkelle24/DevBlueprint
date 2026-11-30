# Développement de DevBlueprint

Depuis la racine, lisez `docs/architecture/architecture.md` avant de modifier un
contrat ou la logique de mise à jour. Le package Python se trouve dans
`code/src/`, et `code/template/` fournit tout le contenu distribué. La copie
racine sous `.blueprint/` appartient au projet auto-hébergé.

Validez avec `python -m pytest code/tests`. Les marqueurs `network` et
`docker` correspondent à des vérifications qui utilisent de vrais outils.
Testez les changements du template sur un projet jetable. Pour un nouveau
module, commencez par `code/development/README.md`.

Appliquez la [décision sur l’automatisation déterministe](../docs/decisions/deterministic-automation.md)
aux services Python, aux scripts et aux intégrations des agents.
Les [décisions fondatrices](../docs/architecture/architecture.md) guident les
contrats. Consultez `blueprint workflow plan` pour choisir les validations
et réutilisez le SDK et les outils verrouillés.
