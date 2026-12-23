#!/bin/sh
# Собирает сайт и публикует его в ветку gh-pages.
# usage: PYTHON=python3 sh scripts/publish_site.sh   (нужен пакет markdown-it-py)
set -e
cd "$(dirname "$0")/.."
"${PYTHON:-python3}" scripts/build_site.py _site
git fetch -q origin gh-pages 2>/dev/null && parent="-p FETCH_HEAD" || parent=""
index="$(git rev-parse --absolute-git-dir)/pages-index"
rm -f "$index"
GIT_INDEX_FILE="$index" git --work-tree=_site add -A -f .
tree=$(GIT_INDEX_FILE="$index" git write-tree)
rm -f "$index"
commit=$(git commit-tree "$tree" $parent -m "Сайт из $(git rev-parse --short HEAD)")
git push -q origin "$commit:refs/heads/gh-pages"
echo "опубликовано: $commit"
