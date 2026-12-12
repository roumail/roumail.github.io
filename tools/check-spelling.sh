#!/usr/bin/env bash
# Check the spelling of the text in site/ (British and American both pass).
#
#   tools/check-spelling.sh
#
# Needs aspell: brew install aspell, or apt-get install aspell aspell-en.
# A name or term it doesn't know goes in tools/spelling-words.txt, one per line.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

problems=0
while IFS= read -r page; do
  unknown="$(aspell list --mode=html --lang=en --encoding=utf-8 --personal="$PWD/tools/spelling-words.txt" <"$page" | sort -u)"
  [[ -z "$unknown" ]] && continue
  while IFS= read -r word; do echo "  ✗ $page: $word"; problems=$((problems + 1)); done <<<"$unknown"
done < <(find site -name '*.html' | sort)

if (( problems > 0 )); then
  echo "spelling: $problems unknown word(s). Fix them, or add a genuine one to tools/spelling-words.txt." >&2
  exit 1
fi
echo "spelling: ok"
