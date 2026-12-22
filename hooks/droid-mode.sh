#!/bin/sh
# Remembers which sessions run droid-mode and gives their agents the worker rules.
# Usage: droid-mode.sh UserPromptExpansion|SubagentStart, with the hook input on stdin
set -eu

event="$1"
session=$(sed -n 's/.*"session_id" *: *"\([A-Za-z0-9-][A-Za-z0-9-]*\)".*/\1/p' | head -n 1)
[ -n "$session" ] || {
	echo "droid-stack: no session_id in the $event hook input" >&2
	exit 1
}
marker="${CLAUDE_PLUGIN_DATA:?}/droid-mode-sessions/$session"

case "$event" in
UserPromptExpansion)
	mkdir -p "$(dirname "$marker")"
	: >"$marker"
	;;
SubagentStart)
	[ -e "$marker" ] || exit 0
	exec sh "$(dirname "$0")/emit-context.sh" "$event" "$(dirname "$0")/../skills/droid-mode/worker.md"
	;;
*)
	echo "droid-stack: unknown hook event '$event'" >&2
	exit 1
	;;
esac
