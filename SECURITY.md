<!--
SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
SPDX-License-Identifier: MIT
-->

# Security Policy

## Reporting a Vulnerability

**Do NOT open a public GitHub issue for security vulnerabilities.**

Please report security issues responsibly via:
**<https://security.owncloud.com>**

You can also report vulnerabilities through our YesWeHack bug bounty program:
**<https://yeswehack.com/programs/owncloud-bug-bounty-program>**

## Scope

CuteCumber is test tooling. The probe is meant only for test builds of an application: it does nothing
unless `CUTECUMBER_PROBE` is set, and then listens only on a local socket restricted to the same OS
user. The ownCloud desktop client builds it only into Debug builds for its GUI tests; configuring any
other build with the probe fails unless explicitly overridden, and the client's shipped releases never
contain it.
Reports about the probe's request handling and about the runner are both welcome.
