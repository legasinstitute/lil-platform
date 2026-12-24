"""Cloudflare Access adapter: keep the Console's allow-list in step with its people.

Inviting someone in the Console adds their email to the Access policy; removing or suspending them
takes it off. Needs a scoped API token (Account · Access: Apps and Policies · Edit) in CF_API_TOKEN.
"""
from __future__ import annotations

from .base import Adapter, AdapterError


class CloudflareAccessAdapter(Adapter):
    system = "cloudflare"

    def _req(self, method, path, body=None):
        import json
        import urllib.error
        import urllib.request

        url = "https://api.cloudflare.com/client/v4" + path
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {self.config['token']}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                payload = json.loads(r.read())
        except urllib.error.HTTPError as e:
            raise AdapterError(f"cloudflare {method} {path}: {e.code} {e.read().decode()[:200]}")
        except Exception as e:  # noqa: BLE001
            raise AdapterError(f"cloudflare {method} {path}: {e}")
        if not payload.get("success", False):
            raise AdapterError(f"cloudflare {method} {path}: {payload.get('errors')}")
        return payload["result"]

    def _policy_path(self):
        c = self.config
        return f"/accounts/{c['account_id']}/access/apps/{c['app_id']}/policies/{c['policy_id']}"

    def _emails(self):
        pol = self._req("GET", self._policy_path())
        return pol, [i["email"]["email"].lower() for i in pol.get("include", []) if i.get("email")]

    def _write(self, pol, emails):
        self._req("PUT", self._policy_path(), {
            "name": pol.get("name", "LIL Console — admin allow-list"),
            "decision": "allow", "precedence": pol.get("precedence", 1),
            "include": [{"email": {"email": e}} for e in sorted(set(emails))],
            "require": pol.get("require", []), "exclude": pol.get("exclude", [])})

    # handlers (ChangeRecord.action) ----------------------------------------
    def _access_add(self, change):
        email = change.after["email"].lower()
        pol, emails = self._emails()
        if email not in emails:
            self._write(pol, emails + [email])
        return {"allowed": email}

    def _access_remove(self, change):
        email = (change.after.get("email") or change.before.get("email", "")).lower()
        pol, emails = self._emails()
        if email in emails:
            self._write(pol, [e for e in emails if e != email])
        return {"removed": email}
