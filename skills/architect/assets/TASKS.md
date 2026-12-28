# Tasks: <name>
<!-- Read by implement. Files lists every path this task will change, including tests and lockfiles. Fixed: the "## T<n>: <title>" headings and the five field labels, each with its value on the same line – arch_lint.py checks them, implement reads them and runs every backticked span of two or more words in Done when from the repo root, and each must exit 0; every name a task consumes is produced by a task it depends on or by working existing code (a skeleton stub is not working). Vertical slices that each end in something testable; prefactoring first. A task holds the decisions implement cannot make alone, not the code. Leave this note out of the written file. -->

Architecture: ARCHITECTURE.md

## T1: <vertical slice, from the user's view>
Depends on: none
Covers: <IDs, e.g. FR1, AC1; or "none – prefactoring">
Files: <path (create|modify)>, ...
Interfaces: produces `<signature>`; consumes `<signature, route, env var or fixture from a task it depends on or the existing code>` (or "none")
Done when: <a command that exits 0 only when the task works, e.g. `pytest tests/test_items.py::test_add`>

## T2: <...>
Depends on: T1
Covers: ...
Files: ...
Interfaces: ...
Done when: ...
