# Graphify module requirements

## ADDED Requirements

### Requirement: Optional locked installation

DevBlueprint SHALL install Graphify only for an explicitly active development
or CI target and verify its version and locked distributions.

#### Scenario: New project

- **WHEN** Copier creates a project
- **THEN** the catalog contains Graphify and no Graphify binary or skill is installed

#### Scenario: Shared environment

- **WHEN** two projects select compatible shared installations
- **THEN** they reuse the verified environment and detaching one preserves the other

### Requirement: Scoped local analysis

DevBlueprint SHALL index selected code with the official deterministic Graphify
implementation, reject linked inputs, apply the documented path and credential filters,
respect Git and project exclusions, and publish complete generations.

#### Scenario: Unsuccessful refresh

- **WHEN** extraction fails during a refresh
- **THEN** the last complete generation is preserved and its freshness remains verifiable

### Requirement: Bounded navigation

DevBlueprint SHALL return a bounded preview, its generation and its graph path, and a
local visualization. It SHALL preserve authored documentary relations.

#### Scenario: Stale source

- **WHEN** a selected source changes after indexing
- **THEN** manual navigation identifies the stale generation and requests a refresh
