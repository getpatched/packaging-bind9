#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
dig -v
host -V
python3 "$(dirname -- "${BASH_SOURCE[0]}")/loopback-dns.py"
