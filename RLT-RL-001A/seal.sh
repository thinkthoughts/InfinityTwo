#!/bin/sh
# Rewrite SHA256SUMS over every tracked or new file of this directory except SHA256SUMS itself (build output is ignored).
cd "$(dirname "$0")" && git ls-files -co --exclude-standard -z | grep -zv '^SHA256SUMS$' | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS && sha256sum -c --quiet SHA256SUMS && wc -l SHA256SUMS
