"""
EaaS (Emotion as a Service) - A Pluggable AI Persona Module

This module provides emotional intelligence as a pluggable component
that any deterministic host system can integrate via simple interface hooks.
"""

from eaas_module.core import PersonaModule, PersonaResponse
from eaas_module.interfaces import ContextProvider, UserProfile
from eaas_module.memory import InMemoryStore

__all__ = [
    "PersonaModule",
    "PersonaResponse",
    "ContextProvider",
    "UserProfile",
    "InMemoryStore",
]
