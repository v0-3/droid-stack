#!/bin/sh
# Prints the droid core as hook JSON. Usage: droid-core.sh SessionStart|SubagentStart
set -eu

event="$1"
core="$(dirname "$0")/../core"
intensity="${CLAUDE_PLUGIN_OPTION_INTENSITY:-full}"

case "$intensity" in
off) exit 0 ;;
full | ultra) ;;
*)
	echo "droid-stack: intensity must be off, full, or ultra, not '$intensity'" >&2
	exit 1
	;;
esac

case "$event" in
SessionStart | SubagentStart) ;;
*)
	echo "droid-stack: unknown hook event '$event'" >&2
	exit 1
	;;
esac

set -- "$core/droid-core.md"
[ "$event" = SubagentStart ] && set -- "$@" "$core/droid-core-subagent.md"
[ "$intensity" = ultra ] && set -- "$@" "$core/droid-core-ultra.md"

context=$(cat "$@" | awk 'BEGIN { ORS = "" } { gsub(/\\/, "\\\\"); gsub(/"/, "\\\""); gsub(/\t/, "\\t"); print $0 "\\n" }')

printf '{"hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' "$event" "$context"
