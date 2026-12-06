#!/usr/bin/env bash
# lint-commit.sh - validate a commit message against Conventional Commits 1.0.0
#
# Usage:
#   ./lint-commit.sh                 # validate HEAD commit message
#   ./lint-commit.sh <sha>           # validate a specific commit
#   ./lint-commit.sh -f <file>       # validate a message stored in a file
#   ./lint-commit.sh -m "<message>"  # validate a literal message string
#
# Exit codes:
#   0  message passes all checks
#   1  one or more spec violations found
#   2  usage / input error
#
# The "recommended" checks (subject length, trailing period) are warnings that
# do not fail the run unless run with --strict.
set -euo pipefail

STRICT=0
SOURCE=""
MSG=""

usage() {
    sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -f|--file) SOURCE="file"; MSG="$2"; shift 2;;
        -m|--message) SOURCE="message"; MSG="$2"; shift 2;;
        --strict) STRICT=1; shift;;
        -h|--help) usage;;
        -*) echo "unknown option: $1" >&2; usage;;
        *) SOURCE="sha"; MSG="$1"; shift;;
    esac
done

read_message() {
    case "$SOURCE" in
        file) cat -- "$MSG";;
        message) printf '%s\n' "$MSG";;
        sha) git show -s --format=%B "${MSG:-HEAD}";;
        "") git show -s --format=%B HEAD;;
    esac
}

RAW="$(read_message)"
# Trim a single trailing newline so line math is predictable.
MSG_TEXT="${RAW%$'\n'}"

if [[ -z "${MSG_TEXT//[[:space:]]/}" ]]; then
    echo "error: empty commit message"
    exit 1
fi

LINES=()
while IFS= read -r line; do
    LINES+=("$line")
done <<< "$MSG_TEXT"

errors=0
warns=0
err()  { echo "error: $1" >&2; errors=$((errors+1)); }
warn() { echo "warn:  $1" >&2; warns=$((warns+1)); }

HEADER="${LINES[0]}"

# --- Header structure: <type>(<scope>)?!?: <description> ----------------------
# Spec rule 1: type is required; type is case-insensitive.
# Spec rule 9: optional scope is a noun in parentheses.
# Spec rule 6: optional '!' before the colon signals a breaking change.
HEADER_RE='^[a-zA-Z]+(\([^)[:space:]]+\))?(!)?: .+'

if [[ ! "$HEADER" =~ $HEADER_RE ]]; then
    err "header does not match '<type>[scope][!]: <description>'"
    echo "  got: '$HEADER'" >&2
    # Further header checks are pointless; jump to structure checks below.
    HEADER_OK=0
else
    HEADER_OK=1
fi

if [[ "$HEADER_OK" -eq 1 ]]; then
    # Spec rule 10: description must not be empty or be only the type.
    desc="${HEADER#*: }"
    desc_trimmed="${desc#"${desc%%[![:space:]]*}"}"
    if [[ -z "$desc_trimmed" ]]; then
        err "description is empty after the colon"
    fi

    # Recommended: lowercase first word, no trailing period.
    first="${desc:0:1}"
    if [[ "$first" =~ [A-Z] ]]; then
        warn "description starts with uppercase (lowercase recommended): '$HEADER'"
    fi
    if [[ "$desc" =~ \.$ ]]; then
        warn "description ends with a period (omit it): '$HEADER'"
    fi
fi

# --- Blanks between header / body / footer -----------------------------------
check_blank_line() {
    # $1 = index, $2 = role name (e.g. "before body")
    local idx="$1" role="$2"
    if (( idx+1 < ${#LINES[@]} )); then
        if [[ -n "${LINES[$((idx+1))]}" ]]; then
            err "missing blank line $role (line $((idx+2)))"
        fi
    fi
}

# Blank line after the header, if there is any further content.
check_blank_line 0 "after the header"

# Blank line before any footer line, and footer token format.
# A footer line matches <token><:|#><value>, where token words are joined by '-'.
FOOTER_RE='^[A-Za-z]+(-[A-Za-z]+)*(#[0-9]+|: .+)'
BREAKING_RE='^BREAKING CHANGE: .+'
# trailing_start is the index of the first line of the run of footer lines that
# ends the message, or the line count when the message does not end in footers.
trailing_start=${#LINES[@]}
for (( i = ${#LINES[@]} - 1; i > 0; i-- )); do
    [[ -z "${LINES[$i]}" ]] && continue
    [[ "${LINES[$i]}" =~ $FOOTER_RE || "${LINES[$i]}" =~ $BREAKING_RE ]] || break
    trailing_start=$i
done
prev_blank=0
last_nonblank_idx=0
for i in "${!LINES[@]}"; do
    line="${LINES[$i]}"
    if [[ -z "$line" ]]; then
        prev_blank=1
        continue
    fi
    # The footer block must be separated from the body or header by a blank
    # line. Footers may follow one another directly. Only the block that ends
    # the message is checked, so a "Word: text" line inside the body passes.
    if (( i > 0 && i == trailing_start )) && [[ "$prev_blank" -eq 0 ]]; then
        err "footer line needs a blank line before it (line $((i+1))): '$line'"
    fi
    # BREAKING CHANGE must be uppercase and use a space, not a hyphen.
    if [[ "$line" =~ ^[Bb][Rr][Ee][Aa][Kk][Ii][Nn][Gg][[:space:]][Cc][Hh][Aa][Nn][Gg][Ee] ]]; then
        if [[ ! "$line" =~ $BREAKING_RE ]]; then
            err "breaking change must be the token 'BREAKING CHANGE:' (line $((i+1))): '$line'"
        fi
    fi
    prev_blank=0
    last_nonblank_idx="$i"
done

# Trailing blank lines are noise but not a spec violation.

if [[ "$STRICT" -eq 1 && "$warns" -gt 0 ]]; then
    errors=$((errors+warns))
fi

if [[ "$errors" -gt 0 ]]; then
    echo "---" >&2
    echo "message failed with $errors violation(s)" >&2
    exit 1
fi

if [[ "$warns" -gt 0 ]]; then
    echo "ok (with $warns warning(s); not enforced without --strict)"
else
    echo "ok"
fi
