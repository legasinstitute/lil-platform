"""Cloudflare Access adapter: keep the Console's allow-list in step with its people.

access.sync calls `reconcile` after every change to people and every minute. Needs a scoped API token (Account · Access: Apps and Policies · Edit) in CF_API_TOKEN.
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
            with urllib.request.urlopen(req, timeout=8) as r:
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

    def reconcile(self, wanted: set[str]) -> tuple[set[str], set[str]]:
        """Make the allow-list hold exactly these addresses. Returns (added, taken off). Rules that are not an address stay."""
        wanted = {e.lower() for e in wanted}
        if not wanted:
            raise AdapterError("refused to empty the allow-list")
        pol = self._req("GET", self._policy_path())
        have = {i["email"]["email"].lower() for i in pol.get("include", []) if i.get("email")}
        if have == wanted:
            return set(), set()
        other = [i for i in pol.get("include", []) if not i.get("email")]
        body = {"name": pol.get("name", "LIL Console allow-list"), "decision": pol.get("decision", "allow"), "precedence": pol.get("precedence", 1),
                "include": other + [{"email": {"email": e}} for e in sorted(wanted)],
                "require": pol.get("require", []), "exclude": pol.get("exclude", [])}
        if pol.get("session_duration"):
            body["session_duration"] = pol["session_duration"]
        self._req("PUT", self._policy_path(), body)
        return wanted - have, have - wanted
