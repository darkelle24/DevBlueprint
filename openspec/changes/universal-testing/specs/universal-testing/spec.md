# Universal testing

## ADDED Requirements

### Requirement: Integrate project-owned test frameworks

The optional testing module SHALL expose a versioned integration contract and a conformance suite. Its SDK SHALL work without an AI model or remote service and SHALL NOT ship a framework adapter catalog.

#### Scenario: An unknown framework joins a mixed-language project

- **WHEN** a project provides a conformant declaration, local script or local adapter
- **THEN** it can discover and execute tests alongside another framework without changing the engine
- **AND** the report distinguishes requested selection, actual execution and unsupported capabilities
- **AND** a template update preserves the project integration and tests

### Requirement: Select affected tests conservatively

The engine SHALL associate tests with stable project identities and derive Git and publication metadata where available. It SHALL explain and reproduce selections from the exact code, catalog and policy inputs.

#### Scenario: An old test can be affected by a local change

- **WHEN** an uncommitted change affects its component, or impact inputs are incomplete or stale
- **THEN** the engine selects the affected regression tests or widens the scope with a reason
- **AND** it never reports an empty required selection as successful

#### Scenario: Release qualification chooses a scope

- **WHEN** a candidate is qualified as a minor or major release
- **THEN** the minor scope includes impacted, changed and required tests since the relevant publication, or widens without a reliable baseline
- **AND** the major scope executes every applicable test and identifies non-executed or incompatible tests

### Requirement: Reuse environments without sharing mutable execution state

The engine SHALL verify environment compatibility independently of the source snapshot, reserve isolated workspaces and coordinate test-framework concurrency with explicit resource budgets and locks.

#### Scenario: Two compatible runs overlap

- **WHEN** two requests use compatible dependencies but different snapshots or mutable fixtures
- **THEN** they can reuse healthy infrastructure while preserving distinct code states, ports, data and results
- **AND** exclusive resources are isolated or serialized, including after interrupted runs
- **AND** a required fresh or native environment is not substituted with weaker isolation or a different OS

### Requirement: Report bounded results and verifiable evidence

The SDK and CLI SHALL produce compact reports by default and retain authorized diagnostic detail separately. Required validation SHALL bind evidence to exact code, configuration, policy, environment and executed scope.

#### Scenario: A required run is interrupted or cannot execute a test

- **WHEN** mandatory tests fail, are skipped, do not run, or evidence is stale or unverifiable
- **THEN** the run is not accepted as successful validation
- **AND** the response identifies the affected scope and gives a reusable report reference

#### Scenario: A project evaluates test optimization

- **WHEN** an operator compares targeted or parallel execution with a complete baseline
- **THEN** the reports expose per-phase durations, reuse and resource metrics, and differences in captured failures
- **AND** no performance threshold is asserted without reproducible measurements
