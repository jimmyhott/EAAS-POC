"""
EaaS Interfaces — The contract between host systems and the AI persona module.

Host systems implement these interfaces to provide context signals.
The module handles all emotional reasoning internally.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class UserProfile:
    """
    Information about the user that the host system provides at initialisation.
    The more context given, the better the persona can adapt its communication style.
    """

    user_id: str
    display_name: str = "User"
    age: int | None = None
    preferences: dict[str, Any] = field(default_factory=dict)
    additional_context: dict[str, Any] = field(default_factory=dict)


@dataclass
class ContextSignals:
    """
    Real-time signals from the host system describing what's happening right now.

    The host system is deterministic — it just counts things, tracks time, fires on thresholds.
    The AI persona module interprets what these signals mean emotionally.
    """

    metrics: dict[str, Any] = field(default_factory=dict)
    event: str | None = None
    event_detail: str | None = None
    timestamp: str | None = None


class ContextProvider:
    """
    Interface that host systems implement to feed context to the persona module.

    The host system decides WHEN to engage the module (the trigger).
    The module decides HOW to respond.
    """

    def get_user_profile(self) -> UserProfile:
        """Return the current user's profile."""
        raise NotImplementedError

    def get_context_signals(self) -> ContextSignals:
        """Return the current context signals from the host system."""
        raise NotImplementedError

    def get_semantic_hints(self) -> dict[str, str]:
        """
        Return plain-language descriptions of what each metric means emotionally.
        This is the key innovation — the LLM interprets domain-specific metrics
        using these hints, no hard-coded rules needed.

        Example:
            {
                "failed_attempts": "Consecutive failed attempts. Higher values suggest mounting frustration.",
                "session_duration_min": "Minutes active. Over 30 on the same task suggests being stuck.",
            }
        """
        raise NotImplementedError
