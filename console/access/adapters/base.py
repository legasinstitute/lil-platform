"""Adapter framework. One adapter per target system turns a ChangeRecord into a real API/CLI call.

In tests and in CI (no live credentials) adapters run in dry-run mode: they validate the change and
report success without touching a live system, so the pipeline is fully exercised. In production the
adapters hold one service credential each (from deploy/ops/.env) and call the real system.
"""
from __future__ import annotations


class AdapterError(Exception):
    """The change did not happen. The pipeline tries once more, then leaves it in the queue."""


class AdapterRefused(AdapterError):
    """The change did not happen and trying again right away is useless or unsafe."""


class Adapter:
    system = "base"

    def __init__(self, dry_run: bool = True, config: dict | None = None):
        self.dry_run = dry_run
        self.config = config or {}

    def apply(self, change) -> dict:
        """Apply the change. Return a result dict on success; raise AdapterError on failure.

        Subclasses implement `_apply`; this wrapper handles dry-run.
        """
        handler = getattr(self, f"_{change.action}", None)
        if handler is None:
            raise AdapterError(f"{self.system} adapter has no handler for action '{change.action}'")
        if self.dry_run:
            return {"dry_run": True, "action": change.action, "target": change.target}
        return handler(change)


class NotConnected(Adapter):
    """Stands in for a system whose key is not set. It never says a change was made."""

    def __init__(self, system: str, missing: str):
        super().__init__(dry_run=False)
        self.system, self.missing = system, missing

    def apply(self, change) -> dict:
        raise AdapterRefused(f"{self.system} is not connected to the Console yet ({self.missing} is not set)")
