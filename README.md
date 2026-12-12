# BIND 9 DNS tools packaging

This recipe rebuilds the Debian Trixie amd64 source package `bind9` at `1:9.20.30-1~deb13u1` without downstream patches.

[Package CI](.github/workflows/package-ci.yml) runs on pushes to `main` and builds the targets pinned at the pushed branch tip. These checks use a temporary signed APT repository.

Package CI builds the recipe, verifies a signed APT install, and compares advisory scan results for the distro package and rebuild. The installed smoke test uses `dig` and `host` to resolve a test record from a local DNS fixture with no external network access.
