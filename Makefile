# hake (hako-edit) — minimal cross-platform build with icon
#
# Windows: icon embedded into .exe via windres (real OS icon).
# macOS:   icon attached via Rez/SetFile if Xcode CLT installed (best-effort);
#          otherwise icon/hake.icns is shipped alongside.
# Linux:   ELF can't embed icons; icon/hake.png is shipped alongside for use
#          with a .desktop entry.
#
# `make`        builds the EDITOR only. That is the whole product here; the Rei
#               pane offers `:install-agent` if no hako is on the system yet.
# `make bundle` builds hake AND the `hako` agent from ../hako-code/hako.c, for
#               shipping the pair together.
# BUNDLE_HAKO=1 forces the agent into the default build (what `make bundle`
#               sets). It used to be the default, which meant every plain
#               `make` here recompiled the agent as well — slow, and it built
#               hako twice when a script already built hako-code itself.
# NO_AGENT=1: build an editor with NO agent path at all. The Rei pane stays inert and
#   says "this build ships without an agent" — it never errors. Implies BUNDLE_HAKO=0.

CC          ?= gcc
CFLAGS      ?= -O2 -Wall
LDLIBS      ?= -lpthread
BUNDLE_HAKO ?= 0
NO_AGENT    ?= 0
HAKO_SRC    ?= ../hako-code/hako.c

ifeq ($(NO_AGENT),1)
    CFLAGS      += -DHAKE_NO_AGENT
    BUNDLE_HAKO := 0
endif

ICON_DIR = icon
BIN      = hake

ifeq ($(OS),Windows_NT)
    PLATFORM = windows
    BIN     := hake.exe
    # -static: MinGW's gcc links pthreads from libwinpthread-1.dll, which stock
    # Windows lacks (12-10: every release hake.exe died on it, unseen by CI,
    # whose PATH has Git's copy). tools/win-dlls.sh checks what it imports.
    LDLIBS  += -static
else
    UNAME_S := $(shell uname -s)
    ifeq ($(UNAME_S),Darwin)
        PLATFORM = macos
    else ifeq ($(UNAME_S),FreeBSD)
        PLATFORM = freebsd
    else
        PLATFORM = linux
    endif
endif

# macOS universal2 toggle: make UNIVERSAL=1 → fat binary (arm64 + x86_64).
ifeq ($(PLATFORM),macos)
    ifeq ($(UNIVERSAL),1)
        CFLAGS += -arch arm64 -arch x86_64
    endif
endif

ifeq ($(BUNDLE_HAKO),1)
TARGETS = $(BIN) hako
else
TARGETS = $(BIN)
endif

PTY  = pty-wide-wrap pty-close-pane pty-hl-test
PTY2 = pty-smoke-1 pty-smoke-2 pty-smoke-3 pty-modes-1 pty-modes-2 pty-modes-3 pty-modes-4 pty-modes-5 pty-modes-6
.PHONY: all bundle clean icons install uninstall smoke test themes-check apart-test spawn-test mac-check asan $(PTY) $(PTY2)
all: $(TARGETS)

# The pair, when you actually want both from this directory.
bundle:
	$(MAKE) BUNDLE_HAKO=1 all

# Build the `hako` agent alongside hake when BUNDLE_HAKO=1.
hako: $(HAKO_SRC)
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

# ---------- icons ----------
# icon/ is generated from the suite's shared masters (one chassis, one glyph per
# product), which live beside the repos, not in them. Needs rsvg-convert.
icons:
	@[ -f ../assets/icons/build.sh ] && sh ../assets/icons/build.sh hake \
	  || echo "icons: the masters live in ../assets/icons (the suite checkout), not in this repo"

# ---------- Windows: embed icon via resource (optional — skip if .ico missing) ----------
ifeq ($(PLATFORM),windows)

HAS_ICO := $(wildcard $(ICON_DIR)/hake.ico)

ifeq ($(HAS_ICO),)
$(BIN): hake.c
	$(CC) $(CFLAGS) hake.c -o $@ $(LDLIBS)
else
hake.rc:
	@printf 'IDI_ICON1 ICON "$(ICON_DIR)/hake.ico"\n' > $@

hake.res: hake.rc $(ICON_DIR)/hake.ico
	windres $< -O coff -o $@

$(BIN): hake.c hake.res
	$(CC) $(CFLAGS) hake.c hake.res -o $@ $(LDLIBS)
endif

endif

# ---------- macOS: build, then attach icon if tools exist ----------
ifeq ($(PLATFORM),macos)

$(BIN): hake.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)
	@if command -v Rez >/dev/null 2>&1 && command -v SetFile >/dev/null 2>&1; then \
		printf 'read %c%s%c (-16455) "%s/hake.icns";\n' "'" "icns" "'" "$(ICON_DIR)" > .hake.r; \
		Rez -append .hake.r -o $(BIN) && SetFile -a C $(BIN) && \
		echo "icon attached to $(BIN)" || echo "icon attach failed (non-fatal)"; \
		rm -f .hake.r; \
	else \
		echo "Rez/SetFile not found — install Xcode CLT to attach icon (xcode-select --install)"; \
	fi

endif

# ---------- Linux: plain build, icon shipped alongside ----------
ifeq ($(PLATFORM),linux)

$(BIN): hake.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)
	@echo "built $(BIN). For a desktop icon: copy $(ICON_DIR)/hake.png to ~/.local/share/icons/ and create a .desktop entry."

endif

# ---------- FreeBSD: plain build ----------
ifeq ($(PLATFORM),freebsd)

$(BIN): hake.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

endif

clean:
	rm -f hake hake.exe hako hake.rc hake.res .hake.r hake_asan
	rm -rf hake_asan.dSYM

# Every check this repo has, on this repo alone. The --pipe wire hake reads is
# checked in hako-code, which serves it (make test-pipe there). Each works in a temp
# dir of its own, so `make -j9 test` runs them side by side: about a minute, not five.
test: smoke spawn-test themes-check apart-test mac-check

# The suite's one theme list lives in hake.c. hako-code and hako-studio each take
# their copy on their own (`make themes` there runs tools/themes.py), so nothing
# here writes into them: `themes-check` says which copy differs and passes, and
# fails only if hake.c's table cannot be read.
themes-check:
	python3 tools/themes.py --note

# the code pane's agent and the runner's shell line, started for real (Windows CI
# runs it too: on Windows neither had ever started). A stand-in hako, no terminal
SPAWN_DIR ?= $(or $(TMPDIR),/tmp)/hake-spawn
spawn-test:
	@mkdir -p "$(SPAWN_DIR)"
	$(CC) -O1 -Wall -Wextra -Dmain=hake_main tools/spawn-test.c -o "$(SPAWN_DIR)/spawn-test" $(LDLIBS)
	"$(SPAWN_DIR)/spawn-test"

# a change here is not a change, or a failure, in hako-code or hako-studio
apart-test:
	@sh tools/apart-test.sh

# the release waits for no Mac, and the Mac binary zig builds for it runs (tools/macos-zig.sh)
mac-check:
	@sh tools/macos-zig.sh check

# pty smoke test of the editor under ASan+UBSan (needs python3 + pyte): saving, panes,
# the rc, nano/emacs keys, the console, the Rei menu; then the highlighting (hl-test)
# ASan+UBSan where the compiler can link them (musl — Alpine, iSh — ships neither).
SAN := $(shell printf 'int main(void){return 0;}\n' | $(CC) -fsanitize=address,undefined -x c - -o /dev/null 2>/dev/null && echo -fsanitize=address,undefined)
asan:
	@[ -n "$(SAN)" ] || echo "smoke: this compiler has no ASan/UBSan — running without them"
	$(CC) $(SAN) -g -O1 -Wall -Wextra hake.c -o hake_asan -lpthread
smoke: $(PTY2) $(PTY)
$(PTY): pty-%: asan
	python3 tools/$*.py ./hake_asan
$(PTY2): pty-%: asan
	python3 tools/$(basename $(subst -,.,$*)).py ./hake_asan $(lastword $(subst -, ,$*))

# ---------- install / uninstall ----------
PREFIX ?=
ICONS  ?= 1

_uname_s := $(shell uname -s 2>/dev/null)
_resolve_prefix = $(if $(PREFIX),$(PREFIX),$(if $(shell test -w /usr/local/bin && echo y),/usr/local,$(HOME)/.local))

install: $(BIN)
	@dest="$(_resolve_prefix)"; \
	mkdir -p "$$dest/bin"; \
	install -m 0755 $(BIN) "$$dest/bin/$(BIN)"; \
	echo "installed: $$dest/bin/$(BIN)"; \
	if [ -f hako ]; then \
		install -m 0755 hako "$$dest/bin/hako-bundled"; \
		echo "installed: $$dest/bin/hako-bundled (BUNDLE_HAKO subprocess wire)"; \
	fi; \
	if [ "$(_uname_s)" = "Darwin" ] && command -v xattr >/dev/null 2>&1; then \
		xattr -d com.apple.quarantine "$$dest/bin/$(BIN)" 2>/dev/null || true; \
	fi; \
	if [ "$(_uname_s)" = "Linux" ] && [ "$(ICONS)" = "1" ] && [ -f $(ICON_DIR)/hake.png ]; then \
		mkdir -p "$$HOME/.local/share/applications" "$$HOME/.local/share/icons/hicolor/256x256/apps"; \
		install -m 0644 $(ICON_DIR)/hake.png "$$HOME/.local/share/icons/hicolor/256x256/apps/hake.png"; \
		printf "[Desktop Entry]\nType=Application\nName=hake\nComment=Mithraeum modal terminal editor\nExec=$$dest/bin/$(BIN)\nIcon=hake\nTerminal=true\nCategories=Development;TextEditor;\n" > "$$HOME/.local/share/applications/hake.desktop"; \
		echo "installed: icon + .desktop entry"; \
	fi; \
	case ":$$PATH:" in *":$$dest/bin:"*) ;; *) echo "note: $$dest/bin not in PATH";; esac

uninstall:
	@for prefix in $(PREFIX) /usr/local $$HOME/.local /opt/local /opt; do \
		[ -z "$$prefix" ] && continue; \
		for b in $(BIN) hako-bundled; do \
			path="$$prefix/bin/$$b"; \
			if [ -e "$$path" ] || [ -L "$$path" ]; then rm -f "$$path" && echo "removed: $$path"; fi; \
		done; \
	done
	@rm -f "$$HOME/.local/share/applications/hake.desktop" 2>/dev/null || true
	@for d in $$HOME/.local/share/icons/hicolor/*/apps; do \
		[ -d "$$d" ] && rm -f "$$d/hake.png" 2>/dev/null; \
	done
