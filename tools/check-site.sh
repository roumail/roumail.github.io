#!/usr/bin/env bash
# Check site/ before it is published:
#   - the pages people link to are there
#   - every local link, anchor and image resolves
#   - no page shows a phone number
#
#   tools/check-site.sh
set -uo pipefail
cd "$(git rev-parse --show-toplevel)/site" || exit 1

problems=0
report() { echo "  ✗ $1"; problems=$((problems + 1)); }

for page in \
  index.html \
  contact/index.html \
  a-scraper-that-scales-part-i/index.html \
  analysis-paralysis/index.html \
  personal-values-part-i/index.html \
  personal-values-part-ii/index.html \
  personal-values-part-iii/index.html \
  post/2023-11-02-i-joined-a-band-as-a-drummer/index.html \
  post/20231017-hello-world/index.html; do
  [[ -f "$page" ]] || report "$page: missing"
done

while IFS= read -r page; do
  while IFS= read -r link; do
    case "$link" in
      http://*|https://*) continue ;;
      # Added by deploy.yml: the CV never enters this repo.
      /uploads/resume.pdf) continue ;;
    esac
    path="${link%%#*}"
    case "$path" in
      "") target="$page" ;;
      /*) target=".$path" ;;
      *)  target="$(dirname "$page")/$path" ;;
    esac
    [[ -d "$target" ]] && target="${target%/}/index.html"
    if [[ ! -f "$target" ]]; then
      report "$page: $link doesn't resolve"
    elif [[ "$link" == *"#"* ]] && ! grep -qF "id=\"${link#*#}\"" "$target"; then
      report "$page: $link has no such anchor"
    fi
  done < <(grep -oE '(href|src)="[^"]*"' "$page" | sed -E 's/^[a-z]+="//; s/"$//')

  if grep -qE '\+[0-9][0-9 ().-]{7,}[0-9]' "$page"; then report "$page: phone number"; fi
done < <(find . -name '*.html')

if (( problems > 0 )); then
  echo "site check: $problems problem(s)" >&2
  exit 1
fi
echo "site check: ok"
