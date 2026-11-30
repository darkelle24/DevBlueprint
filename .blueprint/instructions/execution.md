# Gestion des environnements d’exécution et des ressources système

## Windows

1. Utilisez PowerShell et les outils natifs Windows en priorité.
2. Utilisez Docker Desktop pour les tâches qui nécessitent Linux, de
   l’isolation ou des dépendances spécifiques.
3. L’usage direct de WSL exige l’autorisation explicite de l’utilisateur et
   se fait hors de la sandbox Windows.

Depuis la sandbox Windows, n’invoquez jamais `wsl.exe`, `wsl` ou le lanceur
d’une distribution Linux. Un lancement récursif de processus WSL y a été
signalé. [Incident Codex #62287](https://github.com/openai/codex/issues/62287)

L’utilisation de Docker Desktop via `docker.exe` est autorisée avec son
moteur WSL 2 interne tant qu’elle fonctionne normalement.

## Docker

- Privilégiez Docker pour les builds, tests et outils Linux, ainsi que pour
  les environnements de développement isolés.
- Réutilisez les Dockerfiles, configurations Compose et Dev Containers
  existants.
- Inventoriez les conteneurs existants avant d’en créer. Évitez les doublons
  et identifiez les conteneurs temporaires par projet et par session.
- Pour les tâches ponctuelles, privilégiez `docker run --rm` et
  `docker compose run --rm`.
- Limitez le parallélisme aux cas où il apporte un gain significatif.
- Respectez les restrictions de la sandbox. L’usage de conteneurs
  privilégiés ou le montage de dossiers sensibles exige une autorisation.
- Si le moteur est inaccessible, signalez l’échec et bornez les tentatives.

## Processus et applications

- Réutilisez les instances disponibles de ChatGPT, Codex, navigateurs,
  terminaux et autres applications.
- Privilégiez le mode headless pour les tests automatisés.
- Fixez un délai maximal pour les commandes susceptibles de se bloquer et
  limitez le nombre de relances.
- Surveillez la création de processus et interrompez immédiatement toute
  opération qui en provoque une multiplication incontrôlée.

## Nettoyage et fin de tâche

- Nettoyez les ressources temporaires après chaque test ou tâche, y compris en
  cas d’échec. Utilisez `try/finally` ou un mécanisme équivalent quand possible.
- Fermez les applications et navigateurs ouverts pour la tâche. Arrêtez les
  serveurs de développement et processus enfants devenus inutiles. Arrêtez
  et supprimez les conteneurs temporaires créés pour la tâche.
- Préservez les ressources préexistantes et celles des autres projets, les
  caches de compilation, les images réutilisables et les volumes nécessaires.
  Tout nettoyage Docker global exige une autorisation.
- Vérifiez la libération des ressources temporaires avant de terminer. Si
  certaines doivent rester actives, indiquez leur nom, leur utilité et leur
  commande d’arrêt.

## Validité des tests

Consignez la plateforme réellement testée. Un résultat dans un conteneur
Linux couvre cet environnement. Pour les fonctionnalités propres à Windows,
exécutez les tests avec les outils natifs ou signalez que cette validation
reste à effectuer sur Windows.
