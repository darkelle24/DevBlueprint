# Tâches de gestion des releases

## 1. Contrats et historique

- [x] 1.1 Examiner le socle, les conventions et l'historique Git.
- [x] 1.2 Valider SemVer et migrer le changelog avec contrôle de conservation.

## 2. CLI, distribution et preuves

- [x] 2.1 Intégrer les requêtes, la simulation, les contrôles de release et OpenSpec.
- [x] 2.2 Valider les versions indépendantes des modules et le verrou.
- [x] 2.3 Distribuer les commandes et les contrôles sans écraser les fichiers enfants.

## 3. Validation

- [ ] 3.1 Exécuter les suites disponibles et documenter les résultats par plateforme.
- [ ] 3.2 Obtenir et consigner l'audit indépendant sur le candidat exact.
- [x] 3.3 Vérifier le parcours 0.1.2 vers 1.0.0 sur un enfant existant et
  valider la plage de CLI du verrou, la préservation des personnalisations
  et le refus d'une CLI incompatible.
- [ ] 3.4 Valider l'ordre du commit de version et de l'adoption Copier du
  dépôt racine. Démontrer que le contrôle post-bump retrouve le candidat
  audité en tenant compte des sources déclarées et des fichiers générés.
- [ ] 3.5 Définir la frontière du changelog si la V0.1 est clôturée sans
  publication de 0.1.2. Vérifier la répartition des entrées entre cycles.
