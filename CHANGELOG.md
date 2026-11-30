<!--
SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
SPDX-License-Identifier: MIT
-->

# Changelog

## 0.1.4 - 2026-11-30

- [#10](https://github.com/owncloud/cutecumber/pull/10) - Added: `object.parent(obj)`, Squish's parent of
  an object, through a new probe request `parent`, the inverse of `children`: a Qt Quick item's visual
  parent, the menu that shows an action it does not own (else the action's QObject parent), the widget
  that shows a tab or header item, the view of a model index at the root of the view that showed it last
  and the parent index of a nested one, and the null object at the top. `object.parent()` and
  `object.children()` of the null object raise a `TypeError`.

## 0.1.3 - 2026-11-30

- [#8](https://github.com/owncloud/cutecumber/pull/8) - Changed: a plain-string `text` selector also
  matches a button (Qt Quick ones too), action, tab or buddied label whose text differs only by mnemonic
  markers, as Squish does: `"Choose"` finds the button `&Choose`, the text QFileDialog and QMessageBox
  give their standard buttons. `&&` stays a literal `&`, and the translated form `(&Y)` goes with its
  parentheses and the spaces before it. Other objects (a line edit, a label without a buddy) and
  patterns (`$regex`, `$wildcard`) see the text as it is.

## 0.1.2 - 2026-11-30

- [#6](https://github.com/owncloud/cutecumber/pull/6) - Added: a lookup that times out says why in its
  `LookupError`: the nested `container` or `window` that matches nothing, the single key that rules out
  the near misses (with their class, objectName and value of that key), an `occurrence` past the number
  of matches, a selector part the probe rejects, or that the object exists but is not ready, or appeared
  or became ready just after the timeout. `findObject` without a wait raises the plain error, as before.

## 0.1.1 - 2026-11-30

- [#4](https://github.com/owncloud/cutecumber/pull/4) - Changed: a `window` selector with a non-empty,
  exact objectName (`{"name": "SetupWizardWidget", ...}`) also matches a plain widget above the object,
  up to and through the windows it belongs to, as Squish does. owncloud/client 6 scopes its setup
  wizard's fields by `SetupWizardWidget`, a plain widget inside the settings dialog, which 0.1.0 never
  found. Lookups by such a selector can now find more objects than before. Window selectors without a
  name, with a pattern or an empty name, and handles match windows, dialogs and main windows only, as
  before, and an object is never its own window unless it is window-like.

## 0.1.0 - 2026-11-26

The first release, extracted from owncloud/client, where the tool ran that project's GUI tests without
Squish.

- The probe (`probe/`): a CMake package `CutecumberProbe` with the target `cutecumber::probe`, an object
  library that an application links in. Inert unless `CUTECUMBER_PROBE` names a local socket; then it
  serves newline-delimited JSON on a `QLocalServer`: finding Qt Widgets, item view items and Qt Quick
  items by Squish-style selectors, reading properties, calling slots and `Q_INVOKABLE` methods, mouse and
  keyboard input in Squish key syntax, the clipboard and screenshots.
- The runner (`harness/`): the Python package `cutecumber` with the `cutecumber` command. It runs a Squish
  BDD suite (`suite.conf`, `tst_*/test.py`, `.feature` files, `shared/steps`, `bdd_hooks.py`) unchanged,
  with the modules `squish`, `test`, `object`, `objectmaphelper` and `squishinfo`, Squish tag
  expressions, HTML and JUnit XML reports, per-launch application logs and a GitHub Actions console mode.
