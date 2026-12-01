<!--
SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
SPDX-License-Identifier: MIT
-->

# AGENTS.md -- CuteCumber

## Repository Overview

Squish-compatible BDD GUI testing for Qt Widgets and Qt Quick apps: an existing Squish suite (Gherkin
`.feature` files with Python step definitions) runs against a Qt application without Squish. Public,
MIT licensed, REUSE compliant, owned by `@owncloud/desktop-maintainers`. owncloud/client runs its GUI
tests with it.

- **Primary languages:** C++ (Qt 6.8+) for the probe, Python 3.10+ for the runner.
- **The [README](README.md) is authoritative** for behaviour and the supported Squish surface. The
  documents in `docs/design/` are history and predate the split out of owncloud/client.

## Architecture & Key Paths

- `probe/` -- the probe, a CMake project of its own (`cutecumber::probe`), linked into the application
  under test. It starts only if `CUTECUMBER_PROBE` names a local socket, then serves a line-based JSON
  protocol on a `QLocalServer`, all on the GUI thread.
  - `probe.cpp` -- startup, the socket and request dispatch; `actions.cpp` -- method calls and input;
    `selector.cpp` -- selector matching; `items.cpp` -- item view items, tabs and header sections;
    `quick.cpp` -- Qt Quick items in a `QQuickWidget`; `registry.cpp` -- object handles and errors;
    `jsonvalue.cpp` -- values to and from JSON; `keys.cpp` -- Squish key syntax; `tests/` -- QtTest.
- `harness/cutecumber/` -- the runner, the `cutecumber` command (`__main__.py`, after squishrunner).
  - `suite.py`, `bdd.py`, `tags.py` -- the suite, Gherkin with Squish's BDD semantics, `--tags`;
    `aut.py`, `client.py`, `proxy.py`, `selectors.py` -- the application, the probe client and remote
    objects; `console.py`, `report.py`, `results.py`, `explain.py` -- output and failure explanations.
  - `shim/` -- the modules under their Squish names (`squish`, `test`, `object`, `objectmaphelper`,
    `squishinfo`). They are imported by bare name only, never as `cutecumber.shim.*`.
- `harness/tests/` -- pytest, with `fake_aut.py` / `fake_probe.py` standing in for an application.
- `.github/workflows/ci.yml` -- CI: probe build + ctest, runner tests with black and pylint on two
  Python versions, zizmor, REUSE.

## Build & Test Commands

Run from the repository root:

```bash
# runner
(cd harness && pip install -e ".[test]" -r ../ci/requirements-lint.txt \
  && pytest && black --check . && pylint cutecumber cutecumber/shim/*.py tests/*.py)
# probe
cmake -S probe -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug && cmake --build build
QT_QPA_PLATFORM=offscreen ctest --test-dir build --output-on-failure
# licensing and workflows (zizmor pinned as in CI)
pipx run reuse lint
pip install -r ci/requirements-zizmor.txt && zizmor .github
```

## Development Conventions

- Pull requests only, squash-merged, with conventional commit titles (`fix(probe): …`) and signed
  commits; see [CONTRIBUTING.md](CONTRIBUTING.md).
- A user-visible change adds a CHANGELOG entry under `## Unreleased` linking its pull request. Releases
  follow [RELEASE.md](RELEASE.md).
- Every new file carries the same SPDX copyright and MIT license header as its neighbours.
- Squish compatibility: a systematic incompatibility is fixed here; a one-off quirk of a single suite
  is fixed in that suite.

## Important Constraints

- **The probe runs inside the application under test** and can call methods and inject input. Keep its
  safety properties: inert unless `CUTECUMBER_PROBE` is set, a local socket restricted to the same OS
  user (`QLocalServer::UserAccessOption`), never TCP, and only slots, `Q_INVOKABLE`s and the small
  allowlist in `actions.cpp` callable. Security issues go through [SECURITY.md](SECURITY.md).
- Never make the probe something an application ships: consumers link it behind an option that is
  off by default, and owncloud/client refuses it outside Debug builds.
- **The CI job names are required status checks** of `main`, configured in owncloud/admin
  (`safe-settings/.github/repos/cutecumber.yml`). Renaming a job, or changing the Qt version or the
  Python matrix in a job name, needs a matching admin change first, or every pull request blocks.
- MIT licensed. Do not add copyleft dependencies (GPL, AGPL, LGPL, MPL) -- raise an issue first. The
  runner's only runtime dependency is `gherkin-official`.
- Consumers pin a commit SHA of `main`; whatever lands on `main` reaches them with their next bump.
