# EaaS — Emotion as a Service

A pluggable AI persona module that adds emotional intelligence to any deterministic system.

## The Concept

Traditional applications count things, track time, and fire on thresholds. They know nothing about emotion.

This module plugs into those systems via a simple interface and handles all the emotional reasoning: interpreting what metrics mean for a human, tracking emotional state over time, selecting communication strategies, and generating responses through a configurable persona.

## Architecture

```
Host System (deterministic)          AI Persona Module
─────────────────────────────        ──────────────────────────
Counts things                    →   Interprets what counts mean
Tracks time                      →   Understands what time means for humans
Fires on thresholds              →   Chooses HOW to intervene
Knows nothing about emotion      →   Knows everything about emotion
```

## The Interface

Host systems implement three things:

1. **UserProfile** — Who is the user (name, age, preferences)
2. **ContextSignals** — What's happening right now (metrics + events)
3. **Semantic Hints** — What do those metrics mean emotionally (plain language descriptions)

The module handles everything else internally:
- Memory (recall of past interactions)
- Emotional assessment (LLM interprets signals)
- Multi-layered persona (base seed + situational overlays)
- Strategy selection (how to respond given the emotional state)
- Response generation (the actual message)

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your OpenRouter API key
export OPENROUTER_API_KEY=your_key_here

# Run the demo
python examples/quiz_tutor/app.py
```

## Project Structure

```
eaas-poc/
├── eaas_module/              # The pluggable module
│   ├── __init__.py           # Public interface
│   ├── interfaces.py         # Contract: what host systems implement
��   ├── core.py               # Main orchestrator (the pipeline)
│   ├── assessor.py           # Emotional state assessment (LLM call #1)
│   ├── memory.py             # In-memory store (vector DB in production)
│   └── persona.py            # Multi-layered persona definitions
├── examples/
│   └── quiz_tutor/           # Demo: CLI quiz with adaptive AI tutor
│       ├── app.py            # The host system
│       └── questions.py      # Quiz content
├── requirements.txt
└── README.md
```

## How It Works (Pipeline)

When the host system calls `module.engage()`:

1. **Read context** — pulls UserProfile + ContextSignals from the host
2. **Recall memory** — retrieves relevant past interactions
3. **Assess emotion** (LLM call #1) — interprets signals into structured emotional state
4. **Select strategy** — picks approach based on state + persona rules + what worked before
5. **Generate response** (LLM call #2) — produces message constrained by strategy and persona
6. **Record** — stores the interaction for future recall

## Configuration

The module uses [OpenRouter](https://openrouter.ai/) with the `z-ai/glm-4.5-air:free` model by default (free, no cost to try).

To use a different model:
```python
module = PersonaModule(
    api_key="your_key",
    model="anthropic/claude-sonnet-4",  # or any OpenRouter model
)
```

## Related Articles

- Part 1: *Emotion as a Service: Designing a Standard Interface for AI Emotional Intelligence*
- Part 2: *Implementing Emotion as a Service: A POC and the Hard Questions*

## License

MIT
