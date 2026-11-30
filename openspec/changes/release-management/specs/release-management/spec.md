# Gestion des releases

## ADDED Requirements

### Requirement: Distinguish versions and publication evidence

DevBlueprint SHALL compare versions using SemVer 2.0.0 and distinguish declared, targeted and published versions.

#### Scenario: A draft targets a future version

- **WHEN** an operator simulates a new target
- **THEN** the report lists the target and its readiness without modifying version files, Git references or distant state

### Requirement: Preserve changelog history

DevBlueprint SHALL render its structured changelog deterministically and retain historical content and identifiers.

#### Scenario: A child owns an existing changelog

- **WHEN** Copier updates the child
- **THEN** the child's changelog and source data remain under project ownership

### Requirement: Verify release evidence

DevBlueprint SHALL check associated changes, module compatibility and review evidence before declaring a candidate ready.

#### Scenario: A mandatory change is incomplete

- **WHEN** the selected release contains an unfinished mandatory OpenSpec change
- **THEN** the readiness report records a blocking check
