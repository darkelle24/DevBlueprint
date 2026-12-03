# Gestion des releases

## ADDED Requirements

### Requirement: Distinguish versions and publication evidence

DevBlueprint SHALL compare versions using SemVer 2.0.0 and distinguish
declared, candidate, qualified, published and deployed versions.

#### Scenario: A draft targets a future version

- **WHEN** an operator simulates a new target
- **THEN** the report lists the target and its readiness without modifying version files, Git references or distant state

#### Scenario: An installed version has not been published

- **WHEN** an operator records deployment evidence without publication evidence
- **THEN** the deployment is visible independently of qualification and publication
- **AND** it does not allocate commits to a published version

#### Scenario: Record an official publication

- **WHEN** the operator supplies the attested date and publication URL for an exact, qualified first-parent tag
- **THEN** DevBlueprint records the immutable Git boundary, associates OpenSpec changes and generates notes and changelog
- **AND** pending commits after the tag are shown in `UNRELEASED` without a new target number
- **AND** repeating the same operation does not rewrite matching records or create Git refs

#### Scenario: Publication evidence is inconsistent

- **WHEN** a publication claims a missing tag, a mismatched version or a changed Git scope
- **THEN** reconciliation and changelog checks fail without claiming a verified publication

### Requirement: Preserve changelog history

DevBlueprint SHALL render its structured changelog deterministically and retain historical content and identifiers.

#### Scenario: Several publications and a new generation

- **WHEN** published versions span patches, minors and majors
- **THEN** the changelog groups them by major and minor, newest first
- **AND** commits appear once within first-parent publication bounds or as unpublished changes

#### Scenario: A child owns an existing changelog

- **WHEN** Copier updates the child
- **THEN** the child's changelog and source data remain under project ownership

### Requirement: Verify release evidence

DevBlueprint SHALL check associated changes, module compatibility and review evidence before declaring a candidate ready.

#### Scenario: A mandatory change is incomplete

- **WHEN** the selected release contains an unfinished mandatory OpenSpec change
- **THEN** the readiness report records a blocking check
