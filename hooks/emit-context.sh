#!/bin/sh
# Prints files as hook JSON that adds them to the context. Usage: emit-context.sh <hook event> <file>...
set -eu

event="$1"
shift
for file; do
	[ -r "$file" ] || {
		echo "droid-stack: cannot read $file" >&2
		exit 1
	}
done

context=$(cat "$@" | awk 'BEGIN { ORS = "" } { gsub(/\\/, "\\\\"); gsub(/"/, "\\\""); gsub(/\t/, "\\t"); print $0 "\\n" }')

printf '{"hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' "$event" "$context"
