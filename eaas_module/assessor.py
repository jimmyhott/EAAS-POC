"""
EaaS Emotional Assessor — Interprets context signals into emotional state.

This is the first LLM call in the pipeline. It takes raw metrics + semantic hints
and produces a structured emotional assessment. The LLM acts as a universal
interpreter — no hard-coded rules engine needed.
"""

import json
from openai import OpenAI


ASSESSMENT_PROMPT = """You are an emotional state assessor. Given context signals about a user
and semantic descriptions of what those signals mean, produce a structured emotional assessment.

User Profile:
{user_profile}

Current Context Signals:
{context_signals}

Semantic Hints (what these metrics mean emotionally):
{semantic_hints}

Recent Interaction History:
{history}

Assess the user's current emotional state. Respond in JSON format only:
{{
    "primary_state": "<one of: neutral, frustrated, confused, discouraged, engaged, confident, anxious, exhausted>",
    "intensity": <float 0.0 to 1.0>,
    "dimensions": {{
        "frustration": <float 0.0 to 1.0>,
        "confidence": <float 0.0 to 1.0>,
        "engagement": <float 0.0 to 1.0>,
        "motivation": <float 0.0 to 1.0>
    }},
    "trajectory": "<one of: improving, stable, declining>",
    "detected_signals": ["<list of specific observations that led to this assessment>"],
    "active_conditions": ["<list of conditions from: frustration_high, confidence_low, disengagement, success>"]
}}"""


class EmotionalAssessor:
    """
    Interprets context signals into a structured emotional state assessment.
    Uses the LLM as a universal interpreter of domain-specific metrics.
    """

    def __init__(self, client: OpenAI, model: str):
        self._client = client
        self._model = model

    def assess(
        self,
        user_profile: str,
        context_signals: str,
        semantic_hints: str,
        history: str,
    ) -> dict:
        """
        Perform emotional assessment based on all available context.
        Returns structured emotional state.
        """
        prompt = ASSESSMENT_PROMPT.format(
            user_profile=user_profile,
            context_signals=context_signals,
            semantic_hints=semantic_hints,
            history=history,
        )

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,  # Low temperature for consistent assessment
        )

        content = response.choices[0].message.content.strip()

        # Parse JSON from response (handle markdown code blocks)
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        return json.loads(content)
