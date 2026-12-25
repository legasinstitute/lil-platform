"""Portal write adapter: applies Console control actions to the learning server's portal live.

Reads go through access.portal_client directly; writes go through the ChangeRecord pipeline so they
are audited, retried and queued like every other side-effect. Dry-run (tests/CI) validates without
calling the portal.
"""
from __future__ import annotations

from .. import portal_client
from .base import Adapter, AdapterError


class PortalAdapter(Adapter):
    system = "portal"

    def _set_exempt(self, change):
        number = change.after.get("number")
        on = bool(change.after.get("exempt", True))
        by = change.after.get("by") or change.actor_email or "console"
        if not number:
            raise AdapterError("set_exempt needs a learner number")
        try:
            return portal_client.set_exempt(number, on, by)
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _event_save(self, change):
        try:
            return portal_client.event_save(change.after)
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _event_cancel(self, change):
        try:
            return portal_client.event_cancel(change.after.get("id"), change.after.get("by", "console"))
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _event_broadcast(self, change):
        try:
            return portal_client.event_broadcast(change.after.get("id"), change.after.get("by", "console"))
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _announcement_save(self, change):
        try:
            return portal_client.announcement_save(change.after)
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _announcement_broadcast(self, change):
        try:
            return portal_client.announcement_broadcast(change.after.get("id"), change.after.get("by", "console"))
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _tutor_save(self, change):
        try:
            return portal_client.tutor_save(change.after)
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _tutor_assign(self, change):
        try:
            return portal_client.tutor_assign(change.after)
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _tutor_unassign(self, change):
        try:
            return portal_client.tutor_unassign(change.after.get("assignment_id"))
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e

    def _submission_grade(self, change):
        a = change.after
        try:
            return portal_client.submission_grade(a.get("id"), a.get("result"), a.get("notes", ""),
                                                  a.get("by", "console"))
        except portal_client.PortalUnavailable as e:
            raise AdapterError(f"portal unreachable: {e}") from e
