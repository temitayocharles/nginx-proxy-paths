#!/usr/bin/env python3
"""Check the local lab contract. Exits nonzero if any check fails."""
import json
import re
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def request(base, path):
    req = Request(base + path, headers={"Host": "lab.example"})
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as err:
        response = err
    with response:
        return response.status, response.headers, response.read()


def main():
    port = subprocess.check_output(
        ["docker", "compose", "port", "proxy", "8080"], text=True
    ).strip()
    if not re.fullmatch(r"127\.0\.0\.1:[0-9]+", port):
        print(f"Expected one loopback binding, got {port!r}", file=sys.stderr)
        return 2
    base = f"http://{port}"
    status, headers, body = request(base, "/api/parcel?view=compact")
    data = json.loads(body)
    health, _, _ = request(base, "/api/health")
    static, asset_headers, _ = request(base, "/assets/notice.txt")

    checks = [
        ("parcel status", status, 200),
        ("upstream URI", data.get("path"), "/api/parcel"),
        ("query retained", data.get("query"), "view=compact"),
        ("forwarded host", data.get("forwarded_host"), "lab.example"),
        ("forwarded scheme", data.get("forwarded_proto"), "http"),
        ("API not stored", headers.get("Cache-Control"), "no-store"),
        ("health status", health, 200),
        ("static asset status", static, 200),
        ("static cache policy", asset_headers.get("Cache-Control"), "public, max-age=300"),
    ]
    for name, actual, expected in checks:
        print(f"{'PASS' if actual == expected else 'FAIL'} {name}: {actual!r} (expected {expected!r})")
    fail = sum(actual != expected for _, actual, expected in checks)
    print(f"{len(checks) - fail}/{len(checks)} checks passed")
    return int(bool(fail))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (subprocess.CalledProcessError, URLError, TimeoutError, ValueError) as err:
        print(f"Could not verify the local stack: {err}", file=sys.stderr)
        sys.exit(2)
