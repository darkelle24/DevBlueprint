# Proposition de gestion des releases

## Why

La clôture du jalon `v0-1` demande un parcours vérifiable, réutilisable par les enfants et adapté aux versions correctives et aux préversions. Ce chantier a démarré avec le socle 0.1.2. Ses contrôles s’appliquent au candidat 1.0.0. Les archives 0.1.0 et 0.1.1 ne disposent pas de tags locaux.

## What Changes

- Étendre la CLI existante, ses contrôles Git, ses preuves REV et son template Copier.
- Introduire une source de changelog structurée, une migration simulable et des notes de publication dérivées.
- Vérifier la compatibilité des modules et associer les livraisons aux changements OpenSpec et aux jalons.

## Capabilities

### New Capabilities

- `release-management`: préparation, historique et validation des versions.

### Modified Capabilities

## Impact

CLI, Git, documentation, métadonnées, Copier, CI, modules et OpenSpec. Le jalon de clôture reste soumis à la roadmap et à l'accord humain.
