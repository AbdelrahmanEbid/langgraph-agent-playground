"""Shared runtime context dataclass injected from the frontend into every agent run."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class UserContext:
    """Per-request user information sent from the frontend via LangGraph runtime context.

    All fields are optional strings (empty string = not provided).
    The frontend collects these in the connection setup form and passes them
    as ``context`` in every ``stream.submit`` call.
    """

    user_name: str = ""
    user_id: str = ""
    user_email: str = ""
    user_role: str = ""
    user_language: str = ""
    user_timezone: str = ""
    user_location: str = ""
    extra_notes: str = ""
