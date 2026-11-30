# SPDX-FileCopyrightText: 2026 ownCloud GmbH - A Kiteworks Company and ownCloud contributors
# SPDX-License-Identifier: MIT
"""Squish's ``object`` module."""

from cutecumber.client import current_client
from cutecumber.proxy import RemoteObject, request, wrap
from cutecumber.selectors import encode


def children(obj):
    """The direct children of a live object."""
    if not isinstance(obj, RemoteObject) or obj.is_null():
        raise TypeError(f"object.children() needs a live object, got {obj!r}")
    return wrap(obj.client, request(obj.client, "children", handle=obj.handle))


def parent(obj):
    """The parent of a live object, as the selectors see it; the null object at the top."""
    if not isinstance(obj, RemoteObject) or obj.is_null():
        raise TypeError(f"object.parent() needs a live object, got {obj!r}")
    return wrap(obj.client, request(obj.client, "parent", handle=obj.handle))


def exists(sel):
    """Whether the selector matches an object now, without waiting."""
    if isinstance(sel, RemoteObject):
        return sel.is_alive()
    client = current_client()
    return bool(
        wrap(client, request(client, "find", selector=encode(sel), ready=False))
    )
