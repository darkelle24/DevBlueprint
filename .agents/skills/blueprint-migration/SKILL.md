---
name: blueprint-migration
description: Simuler une mise à jour Copier et vérifier la préservation des fichiers du projet.
---

# Simuler une mise à jour Copier et vérifier la préservation des fichiers du projet

Utilisez `blueprint workflow plan migration` et `blueprint update --plan`
avec la source et la révision approuvées. Examinez les conflits et les règles
de propriété avant d’appliquer une mise à jour. Vérifiez les résultats dans
un enfant jetable et exécutez `blueprint validate`.

Documentez la procédure et les tests dans le changelog, avec 🛠️, mode, prérequis et risques résiduels.

Recensez les outils disponibles avant d’en adapter ou d’en écrire un.
Privilégiez la commande déterministe. Dans le projet jetable, vérifiez les
personnalisations, provoquez un échec représentatif et testez la récupération.
Consignez les résultats exécutés dans un fichier versionné lié dans
`migration_details.validation`. Renseignez `verification` et le risque
résiduel dans la fiche de release.
