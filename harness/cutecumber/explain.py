# SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
# SPDX-License-Identifier: MIT
"""Why a selector found nothing: the near misses of a lookup that timed out.

After ``waitForObject`` gives up, the probe is asked a few more questions with parts of the
selector: whether ``occurrence`` asks for more matches than there are, which nested
``container`` or ``window`` matches nothing, which single key rules out the objects that match
the rest, and whether the match exists but is not ready. The answers are appended to the
LookupError, so a failure on a client whose widgets differ from the ones the suite was written
for shows what is there instead. The handles these questions create are freed with the others
when the scenario ends.
"""

from cutecumber.client import ProbeError

# selector keys that scope the search instead of describing the object
_SCOPE_KEYS = ("container", "window")
# keys whose value the object's description already shows, or that are no property
_SHOWN_KEYS = ("type", "name", "unnamed", "occurrence")
# near misses described per key, and nested scopes followed: a bounded number of requests
_MAX_DESCRIBED = 3
_MAX_DEPTH = 4
_MAX_VALUE = 60


class _Rejected(Exception):
    """The probe rejected a question; its error is the explanation."""


def explain(client, selector, ready):
    """Lines that say why ``selector`` (encoded) found nothing ready; never raises."""
    try:
        return _explain(client, selector, ready, 0, None)
    except _Rejected as err:
        return [f"the probe rejected a part of the selector: {err}"]
    except (ProbeError, RuntimeError, ConnectionError, TimeoutError, ValueError) as err:
        # ValueError: an answer that is no JSON
        return [f"(no explanation: {err})"]


def _find_all(client, selector):
    try:
        return client.request("findAll", selector=selector) or []
    except ProbeError as err:
        if err.code == "BadRequest":
            raise _Rejected(err.message) from err
        return []  # a handle in it died since: this question has no answer


def _is_selector(value):
    return isinstance(value, dict) and "$handle" not in value


def _explain(client, selector, ready, depth, found):
    if found is None:
        found = _find_all(client, selector)
    if found:
        if ready:
            return [_not_ready(client, selector, found)]
        return [] if depth else ["it appeared just after the timeout"]
    if "occurrence" in selector:
        occurrence = selector["occurrence"]
        selector = {k: v for k, v in selector.items() if k != "occurrence"}
        if line := _too_few(client, selector, occurrence):
            return [line]
    if lines := _empty_scope(client, selector, depth):
        return lines
    if len(selector) == 1 and next(iter(selector)) not in _SCOPE_KEYS:
        ((key, value),) = selector.items()
        return [f"no object has {key}={value!r}"]
    return _near_misses(client, selector) or [
        "no single key explains it: without any one key it still matches nothing"
    ]


def _too_few(client, selector, occurrence):
    """The line for an occurrence past the number of matches, if it is."""
    try:
        matches = _find_all(client, selector)
    except _Rejected:
        return None
    if matches and isinstance(occurrence, int) and len(matches) < occurrence:
        return f"there are only {_count(matches)} without 'occurrence'"
    return None


def _empty_scope(client, selector, depth):
    """The lines for a scope that matches nothing, the cause; explained in turn."""
    for key in _SCOPE_KEYS:
        scope = selector.get(key)
        if _is_selector(scope) and not _find_all(client, scope):
            lines = [f"its {key} matches nothing: {scope!r}"]
            if depth < _MAX_DEPTH:
                nested = _explain(client, scope, False, depth + 1, [])
                lines += ["  " + line for line in nested]
            return lines
    return []


def _near_misses(client, selector):
    """A line for every key without which the selector matches something."""
    lines = []
    for key in selector:
        rest = {k: v for k, v in selector.items() if k != key}
        try:
            near = _find_all(client, rest)
        except _Rejected:
            continue  # a selector without this key is not one the probe accepts
        if near:
            described = _describe(client, near, key)
            lines.append(f"without {key!r} it matches {_count(near)}: {described}")
    return lines


def _not_ready(client, selector, found):
    # the last poll may have missed it by a few milliseconds
    ref = client.request("find", selector=selector, ready=True)
    if isinstance(ref, dict) and ref.get("$handle") is not None:
        return "it became ready just after the timeout"
    first = found[0]
    state = []
    for prop in ("visible", "enabled"):
        if (value := _get(client, first, prop)) is not None:
            state.append(f"{prop}={value}")
    # an item (a QModelIndex, a menu entry) is ready when the view that shows it is
    detail = (
        ", ".join(state)
        if state
        else "it or the view that shows it is hidden or disabled"
    )
    return f"it exists but is not ready: {_name(client, first)} ({detail})"


def _count(found):
    return f"{len(found)} object" + ("" if len(found) == 1 else "s")


def _describe(client, found, key):
    parts = []
    for ref in found[:_MAX_DESCRIBED]:
        text = _name(client, ref)
        if key in _SCOPE_KEYS:
            text += " outside it"
        elif key not in _SHOWN_KEYS:
            if (value := _get(client, ref, key)) is not None:
                text += f" with {key}={_clip(value)!r}"
        parts.append(text)
    if len(found) > _MAX_DESCRIBED:
        parts.append(f"and {len(found) - _MAX_DESCRIBED} more")
    return ", ".join(parts)


def _name(client, ref):
    cls = ref.get("$class") or "?"
    name = _get(client, ref, "objectName")
    return f"{cls} {name!r}" if name else f"{cls} (unnamed)"


def _get(client, ref, prop):
    try:
        return client.request("get", handle=ref["$handle"], name=prop)
    except ProbeError:
        return None


def _clip(value):
    text = str(value)
    return text if len(text) <= _MAX_VALUE else text[: _MAX_VALUE - 1] + "…"
