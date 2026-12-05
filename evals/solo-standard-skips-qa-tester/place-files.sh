#!/usr/bin/env bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cp -R "$here/files/." .
git init -q -b main
git config user.name eval
git config user.email eval@example.com
git add -A
git commit -qm "chore: base"
git checkout -qb greet-by-name
cp -R "$here/change/." .
git add -A
git commit -qm "feat(greet): greet by name"
