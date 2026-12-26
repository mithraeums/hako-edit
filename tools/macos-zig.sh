#!/bin/sh
# macos-zig.sh: the macOS release, one universal hake (arm64, x86_64), built by zig on any
# system, as hako's and the engine's are. GitHub had no Mac for hako-code v0.4.9 (cancelled
# unstarted) and publish waits for every build, so the release builds this one on Linux. The
# oldest macOS is chosen on purpose: 11 on Apple silicon (its first), 10.15 on Intel; Apple's
# toolchain stamped the build machine's own (v0.2.3 asks for 26). zig's linker signs the arm64
# slice ad hoc, which Apple silicon requires; tools/macfat.py joins the slices as lipo would.
#   sh tools/macos-zig.sh [OUT]   build it (default ./hake)
#   sh tools/macos-zig.sh check   the release waits for no Mac; then build it here and check
#                                 it: two slices lipo reads, the arm64 one signed, the Intel
#                                 one runs here and edits (tools/smoke.py), neither asking for
#                                 a newer macOS than chosen (the build: skipped without zig or
#                                 off macOS)
# ZIG=path names zig.
set -eu
cd "$(dirname "$0")/.."
ZIG=${ZIG:-zig}
FLAGS="-O2 -Wall -Wextra -Wno-date-time"
B=$(mktemp -d "${TMPDIR:-/tmp}/hake-mac.XXXXXX")
trap 'rm -rf "$B"' EXIT

build() {
	# shellcheck disable=SC2086
	"$ZIG" cc -target aarch64-macos.11.0 -mcpu=apple_m1 $FLAGS -o "$B/arm64" hake.c -lpthread & arm=$!
	# shellcheck disable=SC2086
	"$ZIG" cc -target x86_64-macos.10.15 -mcpu=x86_64 $FLAGS -o "$B/x86_64" hake.c -lpthread
	wait $arm
	python3 tools/macfat.py "$1" arm64="$B/arm64" x86_64="$B/x86_64"
}

case "${1:-hake}" in
check)
	W=.github/workflows/release.yml
	if grep -nE '^[^#]*(runs-on|os):.*macos' $W; then echo "macos-check: $W waits for a GitHub Mac (above)"; exit 1; fi
	grep -q 'tools/macos-zig.sh' $W || { echo "macos-check: $W does not build the Mac binary"; exit 1; }
	if ! command -v "$ZIG" >/dev/null 2>&1 || [ "$(uname -s)" != Darwin ]; then echo "macos-check: needs zig on a Mac, skipped"; exit 0; fi
	out=$B/hake
	build "$out" 2>"$B/cc.log" || { cat "$B/cc.log"; exit 1; }
	[ ! -s "$B/cc.log" ] || { cat "$B/cc.log"; echo "macos-check: warnings"; exit 1; }
	[ "$(lipo -archs "$out")" = "x86_64 arm64" ] || [ "$(lipo -archs "$out")" = "arm64 x86_64" ] || { echo "macos-check: slices are '$(lipo -archs "$out")'"; exit 1; }
	codesign -v --arch arm64 "$out" || { echo "macos-check: the arm64 slice is not signed"; exit 1; }
	for a in arm64:11.0 x86_64:10.15; do
		m=$(otool -arch "${a%%:*}" -l "$out" | awk '/minos/ {print $2; exit}')
		[ "$m" = "${a#*:}" ] || { echo "macos-check: ${a%%:*} asks for macOS $m"; exit 1; }
	done
	lipo "$out" -thin x86_64 -output "$B/run"
	"$B/run" --version | grep -q "^hake v" || { echo "macos-check: the x86_64 slice does not run here"; exit 1; }
	python3 tools/smoke.py "$B/run" 1 >"$B/smoke1.log" 2>&1 & one=$!
	python3 tools/smoke.py "$B/run" 2 >"$B/smoke2.log" 2>&1 & two=$!
	bad=0
	python3 tools/smoke.py "$B/run" 3 >"$B/smoke3.log" 2>&1 || bad=1
	wait $one || bad=1
	wait $two || bad=1
	[ $bad = 0 ] || { grep -h -A30 FAIL "$B"/smoke?.log || tail -20 "$B"/smoke?.log; echo "macos-check: tools/smoke.py fails on it"; exit 1; }
	echo "macos-check: universal hake by zig: arm64 (signed, macOS 11) and x86_64 (run here, macOS 10.15)" ;;
*) build "$1" ;;
esac
