# Préparation d'une release

Identifie le candidat Git, la version cible, la roadmap et les critères
OpenSpec. Obtiens un audit indépendant sur le candidat avant de modifier
les sources de version. Les anomalies P0 et P1 exigent des corrections et
un contre-audit lié à l’original. Applique la règle P2 du projet et consigne
les anomalies restantes. Demande l’accord humain après les vérifications.

Après accord, synchronise uniquement les valeurs de version. Valide et
documente le SHA réellement intégré avec la période de version, le rapport
d’audit et le contre-audit. Vérifie l’état final avec `blueprint release check`.
Demande une autorisation distincte pour le tag et pour la publication.
