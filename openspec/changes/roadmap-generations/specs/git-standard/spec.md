# Git, changelog and releases

## ADDED Requirements

### Requirement: Apply a project versioning policy

Projects SHALL choose between strict SemVer and product evolution for release
classification while preserving the separately versioned technical contracts.

#### Scenario: Functional generation

- **WHEN** product evolution selects a major version for a substantial
  compatible evolution
- **THEN** release readiness requires a justification, independent evidence,
  scoped release notes and human approval

#### Scenario: Incompatible stable interface

- **WHEN** a candidate breaks a stable public interface
- **THEN** its release type is major
- **AND** its Git qualification uses the breaking Gitmoji and the changelog
  identifies the break and the applicable migration evidence

#### Scenario: Consistent version selection

- **WHEN** a candidate has a minimum release type due to its changes
- **THEN** initial selection and prerelease promotion respect that minimum
- **AND** strict SemVer requires reset components for a major or minor increment

### Requirement: Verify publication evidence consistently

The CLI SHALL attest a publication from the ledger on the first-parent
branch when its tag, product version and release boundary are consistent.

#### Scenario: Missing boundary

- **WHEN** a release record names a boundary outside first-parent history
- **THEN** the inventory and roadmap withhold the publication confirmation
- **AND** the changelog rejects the invalid boundary

### Requirement: Disclose compatibility and verify migration evidence

The changelog SHALL disclose effective breaks, changed contracts, required manual
actions, deprecated capabilities and restored backward compatibility. A release
with an effective break SHALL show a breaking warning near its summary. The
release check SHALL verify references, recognized Blueprint commands and evidence
of tested mandatory migrations.

#### Scenario: An incompatible change requires migration

- **WHEN** a release requires a migration
- **THEN** its notes identify affected versions and components, effects without
  migration, mode, prerequisites, command or guide, validation and residual risk
- **AND** readiness fails until the tracked evidence records tool verification,
  successful representative tests, preservation of customizations and recovery
- **AND** Git and qualified changelog entries use the breaking marker for the break

#### Scenario: An incompatible change requires no migration

- **WHEN** an incompatible change has no migration action
- **THEN** release readiness accepts a documented migration exemption
- **AND** the changelog keeps the breaking warning visible
