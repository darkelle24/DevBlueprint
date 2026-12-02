# Graphify integration design

## Context

The optional catalog entry already exists. The parent project uses the Python
product tree. Children choose their logical code directory.

## Decisions

Use the pinned Graphify distribution and the existing module registry. Use a
filtered, path-preserving input mirror, then publish the official output via
a generation pointer. Native Graphify builds, incremental manifests and
queries remain responsible for code knowledge. The offline Canvas renderer
ships in the same wheel. The project keeps authored documentation separately.

A direct scan would save a copy but allow more files into the upstream tool.
Text search costs less for exact literals; use graph traversal for related
symbols. An independent AST implementation would duplicate upstream behavior.

## Risks and verification

Git rules, link checks, file type and known credential patterns bound inputs.
Check native artifacts and source paths using Python and C# fixtures. Check
the hash-locked environment before reuse. Preserve a customized generation
or Skill when ownership cannot be established. Test the default child,
activation, installation, targeted queries, refresh, Copier update, and detach.
