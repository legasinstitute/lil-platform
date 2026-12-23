"""authentik adapter: accounts, group membership, sessions, policies.

Real calls use the authentik API with a service token (config['url'], config['token']). Handlers are
named `_<action>` to match ChangeRecord.action. Kept deliberately small and explicit.
"""
from __future__ import annotations

from .base import Adapter, AdapterError


class AuthentikAdapter(Adapter):
    system = "authentik"

    # --- helpers ---
    def _req(self, method, path, json=None):
        import urllib.error
        import urllib.request

        url = self.config["url"].rstrip("/") + path
        data = None
        headers = {"Authorization": f"Bearer {self.config['token']}", "Content-Type": "application/json"}
        if json is not None:
            import json as _j
            data = _j.dumps(json).encode()
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read().decode()
                import json as _j
                return _j.loads(body) if body else {}
        except urllib.error.HTTPError as e:
            raise AdapterError(f"authentik {method} {path}: {e.code} {e.read().decode()[:200]}")
        except Exception as e:  # noqa: BLE001
            raise AdapterError(f"authentik {method} {path}: {e}")

    # --- handlers (action name == ChangeRecord.action) ---
    def _invite(self, change):
        after = change.after
        user = self._req("POST", "/api/v3/core/users/", {
            "username": after["email"], "email": after["email"], "name": after.get("name", ""),
            "is_active": True, "type": "internal", "path": "lil/console",
        })
        return {"user_pk": user.get("pk"), "email": after["email"]}

    def _suspend(self, change):
        pk = change.after.get("authentik_pk") or change.before.get("authentik_pk")
        if not pk:
            raise AdapterError("no authentik user pk to suspend")
        self._req("PATCH", f"/api/v3/core/users/{pk}/", {"is_active": False})
        self._req("POST", f"/api/v3/core/users/{pk}/remove_session/", {})  # drop live sessions
        return {"suspended": pk}

    def _restore(self, change):
        pk = change.after.get("authentik_pk") or change.before.get("authentik_pk")
        self._req("PATCH", f"/api/v3/core/users/{pk}/", {"is_active": True})
        return {"restored": pk}

    def _group_add(self, change):
        self._req("POST", f"/api/v3/core/groups/{change.after['group_pk']}/add_user/",
                  {"pk": change.after["user_pk"]})
        return {"added": change.after}

    def _group_remove(self, change):
        self._req("POST", f"/api/v3/core/groups/{change.after['group_pk']}/remove_user/",
                  {"pk": change.after["user_pk"]})
        return {"removed": change.after}

    def _force_signout(self, change):
        pk = change.after.get("authentik_pk")
        self._req("POST", f"/api/v3/core/users/{pk}/remove_session/", {})
        return {"signed_out": pk}
