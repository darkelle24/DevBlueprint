# Proposal: Remote development workspace

## Why

An agent authenticated on the user's computer needs to edit and test code in
a dedicated Linux container, including when the engine is remote.

## What Changes

- Ship a locked, opt-in remote workspace module.
- Generate Compose and MCP configurations with a restricted SSH launch path.
- Provide scoped filesystem operations, execution and diagnostics.

## Capabilities

### New Capabilities

- `remote-workspace`: Operate a DevBlueprint project from a local MCP client.

### Modified Capabilities

None.

## Impact

CLI, module SDK, Copier, Docker recipes, documentation and tests.
