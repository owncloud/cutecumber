<!--
SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
SPDX-License-Identifier: MIT
-->

# Releasing

CuteCumber is versioned as a whole: the probe and the runner always carry the same version. While the
version is 0.x, a minor version may break compatibility (the probe's CMake package only matches the same
minor version).

## Cutting a release

1. Open a pull request `release: X.Y.Z` from a branch `release/X.Y.Z` that
   - renames `## Unreleased` in [CHANGELOG.md](CHANGELOG.md) to `## X.Y.Z - YYYY-MM-DD`,
   - sets `version` in `harness/pyproject.toml` and `VERSION` in `project()` of `probe/CMakeLists.txt`,
   - updates the `GIT_TAG <commit sha> # vX.Y.Z` comment in the README's quick start and, on a minor
     version bump, its `find_package(CutecumberProbe X.Y)` example.
2. Once it is merged, tag the merge commit on `main` as `vX.Y.Z` and push the tag.
3. Publish a GitHub release `CuteCumber X.Y.Z` for the tag, with the version's CHANGELOG section as notes.

## Consumers

Consumers pin a **commit SHA**, not the tag, in `FetchContent_Declare(... GIT_TAG <sha>)` and the runner
install, and bump it in a pull request of their own. owncloud/client does so for its GUI tests.
