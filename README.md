# BIND 9 DNS tools packaging

This recipe rebuilds the Debian Trixie amd64 source package `bind9` at `1:9.20.30-1~deb13u1` as `1:9.20.30-1~deb13u1+getpatched1`, without GetPatched patches.

[Package CI](.github/workflows/package-ci.yml) runs on pushes to `main` and builds the targets pinned at the pushed branch tip. These checks use a temporary signed APT repository.

Package CI builds the recipe, verifies a signed APT install, and compares advisory scan results for the distro package and rebuild. The installed smoke test uses `dig` and `host` to resolve a test record from a local DNS fixture with no external network access.

Package CI tests Debian Trixie amd64 userspace in Linux containers that share the runner kernel. This recipe has no kernel-specific test matrix. [GetPatched support scope](https://github.com/getpatched/platform/blob/main/docs/project-policies.md#support-scope)

[Package manifest](package-manifest.json) · [Pinned target](targets/debian/trixie-amd64.json) · [Patch metadata](patches/metadata.json)
