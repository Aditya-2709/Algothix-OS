#!/usr/bin/env bash
set -euo pipefail

# Run shellcheck on all shell scripts and lintian on all built .deb packages.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "==> Running shellcheck"
if ! command -v shellcheck >/dev/null 2>&1; then
    echo "ERROR: shellcheck is not installed." >&2
    exit 1
fi

mapfile -t shell_files < <(
    find auto ci config/hooks tests/qemu packages \
        -type f \( -name "*.sh" -o -name "*.chroot" -o -name "config" -o -name "build" -o -name "clean" \
            -o -path "packages/*/usr/bin/alx-*" -o -path "packages/*/usr/sbin/alx-*" \) \
        -not -path "packages/*/etc/*" -not -path "packages/*/debian/*" \
        2>/dev/null | sort
)

real_shell_files=()
for f in "${shell_files[@]}"; do
    head -n 1 "$f" | grep -qE "python3?" && continue
    real_shell_files+=("$f")
done
if [ "${#real_shell_files[@]}" -gt 0 ]; then
    shellcheck -S warning "${real_shell_files[@]}"
    echo "shellcheck passed (${#shell_files[@]} files)."
else
    echo "No shell files found for shellcheck."
fi

echo "==> Running lintian"
if ! command -v lintian >/dev/null 2>&1; then
    echo "ERROR: lintian is not installed." >&2
    exit 1
fi

shopt -s nullglob
debs=(build/debs/*.deb)
shopt -u nullglob

if [ "${#debs[@]}" -gt 0 ]; then
    lintian --suppress-tags package-contains-file-in-etc-skel --fail-on error "${debs[@]}"
    echo "lintian passed (${#debs[@]} packages)."
else
    echo "No built .deb packages in build/debs/ yet (run 'make packages' first)."
fi
