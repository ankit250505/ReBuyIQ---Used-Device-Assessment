"""Working memory for the ReBuyIQ inference engine."""

from copy import deepcopy
from typing import Any, Dict, Optional


class WorkingMemory:
    """Store and manage facts used during an inference session."""

    def __init__(self) -> None:
        """Initialize an empty working memory."""

        self._facts: Dict[str, Any] = {}

    def set_fact(self, name: str, value: Any) -> None:
        """Store ``value`` under ``name``, replacing any existing value."""

        self._validate_name(name)
        self._facts[name] = deepcopy(value)

    def get_fact(self, name: str, default: Optional[Any] = None) -> Any:
        """Return the value for ``name``, or ``default`` if it is absent."""

        self._validate_name(name)
        value = self._facts.get(name, default)
        return deepcopy(value)

    def has_fact(self, name: str) -> bool:
        """Return whether ``name`` exists in working memory."""

        self._validate_name(name)
        return name in self._facts

    def is_unknown(self, name: str) -> bool:
        """Return whether ``name`` is absent, ``None``, or marked unknown."""

        return not self.has_fact(name) or self._facts[name] in (None, "Unknown")

    def get_all_facts(self) -> Dict[str, Any]:
        """Return a deep copy of all stored facts."""

        return deepcopy(self._facts)

    def clear(self) -> None:
        """Remove all facts from working memory."""

        self._facts.clear()

    @staticmethod
    def _validate_name(name: str) -> None:
        """Validate a fact name before accessing the memory."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Fact name must be a non-empty string.")