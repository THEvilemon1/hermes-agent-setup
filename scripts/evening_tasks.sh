#!/usr/bin/env bash
# Evening check: list open tasks. Prints nothing (= no message) if there are none.
f="$HOME/notes/tasks.md"
[ -f "$f" ] || exit 0
open=$(grep -E '^[[:space:]]*- \[ \]' "$f" | sed -E 's/^[[:space:]]*- \[ \] /• /')
[ -z "$open" ] && exit 0
n=$(printf '%s\n' "$open" | wc -l)
printf 'Evening check: %s open task(s)\n%s\n\nReply "done: X" for finished ones.\n' "$n" "$open"
