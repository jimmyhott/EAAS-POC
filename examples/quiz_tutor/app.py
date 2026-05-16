"""
Quiz Tutor — A demo host system for the EaaS module.

This is a simple CLI quiz app (deterministic) that integrates with the
AI persona module. The app handles the quiz logic; the module handles
the emotional intelligence.

The app:
- Presents Python quiz questions
- Tracks attempts, time, and success rate (deterministic)
- Decides WHEN to call the persona module (threshold triggers)
- Passes context signals describing what's happening

The module:
- Interprets what those signals mean emotionally
- Adapts its response based on the user's state
- Provides suggestions back to the host system
"""

import os
import sys
import time

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from eaas_module import PersonaModule, ContextProvider, UserProfile
from eaas_module.interfaces import ContextSignals
from examples.quiz_tutor.questions import QUESTIONS


class QuizTutorContextProvider(ContextProvider):
    """
    The host system's implementation of the EaaS interface.

    This is all the host needs to do:
    - Track its own metrics (deterministic)
    - Provide them to the module when asked
    - Describe what they mean via semantic hints
    """

    def __init__(self, user_profile: UserProfile):
        self._profile = user_profile
        self._failed_attempts = 0
        self._total_correct = 0
        self._total_answered = 0
        self._session_start = time.time()
        self._current_question_start = time.time()
        self._consecutive_correct = 0
        self._current_event: str | None = None
        self._current_event_detail: str | None = None

    def get_user_profile(self) -> UserProfile:
        return self._profile

    def get_context_signals(self) -> ContextSignals:
        session_minutes = (time.time() - self._session_start) / 60
        question_minutes = (time.time() - self._current_question_start) / 60

        return ContextSignals(
            metrics={
                "consecutive_failures": self._failed_attempts,
                "total_correct": self._total_correct,
                "total_answered": self._total_answered,
                "success_rate": (
                    self._total_correct / self._total_answered
                    if self._total_answered > 0
                    else 0.0
                ),
                "session_duration_min": round(session_minutes, 1),
                "time_on_current_question_min": round(question_minutes, 1),
                "consecutive_correct": self._consecutive_correct,
            },
            event=self._current_event,
            event_detail=self._current_event_detail,
        )

    def get_semantic_hints(self) -> dict[str, str]:
        return {
            "consecutive_failures": (
                "Number of wrong answers in a row on the current question. "
                "Higher values suggest mounting frustration."
            ),
            "success_rate": (
                "Overall success rate this session (0.0 to 1.0). "
                "Below 0.4 suggests the material may be too hard."
            ),
            "session_duration_min": (
                "Total minutes in this session. "
                "Over 20 minutes of struggling suggests fatigue."
            ),
            "time_on_current_question_min": (
                "Minutes spent on the current question. "
                "Over 3 minutes on a single question suggests being stuck."
            ),
            "consecutive_correct": (
                "Correct answers in a row. "
                "3+ suggests building confidence and flow state."
            ),
        }

    # --- Host system internal updates (not part of the interface) ---

    def record_wrong_answer(self, question_topic: str, question_text: str):
        self._failed_attempts += 1
        self._total_answered += 1
        self._consecutive_correct = 0
        self._current_event = "answer_incorrect"
        self._current_event_detail = f"Wrong answer on {question_topic}: {question_text}"

    def record_correct_answer(self, question_topic: str):
        self._total_correct += 1
        self._total_answered += 1
        self._consecutive_correct += 1
        self._failed_attempts = 0
        self._current_event = "answer_correct"
        self._current_event_detail = f"Correct answer on {question_topic}"

    def start_new_question(self):
        self._current_question_start = time.time()
        self._failed_attempts = 0


def run_quiz():
    """Run the interactive quiz with EaaS integration."""

    # --- Configuration ---
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: Please set the OPENROUTER_API_KEY environment variable.")
        print("  export OPENROUTER_API_KEY=your_key_here")
        sys.exit(1)

    # --- User setup ---
    print("=" * 60)
    print("  Python Quiz Tutor — EaaS Demo")
    print("  (An AI persona adapts to your emotional state)")
    print("=" * 60)
    print()

    name = input("What's your name? ").strip() or "Learner"
    print(f"\nHi {name}! Let's go through some Python questions.")
    print("The AI tutor (Ada) will adapt based on how you're doing.\n")
    print("Type 'q' at any time to quit.\n")
    print("-" * 60)

    # --- Initialise the host system and module ---
    profile = UserProfile(
        user_id=f"user_{name.lower()}",
        display_name=name,
        preferences={"communication_style": "casual"},
    )

    context_provider = QuizTutorContextProvider(profile)

    module = PersonaModule(
        api_key=api_key,
        model="z-ai/glm-4.5-air:free",
    )

    # --- Quiz loop ---
    for i, q in enumerate(QUESTIONS):
        context_provider.start_new_question()

        print(f"\nQuestion {i + 1}/{len(QUESTIONS)} [{q['topic']}] (difficulty: {q['difficulty']})")
        print(f"\n  {q['question']}\n")
        for opt in q["options"]:
            print(f"    {opt}")
        print()

        # Allow multiple attempts per question
        attempts_this_question = 0
        while True:
            answer = input("  Your answer (a/b/c/d): ").strip().lower()

            if answer == "q":
                print("\nThanks for playing! Keep learning. 🎯")
                return

            if answer not in ("a", "b", "c", "d"):
                print("  Please enter a, b, c, or d.")
                continue

            attempts_this_question += 1

            if answer == q["answer"]:
                # Correct!
                context_provider.record_correct_answer(q["topic"])
                print(f"\n  ✓ Correct!")

                # Trigger persona on streaks (positive reinforcement)
                if context_provider._consecutive_correct >= 3:
                    print("\n  [Ada]:")
                    response = module.engage(context_provider)
                    print(f"  {response.message}\n")

                break
            else:
                # Wrong answer
                context_provider.record_wrong_answer(q["topic"], q["question"])

                if attempts_this_question < 3:
                    print(f"\n  ✗ Not quite. Try again! ({3 - attempts_this_question} attempts left)")

                # Trigger persona after 2+ failures (emotional support needed)
                if context_provider._failed_attempts >= 2:
                    print("\n  [Ada]:")
                    response = module.engage(
                        context_provider,
                        user_message=f"I got it wrong again on {q['topic']}",
                    )
                    print(f"  {response.message}")

                    # Show suggestions for host system (meta - for the article demo)
                    if response.suggestions_for_host:
                        print(f"\n  [Module → Host suggestions: {response.suggestions_for_host}]")
                    print()

                if attempts_this_question >= 3:
                    print(f"\n  The answer was: {q['answer']}")
                    # Trigger persona for encouragement after failing out
                    print("\n  [Ada]:")
                    context_provider._current_event = "question_skipped_after_max_attempts"
                    response = module.engage(
                        context_provider,
                        user_message="I couldn't get it after 3 tries",
                    )
                    print(f"  {response.message}\n")
                    break

    # --- End of quiz ---
    print("\n" + "=" * 60)
    print("  Quiz complete!")
    signals = context_provider.get_context_signals()
    rate = signals.metrics["success_rate"]
    print(f"  Score: {context_provider._total_correct}/{context_provider._total_answered} ({rate:.0%})")
    print("=" * 60)

    # Final message from persona
    context_provider._current_event = "quiz_completed"
    print("\n[Ada]:")
    response = module.engage(
        context_provider,
        user_message="I finished the quiz!",
    )
    print(f"  {response.message}")
    print()


if __name__ == "__main__":
    run_quiz()
