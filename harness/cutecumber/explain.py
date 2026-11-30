# SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
# SPDX-License-Identifier: MIT
"""Why a selector found nothing: the near misses of a lookup that timed out.

After ``waitForObject`` gives up, the probe is asked a few more questions with parts of the
selector: which nested ``container`` or ``window`` matches nothing, which single key rules out
the objects that match the rest, and whether the match exists but is not ready. The answers
are appended to the LookupError, so a failure on a client whose widgets differ from the ones
the suite was written for shows what is there instead.
"""

from cutecumber.client import ProbeError

# selector keys that scope the search instead of describing the object
_SCOPE_KEYS = ("container", "window")
# keys that are no properties of the object
_NOT_PROPERTIES = ("type", "occurrence", "container", "window", "unnamed")
# near misses described per key, and keys tried per selector: a bounded number of requests
_MAX_DESCRIBED = 3
_MAX_DEPTH = 4
_MAX_VALUE = 60


def explain(client, selector, ready, depth=0):
    """Lines that say why ``selector`` (encoded) found nothing ready; never raises."""
    try:
        return _explain(client, selector, ready, depth)
    except (
        ProbeError,
        RuntimeError,
        ConnectionError,
        TimeoutError,
        ValueError,
        TypeError,
    ) as err:
        return [f"(no explanation: {err})"]


def _find_all(client, selector):
    try:
        return client.request("findAll", selector=selector) or []
    except ProbeError:
        return []


def _is_selector(value):
    return isinstance(value, dict) and "$handle" not in value


def _explain(client, selector, ready, depth):
    if found := _find_all(client, selector):
        if not ready:
            return []
        return [_not_ready(client, found)]
    # a scope that matches nothing is the cause; explain it instead
    for key in _SCOPE_KEYS:
        scope = selector.get(key)
        if _is_selector(scope) and not _find_all(client, scope):
            lines = [f"its {key} matches nothing: {scope!r}"]
            if depth < _MAX_DEPTH:
                lines += [
                    "  " + line for line in _explain(client, scope, False, depth + 1)
                ]
            return lines
    lines = []
    for key in selector:
        if key == "occurrence":
            continue
        if not (rest := {k: v for k, v in selector.items() if k != key}):
            continue
        if near := _find_all(client, rest):
            lines.append(
                f"without {key!r} it matches {_count(near)}: {_describe(client, near, key)}"
            )
    if not lines:
        lines.append(
            "no single key explains it: every key but one still matches nothing"
        )
    return lines


def _not_ready(client, found):
    first = found[0]
    state = []
    for prop in ("visible", "enabled"):
        if (value := _get(client, first, prop)) is not None:
            state.append(f"{prop}={value}")
    detail = ", ".join(state) if state else "not visible or not enabled"
    return f"it exists but is not ready: {_name(client, first)} ({detail})"


def _count(found):
    return f"{len(found)} object" + ("" if len(found) == 1 else "s")


def _describe(client, found, key):
    parts = []
    for ref in found[:_MAX_DESCRIBED]:
        text = _name(client, ref)
        if key == "type":
            pass  # the class is in the name already
        elif key in _SCOPE_KEYS:
            text += " outside it"
        elif key not in _NOT_PROPERTIES:
            prop = "objectName" if key == "name" else key
            if (value := _get(client, ref, prop)) is not None:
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
