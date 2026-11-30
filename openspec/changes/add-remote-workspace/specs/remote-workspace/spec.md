# Remote workspace specification changes

## ADDED Requirements

### Requirement: Optional module

DevBlueprint SHALL distribute the remote workspace module through Copier and
install its assets only when enabled.

#### Scenario: Default child project

- **WHEN** a child project is generated with defaults
- **THEN** the module is available and setup does not install its assets

### Requirement: Isolated and persistent workspace

The generated Docker workspace SHALL use a non-root user, resource limits and
a volume, with no network access or host Docker socket.

#### Scenario: Recreated session

- **WHEN** a new session starts for the same Compose project
- **THEN** the previous session's uncommitted files are present

### Requirement: MCP transports

The CLI SHALL generate stdio client entries for local Docker or provisioned SSH.
SSH SHALL verify a known host key and use a dedicated identity. No AI provider
credentials SHALL be required in the container.

#### Scenario: Remote development

- **WHEN** a local client launches the SSH entry
- **THEN** it can inspect, edit and test files and inspect Git status

### Requirement: Bounded tools

File tools SHALL reject traversals and symlinks. Command output and execution
time SHALL be bounded. Git publication SHALL require an operator action.

#### Scenario: Invalid file access

- **WHEN** an agent requests a traversal or a symlinked path
- **THEN** the file tool rejects the request
