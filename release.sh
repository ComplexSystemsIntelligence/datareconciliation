#!/usr/bin/env bash
# Prepare a release: build everything and copy the PDF and EPUB into release/
# (the GitHub workflow attaches them to the GitHub release; Zenodo archives the source).
set -euo pipefail
cd "$(dirname "$0")"
./build.sh
mkdir -p release
cp _site/book/data-reconciliation-and-soft-sensors.pdf release/
cp _site/book/data-reconciliation-and-soft-sensors.epub release/
ls -la release
