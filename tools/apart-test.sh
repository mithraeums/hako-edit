#!/bin/sh
# apart-test.sh: a change here is not a change, or a failure, in hako-code or
# hako-studio. The theme list in hake.c is the source, and each repo takes its
# copy on its own (`make themes` there); this repo's gate notes a copy that
# differs and never writes one (12-09: a theme edit failed all three gates
# until both copies were written). Usage: sh tools/apart-test.sh
cd "$(dirname "$0")/.." || exit 1
fail=0
say() { echo "FAIL  $*"; fail=1; }
[ -f ../hako-code/hako.c ] && [ -f ../hako-studio/index.html ] || { echo "apart: skipped (needs ../hako-code and ../hako-studio)"; exit 0; }

# a copy of the three, with one theme more in hake.c than the others carry
tmp=$(mktemp -d "${TMPDIR:-/tmp}/apart-test.XXXXXX") || exit 1
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/hako-edit/tools" "$tmp/hako-code" "$tmp/hako-studio"
cp tools/themes.py "$tmp/hako-edit/tools/"
cp Makefile "$tmp/hako-edit/"
cp ../hako-code/hako.c "$tmp/hako-code/"
cp ../hako-studio/index.html "$tmp/hako-studio/"
awk '{ print } /HK_THEMES\[\] = \{/ { getline; print; sub(/\{"[a-z0-9-]+",/, "{\"apart\","); print }' hake.c > "$tmp/hako-edit/hake.c"
grep -q '{"apart",' "$tmp/hako-edit/hake.c" || say "could not add a theme to the copy of hake.c"
cp "$tmp/hako-code/hako.c" "$tmp/agent.0"; cp "$tmp/hako-studio/index.html" "$tmp/studio.0"
T="$tmp/hako-edit/tools/themes.py"

# a note names both copies, writes neither, and is not a failure
out=$(python3 "$T" --note 2>&1) || say "themes.py --note failed: $out"
echo "$out" | grep -q 'hako-code' && echo "$out" | grep -q 'hako-studio' || say "the note did not name both copies: $out"
cmp -s "$tmp/agent.0" "$tmp/hako-code/hako.c" || say "a note wrote hako-code's copy"
cmp -s "$tmp/studio.0" "$tmp/hako-studio/index.html" || say "a note wrote hako-studio's copy"

# this repo's gate passes while the other two differ
make -s -C "$tmp/hako-edit" themes-check >"$tmp/log" 2>&1 || { say "the editor's gate failed on copies that differ"; sed 's/^/      /' "$tmp/log"; }
cmp -s "$tmp/agent.0" "$tmp/hako-code/hako.c" && cmp -s "$tmp/studio.0" "$tmp/hako-studio/index.html" || say "the editor's gate wrote a copy"

# a repo taking its copy takes only its own
python3 "$T" agent >/dev/null 2>&1 || say "themes.py agent failed"
cmp -s "$tmp/agent.0" "$tmp/hako-code/hako.c" && say "themes.py agent did not write hako-code's copy"
cmp -s "$tmp/studio.0" "$tmp/hako-studio/index.html" || say "themes.py agent wrote hako-studio's copy"
grep -q '"apart"' "$tmp/hako-code/hako.c" || say "hako-code's copy did not get the new theme"

# this repo's tests build and run only this repo: the --pipe wire is checked in
# hako-code, which serves it (12-09: this gate built hako-code's working tree)
if make -n test 2>/dev/null | grep -n 'hako-code'; then say "make test reaches into hako-code (above)"; fi

[ $fail = 0 ] || exit 1
echo "apart: a theme change here waits for each repo to take it; the tests are this repo's own"
