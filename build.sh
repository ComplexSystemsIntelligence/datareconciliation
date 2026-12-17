#!/usr/bin/env bash
# Build the website: the book (HTML, PDF, EPUB) and the landing page. Output: _site/
#
# Usage:  ./build.sh          all formats
#         ./build.sh html     web version only (quick preview)
#
# Requirements: Quarto 1.11+, XeLaTeX (TeX Live), poppler-utils (pdftocairo), Python 3.10+
# with the package installed (pip install -e .[dev]) and the fonts of _shared/fonts/ttf.
# Code cells are frozen (book/_freeze); delete a chapter's freeze folder to re-execute it.
set -euo pipefail
cd "$(dirname "$0")"

formats="${1:-all}"
rm -rf _site
mkdir -p _site

if [[ "$formats" == "html" ]]; then
  (cd book && quarto render --to html)
else
  (cd book && quarto render)
fi

cp landing/index.html _site/index.html
cp book/figures/gen/cover.png _site/cover.png
touch _site/.nojekyll

if grep -rl 'class="quarto-unresolved-ref"' _site --include=*.html >/dev/null 2>&1; then
  echo "WARNING: unresolved cross-references:" >&2
  grep -rl 'class="quarto-unresolved-ref"' _site --include=*.html >&2
  exit 1
fi
echo "Done: _site/"
