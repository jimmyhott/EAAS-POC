"""
EaaS Core — The main PersonaModule that orchestrates the full pipeline.

Pipeline:
1. Read context signals from the host system (via ContextProvider interface)
2. Recall relevant memories
3. Assess emotional state (LLM call #1)
4. Select strategy based on assessment + persona overlays
5. Generate response (LLM call #2)
6. Record interaction to memory
"""

import json
from dataclasses import dataclass
from datetime import datetime, timezone

from openai import OpenAI

from eaas_module.assessor import EmotionalAssessor
from eaas_module.interfaces import ContextProvider, ContextSignals, UserProfile
from eaas_module.memory import InMemoryStore, MemoryEntry
from eaas_module.persona import MENTOR_PERSONA, Persona


RESPONSE_PROMPT = """You are {persona_name}, with the following personality:

{base_seed}

BOUNDARIES (never violate these):
{boundaries}

CURRENT SITUATION:
The user's emotional state: {emotional_state} (intensity: {intensity})
Trajectory: {trajectory}

ACTIVE SITUATIONAL GUIDANCE:
{situational_guidance}

RELEVANT MEMORY (what worked before with this user):
{memory_context}

USER'S MESSAGE OR SITUATION:
{user_message}

CONTEXT FROM HOST SYSTEM:
{context_summary}

Respond as {persona_name}. Keep your response concise (2-4 sentences unless the situation
demands more). Be genuine, not performative. Never break character."""


@dataclass
class PersonaResponse:
    """The module's response — includes both the message and metadata for the host system."""

    message: str
    emotional_assessment: dict
    strategy_used: str
    suggestions_for_host: list[str]


class PersonaModule:
    """
    The pluggable AI persona module.

    Host systems interact with this through a simple interface:
    1. Initialise with a user profile and a context provider
    2. Call engage() when it's time for the persona to interact

    Everything else — memory, assessment, strategy, generation — is handled internally.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://openrouter.ai/api/v1",
        model: str = "z-ai/glm-4.5-air:free",
        persona: Persona | None = None,
    ):
        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self._model = model
        self._persona = persona or MENTOR_PERSONA
        self._assessor = EmotionalAssessor(self._client, self._model)
        self._memory = InMemoryStore()

    def engage(
        self,
        context_provider: ContextProvider,
        user_message: str | None = None,
    ) -> PersonaResponse:
        """
        Main entry point. The host system calls this when it's time for the persona to act.

        Args:
            context_provider: The host system's implementation of the context interface
            user_message: Optional direct message from the user (if conversational)

        Returns:
            PersonaResponse with the message, assessment, strategy, and suggestions
        """
        # Step 1: Read context from host system
        profile = context_provider.get_user_profile()
        signals = context_provider.get_context_signals()
        hints = context_provider.get_semantic_hints()

        # Step 2: Recall relevant memories
        recent = self._memory.get_recent_interactions(profile.user_id, limit=3)
        trajectory = self._memory.get_emotional_trajectory(profile.user_id)

        history_text = self._format_history(recent)

        # Step 3: Assess emotional state (LLM call #1)
        assessment = self._assessor.assess(
            user_profile=self._format_profile(profile),
            context_signals=self._format_signals(signals),
            semantic_hints=json.dumps(hints, indent=2),
            history=history_text,
        )

        # Step 4: Select strategy + activate persona overlays
        active_overlays = self._get_active_overlays(assessment.get("active_conditions", []))
        strategy = self._select_strategy(assessment, recent)

        # Step 5: Generate response (LLM call #2)
        response_text = self._generate_response(
            profile=profile,
            signals=signals,
            assessment=assessment,
            active_overlays=active_overlays,
            user_message=user_message,
            memory_context=history_text,
        )

        # Step 6: Record to memory
        self._memory.store_interaction(
            MemoryEntry(
                timestamp=datetime.now(timezone.utc).isoformat(),
                user_id=profile.user_id,
                emotional_state=assessment.get("primary_state", "neutral"),
                intensity=assessment.get("intensity", 0.0),
                event=signals.event,
                strategy_used=strategy,
                response_summary=response_text[:100],
            )
        )

        # Build suggestions for the host system
        suggestions = self._build_suggestions(assessment)

        return PersonaResponse(
            message=response_text,
            emotional_assessment=assessment,
            strategy_used=strategy,
            suggestions_for_host=suggestions,
        )

    def _get_active_overlays(self, conditions: list[str]) -> str:
        """Activate persona overlays based on assessed conditions."""
        active = []
        for overlay in self._persona.overlays:
            if overlay.condition in conditions:
                active.append(overlay.instruction)

        if not active:
            return "No special situational guidance — respond naturally as your base personality."
        return "\n\n".join(active)

    def _select_strategy(self, assessment: dict, history: list[MemoryEntry]) -> str:
        """Select response strategy based on emotional state and history."""
        state = assessment.get("primary_state", "neutral")
        intensity = assessment.get("intensity", 0.0)

        # Check if a previous strategy worked for this state
        # (In production, this would be a more sophisticated lookup)
        if history:
            for entry in reversed(history):
                if entry.emotional_state == state and entry.outcome == "positive":
                    return entry.strategy_used

        # Default strategy selection based on state
        strategies = {
            "frustrated": "validate_then_redirect",
            "confused": "simplify_and_guide",
            "discouraged": "celebrate_past_then_encourage",
            "exhausted": "suggest_break",
            "anxious": "reassure_and_normalise",
            "engaged": "maintain_flow",
            "confident": "challenge_gently",
            "neutral": "warm_engagement",
        }
        return strategies.get(state, "warm_engagement")

    def _generate_response(
        self,
        profile: UserProfile,
        signals: ContextSignals,
        assessment: dict,
        active_overlays: str,
        user_message: str | None,
        memory_context: str,
    ) -> str:
        """Generate the persona's response (LLM call #2)."""
        prompt = RESPONSE_PROMPT.format(
            persona_name=self._persona.name,
            base_seed=self._persona.base_seed,
            boundaries="\n".join(f"- {b}" for b in self._persona.boundaries),
            emotional_state=assessment.get("primary_state", "neutral"),
            intensity=assessment.get("intensity", 0.0),
            trajectory=assessment.get("trajectory", "stable"),
            situational_guidance=active_overlays,
            memory_context=memory_context or "No prior interactions recorded.",
            user_message=user_message or f"[System event: {signals.event}]",
            context_summary=self._format_signals(signals),
        )

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,  # Higher temperature for natural, varied responses
        )

        return response.choices[0].message.content.strip()

    def _build_suggestions(self, assessment: dict) -> list[str]:
        """Generate suggestions for the host system based on the assessment."""
        suggestions = []
        state = assessment.get("primary_state", "neutral")
        intensity = assessment.get("intensity", 0.0)
        dimensions = assessment.get("dimensions", {})

        if state == "frustrated" and intensity > 0.7:
            suggestions.append("Consider simplifying the current task or offering an alternative path.")

        if dimensions.get("confidence", 1.0) < 0.3:
            suggestions.append("Display past achievements or progress indicators to restore confidence.")

        if state == "exhausted" or dimensions.get("engagement", 1.0) < 0.3:
            suggestions.append("Consider suggesting a break or switching to a lighter activity.")

        if state in ("engaged", "confident") and intensity > 0.6:
            suggestions.append("Good moment to introduce slightly more challenging material.")

        return suggestions

    def _format_profile(self, profile: UserProfile) -> str:
        """Format user profile for the LLM prompt."""
        parts = [f"Name: {profile.display_name}"]
        if profile.age:
            parts.append(f"Age: {profile.age}")
        if profile.preferences:
            parts.append(f"Preferences: {json.dumps(profile.preferences)}")
        if profile.additional_context:
            parts.append(f"Additional context: {json.dumps(profile.additional_context)}")
        return "\n".join(parts)

    def _format_signals(self, signals: ContextSignals) -> str:
        """Format context signals for the LLM prompt."""
        parts = []
        if signals.metrics:
            parts.append(f"Metrics: {json.dumps(signals.metrics)}")
        if signals.event:
            parts.append(f"Event: {signals.event}")
        if signals.event_detail:
            parts.append(f"Detail: {signals.event_detail}")
        return "\n".join(parts) or "No specific signals provided."

    def _format_history(self, interactions: list[MemoryEntry]) -> str:
        """Format interaction history for the LLM prompt."""
        if not interactions:
            return "No prior interactions."

        parts = []
        for entry in interactions:
            parts.append(
                f"- [{entry.timestamp}] State: {entry.emotional_state} "
                f"(intensity: {entry.intensity:.1f}), "
                f"Strategy: {entry.strategy_used}, "
                f"Event: {entry.event or 'conversation'}"
            )
        return "\n".join(parts)
