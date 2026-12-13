#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
import importlib.util
import socket
from concurrent.futures import ThreadPoolExecutor

spec = importlib.util.spec_from_file_location("dns_fixture", "loopback-dns.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server, ThreadPoolExecutor(max_workers=1) as pool:
    server.settimeout(4)
    server.bind(("127.0.0.1", 0))
    address, port = server.getsockname()
    result = fixture.query_answer(server, pool, [
        "dig", "-r", f"@{address}", "-p", str(port), "+noedns", "+noall", "+answer",
        "+tries=1", "+time=2", fixture.NAME, "A"])
    if result.split() != [fixture.NAME, "60", "IN", "A", fixture.ADDRESS]:
        raise SystemExit("Unexpected dig answer format")
PY
