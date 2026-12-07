<!--
SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
SPDX-License-Identifier: MIT
-->

# Contributing

Thank you for your interest in contributing to this project!

Please read the general ownCloud contributing guidelines at:
**<https://owncloud.com/contribute/>**

The rules for this repository:

- **Pull requests only.** `main` takes no direct pushes. A change needs an approval from
  `@owncloud/desktop-maintainers` (see `.github/CODEOWNERS`) and green CI.
- **Conventional commits.** The pull request title and the commit subjects read `type(scope): summary`,
  for example `fix(probe): …` or `feat(harness): …`. Pull requests are squash-merged.
- **Signed commits.** `main` requires signed commits.
- **Changelog.** A user-visible change adds an entry under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md)
  that links the pull request: `- [#123](https://github.com/owncloud/cutecumber/pull/123) - Fixed: …`.
- **License headers.** New files carry the SPDX header used throughout the repository (MIT, see
  [REUSE.toml](REUSE.toml)); `reuse lint` must pass.
- **Security issues** are never reported as public issues; see [SECURITY.md](SECURITY.md).

## Local checks

The runner (Python 3.10 or later):

```sh
cd harness
pip install -e ".[test]" -r ../ci/requirements-lint.txt
pytest
black --check .
pylint cutecumber cutecumber/shim/*.py tests/*.py
```

The probe (CMake 3.18+, Ninja, Qt 6.8+ with Widgets, Network, Test, Quick and QuickWidgets):

```sh
cmake -S probe -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build
QT_QPA_PLATFORM=offscreen ctest --test-dir build --output-on-failure
```

Licensing, and the workflows:

```sh
pipx run reuse lint
pip install -r ci/requirements-zizmor.txt && zizmor .github
```

Releases are described in [RELEASE.md](RELEASE.md).
