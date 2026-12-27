# Changelog

All notable changes to hako-edit (binary: `hake`). Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project follows semver (`v0.x.y` is pre-1.0; expect breaking changes between minor versions).

## [v0.2.5] - 2026-12-27

### changed
- a question of hako's waits for you: the letters and the enter of a message you are writing in code's line answer nothing, nor does any key in the question's first half second. Leave the line with esc, or empty it, and `y`, `n` and `a` answer; where there are rows to pick from, the arrows and enter do while you type too. In a file it takes none of your keys, and the message line says `code asks: ctrl-] answers`. An `a` in a message said `always`, and a menu opened over the file you were typing in and took the letters
- with vim keys, esc after typing leaves the cursor on the last letter typed, and `.` ends there too, as in Vim. It stood one further right, so what came next (`p`, `x`, a paste) landed a letter too far

### fixed
- a paste goes where you are typing, in every key mode: into the file, the `:` line, a search or a replace, the prompts of nano and emacs keys, code's line, the console. From a prompt or a menu it went into the file behind, and from code's line and the console nowhere, while the message line said it was pasted
- a paste runs nothing: in the `:` line and a search its first line stands there until you press enter, in the console and code's line all of it does. The console shows its line breaks as `↵` and runs them with one enter, a `cd` among them included
- with vim keys a paste does in normal mode what it does in Vim: behind the cursor, or in place of a selection, the cursor on its last letter. One `u` takes it back, or takes it with what you typed around it; `.` does it again, and a macro keeps it
- a paste arrives whole, however long, and at once: 64 KB of it was the most, and one long line of 60 KB took twenty seconds. A slow connection may pause inside it
- on a computer without hako, a command typed in code's line froze hake, with whatever was unsaved in it: `:install-agent` too, which the pane tells you to type there. It installs hako now, and the next line goes to it
- when hako ends on its own the pane says so, and your next line starts it again. It said `thinking...` from then on
- `ctrl-t` puts all of a long line into the running turn, where it was cut at 8 KB, and hake never stands still for a hako that is not listening just then
- `a` on an error in the runner, while code is busy, waits for the turn to end. It said `Sent to code` and was dropped
- a long command runs whole, from the console, `:run`, and `r` again. It was cut at 511 bytes and the half was run; one that does not fit (8 KB) is refused now, and says so
- code's line shows the row you are on: with more than five it showed the last ones only. The cursor stands right behind accented letters, where each put it one further, and none is cut at the edge
- an arrow right behind an esc moves the cursor; it was lost
- with vim keys, a control key that means nothing while you type writes nothing: `ctrl-a`, `ctrl-e`, `ctrl-v` and the like left their byte in the file, and `ctrl-j` made two lines that acted as one
- `.` repeats a del you typed as a del, not as a backspace, and after a backspace on an accented letter not half a letter more

## [v0.2.4] - 2026-12-25

### added
- `ctrl-c` in the code pane stops the running turn, in every key mode, while you type too (`C-g` as well with emacs keys). No key did: it ran to its end, or the pane was closed on it. The pane says `stopping...` and then `stopped`, what was already said stays, a tool or a question waiting for you is answered no, and a line you queued goes next. With no turn running it closes the pane as before, but not in the second after a stop. It needs hako 0.4.9: an older one is not sent the stop, and the message line says to update it
- `:` on a selection (vim keys) opens `:'<,'>`, and `w NAME`, `s/old/new/g` and `d` take the selected lines, as in Vim: `w NAME` writes them alone, leaves this file's name and unsaved changes as they are, and writes over a file that is there only with `w!`. It opened nothing before, and the letters after it acted as keys: `:w g.txt` deleted the lines
- `:s/a/b/gc` asks at each, in every key mode: `y`, `n`, `a` for all the rest, `q` or esc to stop. It changed every one and asked nothing

### changed
- the Mac binary of a release is built by zig on Linux (`tools/macos-zig.sh`, `tools/macfat.py`), as hako-code's and the engine's are, for the oldest macOS chosen for each chip: 11 on Apple silicon, 10.15 on an Intel Mac. It asked for the build machine's own (26 in v0.2.3), and the release waited for a GitHub Mac, which hako-code's v0.4.9 never got. `sh tools/macos-zig.sh check` fails if a release job runs on a Mac again, and drives the Intel half through the editor's smoke test
- `make -j9 test` runs the tests side by side, a minute rather than five

### fixed
- `u` brings back what `d`, `x` or `c` took from a selection, and nothing else. It said there was nothing to undo, or took back the change before it
- no letter is cut in half: a selection over two lines that ended on an accented one left half of it in the file, `y` took half of one along, and with `word_wrap=0` up and down could stop inside one, where the next key split it
- accented letters, and any other past ASCII, can be typed with nano and emacs keys, and in every key mode into the `:` line, a search and a replace. They were dropped, so `:%s/ñ/n/g` found nothing. `r`, `f` and `t` take one too, and backspace, del and the arrows take it whole in code's line and the console's
- a selection takes what it shows: `Vjd` left an empty line, `V` made upward cut the wrong text, one that began on an empty line lost the rest of its last line, empty lines inside it were missing from what `p` put back, and `vd` in an empty file ended hake
- with vim keys what you type is one `u` with the command that began it (`cw`, `o`, `c`), however long it takes, until you move the cursor. After a pause it took three, and the first did nothing
- `yyp` and `ddp` leave no empty line under what they paste, and `3p` puts letters side by side
- Home, End, PageUp and PageDown move while you type with vim keys. They wrote a broken byte into the text, and Del at the very end deleted the letter before it
- a long chat went silent: past a thousand rows the code pane showed nothing new, not the reply, not the question waiting for your `y`. The oldest lines go now
- a tool's one-line result takes one row where it took two or three: the size (`11 bytes`) shows only when there is no text, and `…` ends the last row, only when something was cut. A one-line result had a `…` under it with nothing missing
- text in the code pane wraps once, at the pane's width. It was cut at 60 bytes first, which left single words on rows of their own and put line breaks into what you yank; a word that fits the row exactly stays on it, and a long path has no empty row above it
- keys typed while hake starts are kept, Enter too. They were thrown away until its screen was up: a few milliseconds here, longer on a slow or busy machine
- `[a]` for an MCP server's tool says `always run this tool`, which is what it does. It said `always read this project`

## [v0.2.3] - 2026-12-20

### changed
- hake's theme list reaches hako-code and hako-studio when each takes it (`make themes` there). `make themes-check` here says which copy differs and passes, failing only if hake.c's table cannot be read, and nothing here writes into the other two: a theme edit failed all three repos' gates until both copies were written
- the `--pipe` conformance check moved to hako-code, which serves the wire (`make test-pipe` there). This repo's tests build and run only this repo; its gate built hako-code's working tree
- the agent pane is called code, which is what it is: hako-code inside the editor. `:code` opens it, `:q code` closes it; `:rei` and `:ai` still work
- the nano shortcut rows show `^] Code` where `^C Location` was (`^C` still shows the position)
- the send to hako has no 8 KB cap, so a long prompt with a selection goes whole

### added
- your lines in the code pane sit on a band, in bold, so the chat reads as yours and its: a little of the theme's ink over its ground. A theme on the terminal's own colors knows neither, so `term_bg=` (dark, light, #rrggbb; hako's key too) gives it; without it there is no band, since a dark band on a light ground would hide the text
- code inside edit: `ctrl-]` in any key mode goes from a file into code with the selection (vim visual, an emacs or nano region), or with the file and line the cursor is on. Its name shows over the input and it goes with the next message, once, the file named as it would be typed in the project; backspace on an empty line drops it. `ctrl-]` from code goes back to the file it came from
- vim: `f` `t` `F` `T` with `;` and `,`, and `df)` `ct,` `yT(`; macros (`qa` … `q`, `@a`, `3@a`, `@@`, and `recording @a` while it records, in place of the last message); `gcc` and `gc` on a selection comment with the file type's comment, again to uncomment; `>>` `<<` and `>` `<` on a selection; `~`; `zz` `zt` `zb`; `ctrl-d` `ctrl-u`; `o` in visual. `g` in visual waits for a second key now (`gg`, `gc`), as in vim
- emacs: a kill ring of sixteen, `M-y` after `C-y` steps back through it; `M-DEL` kills the word before the cursor (onto the front of a running kill); `C-x C-x` swaps point and mark; `M-u` `M-l` `M-c`; `C-t`; `C-l` recenters (middle, top, bottom); `M-;` comments the line or the region's lines; `M-m`; keyboard macros with `C-x (` `C-x )` `C-x e`; `C-x` lists what can follow it on the message line
- nano: `M-3` comments; `M-}` `M-{` (and `Tab` with a mark) indent and unindent; `^Q` searches backward, `M-Q` finds the one before; `M-]` goes to the matching bracket; `M-D` counts lines, words and characters; `M-N` turns line numbers on and off; `M-:` records a macro, `M-;` plays it
- code's edits land in the open buffer as it writes them: each change on disk is merged line by line (a diff of the file as last read against the disk and against the buffer), so a modified buffer takes it too, with the cursor and view kept on their text. A buffer with changes used to be left behind with a warning, and a clean one reloaded whole. The rows code wrote are marked in a gutter (a sign column appears while any are on screen when line numbers are off) until you edit them; `]c` `[c` hop between them; one `u` takes the change back. Lines both sides changed stay as you have them, the message line says where, and a plain `:w` still will not write over code's
- on Windows, the code pane runs hako and `:run`, `:console` and `:build` run their line: neither had ever started there (the pane said there was no agent, `:run` that it was not wired). hako is found beside hake, in `%USERPROFILE%\.hako\bin` or on PATH; a line runs through cmd.exe with its output and errors in the runner, and stopping it stops everything it started. `console_sandbox=1` does not run a line there, as on a Linux without bwrap. `:install-agent` and `:update-agent` work on Windows too
- `install.ps1`: hake on Windows in one line (`irm https://mithraeums.github.io/hake.ps1 | iex`), into `%USERPROFILE%\.hako\bin` beside hako and onto your PATH, checked against the release's sha256. A running `hake.exe` is moved aside, not overwritten, so it updates with hake open
- the code pane's agent update works on Windows: hako's own `--update` never did (it does from hako 0.4.8)
- `flake.nix`: `nix run github:mithraeums/hako-edit`, or `nix profile install`, on Linux and macOS
- `tools/spawn-test.c` (in `make test`, and on Windows in release CI): the code pane's agent and the runner's line started for real, with a stand-in hako; on Windows the old build fails it
- `tools/apart-test.sh` (in `make test`): a theme change here writes neither copy and fails neither gate, `themes.py agent` or `studio` writes only that copy, and `make test` does not reach into hako-code
- `tools/modes.py` sections 8 to 12 pin every key above, code inside edit and code's edits landing in the buffer; each check fails on v0.2.2
- vim's every-pane forms: `:wa` writes each changed file, `:qa` leaves when nothing is unsaved (and says how many are), `:wqa` and `:xa` do both, `:qa!` leaves whatever is unsaved (`tools/modes.py` section 13)

### fixed
- the Windows release never started on a stock Windows: MinGW's gcc took its threads from `libwinpthread-1.dll`, which Windows does not have, so `hake.exe` died before its first line (`0xC0000135`, nothing printed). Release CI passed because the runner's PATH has Git for Windows' copy of that DLL. It is linked in now (`-static`), `tools/win-dlls.sh` fails a release `.exe` that imports a DLL stock Windows lacks, and CI starts the zip's `hake.exe` on stock Windows' PATH
- hake never started in a Windows console: it asked the console its size before it had taken the console's handles, and died on "getWindowSize" with its escape codes printed raw. It opens in conhost and Windows Terminal now
- on Windows, Enter waited for a second byte and the next key died on "read: Permission denied", and with no key the screen never moved: a reply streaming in, the runner's output and a file changed on disk all waited for a keypress. Keys are read from the console as a POSIX terminal hands them over (UTF-8, arrows as escape sequences), at most 100 ms at a time, and a resized window is redrawn
- hake drew Windows' own console in 8 colors, every theme flat and the code pane's band gone to black: the console names no terminal (no `TERM`, no `COLORTERM`), and hake took that for the plainest one. It draws in full color there now, as conhost and Windows Terminal both can

## [v0.2.2] - 2026-11-24

### added
- the plan's usage in the Rei pane's header (`5h 31%`), right-aligned, when hako's bar shows it (`:usage bar`, or `usage_bar=1`); it follows each reply with no flash of the status line
- `auto_pairs=1`: ( [ { and quotes close themselves, a closer already next is stepped over, backspace between an empty pair takes both; a quote inside a word or after a backslash stays one, a paste never pairs; off by default (issue #18)

### fixed
- no cursor at all on start in iSh until `i` then esc: hake set the cursor's shape only on a mode change, and iSh's default draws none; it is set as hake takes the screen now
- the standard library's names (`print`, `len`, `printf`, `console`, `append` ...) had no color in Python, C, C++, Go, Java, Kotlin, JavaScript, TypeScript or C#; they take the theme's type color now (issue #16)
- a SIGWINCH with the size unchanged did not repaint, so cells already drawn kept a terminal's old palette after it changed; it repaints the whole screen now (issue #17)

## [v0.2.1] - 2026-11-19

### added
- steering in the Rei pane: ctrl-t while a turn runs puts the line into that turn (hako reads it after the tool it is running and says it back where the model read it); in nano keys ctrl-t is still the command line when no turn runs

### fixed
- a line sent while a turn ran was dropped ("Waiting for response..."); it is queued and goes when the turn ends, several as one
- the Rei pane answers hako's `input_request`: `:login <provider>` shows hako's ask, the key is drawn as `*` while typed, enter sends it, and the transcript says `(hidden)`. the key used to land in the transcript as a chat line while the login waited forever
- `install.sh` installed an unverified binary when a release had no `.sha256` sidecar or no sha256 tool was found; it stops now (`VERIFY=0` still skips the check on purpose)
- macOS release tarballs could carry AppleDouble `._hake` files; the release workflow sets `COPYFILE_DISABLE`

## [v0.2.0] - 2026-10-29

### changed: lighter, like vim
- the `mithraeum` and `washi` themes print in one ink like the rest of the suite: bone on near-black and sumi on paper, faint tints for syntax, every color at least 4.5:1; no blue, no vermilion
- the icon is one ink on one ground, like the rest of the suite: sumi on washi (the windows `.exe` carries it)
- the splash and the mascot are gone (the block letters, the Rei pane's invader); with no file you get vim's start screen: `~` rows and a few lines in the middle (name, version, the keys for your key mode) that go on the first key
- one window has no status bar, no title bar and no line numbers; a ruler (name, filetype, `line,col`) sits at the right of the last line. the bar and the title bars come with a second pane. `status_line=0|1|2` and `show_line_numbers=1` bring them back
- normal mode says nothing on the last line; a file opens with `"name" 12L, 340B`
- `terminal` is the default theme: the profile's own fg/bg and its 16 colors, no background painted, reverse video for the status bar and the selection
- no full-screen clears from popups, the theme picker or the runner (the grid diff repaints); mouse reporting drops any-motion tracking, so moving the mouse no longer wakes the editor
- the window commands no longer narrate (`Split pane created`, `Pane closed`, `Explorer opened`)

### added
- **emacs and nano keys**: `hake --emacs`, `hake --nano` (or `--vim`) for a run, `edit.keys=emacs|nano` in the rc. nano: `^O ^X ^W ^\ ^K ^U ^G ^C ^_ ^R`, mark and copy, two rows of shortcuts at the bottom. emacs: `C-x C-s/C-c/C-f/C-w`, motion, `C-k C-y`, region with `C-SPC C-w M-w`, incremental `C-s C-r`, `C-/`, `C-x b`, `C-x 2 3 o 0 1`. the panes and every `:` command work in all three: `^T` in nano, `M-x` in emacs
- **`:console`**: a shell line under the runner's output, in the project dir, with history; `console_sandbox=1` runs each line under `sandbox-exec` (macOS) or `bwrap` (Linux), writes only to the project and `$TMPDIR`, no network, and refuses to run when neither exists. a project rc cannot set it
- **one rc, layered**: the first of `$HAKORC`, `~/.hakorc`, `${XDG_CONFIG_HOME:-~/.config}/hako/hakorc`, then the project's `./.hakorc` on top (it used to replace the home one). `edit.` keys are hake's and win; `code.` and `studio.` keys are skipped. a project rc cannot set `ai_endpoint`, `ai_api_key`, `ai_auto_approve`, `editor`, `voice_cmd`, `console_sandbox` or a `*_cmd` other than `build_cmd`, `test_cmd`, `run_cmd`, and says so once. `HAKORC` is passed on, so the agent reads the same file
- **custom themes**: `theme.<name>.<slot>=#rrggbb|ansiN|default`, `theme.<name>.base=<preset>`; they show in the picker after the presets. `theme_bg=R,G,B` still works
- `:theme` and the picker save the pick: the line that holds `edit.theme` (or `theme`) is rewritten in place, comments and order kept. `:config` opens the rc (a short commented one when there is none); `:config key=value` sets one key in place; `:set key=value` (and `:set nu`, `:set nowrap`) for the session
- the Rei pane draws hako's commands as a menu over its input when the line starts with `:` or `/` (from `commands` in hako's init or state): `up`/`down`, `tab` completes, `enter` runs, `esc` closes the menu and keeps the line; without `commands` (an older hako) nothing changes
- the Rei pane looks like hako: `›` your lines, `◆` opens a reply and `│` runs down it, `├` for each tool with its output under it, `·` notices, the chat's name highlighted in the header (no brackets); the three startup lines are one
- `:voice` goes to hako; `:undo`, `:redo`; `hake --hl-dump <file>`

### fixed: syntax
- a new highlighter that reads tokens: multi-line strings (python `"""`, js templates, go raw strings, lua `[[ ]]`, shell and rust strings over lines), nested block comments (rust, swift, haskell, ocaml), escapes (`\x41`, `\u{..}`), numbers (`0x1F`, `1e-5`, `1_000`, `10u32`, not `x1` or `0..10`), char literals against rust lifetimes and primes, `#include <...>`, decorators, `$vars` (also inside shell strings), `name!` macros, and keywords matched as whole words (a prefix match colored the start of longer names)
- **markdown**: atx and setext headings, emphasis, strong, both, strikethrough, inline code, fenced blocks highlighted in their language (` ```c `), lists and task boxes (done ones struck through), links, images, autolinks and bare urls, quotes, rules, tables (header, delimiter row, pipes), `<!-- -->`, yaml front matter, backslash escapes, `snake_case` left alone
- c++ and typescript files had no `if`/`for`/`return` (their lists held only the extras); `.txt` and every unknown file were colored as an rc file, so an apostrophe turned the rest of the line into a string; `Makefile` matched any path containing the word; plain `.css` treated `//` in `url(http://...)` as a comment; yaml read `it's` as a string
- new: diff/patch, ini/conf (`.editorconfig`, `.gitconfig`, `.env` ...), scss, jsonc, `.hakorc` keys, xml split from html, `#!` picks the type of a file with no extension; search matches draw like a selection
- `tools/hl-test.py` (in `make smoke`) pins 95 pieces of the samples in `tools/hl/`

### fixed
- the Rei pane wrapped long lines at a fixed column, through the middle of words (`replac` / `ed`); it breaks between words now, and mid-word only for a word longer than the pane (pinned in `tools/modes.py`)
- `:split <file>` and `:vsplit <file>` open the file in the new pane, as in vim; with a file named they did nothing at all
- a folder with its own `.hakorc` freed the path `:console`'s sandbox is rooted at, so a sandboxed command read freed memory
- `console_sandbox=1`: the command starts in its own session, so it cannot open the terminal and type into the editor, and a project path with a quote in it no longer runs (it would have rewritten the macOS sandbox profile)
- nano: M-< goes to the previous window (it went forward, like M->), and the shortcut rows keep a space between columns
- smart indent stays out of prose: a markdown or plain text line ending in `:` or `(` keeps its indent instead of adding one
- runner and console commands read `/dev/null`, not the editor's keyboard, and stop as a process group
- `:e` on a modified buffer threw the changes away; it opens beside it now (vim refuses)
- hake.c builds with zig `-std=c99` for linux (glibc, musl, i386, arm64) and freebsd: the posix names needed feature macros; zero warnings there, with clang and with mingw (four old windows-only warnings gone)
- startup with a 10k-line C file: 34 to 20 ms
- tests: `tools/modes.py` (in `make smoke`, under ASan): the layered rc and its denylist, theme writes, custom themes, the start screen, nano, emacs, the console and its sandbox, the Rei menu; fails 8 checks on the 0.1.8 binary. `pipe-conformance.py` uses a temp dir, not fixed paths in `/tmp`

## [v0.1.8] - 2026-10-22

### changed
- the Rei pane shows a provider or model change in the status line (hako's new `state` event); a menu pick no longer writes anything into the chat

## [v0.1.7] - 2026-10-15

theme: **the pane shows what the agent did, and the wire is tested.** ships alongside
hako-code v0.2.4; the two must move together (the `--pipe` protocol lives on both sides).

### fixed: found editing the release notes in hake (2026-10-15)
- **wide characters on a wrapped line:** the wrap was measured in bytes while the cursor counted cells, so with katakana on a long line the cursor drifted and backspace deleted a character several places away; the layout is by cells now (a character that would cross the edge starts the next row) for drawing, the cursor, j/k, scrolling and mouse clicks
- **`x` removed one byte of a multi-byte character** and left the file invalid UTF-8; `x`, `r`, a one-line visual delete and the cursor step after them now work in whole characters
- **closing a window next to a split froze the cursor:** focus landed on the split itself (no rows, not in the ctrl-w list), so nothing moved and ctrl-w w did nothing until kami was opened; it lands on the nearest window now
- **the screen flashed while rei worked:** every event from the agent, every line of `:build` output and every reload of a file rei saved cleared the whole screen; the 100 ms redraw repaints only what changed
- tests: `tools/wide-wrap.py` and `tools/close-pane.py` in `make smoke` (under ASan), and smoke counts full-screen clears during a rei reply; each fails on the old binary

### changed: the new look (2026-10-12)
- **two suite themes, 19 in all:** `mithraeum` is the riso inks on a dark ground (washi text, bright ultramarine and vermilion; every color at least 4.5:1 on a black terminal), and `washi` is the light one, the inks on paper
- **code is drawn in the theme's colors.** syntax highlighting was one fixed VS Code palette for every theme, so the comment, keyword and string colors each theme defines were never used, and on a light theme operators were light grey on paper; invisible. The message line and the splash had fixed greys with the same problem
- **terminal.app (no true color) gets the nearest 256 color.** each channel was rounded down to a sixth, which muddied every theme there; it now picks the nearest of the cube and the grey ramp, so paper stays paper instead of turning pink
- new icon, the suite's new look: two inks, ultramarine and vermilion, on washi, printed the way a risograph misprints: the block katakana ケ. README banner and badges in the new inks
- `tools/themes.py`: hako studio's `mithraeum` theme is the washi page now; the terminal themes are unchanged

### added: Rei catches up with the CLI (2026-09-21 → 22)
- **pickers in the pane.** `:model`, `:provider`, `:sessions`, `:theme` and the model's own `ask_user` arrive as `choice_request` and open the editor's popup; enter answers, esc cancels without leaving the agent waiting
- **`:cmd` and `/cmd` reach hako** as commands; they were going to the model, which invented an answer
- **a clean buffer reloads when its file changes on disk**, so rei's edits show up without reopening, and a stale save cannot put the old text back
- **panes have a title bar** (` 箱 name`, `•` when modified); the bottom bar drops the duplicate name. `pane_titles=0` restores the bare pane
- `Ctrl-W 1-9` jumps to an editor pane, `Ctrl-W r` / `k` to rei / kami, without the full-screen flash `Ctrl-W w` never had. `:kami` toggles the explorer

### changed: housekeeping (2026-10-12)
- `install.sh` (behind `mithraeums.github.io/hake.sh`) builds from source where there is no release binary; iSh, 32-bit x86, was refused as "unsupported linux arch". `SOURCE=1` forces it
- the windows `.exe` icon was still the April art; regenerated from the suite's masters, and `make icons` runs the shared builder instead of a script that no longer existed

### fixed: hardening pass before tag (2026-09-30)
- **saving could lose data.** the file was truncated before it was written, and a short write (legal on large buffers and network filesystems like icloud) was treated as a failure; leaving the file cut short. written first, truncated after, `fsync`ed
- **`:w` overwrote rei's edit.** a modified buffer whose file changed on disk was warned about once, then saved over it. `:w` refuses now and says why; **`:w!`** overwrites on purpose, **`:e!`** reloads (the status line already told you to use `:e!`, which did not exist)
- **a change in the same second as the load went unseen**; the check compared whole seconds. it compares nanoseconds and size now, and it runs on an idle tick, not only after a keypress
- **agent events over 64 KB were split in two**, the first half parsed with its fields missing (a large tool result, a big diff, a long answer). lines are read whole
- **`:` commands vanished while rei had focus.** anything but rei's own (`q`, `w`, `clear`, `auto`) was dropped silently; they go to the editor now, so `:help` is always hake's help. hako's help is `i` then `:help`
- **one mouse key with hako:** `mouse=` (the old `mouse_enabled` still works). `:config` writes it only when you set it; a written default would also switch hako's mouse on, and that takes the scroll wheel. the generated config lists which themes each tool has
- `make test` (smoke + conformance); release CI runs the smoke test on linux. `hake -v` prints `hake v… (build …)`
- **hake's 18 themes are now the suite's**: `tools/themes.py` writes hako-code's and hako studio's copies from the table in hake.c (`make themes`; `make themes-check` / `make test` fail on drift)
- `make smoke` runs on musl (alpine, iSh): ASan/UBSan only where the compiler can link them
- zero warnings on Ubuntu's gcc 13 at `-O2`: `:e` of a relative name never opens a clipped `cwd/name` path, and every ignored `write()` result is handled
- status messages name the file, not its absolute path; on a phone-width terminal the useful part never showed
- new: `make smoke` (pty test of save/undo/on-disk reload/resize/Rei, under ASan+UBSan) and `make conformance`

### fixed
- **tool output was dropped.** the agent emits `tool_result` with the tool's text; the pane
  handled only `tool_start`/`tool_end`, so it showed the call and never the result. rendered
  now, clipped to `HAKE_TOOL_RESULT_LINES` (10) with a `…` marker
- **nothing was unescaped.** `hkExtractJsonString` returns the raw slice between the quotes,
  still JSON-escaped, and `message` passed it straight to the history; a literal `\n`
  mid-sentence. new `hkJsonUnescapeDup()` (incl. `\uXXXX` → UTF-8) used for `message` and
  `tool_result`
- **escape scan.** the closing-quote lookbehind could not distinguish `\"` from `\\"`, so a
  value ending in a backslash ran off the end and read as absent. forward scan honouring
  escapes, as in hako-code
- under real gcc: `pos[24]` in the popup footer could be overrun by two ints (now 32); an
  unused `update` parameter on the windows branch

### added
- **`tools/pipe-conformance.py`**; drives `hako --pipe` exactly as the rei pane does against
  the fake engine and asserts the contract: `tool_request` with `id`/`name`/`kind`/`subject`,
  `approve` runs the tool, `tool_end`, turn completes. this is the check that would have caught
  the month-long protocol drift fixed in hako-code v0.2.4

## [v0.1.6] — 2026-07-08

Theme: **lean pass — the code speaks for itself.** No new features; the whole file was
read line by line and made smaller and straighter. `hake.c` drops from 9153 to 8113
lines (−11.4%) with zero intended behavior change. Builds `-Wall -Wextra` clean in all
three configs (default, `NO_AGENT=1`, `BUNDLE_HAKO=0`); ASan/UBSan clean; editing flow
verified live at a pty.

### Changed
- **Comments stripped to structure.** What remains: license header, `/*** section ***/`
  table-of-contents lines, the pipe-protocol block, and one thread-teardown invariant.
- **Theme presets are a data table** (`HK_THEMES[]`) instead of a 290-line if-else
  chain. Theme struct trimmed to the 12 colors actually rendered.
- **Duplicated logic folded into shared helpers** — yank/delete lines (`yy`/`dd`),
  delete-to-EOL (`D`/`C`), delete-word (`dw`/`cw`/dot-repeat), join (`J`), word motions
  (normal + visual), undo/redo (single engine), word-wrap math (4 helpers replace 10+
  inline copies), side-panel close (explorer/AI), AI prompt insertion + wrap layout
  (render and cursor placement now share one segmenter), splash and status bar drawing.
- Dot-repeating `dw` now fills the register like a first `dw` does (vim-consistent).

### Removed
- Dead scaffolding with no execution path: plugin system stubs, stream-slot handling
  (no token event in the wire protocol yet), token-usage counters, ~15 write-only fields,
  4 unreferenced functions, unused enums (`themePreset`, `MODE_AI`, `MODE_COMMAND`).

### Fixed
- **Mithraeum status bar text was invisible** — theme set `status_fg` to the same gold
  as the bar background. The bar is now the brand gold with near-black text, and the
  bar draws from `status_bg`/`status_fg` as designed (explorer/AI pane headers match).
- **Visual selection showed no highlight box** — selection now changes only the cell
  background (text keeps its syntax color), and the mithraeum `visual_bg` was lifted so
  it survives 256-color quantization (Terminal.app maps to the 256 cube; the old value
  landed on the same cell as the editor background).
- **Explorer can no longer clobber unsaved work** — `Enter` on a file opens in a new
  split when the target pane is dirty (falls back to a status warning if there is no
  room to split). `o` still always split-opens.
- **Fast key bursts after `Esc` are no longer swallowed** — the escape-sequence reader
  consumed the next two bytes even when they weren't a terminal sequence (pasting
  `<Esc>:cmd` into normal mode, or typing over slow SSH, silently ate keys). Unrecognized
  bytes are now pushed back and executed. Tradeoff: `Alt+<key>` now behaves as
  `Esc` then `<key>` instead of being dropped.
- **Dead-agent deadlock** — pressing Enter on a prompt while the agent process was gone
  locked an already-held mutex (`aiWorkerSend`'s reconnect path) and froze the editor.
  The send now happens after the pane lock is released.

### Added
- **`:e <dir>` opens the explorer at that directory** — `:e ..`, `:e .`, `:e ~/src`
  all work (vim-style); files behave as before.
- **`:!<cmd>`** — run a shell command, output (stdout+stderr) in a scrollable popup
  with the exit code in the title. Blocking, vim-style.
- **Runner pane** — `:run <cmd>`, `:build` (`build_cmd` from `.hakorc`, default `make`),
  `:test` (`test_cmd`, default `make test`). Runs async in a bottom pane that streams
  output live while you keep editing; header shows running state / exit code. Keys in
  the pane: `j/k` select, `Enter` jump to error, `[`/`]` prev/next error, `r` rerun,
  `a` send the selected line to the agent, `q` stop (if running) then close. Mouse
  wheel scrolls; `Ctrl-W` cycles it like any pane. POSIX only for now (`:!` works
  everywhere).
- **Quickfix** — lines matching `file:line[:col]` are tinted and jumpable: `]e` / `[e`
  from normal mode walk errors and put the cursor there (dirty buffers open in a split
  instead of being replaced — same guard as the explorer).
- **Send-to-agent** — `a` on an error line opens the Rei pane if needed and asks the
  agent to fix that error, citing the command that produced it.
- `.hakorc` keys: `build_cmd`, `test_cmd`, `run_cmd` (preserved and hinted by `:config`).

## [v0.1.5] — 2026-06-21

Theme: **futureproof the agent wire + make a no-agent build first-class.** The editor
talks to `hako --pipe` over JSONL; this release hardens that seam so agent updates land
without an editor change, and makes "I don't have the agent yet" a smooth path instead
of a dead pane. Full wire spec now lives in `.claude/hako-edit/PROTOCOL.md`.

### Added — agent integration (protocol 2)
- **In-pane tool-permission prompts.** When the agent asks to write a file or run a
  command, the Rei pane now shows `● write_file  foo.c` with `[y] once / [n] no /
  [a] always` and sends the answer back (`permission_request` → `permission_response`).
  Previously a `--pipe` agent could not prompt at a non-tty, so every tool call was
  silently denied — the pane looked broken. The editor side ships now; it lights up the
  moment the agent advertises `protocol >= 2`.
- **`:auto` / `:noauto`** in the Rei pane — skip (or restore) per-tool prompts for the
  session. Rides the agent's existing `:auto on|off`, so it works against today's agent
  too.
- **`:install-agent`** — install the agent from inside the editor when none is found, then
  reconnect in place. No leaving the editor to run a curl line.
- **`:update-agent`** — self-update the running agent (`hako --update`, falling back to
  the installer) and relaunch the child so the new binary takes effect immediately.
- **Agent version shown.** The pane prints `agent: hako v0.2.0 (protocol N)` from the
  handshake, or a clear "protocol 1 — tool writes need :auto" notice on an older agent.
- **`make NO_AGENT=1`** — build an editor with no agent path at all. The Rei pane says
  "This build ships without an agent" and never errors; editing is fully intact.

### Added — interface
- **Scrollable popup menus.** `:help` and a bare `:theme` / `:colorscheme` open a centered,
  scrollable popup instead of a one-line status-bar dump. Navigate with `j/k`, arrows,
  `gg`/`G`, `Ctrl-D`/`Ctrl-F`/`Ctrl-U`/`Ctrl-B`, or the mouse wheel; `esc`/`q` closes.
- **Theme picker with live preview.** `:theme` (no argument) lists all 17 themes; the
  highlighted theme applies live as you move, `enter` keeps it, `esc` restores the one you
  opened with. `:theme <name>` still applies directly.
- **Mouse in popups.** Click a row to select (and preview), click it again to apply, click
  outside the box to dismiss.
- **`:registers` / `:reg` popup.** Lists every set register with its byte count and a
  content snippet, scrollable, instead of a truncated status line.

### Changed — theme
- **`mithraeum` theme realigned to the brand palette** (`mithraeums.github.io`):
  void/bone/ash/rust/phosphor/gold/paper/chalk. Comments are warm ash (were a stray
  sage-green that gave the whole theme a greenish cast); only strings carry the intended
  olive-green. Gold `#b89656` is now the primary UI accent — pane borders, the splash logo,
  popup frames, line-number column, functions/types, and the status bar all wear it.
- **`:config` writes one unified, merge-aware `~/.hakorc`.** Regenerating now *reads* the
  existing file and **preserves every key** — including the agent's `ai_*` and any keys
  other tools wrote — then lays them out in Shared / Editor / Agent / Models sections. New
  configs default `theme=mithraeum`. One file the editor, agent, and models can all share.

### Changed — graceful when the agent is missing
- **"No agent" is now distinct from "launch failed."** `hakoFindBinary` walks `$PATH`
  itself and returns *nothing* when no agent is installed, so the pane offers
  `:install-agent` instead of the old generic "not connected." A real launch error still
  reports separately.
- **Auto-respawn.** If the agent process died mid-session, the next prompt silently
  relaunches it instead of stranding the pane until you close and reopen it.

### Fixed
- **Closing the AI (Rei) pane no longer crashes or freezes the editor.** `Ctrl-C` in the
  agent pane (and any `:ai`/`:q rei` toggle-off) tore the pane down in the wrong order:
  it destroyed the pane's mutex and freed its `aiData` *before* stopping the agent's
  background reader thread — which was still reading subprocess output into that same
  struct. Result: a heap-use-after-free (crash) or a destroyed-mutex deadlock (freeze).
  The reader is now joinable; `hakoShutdown` reaps the child, **joins the reader**, then
  closes the pipe, and the teardown runs *before* the free. Confirmed under ASan (the old
  order faults in `hakoReaderThread`; the new one is clean across repeated open/close).
- **Search no longer reads out of bounds at end of line.** `editorFindNext` advanced past a
  match with `render + rx + 1`; when the cursor sat at the end of a line (`rx == rsize`) that
  pointed one byte past the rendered row, so `strstr` walked off the buffer (ASan
  heap-buffer-overflow, surfaced via `$` + `/pat` + `n`/`N`). Now guarded.
- **Search highlight now clears on `Esc`.** It cleared the match marks then immediately
  re-applied them from the still-set query — so the highlight never went away. The query is
  now dropped before the rows are re-highlighted.
- `hakoLaunch` reported success even when `execvp` failed (the child `_exit(127)` was
  invisible to the parent) — masking a missing agent as a connected-but-dead pane.
- Two `-Wall -Wextra` warnings (`paste_len` sign-compare; unused `button` param).

### Internal
- One verified kanji across the suite: every glyph in `hake.c` is now 箱 (hako). The
  unverifiable Kami / Rei panel + config glyphs were replaced with 箱.
- New `.claude/hako-edit/PROTOCOL.md` is the canonical editor⇄agent contract; the
  remaining half (emit `permission_request`, add `version`/`protocol` to `init`) is a
  tracked TODO on the hako-code side.

## [v0.1.4] — 2026-06-05

### Fixed — bundled agent discovery
- **`hakoFindBinary` now finds `hako-bundled`.** `BUNDLE_HAKO=1 make install` drops the agent as `hako-bundled` (to avoid clobbering a standalone `hako`), but the finder only looked for `hako` — so a bundle-only install was invisible and the Rei pane showed "not found". The finder now tries `hako` then `hako-bundled` at each location (exe dir → cwd → `~/.local/bin` → `/usr/local/bin` → PATH), preferring a standalone `hako`.

### Changed — suite alignment (hako-code v0.1.8 / flattened engine)
- The embedded agent runs as a `--pipe` subprocess and is the *same* binary as the standalone `hako`: `:pull hako-sho` / `:model` / the `hakm` engine all work identically inside the editor. No ollama, no in-process engine link (the old `BUNDLE_HAKO` engine-link concern is moot — the agent spawns `hakm` as a subprocess).
- Sharper "agent not found" guidance in the Rei pane: `hako.sh` installer, bundled-rebuild hint, and the `:pull hako-sho` next step.

### Removed
- Duplicate `LICENSE.txt` (GPL-3.0 lives in `LICENSE`).

## [v0.1.3] — 2026-05-25

### Fixed — clipboard fidelity
- **`hkSystemClipboardWrite` / `hkSystemClipboardRead`** — OS-aware transport replaces the old `xclip … 2>/dev/null || pbcopy …` chain. macOS picks `pbcopy`, Wayland picks `wl-copy`, X11 picks `xclip -selection clipboard -i`, Windows picks `clip`. The old shell `||` chain leaked the first chunk of large yanks on macOS (xclip-not-found path) and dropped non-newline trailing bytes via `fgets`-based reader. Tabs / indents / multi-line code now survive round-trip yank-out → external paste verbatim.
- **`editorPasteFromSystemClipboard`** — rewritten to walk bytes verbatim (no more `fgets` line buffering). Tab characters preserved; raw control bytes silently dropped.

### Added — naming rename
- **CLI: `hako` → `hake`.** Repo: `mithraeums/hako` → `mithraeums/hako-edit` (GitHub auto-redirects old URL). Source file: `hako.c` → `hake.c`. Macros: `HAKO_VERSION` / `HAKO_HELP_TEXT` / `HAKO_HL_*` / `HAKO_TRACE` → `HAKE_*`. Status bar / splash / `--help` / `--version` updated. Splash gains an `EDIT` line under the block-letter logo (above the kanji 箱).
- **Subprocess wire renamed.** Internal `claw*` symbols → `hako*` (the wire targets the v0.1.6 `hako` agent, not the legacy `claw` name). Binary lookup chain now searches for `hako` on `PATH` / `./hako` / `~/.local/bin/hako` / `/usr/local/bin/hako`.
- **`BUNDLE_HAKO` Makefile flag** (was `BUNDLE_CLAW`). Default `1` — `make` compiles `../hako-code/hako.c` into a bundled `hako` agent next to `hake`. `make BUNDLE_HAKO=0` builds the editor alone.

### Notes
- `~/.hakorc` is shared with the `hako` agent (the agent moved off `~/.hakocrc` in v0.1.6). Editor reads its own keys; AI keys are read by the spawned agent.
- The v0.1.6 hako-code companion ships an auto-migrator for `~/.hakoc/` → `~/.hako/`. The editor needs no migrator since it never wrote to either path.

## [v0.1.2]

### Added
- **Mithraeum default theme** — void / paper / gold / rust palette matches the site banners + claw/hako icons. Sets `THEME_MITHRAEUM` as the boot default; classic `dark` and the other 16 presets remain available via `:theme <name>` or `theme=<name>` in `.hakorc`.
- **`BUNDLE_CLAW` Makefile flag** (default `1`) — `make` builds both `hako` and `hakoc` from `../hakoCLAW/hakoCLAW.c`; `make BUNDLE_CLAW=0` builds the editor alone. Bundled `hakoc` installs alongside hako; the Rei pane finds it at runtime.

### Changed
- **Rei pane decoupled from in-source AI.** All AI logic (HTTP, providers, tools, sessions, slash commands, history persistence) has moved to `hakoCLAW`. Hako spawns `hakoc --pipe` as a subprocess and talks JSONL over stdin/stdout. The Rei pane keeps render + key handling only; tool announcements, streaming responses, slash output all flow back as `message` / `tool_start` / `tool_end` / `done` events.
- Hako source dropped from ~10,240 → ~8,555 LOC (≈1,700 lines moved out).
- Rei pane no longer touches `.hako/` on disk. All session + skill + log state now lives under `.hakoc/` (hakoc's domain). Removes the dual-state-dir confusion.
- `~/.hakorc` AI keys (`ai_provider`, `ai_api_key`, `ai_model`, etc.) are now silently ignored by hako — they belong in `~/.hakocrc` (read by hakoc). Old configs still load cleanly.

### Fixed
- **`SIGPIPE` no longer kills the editor** when hakoc dies mid-turn. Hako installs `SIG_IGN`; `clawSendLine` detects `EPIPE` and marks the pipe dead so further sends no-op.
- `clawShutdown` reaps the subprocess cleanly — graceful drain loop, then `SIGTERM` + blocking `waitpid` fallback. No zombies on Rei pane close.

### Removed
- In-source AI transport: `aiBuildCurlCommand`, `aiBuildMessagesJson`, `aiWorkerThread`, `HK_TOOLS[]`, `hkExecTool`, `hkFnToolExecAll`, `hkProviderName/Parse/ApplyAlias`, `hkLoadSession`, `hkSaveSession`, `hkLoadHistoryTail`, `hkLoadSkills`, `hkLogMessage`, `hkProjectTrusted/Grant`, `hkUpdateUsage`, all `aiProvider` / `aiMessage` structs, all `E.ai_*` and `E.session_*` config fields.
- Trust y/N popup on first `:rei` — trust state now lives in hakoc; granted via `/trust` slash inside the Rei pane.

## [v0.1.1]

Windows + iSh fixes + splash polish.

- **Windows build fixed** — `detectTerminalType` definition moved outside the `#ifndef _WIN32` block (forward-decl was visible, body wasn't — MinGW link error). Unblocks `v0.1*` tag artifacts.
- **iSh hardening** — `gridResize` caps `w`/`h` at 4096 with `size_t` math + alloc-failure rollback; `editorUpdateWindowSize` clamps `rows`/`cols` (24×80 floor, 4096 ceil). Defensive fix for iPad memlock on startup.
- **Skill loader bounded** — checked `realloc`, `fread` advance uses `got` not requested size, 64-skill ceiling, 1 MiB cumulative prompt cap, `fclose` on every early break path.
- **`editorLoadConfig` early-return bug** — no `.hakorc` previously short-circuited before `hkLoadSession()`; fresh setups never resumed. Now loads session even when config absent.
- **Splash gained `# NEW` + `# TIPS`** sections (renders when screen has the vertical room).
- New mithraeum-aesthetic icon (`icon/hako.svg`): kanji `箱` on void, phosphor-green cursor block, gold corner ticks. `make icons` target regenerates `.icns` / `.ico` / `.png`.

## [v0.1.0]

Polish + portability + safety pass.

### Editor / panes
- Cell-grid diff renderer: front/back buffers, minimal escape emission, no flicker.
- Squished-terminal vertical pane stack: AI auto-stacks below editor when too narrow (≥ 16 rows).
- Cross-pane close: `:q rei` / `:q kami` (also `:close <name>`) closes named side from any focused pane.
- Explorer border fix; mouse hit-testing covers all panes including stacked.
- Themes: `:theme <name>` / `:colorscheme <name>` runtime switch (17 presets).
- Binary-file refuse: NUL-byte detection in first 4 KB → no garbage spew on image opens.

### Rei (AI panel)
- Cursor in prompt: `←/→/↑/↓/Home/End`, BS/DEL splice at cursor, mid-text edits.
- Visual mode in chat history: `j/k/gg/G/Ctrl-D/Ctrl-F/Ctrl-U/Ctrl-B/V/y/Esc/Ctrl-C/Ctrl-W`.
- Provider aliases: `deepseek`, `mistral`, `together`, `fireworks`, `openrouter`, `groq`, `xai/grok`; endpoint auto-filled.
- Token tracking: `/usage` shows `last N in / M out  total ... (cap K)` across Anthropic / OpenAI / Ollama.
- Blockquote tint: AI lines starting `> ` use comment color.
- `ai_autowrite=0` stages writes to `<path>.hako-pending` (line / byte diff returned).
- Sessions: `/sessions`, `/resume <id>`, `/session [new]`; auto-resume hint on launch.
- Universal tools (Anthropic native + Ollama / OpenAI function-calling fallback).
- Per-call announcements (`→ read_file(test.txt)` / `← N bytes` / `error: ...`).
- Spinner: `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏ thinking...`.
- Streaming: `\n` sanitized live, multi-line split on stream end.

### Build / release
- GitHub Actions release workflow (linux / macos / windows on tag `v0.1*`).
- README documents iSh build (`apk add gcc make musl-dev curl && make`).
- Makefile unchanged for one-liner: `gcc -O2 -Wall hako.c -o hako -lpthread`.

## [v0.0.9]

HAKO goes from editor-with-AI-panel to modal editing environment with a real agent inside.

### Editor
- Full vim-motion set: count prefix (`5j`, `3dd`), named registers (`"ayy`, `"ap`), text objects (`diw`, `ci"`, `da(`), marks (`ma`, `'a`), jumplist (`Ctrl-O` / `Tab`), dot-repeat (`.`), substitution (`:s/foo/bar/g`), bracket match (`%`), word-under-cursor search (`*`, `#`).
- Search highlighting persists across edits, all matches lit (not just current).
- Line-delete feedback in status (`N lines deleted`).
- `:e` expands `~/`, resolves relative and absolute paths so `:w` saves where you meant.
- `:q` closes the active pane, not the whole program.
- `dw`, `cw`, `:w file.txt` confirmed working.
- 17 theme presets (dark, light, gruvbox, nord, dracula, monokai, solarized, tokyonight, catppuccin, onedark, material, everforest, rosepine, github-dark, github-light, ayu, kanagawa).
- Responsive layout; side panels auto-collapse on narrow terminals.
- Explorer entries always sorted: directories first, then files, case-insensitive.
- Status bar now uses the border color so panels feel like one chassis.

### Rei 零
- Multi-provider: Anthropic, OpenAI, Ollama (swap with `/provider`).
- Function-calling tool loop (Anthropic): `read_file`, `list_dir`, `write_file`, `run_shell`.
- SSE streaming for text responses.
- Project trust: first `:ai` asks before enabling file tools in a directory; grants stored in `<project>/.hako/trust`.
- Per-project chat history in `<project>/.hako/history` when trusted, falls back to `~/.hako/history`.
- Skills loader: `~/.hako/skills/*.md` injected into system prompt; `/skill install <url>` downloads a skill.
- Multi-line input: Enter inserts newline in INSERT, sends in NORMAL. Input bar wraps and stays visible.
- Slash commands: `/help`, `/provider`, `/model`, `/tools`, `/trust`, `/skills`, `/skill install`, `/history`, `/file`, `/clear`, `/quit`.
- Model + provider choice persists across restarts (`~/.hako/state`).
- Configurable mascot (`ai_mascot=path/to/art.txt`), lucky-cat default.

### Fixes
- Pane focus no longer dangles when a side panel is closed from inside it.
- Ctrl-W back from Rei does not lock the terminal.
- Inline prompt reads (`"a`, `di"`, `ma`, `r`) skip mouse-motion events instead of consuming them as the expected letter.
- Splash logo + status bar now theme-aware (match border color).
- Cursor lands in the selected explorer entry and in the Rei input bar instead of the status line.
- Window-size changes resize panes immediately instead of drifting until the next SIGWINCH.

## [v0.0.8]

Major stability and usability update.

### Features
- Bracketed paste mode support; no more staircase indentation on paste.
- Rapid-input paste detection fallback for terminals without bracketed paste.
- System clipboard integration (Ctrl-C to copy, Ctrl-V to paste).
- New vim motions: I, a, A, o, O (insert variants), x (delete char), D (delete to EOL), C (change to EOL).
- Visual mode navigation: w/b, 0/$, gg/G, Ctrl-F/Ctrl-B for fast selection.
- `dd` now yanks the deleted line into the paste buffer (vim behavior).
- Scroll wheel moves cursor naturally (like j/k) instead of jumping the viewport.
- Mouse click works in insert mode without producing artifacts.
- Dynamic line number width; scales for 10,000+ line files.
- Improved terminal type detection (Apple Terminal 256-color support).
- Improved ANSI color fallback for basic terminals (visual selection visible everywhere).

### Bug fixes
- Fixed file save writing to wrong location when opened from a path.
- Fixed pane tree memory leaks on close and exit.
- Fixed right panel (AI) not being freed on cleanup.
- Reduced screen flicker via buffer optimization (geometric growth in append buffer).
- Consistent naming across codebase (紙 Kami = explorer, 角 Kaku = AI).
- Explicit smart_indent initialization.

## [v0.0.7]

- New splash screen.
- Complete visual mode implementation (v/V).
- Full copy/paste system with yank buffer.
- Additional vim motions (w/b, 0/$, r, J).
- Screen splitting.
- 紙 Kami explorer panel.
- 角 Kaku AI assistant panel (scaffolding).
- Enhanced help system.
- Improved terminal cleanup.
- Themes in `.hakorc`.
- Config generation via `:config` command.
- Mouse support with click-to-position and scroll wheel.

## [v0.0.6]

### Features
- Full visual mode implementation (v for character, V for line selection).
- Complete copy/paste system with yank buffer (y to copy, p/P to paste).
- Additional vim motions: w/b (word movement), 0/$ (line start/end).
- Character replacement with r, line joining with J.
- Enhanced help system (`:help` in editor, `-h` / `--help` from command line).
- New file creation — editing non-existent files creates them on save.
- Improved terminal cleanup on exit.

### Bug fixes
- Fixed undo/redo segfault when undoing paste operations.
- Resolved terminal color persistence after exit.
- Corrected visual selection boundary handling.
- Fixed edge cases with empty line selections.

## [v0.0.5]

### Features
- More vi-like functionality with undo (u in normal) / redo (Ctrl+R in normal) blocks.
- Undo blocks function with time, action, and mode based boundaries.
- Configurable undo levels in `.hakorc` (default = 100).
- Options for number and relative number mode (replacing e.g. `~` with `1`) in `.hakorc`.
- Number mode currently supports up to 4 characters (e.g. 9999 lines).

### Bug fixes
- Fixed terminal crashing from invalid line jumps.
- Corrected cursor positioning and edge cases pertaining to empty file navigation.
- Removed duplicate code and minor debug output.

## [v0.0.4]

- Added familiar vi-inspired modes & commands (normal & insert, `/`, `:`, `:w`, `:wq`, `:q`).
- Line jump via `:NUMBER` (e.g. `:120` goes to line 120).
- `Ctrl+F` pages forward, `Ctrl+B` pages back.

## [v0.0.3]

- Implemented `tt` (go to line 1) and `bb` (go to last line) normal-mode shortcuts.
- Improved fuzzy find triggered by `/`; use arrow keys or scroll to move between hits, enter/esc to exit.
- Language support added for C++, C#, Java, Rust, SQL, HTML/CSS, and JavaScript (in addition to Python & C).

## [v0.0.2]

- Established default font color theme, found in `.hakorc`.
- Alternate-screen & clean exit, wiping the terminal.

## [v0.0.1]

- Initial push.
- Basic text editing.
- Ability to save and load files.
