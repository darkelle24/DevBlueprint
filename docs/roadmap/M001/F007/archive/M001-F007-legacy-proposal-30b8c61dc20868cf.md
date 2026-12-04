---
schema_version: 1
id: M001-F007:SPEC-30B8C61DC20868CF
owner: M001-F007
type: specification
title: 'Proposal: Remote development workspace'
summary: 'Proposal: Remote development workspace'
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F007
legacy_source:
  path: openspec/changes/add-remote-workspace/proposal.md
  sha256: e6c6b6b1b8b05804e0cda349ec8a194f0944c569db1c72980d7bac0c3857dbe6
  byte_length: 634
  mapped_title: 'Proposal: Remote development workspace'
---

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

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=8906e0eaaff87e499b849efddc7ea475f5b4cffb542a66b11a38f98af806e7e3 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F007 — Qualification du workspace distant](../M001-F007.md) |

<!-- blueprint:relations:end -->
