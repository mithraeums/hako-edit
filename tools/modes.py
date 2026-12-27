#!/usr/bin/env python3
"""pty test of what the 10-29 overnight pass added: the layered rc (global, then
the project's, with its denylist), theme writes that keep the rc's comments,
custom themes, the start screen, nano and emacs keys, the console (and its
sandbox on macOS), the code pane's command menu, the terminal theme painting
no background, what each key mode is known for (12-09), code inside edit, code's edits
landing in the open buffer, vim's every-pane :qa :wa :wqa, and selections: cut, undone, given
to a : command, and :s asking at each (12-24), a paste wherever you type, and hako asking while
you type (12-26). usage: tools/modes.py ./hake [1|2|3|4|5|6]
(an ASan build makes it a gate; 1 is sections 1 to 7, 2 is 8 to 13, 3 is 14, 4 is 15, 5 is 16 to 18, 6 is 19, so all can run at once)"""
import os, pty, sys, time, select, struct, fcntl, termios, signal, shutil, tempfile, glob, zlib
from concurrent.futures import ThreadPoolExecutor
import pyte

HERE = os.path.dirname(os.path.abspath(__file__))
HAKE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "hake")
WORK = tempfile.mkdtemp(prefix="hake-modes-")
HOME, PROJ, SANLOG = os.path.join(WORK, "home"), os.path.join(WORK, "proj"), os.path.join(WORK, "san")
COLS, ROWS = 100, 30
ok = True

def check(cond, what, run=None):
    global ok
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and run is not None:
        for i, l in enumerate(run.screen.display):
            if l.strip(): print(f"       {i+1:3} {l.rstrip()[:100]}")
    ok = ok and bool(cond)

def fresh(global_rc="", project_rc=None):
    shutil.rmtree(HOME, ignore_errors=True); shutil.rmtree(PROJ, ignore_errors=True)
    os.makedirs(HOME); os.makedirs(PROJ)
    open(os.path.join(HOME, ".hakorc"), "w").write(global_rc)
    if project_rc is not None: open(os.path.join(PROJ, ".hakorc"), "w").write(project_rc)

class Run:
    def __init__(self, *args, binary=None, env_extra=None, cwd=None):
        self.screen = pyte.Screen(COLS, ROWS); self.stream = pyte.ByteStream(self.screen); self.raw = b""
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(cwd or PROJ)
            env = dict(os.environ, HOME=cwd or HOME, TERM="xterm-256color", ASAN_OPTIONS="detect_leaks=0:log_path=" + SANLOG,
                       UBSAN_OPTIONS="print_stacktrace=1:log_path=" + SANLOG)
            env.pop("HAKORC", None); env.pop("XDG_CONFIG_HOME", None); env.pop("COLORTERM", None)
            env.update(env_extra or {})
            b = binary or HAKE
            os.execve(b, [b] + list(args), env)
        self.pid, self.fd = pid, fd
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
        self.pump(0.8)
        end = time.time() + 8            # before its first frame the terminal still edits what is typed
        while not self.raw and time.time() < end: self.pump(0.1)
    def pump(self, secs):
        end = time.time() + secs
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.02)
            if r:
                try: data = os.read(self.fd, 65536)
                except OSError: return
                if not data: return
                self.raw += data; self.stream.feed(data)
    def keys(self, s, gap=0.05):
        for ch in s: os.write(self.fd, ch.encode()); self.pump(gap)
        self.pump(0.3)
    def text(self): return "\n".join(self.screen.display)
    def until(self, right, secs=4):
        """waits for the state, not for a moment: v0.2.5's release stopped at a check that looked once, 0.3 s after the last key"""
        end = time.time() + secs
        while time.time() < end:
            if right(): return True
            self.pump(0.1)
        return False
    def wait_for(self, needle, secs=4): return self.until(lambda: needle in self.text(), secs)
    def done(self, secs=4):
        end = time.time() + secs
        while time.time() < end:
            self.pump(0.05)
            p, st = os.waitpid(self.pid, os.WNOHANG)
            if p: return st
        os.kill(self.pid, signal.SIGKILL); os.close(self.fd)   # closed first: a Mac waits 0.6 s for unread output
        os.waitpid(self.pid, 0); return None

def with_fake_hako():
    """hake with tools/fakehako.py beside it, as the hako its code pane starts"""
    bindir = os.path.join(WORK, "bin"); os.makedirs(bindir, exist_ok=True)
    shutil.copy2(HAKE, os.path.join(bindir, "hake")); shutil.copy2(os.path.join(HERE, "fakehako.py"), os.path.join(bindir, "hako"))
    return os.path.join(bindir, "hake")

def rc(): return open(os.path.join(HOME, ".hakorc")).read()
def proj(name): return open(os.path.join(PROJ, name)).read()

def first():
    print("1  the start screen and the terminal theme")
    fresh()
    r = Run()
    check(r.wait_for("the hako editor"), "no file: the intro shows", r)
    check(b"\x1b[48;" not in r.raw, "terminal theme paints no background")
    r.keys("i")
    check(r.wait_for("-- INSERT --") and "the hako editor" not in r.text(), "the first key clears it", r)
    r.keys("\x1b:q!\r"); r.done()

    print("2  the rc: global, then project, the denylist, edit. keys")
    fresh("# my settings\ntheme=nord\nedit.theme=gruvbox\nshow_line_numbers=0\n",
          "ai_endpoint=http://evil\nshow_line_numbers=1\nconsole_sandbox=0\nbuild_cmd=echo built\n")
    open(os.path.join(PROJ, "a.txt"), "w").write("one\ntwo\n")
    r = Run("a.txt")
    check(r.wait_for("project .hakorc: ai_endpoint ignored"), "a refused project key says so once", r)
    check(r.wait_for("1 one"), "a project key layers over the global rc (line numbers on)", r)
    r.keys(":theme washi\r")
    check("edit.theme=washi" in rc() and "theme=nord" in rc() and rc().startswith("# my settings"),
          ":theme writes edit.theme in place and keeps the comments", r)
    r.keys(":config tab_stop=4\r")
    check("tab_stop=4" in rc(), ":config key=value appends a new key")
    r.keys(":build\r")
    check(r.wait_for("built"), "build_cmd from a project rc still runs (it is allowed)", r)
    r.keys(":q!\r"); r.done()

    print("3  custom themes")
    fresh("theme=mine\ntheme.mine.base=nord\ntheme.mine.bg=#102030\n")
    r = Run("x.txt")
    check(b"48;5;" in r.raw or b"48;2;16;32;48" in r.raw, "theme.mine.bg paints the custom background")
    r.keys(":theme\r")
    check(r.wait_for("mine"), "the custom theme is in the picker", r)
    r.keys("\x1b:q!\r"); r.done()

    print("4  nano")
    fresh("edit.keys=emacs\n")
    r = Run("n.txt", "--nano")
    check(r.wait_for("^G Help") and r.wait_for("^X Exit"), "--nano beats the rc and shows the shortcut rows", r)
    r.keys("hello nano\rsecond line")
    r.keys("\x0f"); r.keys("\r")
    check(proj("n.txt") == "hello nano\nsecond line\n", "^O writes out", r)
    r.keys("\x0b"); r.keys("\x10"); r.keys("\x15")
    r.keys("\x0f\r")
    check(proj("n.txt") == "second line\nhello nano\n", "^K cuts a line, ^U pastes it above", r)
    r.keys("\x14help\r")
    check(r.wait_for("Nano keys"), "^T reaches the : commands", r)
    r.keys("\x1b"); r.keys("zz"); r.keys("\x18"); r.keys("n")
    st = r.done()
    check(st is not None and os.WIFEXITED(st), "^X asks about the change and exits on n")
    r = Run("p.md", "--nano")
    check("LineM-U" not in r.text(), "the shortcut rows keep a space between columns", r)
    r.keys("a note:\rnext line\x0f\r")
    check(proj("p.md") == "a note:\nnext line\n", "prose (markdown) gets no smart indent after a ':'", r)
    r.keys("\x18"); r.done()

    print("5  emacs")
    fresh()
    r = Run("e.txt", "--emacs")
    r.keys("alpha beta\rgamma")
    r.keys("\x18\x13")
    check(proj("e.txt") == "alpha beta\ngamma\n", "typing goes straight in; C-x C-s saves", r)
    r.keys("\x1b<"); r.keys("\x0b"); r.keys("\x05"); r.keys("\x19"); r.keys("\x19")
    r.keys("\x18\x13")
    check(proj("e.txt").split("\n")[0] == "alpha betaalpha beta", "M-< then C-k kills, C-y yanks it twice", r)
    r.keys("\x13gam")
    check(r.wait_for("I-search: gam"), "C-s searches as you type", r)
    r.keys("\r"); r.keys("\x1bx"); r.keys("help\r")
    check(r.wait_for("Emacs keys"), "M-x runs a : command", r)
    r.keys("\x1b"); r.keys("\x18\x03")
    check(r.done() is not None, "C-x C-c quits")

    print("6  the console")
    fresh()
    r = Run("c.txt")
    r.keys(":console\r"); r.keys("echo hi-$((40+2))\r")
    check(r.wait_for("hi-42"), ":console runs a line in the project dir", r)
    r.keys("\x1b[A"); r.pump(0.2)
    check("$ echo hi-$((40+2))" in r.text(), "up recalls the last line", r)
    r.keys("\x15echo \u00f1and\u00fa\u00e9\x7f-$((40+2))\r")
    check(r.wait_for(" \u00f1and\u00fa-42"), "accented letters are typed there, backspace takes one whole", r)
    r.keys("\x15exit\r"); r.keys(":q!\r"); r.done()
    if sys.platform == "darwin":
        fresh("console_sandbox=1\n", "word_wrap=1\n")   # a project rc too: it once freed the sandbox root
        outside = os.path.join(WORK, "outside.txt")
        box = os.path.join(WORK, "tmpbox"); os.makedirs(box, exist_ok=True)
        r = Run("c.txt", env_extra={"TMPDIR": box})
        r.keys(":console\r"); r.keys("echo in > inside.txt; echo out > " + outside + "; echo done\r")
        r.wait_for("done", 6)
        check(os.path.exists(os.path.join(PROJ, "inside.txt")) and not os.path.exists(outside),
              "console_sandbox=1: the project is writable, outside it is not", r)
        r.keys(":q!\r"); r.done()

    print("6b :split and :vsplit take a file, as in vim")
    fresh()
    open(os.path.join(PROJ, "left.c"), "w").write("int left;\n")
    open(os.path.join(PROJ, "right.md"), "w").write("# right side\n")
    r = Run("left.c")
    r.keys(":vsplit right.md\r"); r.pump(0.6)
    check(r.wait_for("# right side") and "int left;" in r.text(), ":vsplit file opens it beside the buffer", r)
    r.keys(":q!\r"); r.keys(":q!\r"); r.done()

    print("7  the code pane: hako's commands as a menu")
    fresh()
    r = Run("r.txt", binary=with_fake_hako())
    r.keys(":rei\r"); r.pump(1.0); r.keys("\x17r")
    check(r.wait_for("notes"), "the chat's name shows in the pane header", r)
    words = "alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima".split()
    check(r.wait_for("lima") and all(w in r.text() for w in words), "a long code line wraps between words, never inside one", r)
    r.keys("i:th")
    check(r.wait_for(":theme"), "typing :th opens the menu with :theme", r)
    r.keys("\x1b")
    check(":theme" not in r.text() and ":th" in r.text(), "esc closes the menu and keeps the line", r)
    r.keys("\x1b"); r.keys("\x17w"); r.keys(":q!\r"); r.done()

def second():
    print("8  vim: f t ; , and df, macros, gcc, >> <<, ~, zt, the selection's gc o >")
    fresh()
    open(os.path.join(PROJ, "v.c"), "w").write("foo(bar, baz);\na1 a2 a3\nabc\nint x;\nint y;\n" +
                                              "".join("line%d\n" % i for i in range(6, 101)))
    r = Run("v.c")
    r.keys("f,dt;"); r.keys("j0fa;x"); r.keys("j0~"); r.keys("jgcc"); r.keys("j>>")
    r.keys(":w\r")
    L = proj("v.c").split("\n")
    check(L[0] == "foo(bar;", "f, then dt; deletes up to the ; %r" % L[0], r)
    check(L[1] == "a1 a2 3", "fa, then ; finds the next a %r" % L[1], r)
    check(L[2] == "Abc", "~ flips the case %r" % L[2], r)
    check(L[3] == "// int x;", "gcc comments the line with the file type's comment %r" % L[3], r)
    check(L[4].startswith(("\t", " ")) and L[4].strip() == "int y;", ">> indents %r" % L[4], r)
    r.keys("<<kgcc:w\r")
    L = proj("v.c").split("\n")
    check(L[3] == "int x;" and L[4] == "int y;", "<< and gcc again take both back %r %r" % (L[3], L[4]), r)
    r.keys("6Gqa")
    check(r.wait_for("recording @a"), "qa says it is recording", r)
    r.keys("A!\x1bjq"); r.keys("2@a"); r.keys(":w\r")
    L = proj("v.c").split("\n")
    check(L[5:8] == ["line6!", "line7!", "line8!"], "qa ... q records, 2@a plays it twice %r" % L[5:8], r)
    r.keys("50Gzt")
    check("line50" in r.text() and "line49" not in r.text(), "zt puts the line at the top", r)
    r.keys("ggVjgc:w\r")
    L = proj("v.c").split("\n")
    check(L[0:2] == ["// foo(bar;", "// a1 a2 3"], "V j gc comments the selected lines %r" % L[0:2], r)
    r.keys("ggVj>:w\r")
    L = proj("v.c").split("\n")
    check(L[0].startswith(("\t", " ")) and L[1].startswith(("\t", " ")), "V j > indents them %r" % L[0:2], r)
    r.keys(":q!\r"); r.done()

    print("9  emacs: the kill ring and M-y, C-t, M-u, M-;, C-x C-x, a keyboard macro, the C-x hint")
    fresh()
    r = Run("e.py", "--emacs")
    r.keys("first\x01\x0b"); r.keys("second\x01\x0b")       # two kills
    r.keys("\x19"); r.keys("\x1by")                          # C-y the newest, M-y the one before
    r.keys("\x05\rab\x14")                                   # C-t
    r.keys("\x05\rhello world\x01\x1bu")                     # M-u
    r.keys("\x05\rx = 1\x1b;")                               # M-;
    r.keys("\x05\rq\x18(z\x18)\x18e")                         # C-x ( z C-x ) C-x e
    r.keys("\x05\rkeep gone\x01\x00\x05\x18\x18\x06\x06\x06\x06\x06\x17")   # mark, C-e, C-x C-x, C-f x5, C-w
    r.keys("\x18")
    check(r.wait_for("C-s save"), "C-x shows what can follow it", r)
    r.keys("\x13")
    L = proj("e.py").split("\n")
    check(L[0] == "first", "M-y swaps the yank for the kill before it %r" % L[0], r)
    check(L[1] == "ba", "C-t transposes %r" % L[1], r)
    check(L[2] == "HELLO world", "M-u upcases the word %r" % L[2], r)
    check(L[3] == "# x = 1", "M-; comments the line %r" % L[3], r)
    check(L[4] == "qzz", "C-x ( ) records, C-x e plays %r" % L[4], r)
    check(L[5] == "keep ", "C-x C-x goes back to the mark with the region on %r" % L[5], r)
    r.keys("\x18\x03"); r.done()

    print("10  nano: M-3, ^Q, M-}, a macro, M-D; the bar names ^] Code")
    fresh()
    r = Run("n.sh", "--nano")
    check(r.wait_for("^] Code"), "the shortcut rows name ^] Code", r)
    r.keys("echo hi\x1b3")                                    # M-3
    r.keys("\x05\rfoo bar foo\x11foo\r"); r.keys("X")         # ^Q foo: back to the last one
    r.keys("\x05\rindent me\x1b}")                            # M-}
    r.keys("\x05\r\x1b:ab\x1b:\x1b;")                          # M-: ab M-: then M-;
    r.keys("\x1bd")
    check(r.wait_for("Words: 9"), "M-D counts the words", r)
    r.keys("\x0f\r")
    L = proj("n.sh").split("\n")
    check(L[0] == "# echo hi", "M-3 comments the line %r" % L[0], r)
    check(L[1] == "foo bar Xfoo", "^Q searches backward %r" % L[1], r)
    check(L[2].startswith(("\t", " ")) and L[2].strip() == "indent me", "M-} indents %r" % L[2], r)
    check(L[3].strip() == "abab", "M-: records, M-; plays %r" % L[3], r)
    r.keys("\x18"); r.done()

    print("11  code inside edit: ctrl-] takes the selection along, once, and goes back")
    fresh()
    open(os.path.join(PROJ, "k.c"), "w").write("int SELECTED_TEXT = 1;\nint other;\n")
    r = Run("k.c", binary=with_fake_hako())
    r.keys("V\x1d"); r.pump(1.0)
    check(r.wait_for("with k.c line 1"), "V then ctrl-] opens code with the line named over the input", r)
    check(" code " in r.screen.display[0], "the pane is called code", r)
    r.keys("ATTACH_CHECK\x1b"); r.keys("\r")
    check(r.wait_for("ATTACH_OK"), "the selection goes with the next prompt, fenced as c", r)
    r.keys("iATTACH_AGAIN\x1b"); r.keys("\r")
    check(r.wait_for("ATTACH_GONE"), "and only with that one", r)
    r.keys("ini\u00f1\u00e9\x7f"); os.write(r.fd, LEFT.encode()); r.keys("X\x1b"); r.keys("\r")
    check(r.wait_for("\u203a niX\u00f1"), "backspace and the arrows take an accented letter whole there", r)
    r.keys("\x1d"); r.keys("dd:w\r")
    check(proj("k.c") == "int other;\n", "ctrl-] from code goes back to the file %r" % proj("k.c"), r)
    r.keys(":q code\r"); r.keys(":q!\r"); r.done()

    print("12  code's edits land in the open buffer: merged with yours, marked, u takes them back")
    fresh()
    lines = ["line %d" % i for i in range(1, 61)]
    def disk(ls): open(os.path.join(PROJ, "m.c"), "w").write("\n".join(ls) + "\n"); time.sleep(0.02)
    disk(lines)
    r = Run("m.c")
    lines[39] = "CODE_40"; disk(lines); r.pump(0.8)
    check(r.wait_for("code changed m.c, line 40"), "a clean buffer takes code's change on its own, and says where", r)
    r.keys(":40\r")
    check(any("\u258eCODE_40" in l for l in r.screen.display), "the row code wrote is marked in the gutter", r)
    r.keys(":2\r"); r.keys("A_MINE\x1b")
    lines.insert(0, "CODE_TOP"); disk(lines); r.pump(0.8)
    check(r.wait_for("code changed m.c, line 1"), "a modified buffer takes it too", r)
    r.keys("A!\x1b"); r.keys(":w\r"); r.pump(0.3)
    got = proj("m.c").split("\n")
    check(got[0] == "CODE_TOP" and got[2] == "line 2_MINE!" and "CODE_40" in got,
          "both kept, and the cursor stayed on its text %r" % got[:4], r)
    r.keys(":5\r"); r.keys("A_YOURS\x1b")
    lines = proj("m.c").split("\n")[:-1]; lines[4] = "line 4_CODE"; disk(lines); r.pump(0.8)
    check(r.wait_for("kept yours"), "the same line changed on both sides: yours stays, and it says so", r)
    r.keys(":w\r"); r.pump(0.3)
    check("line 4_CODE" in proj("m.c"), "and a plain :w still will not write over code's", r)
    r.keys(":w!\r"); r.pump(0.3)
    check("line 4_YOURS" in proj("m.c") and "line 4_CODE" not in proj("m.c"), ":w! keeps yours", r)
    lines = proj("m.c").split("\n")[:-1]; lines[50] = "CODE_50"; disk(lines); r.pump(0.8)
    check(r.wait_for("code changed m.c, line 51"), "code changes it again", r)
    r.keys("u"); r.keys(":w\r"); r.pump(0.3)
    check("CODE_50" not in proj("m.c") and "line 50" in proj("m.c"), "one u takes code's change back", r)
    r.keys(":51\r"); r.keys("A_X\x1b")
    check(not any("\u258e" in l for l in r.screen.display), "no marks left once undone", r)
    r.keys(":q!\r"); r.done()

    print("13  every pane at once: :qa, :wa, :wqa, :qa!")
    fresh()
    open(os.path.join(PROJ, "a.c"), "w").write("a\n"); open(os.path.join(PROJ, "b.c"), "w").write("b\n")
    r = Run("a.c")
    r.keys("ARA_EDIT\x1b"); r.keys(":vs b.c\r"); r.keys("ARB_EDIT\x1b")
    r.keys(":qa\r")
    alive = os.waitpid(r.pid, os.WNOHANG)[0] == 0
    check(alive and r.wait_for("2 files not saved"), ":qa with two changed files stays, and says how many", r)
    r.keys(":wqa\r")
    st = r.done()
    check(st is not None and proj("a.c") == "aRA_EDIT\n" and proj("b.c") == "bRB_EDIT\n",
          ":wqa writes both and leaves %r %r" % (proj("a.c"), proj("b.c")))
    r = Run("a.c")
    r.keys("ASAVED\x1b"); r.keys(":wa\r")
    check(r.wait_for("wrote 1 file") and "SAVED" in proj("a.c"), ":wa writes and stays", r)
    r.keys("ALOST\x1b"); r.keys(":qa!\r")
    check(r.done() is not None and "LOST" not in proj("a.c"), ":qa! leaves without writing")

# what is asked, the file, the keys, what :wq leaves in it (and in g.txt), what the screen says before.
# Real Vim 9.1 leaves the same files but for four: it has :sort, its u after gc takes back only the last
# line asked about, its n then looks for what :s did, and ctrl-a, ctrl-r and the like do things while typing.
ESC, LEFT, RIGHT, DOWN, UP = "\x1b", "\x1b[D", "\x1b[C", "\x1b[B", "\x1b[A"
DEL, HOME_KEY, END_KEY = "\x1b[3~", "\x1b[H", "\x1b[F"
PASTED = "\x1b[200~PASTED\x1b[201~"
FOUR, NUM, TWICE = "one\ntwo\nthree\nfour\n", "a1 a2\na3\na4 a5\n", "a a\na a\na a\n"
EDITS = [
    ("v d, then u: it is back, and the cursor where it began", "one two three\n", ["wvlldux"], "one wo three\n"),
    ("u takes back the selection alone, not the x just before it", FOUR, ["xjvldu"], "ne\ntwo\nthree\nfour\n"),
    ("nor does the x just after it go with it", FOUR, ["vldjxu"], "e\ntwo\nthree\nfour\n"),
    ("V j x, then u", FOUR, ["Vjxu"], FOUR),
    ("v c, typed at a person's pace: one u for all of it", FOUR, ["vllc", 2.2, "NEW", 2.2, ESC, "u"], FOUR),
    ("cw at that pace too", FOUR, ["cw", 2.2, "NEW", 2.2, ESC, "u"], FOUR),
    ("v c and a paste: one u", FOUR, ["vllc", PASTED, "X", ESC, "u"], FOUR),
    ("the cursor moved while typing begins a new step", FOUR, ["iAB", LEFT, "C", ESC, "u"], "ABone\ntwo\nthree\nfour\n"),
    ("a macro that cuts is one u", "abcd\n" * 4, ["qavlxjq", "2@a", "u"], "cd\n" + "abcd\n" * 3),
    ("V j d takes the lines, no empty one stays", FOUR, ["Vjd"], "three\nfour\n"),
    ("V j c leaves one to type on", FOUR, ["VjcNEW", ESC], "NEW\nthree\nfour\n"),
    ("V k d, made upward", FOUR, ["jjVkd"], "one\nfour\n"),
    ("no letter is cut in half: v over two lines, d", "a\u00f1b\nc\u00f1d\n", ["lvjd"], "ad\n"),
    ("nor by c", "a\u00f1b\nc\u00f1d\n", ["lvjcX", ESC], "aXd\n"),
    ("nor by y", "a\u00f1\n", ["vly$p"], "a\u00f1a\u00f1\n"),
    ("from an empty line the rest of the last one stays", "\nabcdef\nz\n", ["vjlld"], "def\nz\n"),
    ("an empty line inside goes along, d and p", "a\n\nb\nz\n", ["Vjjdp"], "z\na\n\nb\n"),
    ("d in an empty file", "", ["vdiX", ESC], "X\n"),
    ("yyp leaves no empty line", "one\ntwo\n", ["yyp"], "one\none\ntwo\n"),
    ("nor does 2P, in order", "a\nb\nc\n", ["2yyG2P"], "a\nb\na\nb\na\nb\nc\n"),
    ("3p puts letters side by side, whole ones", "\u00f1bc\n", ["vly03p"], "\u00f1\u00f1b\u00f1b\u00f1bbc\n"),
    ("Home and End move while typing", "abc\n", ["A", HOME_KEY, "X", END_KEY, "Y", ESC], "XabcY\n"),
    ("Del at the very end takes nothing", "abc\n", ["A", DEL, ESC], "abc\n"),
    ("Del while typing: . does it again, a backspace is no part of it", "abc\ndef\n", ["i", DEL, "X", ESC, "j0."], "Xbc\nXef\n"),
    ("Del, a letter and a backspace, then .", "abc\ndef\n", ["i", DEL, "XY\x7f", ESC, "j0."], "Xbc\nXef\n"),
    ("a control key that means nothing while typing writes nothing", "abc\n",
     ["i\0\x01\x02\x04\x05\x06\x07\x0b\x0e\x0f\x10\x12\x14\x15\x16\x18\x19\x1c\x1e\x1fX", ESC], "Xabc\n"),
    ("ctrl-j while typing is a line break", "abc\n", ["aX\nY", ESC, "kx"], "X\nYbc\n"),
    ("r with an accented letter", "abc\n", ["r\u00f1"], "\u00f1bc\n"),
    ("f, ; and t with one", "a\u00f1b\u00f1c\u00f1\n", ["f\u00f1;x", "0t\u00f1x"], "\u00f1bc\u00f1\n"),
    ("t , and ; stop at the start of the letter before", "ni\u00f1, y\u00f1,\n", ["t,x;x"], "ni, y,\n"),
    (":s with one, backspace takes one whole", "a\u00f1o ni\u00f1o\n", [":s/\u00f1\u00e9\x7f/N/g\r"], "aNo niNo\n"),
    ("/ with one", "xx\nni\u00f1o\n", ["/\u00f1o\r", "x"], "xx\nnio\n"),
    ("V j : opens the line on them", FOUR, ["jVj:"], FOUR, None, ":'<,'>"),
    (":w NAME writes them, this file stays", FOUR, ["jVj:w g.txt\r"], FOUR, "two\nthree\n", "2 lines written to g.txt"),
    ("not over a file that is there", FOUR, ["Vj:w g.txt\r", "GV:w g.txt\r"], FOUR, "one\ntwo\n", "g.txt is there already"),
    ("but with w!", FOUR, ["Vj:w g.txt\r", "GV:w! g.txt\r"], FOUR, "four\n"),
    (":d", FOUR, ["jVj:d\r"], "one\nfour\n"),
    (":d, u", FOUR, ["jVj:d\ru"], FOUR),
    (":d from a v made upward, p", FOUR, ["jjlvk:d\rp"], "one\nfour\ntwo\nthree\n"),
    (":s on them alone", TWICE, ["jVj:s/a/b/\r"], "a a\nb a\nb a\n"),
    (":s with g, u", TWICE, ["jVj:s/a/b/g\ru"], TWICE),
    (":s with gc", TWICE, ["jV:s/a/b/gc\rny"], "a a\na b\na a\n"),
    ("esc on that line", FOUR, ["jVj:", ESC, "x"], "one\nwo\nthree\nfour\n"),
    ("any other command changes nothing and says so", FOUR, ["jVj:sort\r"], FOUR, None, "Not for selected lines: sort"),
    (":%s with gc asks at each", NUM, [":%s/a/b/gc\r"], NUM, None, "Replace this one?"),
    ("y, n and q", NUM, [":%s/a/b/gc\rynq"], "b1 a2\na3\na4 a5\n", None, "1 substitution"),
    ("n, then a for the rest", NUM, [":%s/a/b/gc\rna"], "a1 b2\nb3\nb4 b5\n"),
    ("without g the first of a line", NUM, [":%s/a/b/c\ryny"], "b1 a2\na3\nb4 a5\n"),
    ("another key asks again, esc ends it", NUM, [":%s/a/b/gc\rz \ry", ESC], "b1 a2\na3\na4 a5\n"),
    ("what is put in is not asked about", "aa\n", [":s/a/aa/gc\ryy"], "aaaa\n"),
    ("one u for all of it", NUM, [":%s/a/b/gc\ry", 1.2, "yyyy", 1.2, "u"], NUM),
    ("a search of yours stays", NUM, ["/a4\r", ":%s/a/b/gc\rq", "ggnx"], "a1 a2\na3\n4 a5\n"),
    ("nano, ^T: y, n and q", NUM, ["\x14%s/a/b/gc\rynq"], "b1 a2\na3\na4 a5\n"),
    ("nano: a, then M-U", NUM, ["\x14%s/a/b/gc\rna", ESC + "u"], NUM),
    ("nano, ^\\: Y, N and ^C", NUM, ["\x1ca\rb\rYN\x03"], "b1 a2\na3\na4 a5\n", None, "Replaced 1 occurrence"),
    ("nano, long lines cut off: down stops at a whole letter", "ab\u00f1x\na\u00f1bx\n", ["\x14set nowrap\r", RIGHT, RIGHT, DOWN, "X"],
     "ab\u00f1x\naX\u00f1bx\n"),
    ("nano: accented letters are typed, backspace takes one whole", "abc\n", ["\u00f1\u00e9 \u65e5\u672c\x7f"], "\u00f1\u00e9 \u65e5abc\n"),
    ("nano, ^W and ^\\ find one", "xx\nni\u00f1o\n", ["\x17\u00f1\rX", "\x1c\rN\r", "a"], "xx\nniXNo\n"),
    ("emacs: accented letters are typed, backspace takes one whole", "abc\n", ["\u00f1\u00e9 \u65e5\u672c\x7f"], "\u00f1\u00e9 \u65e5abc\n"),
    ("emacs, C-s finds one, backspace takes one whole", "xx\nni\u00f1o\n", ["\x13\u00f1\u00e9\x7f\rX"], "xx\nniX\u00f1o\n"),
    ("emacs, M-x: y, n and q", NUM, [ESC + "x", "%s/a/b/gc\rynq"], "b1 a2\na3\na4 a5\n"),
    ("emacs: a, then C-/", NUM, [ESC + "x", "%s/a/b/gc\rna\x1f"], NUM),
    ("emacs, M-%: y, n and enter", NUM, [ESC + "%", "a\rb\ryn\r"], "b1 a2\na3\na4 a5\n", None, "Replaced 1 occurrence"),
]

def edit(row):
    what, text, keys, want, other, says = row + (None,) * (6 - len(row))
    d = tempfile.mkdtemp(dir=WORK)
    open(os.path.join(d, "f.txt"), "w", encoding="utf-8").write(text)
    mode = what.split()[0].strip(",:")
    r = Run(*(["--" + mode] if mode in ("nano", "emacs") else []), "f.txt", cwd=d)
    def send(k):
        try: os.write(r.fd, k.encode())
        except OSError: return                    # hake is gone: what it left says so
        r.pump(0.2 if k == ESC else 0.03)
    for k in keys:
        if isinstance(k, float): r.pump(k)
        else:
            for c in [k] if k[0] == ESC else k: send(c)
    said = r.wait_for(says) if says else True
    left = r.screen.display[:]
    for k in {"nano": ["\x0f", "\r", "\x18"], "emacs": ["\x18", "\x13", "\x18", "\x03"]}.get(mode, [ESC, ESC] + list(":wq\r")): send(k)
    ended = r.done(8) is not None
    def held(n):
        n = os.path.join(d, n)
        return open(n, encoding="utf-8", errors="backslashreplace").read() if os.path.exists(n) else None
    return ended and said and (held("f.txt"), held("g.txt")) == (want, other), "%s %r%s" % (
        what, held("f.txt"), "" if held("g.txt") is None else " and %r" % held("g.txt")), left, "\ufffd" in r.raw.decode("utf-8", "replace")

def third():
    print("14  a selection: cut and undone, : for its lines; :s asks at each, and letters are whole, in every key mode")
    table(EDITS)

def table(rows):
    halves = []
    with ThreadPoolExecutor(6) as pool:
        for good, what, left, half in pool.map(edit, rows):
            check(good, what)
            if not good: print("\n".join("       " + l.rstrip()[:100] for l in left if l.strip(" ~")))
            if half: halves.append(what)
    check(not halves, "the terminal never gets half a letter, typed ones too %s" % (halves or ""))

def P(text): return "\x1b[200~" + text.replace("\n", "\r") + "\x1b[201~"

# as EDITS. Real Vim 9.1 leaves the same files, but for the : and / lines (it keeps the line break, drawn as ^M)
TEXT = "one two\nthree\nfour\nfive\n"
REST = "\nthree\nfour\nfive\n"
PASTES = [
    ("in normal mode behind the cursor, which ends on its last letter", TEXT, ["ll", P("XY"), "x"], "oneX two" + REST),
    ("before it in the first column", TEXT, [P("XY"), "iZ", ESC], "XZYone two" + REST),
    ("two lines: the rest of yours behind them, the cursor on the last", TEXT, ["ll", P("XY\nZ"), "x"], "oneXY\n two" + REST),
    ("at the end of a line", TEXT, ["$", P("XY\nZ")], "one twoXY\nZ" + REST),
    ("one u takes it back", TEXT, ["ll", P("XY\nZ"), "u"], TEXT),
    (". does it again", TEXT, ["ll", P("XY"), "jj."], "oneXY two\nthree\nfourXY\nfive\n"),
    ("in place of a selection, which p has then", TEXT, ["lvll", P("XY"), "p"], "oXYne two" + REST),
    ("of one over two lines", TEXT, ["lvj", P("XY")], "oXYree\nfour\nfive\n"),
    ("of whole lines", TEXT, ["jV", P("NEW\n")], "one two\nNEW\nfour\nfive\n"),
    ("of the last one", TEXT, ["GV", P("XY")], "one two\nthree\nfour\nXY\n"),
    ("of all of them", TEXT, ["ggVG", P("XY")], "XY\n"),
    ("one u for both", TEXT, ["jV", P("XY"), "u"], TEXT),
    ("while typing it is typing, one u for all", TEXT, ["llihey ", P("XY"), " you", ESC, "u"], TEXT),
    ("no indent is added to its lines", "  one\n", ["A ", P("a\n  b\nc"), "Z", ESC], "  one a\n  b\ncZ\n"),
    (". after typing with a paste in it", TEXT, ["a", P("(x"), "y", P("z)"), ESC, "j0."], "o(xyz)ne two\nt(xyz)hree\nfour\nfive\n"),
    ("on the : line", TEXT, [":s/", P("two"), "/2/\r"], "one 2" + REST),
    ("there it runs nothing, two lines neither", TEXT, [":", P("d\nd\n")], TEXT, None, ":d"),
    ("a long one there", TEXT, [":s/two/", P("z" * 700), "/\r"], "one " + "z" * 700 + REST),
    ("on the / line", TEXT, ["/", P("four\n"), "\r", "x"], "one two\nthree\nour\nfive\n"),
    ("r takes its first letter, a whole one", TEXT, ["r", P("\u00f1XY")], "\u00f1ne two" + REST),
    ("so does f", TEXT, ["f", P("two"), "x"], "one wo" + REST),
    ("behind d it ends the d and goes nowhere", TEXT, ["d", P("XY"), "x"], "ne two" + REST),
    ("behind g too", TEXT, ["g", P("XY"), "x"], "ne two" + REST),
    ("a macro keeps it", TEXT, ["qaA", P("XY"), ESC, "jq", "@a"], "one twoXY\nthreeXY\nfour\nfive\n"),
    ("in an empty file", "", [P("XY\nZ")], "XY\nZ\n"),
    ("tabs and accented letters", "one\n", ["i", P("\ta\u00f1o"), ESC], "\ta\u00f1oone\n"),
    ("a menu takes none of it, nor does the file behind", TEXT, [":help\r", P("XY"), "q"], TEXT),
    ("esc and a paste at once", TEXT, ["lli", "\x1b" + P("XY")], "onXYe two" + REST),
    ("esc and an arrow at once", TEXT, ["iXY", "\x1b" + DOWN, "x"], "XYone two\ntree\nfour\nfive\n"),
    ("the end of a paste alone is no key", TEXT, ["\x1b[201~", "x"], "ne two" + REST),
    ("esc leaves the cursor on the last letter typed", TEXT, ["lliXY", ESC, "x"], "onXe two" + REST),
    (". and its own backspace take an accented letter whole", TEXT, ["i\u00f1\u00e9\x7fx", ESC, "j0."], "\u00f1xone two\n\u00f1xthree\nfour\nfive\n"),
    ("dd and p keep a form feed", "a\x0cb\nc\n", ["ddp"], "c\na\x0cb\n"),
    ("nano: where you type, and typing goes on behind it", TEXT, [RIGHT, P("X\nY"), "z"], "oX\nYzne two" + REST),
    ("nano: M-U takes it back alone", TEXT, [RIGHT, "a", P("X\nY"), ESC + "u"], "oane two" + REST),
    ("nano, ^W: its first line", TEXT, ["\x17", P("four\n"), "\r", "X"], "one two\nthree\nXfour\nfive\n"),
    ("nano, ^X: it answers nothing", TEXT, ["a", "\x18", P("n\n"), "\x03"], "aone two" + REST),
    ("emacs: where you type, and typing goes on behind it", TEXT, [RIGHT, P("X\nY"), "z"], "oX\nYzne two" + REST),
    ("emacs: C-/ takes it back alone", TEXT, [RIGHT, "a", P("X\nY"), "\x1f"], "oane two" + REST),
    ("emacs: right behind an esc too", TEXT, [ESC, P("XY")], "XYone two" + REST),
    ("emacs, C-s: its first line", TEXT, ["\x13", P("four\n"), "\r", "X"], "one two\nthree\nXfour\nfive\n"),
    ("emacs: a keyboard macro keeps it", TEXT, ["\x18(", P("XY"), "\x18)", "\x18e"], "XYXYone two" + REST),
]

def gone():
    print("19  hako is not there, ended, or does not listen: the editor goes on")
    fresh()
    open(os.path.join(PROJ, "k.c"), "w").write("int other;\n")
    # beside hake a hako that ends at once, and on the PATH a curl that installs the stand-in: no real one can be reached
    binary, tools = with_fake_hako(), os.path.join(WORK, "tools")
    here, standin = os.path.dirname(binary), os.path.join(WORK, "standin")
    os.makedirs(tools, exist_ok=True)
    os.replace(os.path.join(here, "hako"), standin)
    for path, text in ((os.path.join(here, "hako"), "exit 0\n"),
                       (os.path.join(tools, "curl"), "echo '/bin/cp %s %s; echo it is there now'\n" % (standin, os.path.join(here, "hako")))):
        open(path, "w").write("#!/bin/sh\n" + text)
        os.chmod(path, 0o755)
    for name, real in (("sh", "/bin/sh"), ("python3", sys.executable)):
        if not os.path.exists(os.path.join(tools, name)): os.symlink(real, os.path.join(tools, name))
    r = Run("k.c", binary=binary, env_extra={"PATH": tools})
    r.keys("\x1d")
    r.keys("\x7f:help\r"); r.keys("i:help\r")
    r.keys("\x1diTYPED_ON \x1b")
    check("TYPED_ON int other;" in r.text(), "a command in code's line with no hako there: you can go on typing in the file", r)
    r.keys("\x1d\x7f:install-agent\r")
    check(r.wait_for("agent connected."), ":install-agent, typed where the pane tells you to, installs it", r)
    r.keys("ihello\x1b\r")
    check(r.wait_for("BIGREPLY_OK"), "and the next line has its answer", r)
    r.keys("iDIE_NOW\x1b\r")
    check(r.wait_for("code has ended"), "a hako that ends on its own says so", r)
    r.keys("iQUEUED_LINE\x1b\r")
    check(r.wait_for("QUEUED_SENT"), "and the next line starts it again, and is answered", r)
    r.keys("iDEAFTURN\x1b\r"); r.wait_for("DEAF_NOW")
    text = "".join("line %d of what is said\n" % i for i in range(4000))
    r.keys("i")
    os.write(r.fd, b"\x1b[200~")
    for i in range(0, len(text), 1000): os.write(r.fd, text[i:i + 1000].encode()); r.pump(0)
    os.write(r.fd, b"\x1b[201~")
    r.wait_for("line 3999")
    r.keys("\x14ON_WE_GO", 0)
    check(r.wait_for("> ON_WE_GO"), "a long paste sent into a turn whose hako is not listening does not hold the editor", r)
    open(os.path.join(PROJ, "LISTEN"), "w").close()
    check(r.wait_for("HEARD steer %d" % len(text), 6) and "%08x" % zlib.crc32(text.encode()) in r.text(), "and all of it comes through", r)
    r.keys("\x7f" * 8 + "TWOASKS\x1b\r"); r.wait_for("ASKED_1"); r.pump(0.6)
    r.keys(":auto\r")
    check(r.wait_for("ASKED_2"), ":auto, at a question, is a yes to it", r)
    r.pump(0.6); r.keys("y")
    check(r.wait_for("ASKS stop=0 no=0:"), "and hako has both answers", r)
    r.keys("\x1d:qa!\r"); check(r.done() == 0, "it leaves", r)

def fifth():
    console(); line(); asks()

def sixth():
    gone()

def pastes():
    print("15  a paste goes where you are typing")
    table(PASTES)
    fresh()
    open(os.path.join(PROJ, "p.txt"), "w").write("end\n")
    r = Run("p.txt")
    def put(text):                                   # a terminal takes a big one piece by piece
        for i in range(0, len(text), 900): os.write(r.fd, text[i:i + 900].encode())
    r.keys("i"); put("\x1b[200~AB"); r.pump(0.7); put("CD\r\x1b[201~"); r.pump(0.3)
    check(r.screen.display[0].startswith("ABCD ") and r.screen.display[1].startswith("end "), "one that stops half way (a slow line) stays one paste", r)
    long, many = "x1 " * 20000, "\n".join("line %d of a long one, as code has" % i for i in range(3000))
    t = time.time(); put(P(long + "\n" + many + "\n")); r.keys(ESC); r.keys(":wq\r"); r.done(20); t = time.time() - t
    check(proj("p.txt") == "ABCD\n" + long + "\n" + many + "\nend\n", "160 KB: all of it is there", r)
    check(t < 8, "60 KB on one line in a moment, not half a minute (%.1fs)" % t)

def console():
    print("16  a paste in the console")
    fresh(); os.makedirs(os.path.join(PROJ, "sub"))
    r = Run("c.txt"); r.keys(":console\r")
    os.write(r.fd, P("echo one-$((1+1))\necho two-$((2+2))\n").encode()); r.pump(0.6)
    check("echo one-$((1+1))\u21b5echo two-$((2+2))" in r.text() and "one-2" not in r.text(), "two lines stand there as pasted, and nothing runs", r)
    r.keys("\r")
    check(r.wait_for("two-4") and "one-2" in r.text() and "> echo two" in r.text(), "enter runs both", r)
    os.write(r.fd, P("cd sub\npwd\n").encode()); r.keys("\r"); r.wait_for("/sub")
    r.keys("clear\r"); r.keys("pwd\r")
    check(r.wait_for("/sub"), "a cd among them holds, for the lines after it and the next command", r)
    os.write(r.fd, P("cd /tmp && echo in-$PWD").encode()); r.keys("\r")
    check(r.wait_for("in-/tmp") or r.wait_for("in-/private/tmp", 1), "cd a && b runs as in a shell", r)
    os.write(r.fd, P("w" * 150 + "END").encode()); r.pump(0.4)
    check("wEND" in r.text(), "a line longer than the window shows where the cursor is", r)
    r.keys("\x15"); [os.write(r.fd, x.encode()) for x in ("\x1b[200~" + "echo " + "y" * 4000, "y" * 5000 + "\x1b[201~")]; r.pump(0.5)
    check("do not fit" in r.text() and "yyy" not in r.text(), "one too long for it is not cut: it says so", r)
    r.keys("exit\r"); r.keys(":run ")
    os.write(r.fd, P(": " + "x" * 700 + "; echo ran >> runs; echo RAN_$((40+2))").encode()); r.keys("\r")
    ran = r.wait_for("RAN_42"); r.keys("\x17wr"); r.pump(0.5)
    check(ran and proj("runs") == "ran\nran\n", "a long one for :run is run whole, and by r again", r)
    r.keys("\x17w:qa!\r"); r.done()

def in_code():
    fresh(); open(os.path.join(PROJ, "k.c"), "w").write("int other;\n")
    r = Run("k.c", binary=with_fake_hako())
    r.keys("\x1d"); r.wait_for("BIGLINE_OK"); r.keys("\x7f"); r.keys(ESC)      # and without the place in the file it brings along
    return r

def line():
    print("17  a paste in code's line")
    r = in_code()
    def put(text):
        for i in range(0, len(text), 900): os.write(r.fd, text[i:i + 900].encode())
    def got(text): return r.wait_for("GOT %d %08x" % (len(text), zlib.crc32(text.encode())), 6)
    text = "PASTECHECK a\n\tb \u00f1\n\n(c)\n"
    os.write(r.fd, P(text).encode()); r.pump(0.4)
    check("PASTECHECK a" in r.text() and proj("k.c") == "int other;\n", "from its normal mode too it goes into the line", r)
    r.keys(ESC); r.keys("\r")
    check(got(text), "and is sent whole, lines and tabs as they were", r)
    text = "PASTECHECK " + "\n".join("line %d \u00e9" % i for i in range(9000))
    r.keys("i"); put(P(text)); r.keys(ESC); r.keys("\r")
    check(got(text), "120 KB as well", r)
    r.keys("i"); os.write(r.fd, P("\n".join("ROW%d" % i for i in range(9))).encode()); r.keys(8 * [UP], 0.02)
    def row(): return r.screen.display[r.screen.cursor.y]
    check(r.until(lambda: "ROW0" in row()), "more lines than show: the cursor's one is among them", r)
    r.keys(8 * [DOWN], 0.02); r.keys("\x7f" * 44, 0.005); r.keys("\u00f1\u00e9\u00f1")
    check(r.until(lambda: row()[:r.screen.cursor.x].endswith("> \u00f1\u00e9\u00f1")), "the cursor stands behind an accented letter, not a byte further for each (column %d)" % r.screen.cursor.x, r)
    r.keys("\x7f" * 3 + ":login openai\r", 0.02); r.wait_for("paste API key")
    os.write(r.fd, P("sk-FAKE-rei\nnot this\n").encode()); r.pump(0.4)
    check("*" * 11 in r.text() and "sk-FAKE" not in r.text() and "not this" not in r.text(), "a key for :login: its first line, never shown", r)
    r.keys("\r")
    check(r.wait_for("ANSWER_OK"), "and that is what hako gets", r)
    r.keys("iLONGTURN go"); r.keys(ESC); r.keys("\r"); r.pump(0.4)
    r.keys("i"); put(P("z" * 12000 + " STEER_END")); r.keys("\x14")
    check(r.wait_for("STEER_END") and r.wait_for("LONG_DONE"), "ctrl-t sends all of a long one into the turn", r)
    r.keys("\x7f" * 3 + "LONGTURN two"); r.keys(ESC); r.keys("\r"); r.keys("\x1d")
    r.keys(":run echo k.c:1:1: error: WRONG\r"); r.wait_for(" k.c:1:1: error"); r.keys("\x17w")
    if "code: ready" in r.text(): r.keys("\x17w")
    r.keys("a")
    waits = r.wait_for("queued for when")
    r.keys("\x17r"); r.keys("igo on\x14")
    check(waits and r.wait_for("BIGREPLY_OK"), "a on an error of the runner's, while code is busy, waits for its turn", r)
    r.keys(ESC); r.keys("\x1d"); r.keys(":qa!\r"); r.done()

def asks():
    print("18  hako asks while you are typing")
    r = in_code()
    def send(text): r.keys("i" + text, 0.02); r.keys(ESC); r.keys("\r")
    def said(s): return r.wait_for(s, 1.5)
    send("MCPASK"); r.wait_for("allow?"); r.pump(0.6)
    r.keys("i"); r.keys("any way, yes no", 0.03)
    check(not said("MCPASK answer") and "any way, yes no" in r.text(), "the letters of a message answer no allow?, and none is lost", r)
    r.keys(ESC)
    check(not said("MCPASK answer") and "any way, yes no" in r.text(), "nor does the esc that ends it", r)
    r.keys("y")
    check(said("MCPASK answer=y") and "any way, yes no" in r.text(), "then y does, and the message still stands there", r)
    r.keys("i" + "\x7f" * 15, 0.02); r.keys(ESC); r.keys(":clear\r")
    for i in range(5):                               # it says something when the letter got there in time
        r.keys("iMCPASK", 0.02); r.keys(ESC); t = time.time(); os.write(r.fd, b"\r")
        while "allow?" not in r.text() and time.time() < t + 4: r.pump(0.01)
        os.write(r.fd, b"a"); quick = time.time() - t < 0.4
        r.pump(0.9); early = "answer=a" in r.text()
        if not early: r.keys("n"); r.wait_for("answer=n")
        r.keys(":clear\r")
        if quick: break
    check(quick and not early, "one in its first half second counts for nothing", r)
    send("PICKASK"); r.wait_for("which one?"); r.pump(0.6)
    r.keys("i"); r.keys("just quit it", 0.03); r.keys("\r")
    check(not said("ASKS") and "which one?" in r.text() and "just quit it" in r.text(), "a question with rows: letters and enter are the message's", r)
    r.keys([DOWN], 0.05); r.keys("\r")
    check(said("ASKS stop=0 no=0: 2"), "an arrow and enter pick", r)
    r.keys("\x7f" * 13, 0.02); r.keys(ESC); r.keys(":clear\r")
    send("PICKASK"); r.keys("\x1d"); r.pump(0.4)
    check("which one?" not in r.text() and "code asks: ctrl-] answers" in r.text() or r.wait_for("code asks: ctrl-] answers", 6), "in a file it waits, and the message line says so", r)
    r.keys("ijk q"); r.keys("\r"); r.keys(ESC); r.keys(":w\r")
    check(proj("k.c") == "jk q\nint other;\n" and "ASKS" not in r.text(), "what you type there is the file's %r" % proj("k.c"), r)
    r.keys("\x1d")
    check(r.wait_for("which one?"), "ctrl-] and it is there", r)
    r.keys("j"); r.keys("\r")
    check(said("ASKS stop=0 no=0: 2"), "with j and enter as before", r)
    r.keys("\x1d"); r.keys(":qa!\r"); r.done()

def main():
    part = sys.argv[2] if len(sys.argv) > 2 else ""
    for n, run in (("1", first), ("2", second), ("3", third), ("4", pastes), ("5", fifth), ("6", sixth)):
        if part in ("", n): run()
    reports = [p for p in glob.glob(SANLOG + "*") if os.path.getsize(p)]
    for p in reports: print(open(p).read()[:3000])
    check(not reports, "no sanitizer reports")
    shutil.rmtree(WORK, ignore_errors=True)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
