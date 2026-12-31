"""Portal write adapter: applies Console control actions to the learning server's portal live.

Reads go through access.portal_client directly; writes go through the ChangeRecord pipeline so they
are audited and queued like every other side-effect. Dry-run (tests/CI) validates without calling the portal.

A write is never repeated by itself: if the answer is lost, the portal may have done the work already, and a
second try could make a second event. The person sees what happened and decides.
"""
from __future__ import annotations

from .. import portal_client
from .base import Adapter, AdapterRefused


class PortalAdapter(Adapter):
    system = "portal"

    @staticmethod
    def _send(call, *args):
        try:
            return call(*args)
        except portal_client.PortalUnavailable as e:
            raise AdapterRefused(str(e)) from e

    def _set_exempt(self, change):
        number = change.after.get("number")
        if not number:
            raise AdapterRefused("set_exempt needs a learner number")
        return self._send(portal_client.set_exempt, number, bool(change.after.get("exempt", True)),
                          change.after.get("by") or change.actor_email or "console")

    def _event_save(self, change):
        return self._send(portal_client.event_save, change.after)

    def _event_cancel(self, change):
        return self._send(portal_client.event_cancel, change.after.get("id"), change.after.get("by", "console"))

    def _event_broadcast(self, change):
        return self._send(portal_client.event_broadcast, change.after.get("id"), change.after.get("by", "console"))

    def _announcement_save(self, change):
        return self._send(portal_client.announcement_save, change.after)

    def _announcement_broadcast(self, change):
        return self._send(portal_client.announcement_broadcast, change.after.get("id"), change.after.get("by", "console"))

    def _tutor_save(self, change):
        return self._send(portal_client.tutor_save, change.after)

    def _tutor_assign(self, change):
        return self._send(portal_client.tutor_assign, change.after)

    def _tutor_unassign(self, change):
        return self._send(portal_client.tutor_unassign, change.after.get("assignment_id"))

    def _submission_grade(self, change):
        a = change.after
        return self._send(portal_client.submission_grade, a.get("id"), a.get("result"), a.get("notes", ""), a.get("by", "console"))


# Actions that send the form's data as it is to one address of the learning system.
_PLAIN = {"cohort_save": "cohort/save", "cohort_members": "cohort/members", "help_reply": "help/reply", "document_verify": "document/verify",
          "certificate": "certificate", "course": "learner/course", "remove": "learner/remove"}
for _action, _path in _PLAIN.items():
    setattr(PortalAdapter, f"_{_action}", lambda self, change, _path=_path: self._send(portal_client.post, _path, change.after))
