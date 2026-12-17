"""Per-visitor scoping for the hosted workbench.

The hosted service at rikiworld.com/xpedit runs one shared Cloud Run
instance.  Without scoping, every visitor could list, open, rename,
duplicate and delete every other visitor's saved session.  When
WORKBENCH_VISITOR_ISOLATION is on, each browser gets a random visitor id
in an HttpOnly cookie, new sessions are stamped with that id, and a
session is only visible to the browser that created it.

Local single-user runs leave the flag off, so existing local sessions
(which carry no owner) keep working unchanged.
"""

from __future__ import annotations

import os
import re
import secrets
from typing import Any

COOKIE_NAME = "xpedit_visitor"
OWNER_FIELD = "visitor_owner"
COOKIE_MAX_AGE_S = 30 * 24 * 3600

_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{32,64}$")


def isolation_enabled() -> bool:
    raw = os.environ.get("WORKBENCH_VISITOR_ISOLATION", "")
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def valid_token(token: str | None) -> bool:
    return bool(token) and bool(_TOKEN_RE.match(token))


def new_token() -> str:
    return secrets.token_urlsafe(32)


def current_visitor() -> str | None:
    """Visitor id for the active request, or None when scoping does not apply.

    None means: isolation is off, or the call is outside a request
    (background job threads, scripts, tests without a request).
    """
    if not isolation_enabled():
        return None
    try:
        from flask import g, has_request_context
    except ImportError:  # pragma: no cover - flask is a hard dependency
        return None
    if not has_request_context():
        return None
    return getattr(g, "visitor_id", None)


def can_access(payload: dict[str, Any], visitor: str | None) -> bool:
    """True when the visitor may see this session.

    With scoping active, a session without an owner is not visible to
    anyone, which fails closed for files written outside a request.
    """
    if visitor is None:
        return True
    return payload.get(OWNER_FIELD) == visitor


def stamp_owner(payload: dict[str, Any], visitor: str | None) -> None:
    if visitor is not None:
        payload[OWNER_FIELD] = visitor
