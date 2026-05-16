"""
EaaS Memory — In-memory implementation for the POC.

In production, this would be backed by:
- Vector DB (e.g. ChromaDB, pgvector) for semantic recall
- BM25 search for keyword matching
- Graph DB for relationship hopping

For this POC, we use simple in-memory storage that demonstrates the pattern.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MemoryEntry:
    """A single memory record of an interaction."""

    timestamp: str
    user_id: str
    emotional_state: str
    intensity: float
    event: str | None
    strategy_used: str
    response_summary: str
    outcome: str | None = None


class InMemoryStore:
    """
    Simplified memory store for the POC.

    Provides:
    - Storage of past interactions with emotional metadata
    - Retrieval of relevant memories for context building
    - Emotional state trajectory tracking
    """

    def __init__(self):
        self._interactions: list[MemoryEntry] = []
        self._emotional_trajectory: list[dict] = []

    def store_interaction(self, entry: MemoryEntry) -> None:
        """Record an interaction with its emotional context."""
        self._interactions.append(entry)
        self._emotional_trajectory.append(
            {
                "timestamp": entry.timestamp,
                "state": entry.emotional_state,
                "intensity": entry.intensity,
            }
        )

    def get_recent_interactions(self, user_id: str, limit: int = 5) -> list[MemoryEntry]:
        """Retrieve recent interactions for context building."""
        user_interactions = [i for i in self._interactions if i.user_id == user_id]
        return user_interactions[-limit:]

    def get_emotional_trajectory(self, user_id: str) -> list[dict]:
        """Get the emotional state history — how has the user been feeling over time?"""
        return [
            t
            for i, t in enumerate(self._emotional_trajectory)
            if self._interactions[i].user_id == user_id
        ]

    def get_last_successful_strategy(self, user_id: str, emotional_state: str) -> str | None:
        """
        Recall: "Last time this user was in this emotional state, what strategy worked?"
        This is where a vector DB would enable semantic search in production.
        """
        for entry in reversed(self._interactions):
            if (
                entry.user_id == user_id
                and entry.emotional_state == emotional_state
                and entry.outcome == "positive"
            ):
                return entry.strategy_used
        return None
