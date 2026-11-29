# Messages de commit DevBlueprint

Examine les changements indexés, puis lis `config/git.yml` et les valeurs par défaut
de `.blueprint/git/defaults.yml`. Utilise un Gitmoji Unicode du catalogue
`.blueprint/git/gitmojis.json` associé au type choisi.

Rédige `<gitmoji> <type>(<scope>): <description>` dans la langue du projet.
Applique les règles du scope et décris le changement de façon concise. Indique
une rupture avec `!` ou un pied de message `BREAKING CHANGE: …`. Ajoute la
référence OpenSpec quand elle est pertinente ou obligatoire.

Regroupe les modifications en unités cohérentes. Sépare les sujets sans rapport.
Préserve les travaux existants et vérifie l'absence de secrets dans les changements.
Valide avec `blueprint git validate --message-file <fichier>`. Respecte la
politique de release et demande l'autorisation avant tout push.
