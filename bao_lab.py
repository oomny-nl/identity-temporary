"""Verify short-lived service access against an isolated, in-memory OpenBao."""

import json
import os
import secrets
import subprocess
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from http.client import HTTPConnection

from demo import Request, approve
from principals import authenticate
from relations import Relations


def call(path: str, token: str, data: dict | None = None) -> tuple[int, bytes]:
    """Keep the caller's token on the loopback interface and refuse redirects."""
    client = HTTPConnection("localhost", 8200, timeout=4)
    try:
        body = None if data is None else json.dumps(data)
        headers = {"X-Vault-Token": token, "Content-Type": "application/json"}
        client.request("GET" if body is None else "POST", "/v1/" + path, body, headers)
        response = client.getresponse()
        return response.status, response.read()
    finally:
        client.close()


def write(path: str, root: str, data: dict) -> bytes:
    """Abort on provisioning failures without printing credentials."""
    status, payload = call(path, root, data)
    if status not in (200, 204):
        raise RuntimeError(f"OpenBao setup failed on {path} (HTTP {status})")
    return payload


@contextmanager
def server():
    """Start an ephemeral server in this container, with no host port or token file."""
    root = secrets.token_hex(32)
    with subprocess.Popen(
        ["bao", "server", "-dev", "-dev-no-store-token"],
        env={**os.environ, "BAO_DEV_ROOT_TOKEN_ID": root},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    ) as process:
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("OpenBao exited during startup")
                try:
                    ready = call("sys/health", "")[0] == 200
                except ConnectionRefusedError:
                    ready = False
                    if process.poll() is not None:
                        raise RuntimeError("OpenBao stopped before readiness") from None
                if ready:
                    yield root
                    return
                time.sleep(0.1)
            raise TimeoutError("OpenBao did not become ready")
        finally:
            process.terminate()


def check(token: str, report: str, expected: int) -> None:
    """Require the exact fixture on success and a real permission denial otherwise."""
    status, payload = call("reports/" + report, token)
    if status != expected or status not in (200, 403):
        raise RuntimeError(f"{report}: expected HTTP {expected}, received {status}")
    result = json.loads(payload)
    if status == 200 and result["data"] != {"report": report}:
        raise ValueError("Unexpected report")
    if status == 403 and result["errors"] not in (
        ["permission denied"],
        ["1 error occurred:\n\t* permission denied\n\n"],
    ):
        raise ValueError("OpenBao did not confirm a permission denial")


def issue(root: str, seconds: int) -> str:
    """Issue only after a separate reviewer and the target approve publication."""
    request = Request(authenticate("operator-3"), "publish", 1)
    if type(seconds) is not int or not 1 <= seconds < request.minutes * 60:
        raise ValueError("Token must expire within the approved minute")
    reviewer = authenticate("reviewer-2")
    store = Relations()
    if not approve(store, request, reviewer, datetime.now(UTC)):
        raise PermissionError("OPA rejected the request")
    if not store.check(request.requester, request.task, datetime.now(UTC)):
        raise PermissionError("OpenFGA refused publication")
    body = {
        "policies": ["publish"],
        "no_default_policy": True,
        "renewable": False,
        "ttl": f"{seconds}s",
    }
    auth = json.loads(write("auth/token/create", root, body))["auth"]
    if auth["lease_duration"] != seconds or auth["renewable"] or auth["policies"] != ["publish"]:
        raise ValueError("Unexpected OpenBao grant")
    return auth["client_token"]


def run() -> None:
    """Use one real clock for expiry and explicitly revoke a second token."""
    dutch = os.environ.get("LANGUAGE") == "nl"
    with server() as root:
        write("sys/mounts/reports", root, {"type": "kv", "options": {"version": "1"}})
        for report in ("C-17", "C-18"):
            write("reports/" + report, root, {"report": report})
            check(root, report, 200)
        write(
            "sys/policies/acl/publish",
            root,
            {"policy": 'path "reports/C-17" {capabilities=["read"]}'},
        )
        check("", "C-17", 403)
        print("Zonder token geweigerd" if dutch else "Denied without a token")
        first = issue(root, 5)
        check(first, "C-17", 200)
        check(first, "C-18", 403)
        print("C-17 gelezen, C-18 geweigerd" if dutch else "C-17 read, C-18 denied")
        time.sleep(6)
        check(first, "C-17", 403)
        print("Na afloop geweigerd" if dutch else "Denied after expiry")
        start = time.monotonic()
        second = issue(root, 45)
        check(second, "C-17", 200)
        check(second, "C-18", 403)
        write("auth/token/revoke", root, {"token": second})
        check(second, "C-17", 403)
        if time.monotonic() - start >= 45:
            raise TimeoutError("Cannot distinguish revocation from expiry")
        print("Na intrekking geweigerd" if dutch else "Denied after early revocation")


if __name__ == "__main__":
    run()
