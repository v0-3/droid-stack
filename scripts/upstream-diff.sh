#!/bin/sh
# Shows what changed upstream since the commits pinned in upstream.lock.
# Usage: scripts/upstream-diff.sh [name] [--full]
#   name    one source from upstream.lock (default: all)
#   --full  print the full diff, not only the commit list and file stats
# Clones each upstream once into ${XDG_CACHE_HOME:-~/.cache}/droid-stack-upstream/.
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
cache="${XDG_CACHE_HOME:-$HOME/.cache}/droid-stack-upstream"
only=""
full=no
for arg in "$@"; do
	case "$arg" in
	--full) full=yes ;;
	-h | --help) sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
	-*) echo "error: unknown option $arg" >&2; exit 2 ;;
	*) only="$arg" ;;
	esac
done

if [ -n "$only" ] && ! grep -q "^$only " "$root/upstream.lock"; then
	echo "error: $only is not in upstream.lock" >&2
	exit 2
fi

grep -v '^#' "$root/upstream.lock" | while read -r name repo commit paths; do
	[ -n "$name" ] || continue
	[ -z "$only" ] || [ "$only" = "$name" ] || continue
	dir="$cache/$(printf '%s' "$repo" | sed 's#^https://##; s#[/.]#-#g')"
	if [ ! -d "$dir" ]; then
		git clone --quiet --filter=blob:none --no-checkout "$repo" "$dir"
	else
		git -C "$dir" fetch --quiet origin
	fi
	head=$(git -C "$dir" rev-parse origin/HEAD)
	echo "## $name: $commit..$head"
	git -C "$dir" log --oneline "$commit..$head" -- $paths
	git -C "$dir" diff --stat "$commit" "$head" -- $paths
	if [ "$full" = yes ]; then
		git -C "$dir" diff "$commit" "$head" -- $paths
	fi
	echo
done
