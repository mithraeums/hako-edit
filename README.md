<p align="center">
  <a href="https://mithraeums.github.io">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://mithraeums.github.io/assets/banner-hake-night.png"/>
      <img src="https://mithraeums.github.io/assets/banner-hake.png" alt="hake: a quiet box around the cursor" width="100%"/>
    </picture>
  </a>
</p>

<p align="center">
  <em>A minimalistic modal text environment, containing your code without distraction.</em>
</p>

<p align="center">
  <a href="https://github.com/mithraeums/hako-edit/releases"><img src="https://img.shields.io/badge/version-v0.2.5-ece7da?style=flat-square&labelColor=14130f" alt="v0.2.5"/></a>
  <img src="https://img.shields.io/badge/license-GPL--3.0-ece7da?style=flat-square&labelColor=14130f" alt="GPL-3.0"/>
  <img src="https://img.shields.io/badge/C99-single%20file-ece7da?style=flat-square&labelColor=14130f" alt="C99 single file"/>
  <img src="https://img.shields.io/badge/themes-20-ece7da?style=flat-square&labelColor=14130f" alt="20 themes"/>
  <img src="https://img.shields.io/badge/languages-40%2B-ece7da?style=flat-square&labelColor=14130f" alt="40+ languages"/>
</p>

<p align="center">
  <sub><a href="https://mithraeums.github.io">site</a> &nbsp;·&nbsp; <a href="https://github.com/mithraeums/hako-edit/releases">releases</a> &nbsp;·&nbsp; <a href="https://github.com/mithraeums/hako-code">hako-code</a> &nbsp;·&nbsp; <a href="https://github.com/mithraeums/hako">hako (engine)</a> &nbsp;·&nbsp; <a href="https://github.com/mithraeums/hako-studio">hako-studio</a> &nbsp;·&nbsp; <a href="https://github.com/mithraeums">org</a></sub>
</p>

<br>

<!-- terminal media: real sessions through a pty, drawn in the night terminal at 2x (Code/mithraeums/.claude/web/look/media.py).
     one image per row, width only, never a height: GitHub can shrink them but never stretch them -->
<p align="center">
  <img src="https://github.com/mithraeums/mithraeums.github.io/blob/main/assets/readme-screenshots/hako-edit/tour.gif?raw=true" alt="hake: the start screen, main.c, a split with notes.md, the theme picker" width="100%"/>
</p>

<p align="center">
  <img src="https://github.com/mithraeums/mithraeums.github.io/blob/main/assets/readme-screenshots/hako-edit/rei.png?raw=true" alt="hake with code beside main.c: the program code wrote into the open file, each of its rows marked, then built and run in the pane" width="100%"/><br/>
  <sub>箱 <b>code inside edit</b>: <a href="https://github.com/mithraeums/hako-code">hako-code</a> in a split pane, its tools and approvals drawn by the editor</sub>
</p>

<p align="center">
  <img src="https://github.com/mithraeums/mithraeums.github.io/blob/main/assets/readme-screenshots/hako-edit/markdown.png?raw=true" alt="a markdown file: front matter, headings, emphasis, task boxes, a table and a fenced C block highlighted as C" width="100%"/><br/>
  <sub>a highlighter that reads tokens: markdown with fenced code in its own language</sub>
</p>

<p align="center">
  <img src="https://github.com/mithraeums/mithraeums.github.io/blob/main/assets/readme-screenshots/hako-edit/nano.png?raw=true" alt="hake --nano with the two rows of shortcuts at the bottom" width="100%"/><br/>
  <sub><code>hake --nano</code> (or <code>--emacs</code>): the same panes and <code>:</code> commands, other keys</sub>
</p>

<br>

<p align="center"><sub><b>—— I ——</b></sub></p>

## Overview

- **Modal Editing**: vim keys by default (normal, insert, visual, visual-line); emacs or nano keys with `--emacs` / `--nano` or `edit.keys=` in the rc
- **Each mode's own habits**: vim's macros (`qa` … `@a`), `f`/`t` with `;`, `gcc`, `zz`, `>>`; emacs's kill ring (`M-y`), `C-x C-x`, `M-u`, `C-t`, `C-l`, keyboard macros; nano's `M-3`, `M-}`, `^Q`, `M-D`, `M-:` macros. Wherever you come from, the keys you reach for do what you expect
- **Barebones by default**: one window looks like vim (`~` rows, a ruler on the last line, no status bar, no line numbers); bars and titles appear with a second pane
- **Motions and commands**: counts, named registers, text objects (`diw`, `ci"`, `da(`), `f`/`t` and `df)`, marks, jumplist, dot-repeat, macros, `:s/` substitution (with `c` it asks at each), bracket match
- **Multi-Pane Support**: Split horizontally and vertically, resize with `Ctrl-W +/-/</>`, jump with `Ctrl-W 1-9`; with more than one pane each gets a title bar (`pane_titles=0` turns it off)
- **File Explorer**: 箱 Kami - directory navigation, hidden-file toggle, dirs-first sort
- **Code inside edit**: [hako-code](https://github.com/mithraeums/hako-code) in a split pane, over its `--pipe` protocol. `ctrl-]` in any key mode goes there with your selection (or the file and line you are on) and back again. Local hako models (`hako-sho` 3B / `hako-koi` 7B) or any of its 14 cloud providers; its tools, approvals, pickers and sessions, rendered by the editor. A file code edits changes in front of you as it writes, merged with what you are typing elsewhere in it
- **Skills**: the agent's [Agent Skills](https://agentskills.io): `:skill install owner/repo` from the code pane
- **Syntax Highlighting**: 45 file types; markdown done properly (headings, emphasis, code spans and fenced blocks in their own language, lists and task boxes, links, quotes, tables, front matter); multi-line strings and comments, escapes and numbers in every language
- **Undo/Redo**: with vim keys one `u` takes back a command and all you typed with it, blocks by time with the other two; configurable depth
- **Visual Selection**: character and line modes with yank/delete/change, and `:` for its lines: write them to a file of their own, replace in them, delete them
- **Paste**: goes where you are typing, in every key mode: the file, the `:` line, a search, code's line, the console. Whole however long, one `u` takes it back, and nothing in it runs before you press enter. With vim keys `Ctrl-C` and `Ctrl-V` reach the system clipboard too
- **Fast Search**: incremental with `n`/`N`, all matches highlighted
- **Console**: `:console` opens a shell line under the runner pane, in the project dir; `console_sandbox=1` runs it under `sandbox-exec` (macOS) or `bwrap` (Linux), writes only to the project and `$TMPDIR`, no network
- **Runner**: `:build` / `:test` / `:run` stream into a bottom pane while you edit; `]e`/`[e` jump to `file:line` errors; `a` hands the error to code. `:!<cmd>` for quick one-shots
- **Line Numbers**: absolute or relative, dynamic width
- **Mouse Support**: click to position, scroll wheel moves cursor
- **20 Themes**: `terminal` (the default: your profile's own colors, nothing painted), mithraeum and washi (the suite's own, dark and light), dark, light, gruvbox, nord, dracula, monokai, solarized, tokyonight, catppuccin, onedark, material, everforest, rosepine, github-dark, github-light, ayu, kanagawa - live-preview picker via `:theme` (saved to the rc); your own as `theme.<name>.<slot>=`
- **Customizable**: one `.hakorc` for every suite tool, a project's own on top

<p align="center"><sub><b>—— II ——</b></sub></p>

## Build

```sh
# One-liner - works on Linux, macOS, Windows (mingw)
gcc hake.c -o hake -lpthread

# Or use the Makefile to also embed the executable icon where the OS allows
make                 # the editor; :install-agent fetches the agent later
make bundle          # the editor AND the hako agent, from ../hako-code/hako.c
make NO_AGENT=1      # editor with no agent path at all (the code pane stays inert)
make -j9 test        # the pty smoke tests, the spawn test, theme sync: a minute, side by side
```

**Run**
```sh
./hake              # or  ./hake [filename]
```

**Install** (drop the binary into your PATH):
```sh
cp hake /usr/local/bin/hake          # Linux / macOS
```

> **Deps:** C standard library + POSIX/Win32 system headers + `pthread`. No third-party libraries linked. AI features shell out to `curl(1)` at runtime.

## Install

```sh
curl -fsSL https://mithraeums.github.io/hake.sh | sh       # the editor
curl -fsSL https://mithraeums.github.io/install.sh | sh    # the whole suite: editor, agent, engine
brew install mithraeums/tap/hake                          # with Homebrew
nix profile install github:mithraeums/hako-edit            # with Nix (or nix run)
```

```powershell
irm https://mithraeums.github.io/hake.ps1 | iex            # Windows, in PowerShell
```

Verifies sha256, installs to `/usr/local/bin` if writable else `~/.local/bin`. macOS quarantine xattr stripped post-install. The macOS binary is built for macOS 11 and later on Apple silicon, 10.15 and later on Intel. Where there is no release binary (iSh is 32-bit x86) it builds from source. `VERIFY=0` skips the sha check, `PREFIX=/opt` relocates, `SOURCE=1` forces a source build. On Windows it puts `hake.exe` in `%USERPROFILE%\.hako\bin`, where hako goes too, and adds that folder to your PATH; the code pane and `:run` work in any Windows console.

### Executable icon

The icon files live in `icon/`:

| Platform | File          | What `make` does                                                                |
|----------|---------------|---------------------------------------------------------------------------------|
| Windows  | `hake.ico`    | Embeds icon into `.exe` via `windres`; real OS icon.                           |
| macOS    | `hake.icns`   | Attaches icon as a resource fork via `Rez`+`SetFile` (Xcode CLT). Best-effort.  |
| Linux    | `hake.png`    | ELF can't embed icons; ship `hake.png` and reference it from a `.desktop` file. |

A plain `gcc hake.c -o hake` produces a working binary on every platform; the icon is purely cosmetic.

### iSh (iOS - experimental)

hake compiles on Alpine via [iSh](https://ish.app):

```sh
apk add build-base git curl
make
```

Notes:
- The code pane needs `curl` for HTTPS requests; `apk add curl` is required before using it.
- Narrow screens auto-stack the code pane below the editor instead of squeezing horizontally.
- iSh runs single-threaded under emulation; expect slower stream rendering.

<p align="center"><sub><b>—— III ——</b></sub></p>

## Key Bindings & Commands

### Key modes

vim is the default. `hake --emacs` or `hake --nano` for one run, `edit.keys=emacs|nano` in the rc for good.
every pane, `:` command, the explorer, runner, console and code work in all three: nano reaches the `:` line with `^T`, emacs with `M-x`.

|nano       |                     |emacs      |                          |
|-----------|---------------------|-----------|--------------------------|
|`^O` `^S`  |write out, save      |`C-x C-s` `C-x C-w`|save, save as     |
|`^X`       |exit (asks to save)  |`C-x C-c`  |quit                      |
|`^W` `M-W` |where is, next       |`C-s` `C-r`|incremental search        |
|`^\`       |replace              |`M-%`      |replace                   |
|`^K` `^U`  |cut line, paste      |`C-k` `C-y`|kill line, yank           |
|`^^` `M-6` |mark, copy           |`C-SPC` `C-w` `M-w`|mark, kill, copy region|
|`^_` `^C`  |go to line, position |`M-g` `M-<` `M->`|go to line, top, bottom|
|`^R`       |insert a file        |`C-x C-f` `C-x b`|find file, buffers  |
|`M-U` `M-E`|undo, redo           |`C-/` `C-g`|undo, cancel              |
|`^G`       |help                 |`C-x 2 3 o 0 1`|windows               |
|`^Q` `M-Q` |search back, previous|`C-y` `M-y`|yank, then the kills before it|
|`M-3`      |comment              |`M-;`      |comment                   |
|`M-}` `M-{`|indent, unindent (`Tab` with a mark)|`C-x C-x`|point and mark swap|
|`M-]` `M-D`|matching bracket, word count|`M-u` `M-l` `M-c` `C-t`|word case, transpose|
|`M-N`      |line numbers         |`C-l` `M-m`|recenter, back to indentation|
|`M-:` `M-;`|record, play a macro |`C-x (` `C-x )` `C-x e`|keyboard macro    |
|`^]`       |code, and back       |`C-]`      |code, and back            |

`C-x` shows what can follow it on the message line, the way which-key does.

### Normal Mode

|Key      |Action                 |
|---------|-----------------------|
|`i`      |Enter insert mode      |
|`I`      |Insert at first non-blank|
|`a`      |Append after cursor    |
|`A`      |Append at end of line  |
|`o`      |Open line below        |
|`O`      |Open line above        |
|`v`      |Visual mode (character)|
|`V`      |Visual mode (line)     |
|`h,j,k,l`|Navigate (←↓↑→)        |
|`w,b`    |Next/previous word     |
|`0,$`    |Start/end of line      |
|`gg,G`   |Top/bottom of file     |
|`dd`     |Delete line (yanks)    |
|`D`      |Delete to end of line  |
|`x`      |Delete character       |
|`C`      |Change to end of line  |
|`yy`     |Yank (copy) line       |
|`p,P`    |Paste after/before     |
|`u`      |Undo                   |
|`Ctrl-R` |Redo                   |
|`r`      |Replace character      |
|`J`      |Join lines             |
|`/`      |Search                 |
|`n,N`    |Next/previous match    |
|`f,t,F,T`|To (or just before) a character on the line; `;` `,` repeat|
|`df) ct, yT(`|Delete, change, yank up to a character|
|`qa`…`q`, `@a`, `@@`|Record a macro, play it (`3@a`), play the last again|
|`gcc`    |Comment the line (`3gcc`, and again to uncomment)|
|`>>,<<`  |Indent, unindent       |
|`~`      |Flip the case          |
|`zz,zt,zb`|This line to the middle, top, bottom|
|`Ctrl-D,Ctrl-U`|Half a page down, up|
|`Ctrl-]` |code, with the file and line; again to come back|
|`Ctrl-C` |Copy to system clipboard|
|`Ctrl-V` |Paste from system clipboard|
|`:w`     |Save                   |
|`:e <file\|dir>`|Open file, or explorer at a directory (`:e ..`)|
|`:s/a/b/g`, `:%s/a/b/gc`|Replace on the line; on every line, asked at each: `y` `n`, `a` for all the rest, `q` to stop|
|`:q`     |Quit                   |
|`:wq`    |Save and quit          |
|`Ctrl-F` |Page forward           |
|`Ctrl-B` |Page backward          |
|`]e,[e`  |Next/previous runner error|
|`:!<cmd>`|Run shell command (popup)|
|`:run <cmd>`|Run in the runner pane (async)|
|`:build,:test`|Run `build_cmd` / `test_cmd` from `.hakorc`|

### Visual Mode

|Key       |Action                 |
|----------|-----------------------|
|`h,j,k,l` |Extend selection      |
|`w,b`     |Word-wise selection    |
|`0,$`     |Select to start/end   |
|`gg,G`    |Select to top/bottom   |
|`Ctrl-F`  |Page forward selection |
|`Ctrl-B`  |Page backward selection|
|`y`       |Yank selection         |
|`d,x`     |Delete selection       |
|`c`       |Change selection       |
|`o`       |To the other end       |
|`>,<`     |Indent, unindent the lines|
|`gc`      |Comment the lines      |
|`:`       |A command for its lines: `:w NAME` writes them to a file, `:s/a/b/g`, `:d`|
|`Ctrl-]`  |code, with the selection|
|`Ctrl-C`  |Copy to system clipboard|
|`Esc`     |Exit visual mode       |

### Window Management

|Key       |Action          |
|----------|----------------|
|`Ctrl-W s`|Split horizontal|
|`Ctrl-W v`|Split vertical  |
|`Ctrl-W w`|Switch pane     |
|`Ctrl-W 1-9`|Jump to editor pane N|
|`Ctrl-W r` / `k`|Jump to code / Kami|
|`Ctrl-W + - < >`|Resize       |
|`Ctrl-W c`|Close pane (`Ctrl-W !` discards unsaved changes)|

### File Explorer (箱 Kami)

|Key        |Action             |
|-----------|-------------------|
|`:kami`, `:ex`|Toggle explorer (`:e <dir>` opens it on a folder) |
|`j,k`      |Navigate files     |
|`h,l`      |Parent/open        |
|`g,G`      |Top/bottom of list |
|`.`        |Toggle hidden files|
|`r`        |Refresh            |
|`q,Esc`    |Close explorer     |

### Console

`:console` (or `:term`) opens a shell line under the runner's output, in the project dir. `enter` runs the line,
a paste stands there first, its line breaks as `↵`, and one `enter` runs all of it. `up`/`down` walk its history,
`ctrl-c` stops a command, `cd` moves it, `clear` and `exit` do what they say, `esc` goes back to the file. With
`console_sandbox=1` in your own rc (a project's rc may not set it) every line runs under `sandbox-exec` on macOS or
`bwrap` on Linux: writes only to the project and `$TMPDIR`, no network; with neither, it refuses rather than running
unsandboxed.

### Runner (bottom pane)

`:build`, `:test`, `:run <cmd>` stream a command's output into a bottom pane while you
keep editing. Lines that look like `file:line[:col]` are highlighted and jumpable,
so the compile/fix loop never leaves the editor.

|Key        |Action                                  |
|-----------|----------------------------------------|
|`j,k`      |Select line                             |
|`Enter`    |Jump to `file:line[:col]` under selection|
|`],[`      |Next / previous error line              |
|`a`        |Ask the agent to fix the selected error |
|`r`        |Rerun                                   |
|`q`        |Stop if running, close otherwise        |

### Code inside edit

`ctrl-]` from a file, in any key mode, opens code beside it and puts you in its input with what
you selected (vim visual, an emacs or nano region), or with the file and line you are on. Its name
shows over the input, and it goes with your next message, once; backspace on an empty line drops
it. `ctrl-]` again goes back to the file.

Open the files code is working on and watch them change as it writes. Each change is merged into
the buffer line by line, so what you are typing elsewhere in the same file stays, and your cursor
and view stay on the text they were on. The rows code wrote are marked in the gutter until you
edit them (`]c` and `[c` hop between them in vim), and one `u` takes code's change back. Where
code and you changed the same lines, yours are kept and the message line says so: `:e!` takes
code's file, `:w!` keeps yours.

|Key        |Action                              |
|-----------|------------------------------------|
|`Ctrl-]`   |Into code from a file, and back     |
|`]c` `[c`  |Next, previous of code's changes (vim)|
|`:code`    |Toggle the pane (`:ai` and `:rei` still work)|
|`i`        |Enter prompt mode                   |
|`Enter`    |In INSERT: newline. In NORMAL: send; while a turn runs, it waits for the turn to end|
|`Ctrl-T`   |While a turn runs: put the line into it, read after its current step|
|`:` `/`    |hako's commands, as a menu; `up`/`down` pick, `tab` completes, `enter` runs, `esc` closes it|
|`Esc`      |Back to NORMAL                      |
|`v`        |Visual select (copy-only in history)|
|`j,k`      |Navigate history                    |
|`Ctrl-W w` |Switch pane                         |
|`Ctrl-C`   |While a turn runs: stop it (`C-g` too with emacs keys). With none running: close the panel|
|`:q`       |Close panel                         |

### Pane commands (editor-owned: the `:` line, not sent to the agent)

|Command           |Action                                                        |
|------------------|--------------------------------------------------------------|
|`:auto` / `:noauto`|Skip / restore per-tool permission prompts for the session   |
|`:install-agent`  |Install the hako agent in place when none is found, then connect (code's input takes it too)|
|`:update-agent`   |Self-update the agent (`hako --update`) and relaunch it        |
|`:clear`          |Wipe visible history · `:w` saves the chat to `ai_chat.txt`   |

When the agent asks to write a file or run a command, the pane prompts inline:
`● write_file  foo.c` then `[y] once  [n] no  [a] always`. `:auto` skips the prompts. While you are
writing a message there your letters are the message's: `esc`, then `y`, `n` or `a`. While you are in a
file the message line says `code asks: ctrl-] answers`.

### Agent commands (inside the prompt, forwarded to hako)

Anything starting with `:` or `/` that the pane does not own goes to the agent as a
command, not to the model: `:model`, `:provider`, `:sessions`, `:theme`, `:login`,
`:skill install`, `:use`, `:usage`, `:help` and the rest. Bare `:model` / `:provider` /
`:sessions` open the editor's own picker; enter picks, esc cancels. The full list is in
the [hako-code README](https://github.com/mithraeums/hako-code#commands-inside-prompt).

**Tools** (once the project is trusted with `:trust`): the agent's (`read_file`, `list_dir`, `grep`, `glob`, `write_file`, `edit_file`, `edit_lines`, `run_shell`, `web_fetch`), each behind the `[y]/[n]/[a]` prompt above, with the output shown in the pane.

**Pane control** (any focused pane): `:q code` / `:q kami` (also `:close <name>`) closes the named side panel.

<p align="center"><sub><b>—— IV ——</b></sub></p>

## Configuration

one rc for every tool in the suite. hake reads, in order:
- the first that exists of `$HAKORC`, `~/.hakorc`, `${XDG_CONFIG_HOME:-~/.config}/hako/hakorc` (writes go there)
- `./.hakorc`, on top: a project's own settings. it may not set what runs a command or reaches the network (`ai_endpoint`, `ai_api_key`, `ai_auto_approve`, `editor`, `console_sandbox`, `*_cmd` except `build_cmd`, `test_cmd`, `run_cmd`); hake says so once when it skips one

`edit.` before a key makes it hake's alone and beats the plain key; `code.` and `studio.` keys are the other tools'.
`:theme` and `:config key=value` change the one line that holds the key and keep the rest of the file;
`:config` opens the rc; `:set key=value` lasts for the session.

```
# ~/.hakorc
theme=terminal           # the default: your profile's colors
edit.theme=gruvbox       # hake only
term_bg=dark             # the ground under a theme on your terminal's colors, for the band under your lines (or light, #rrggbb)
edit.keys=vim            # or emacs, nano
show_line_numbers=1      # 2: relative
status_line=1            # 0 never, 1 with more than one pane, 2 always
word_wrap=1
tab_stop=8
mouse=1
auto_pairs=1             # ( [ { and quotes close themselves (off by default)
build_cmd=make           # :build; test_cmd, run_cmd too
console_sandbox=1        # :console in a sandbox

theme.mine.base=nord     # a theme of your own: #rrggbb, ansi0-15 or default
theme.mine.bg=default
theme.mine.comment=#7a7a7a
```

slots: `bg fg comment keyword type string number line_number status_bg status_fg visual_bg visual_fg accent err`.
the old `theme_bg=R,G,B` keys still work on top of the active theme. the agent's keys (`ai_provider`, `ai_model` ...)
live in the same file; keys are better kept out of it: `:login <provider>` in the code pane stores them in `~/.hako/credentials`.

<p align="center"><sub><b>—— V ——</b></sub></p>

## Supported Languages

hake colors 45 file types (`hake --hl-dump <file>` shows what it sees):

**Systems**: C, C++, Rust, Go, Zig, Assembly  
**Scripting**: Python, Ruby, Perl, Lua, Shell, PHP  
**Web**: JavaScript, TypeScript, CSS, SCSS  
**JVM**: Java, Kotlin, Scala, Clojure  
**Functional**: Haskell, OCaml, F#, Elixir  
**Modern**: Swift, Dart, Julia, Nim  
**Writing**: Markdown (with fenced code in its own language), HTML, XML  
**Config**: YAML, TOML, INI, JSON, Dockerfile, Makefile, diff, `.hakorc`

<p align="center"><sub><b>—— VI ——</b></sub></p>

## Change Log

### Latest: v0.2.5
- **A paste goes where you are typing.** In every key mode: into the file, the `:` line, a search, code's line, the console. From a prompt it went into the file behind, and from code's line and the console nowhere.
- **Whole, at once, and nothing in it runs.** However long it is. It stands there until you press enter, and one `u` takes it back. With vim keys it lands where Vim puts it.
- **A question waits for you.** The letters of a message you are writing no longer answer hako's `allow?`, and its menus no longer open over the file you are typing in: the message line says code asks.
- **No hako there, or one that ended.** A command in code's line froze the editor on a computer without hako, `:install-agent` too. It installs it now, and a hako that ended starts again with your next line.
- **`esc` as in Vim.** The cursor ends on the last letter typed.

Earlier versions, and the full detail → [CHANGELOG.md](./CHANGELOG.md).

<p align="center"><sub><b>—— VII ——</b></sub></p>

## Contributing
If you share the belief that simplicity empowers creativity, feel free to contribute.

### Contribution is welcome in the form of:
- Forking this repo
- Submitting a Pull Request
- Bug reports and feature requests

Please ensure your code follows the existing style. I realize the single file is a personal choice, though if you choose to assist, I have divided the code.<br>

The file is divided into sections marked `/*** name ***/`: includes, defines, structs,
syntax, terminal, the cell grid, panes, rows, cursor, undo, search, file i/o, drawing, input,
key modes, popups, explorer, runner, the code pane, the agent pipe client, init, main. `grep -n '^/\*\*\*' hake.c`
lists them with line numbers.

### Thank you for your attention.
This project started out of curiosity and a simple C text editor tutorial. If you hit any issues, feel free to open an issue on GitHub.
Pull requests, suggestions, or even thoughtful discussions are welcome.

<p align="center"><sub><a href="LICENSE">— SEE LICENSE —</a> &nbsp;·&nbsp; GPL-3.0</sub></p>

<p align="center"><sub><em>— deus sol invictus mithras —</em></sub></p>

