#!/usr/bin/env python3
"""pty smoke test for the editor itself (the --pipe wire is checked in hako-code: make test-pipe).
Drives hake in a pseudo-terminal and checks what a user would lose data over:
save writes the buffer, undo, a clean buffer reloads when the file changes on
disk (even within the same second), a dirty buffer refuses to overwrite a file
changed on disk until :w!, :e! reloads, a resize storm, a clean quit.

Needs python3 + `pip install pyte`. Usage: python3 tools/smoke.py [path/to/hake [1|2|3]]
(1 is sections 1 to 5, 2 is 6 to 8, 3 is 9: parts to run at once)
Build with -fsanitize=address,undefined to make it a sanitizer gate: reports go
to a log file here, and any report fails the run."""
import os, pty, sys, time, select, struct, fcntl, termios, signal, shutil, tempfile, glob
try:
    import pyte
except ImportError:
    sys.exit("pip install pyte")

HERE = os.path.dirname(os.path.abspath(__file__))
HAKE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "hake")
WORK = tempfile.mkdtemp(prefix="hake-smoke-")
HOME, PROJ = os.path.join(WORK, "home"), os.path.join(WORK, "proj")
SANLOG = os.path.join(WORK, "san")
COLS, ROWS = 100, 30
ok = True

def check(cond, what, run=None):
    global ok
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond and run is not None:
        for i, l in enumerate(run.screen.display):
            if l.strip(): print(f"       {i+1:3} {l.rstrip()[:100]}")
    ok = ok and bool(cond)

def fresh():
    shutil.rmtree(HOME, ignore_errors=True); shutil.rmtree(PROJ, ignore_errors=True)
    os.makedirs(HOME); os.makedirs(PROJ)
    open(os.path.join(HOME, ".hakorc"), "w").write("show_splash=0\n")

class Run:
    def __init__(self, *args):
        self.screen = pyte.Screen(COLS, ROWS)
        self.stream = pyte.ByteStream(self.screen)
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(PROJ)
            env = dict(os.environ, HOME=HOME, TERM="xterm-256color",
                       ASAN_OPTIONS="detect_leaks=0:log_path=" + SANLOG,
                       UBSAN_OPTIONS="print_stacktrace=1:log_path=" + SANLOG)
            os.execve(HAKE, [HAKE] + list(args), env)
        self.pid, self.fd = pid, fd
        self.size(ROWS, COLS)
    def size(self, rows, cols):
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        self.screen.resize(rows, cols)
        try: os.kill(self.pid, signal.SIGWINCH)
        except ProcessLookupError: pass
    def pump(self, secs):
        end = time.time() + secs
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.02)
            if r:
                try: data = os.read(self.fd, 65536)
                except OSError: return False
                if not data: return False
                self.clears = getattr(self, "clears", 0) + data.count(b"\x1b[2J")
                self.raw = getattr(self, "raw", b"") + data
                self.stream.feed(data)
        return True
    def keys(self, s, gap=0.05):
        for ch in s:
            os.write(self.fd, ch.encode()); self.pump(gap)
        self.pump(0.3)
    def cmd(self, c):
        self.keys("\x1b"); self.keys(":" + c + "\r")
    def text(self):
        return "\n".join(self.screen.display)
    def wait_for(self, needle, secs=5):
        end = time.time() + secs
        while time.time() < end:
            if needle in self.text(): return True
            self.pump(0.1)
        return False
    def exit_status(self, secs=5):
        end = time.time() + secs
        while time.time() < end:
            self.pump(0.05)
            p, st = os.waitpid(self.pid, os.WNOHANG)
            if p: return st
        self.kill()
        return None

    def kill(self):
        os.kill(self.pid, signal.SIGKILL); os.close(self.fd)   # closed first: a Mac waits 0.6 s for unread output
        os.waitpid(self.pid, 0)

def read(name):
    return open(os.path.join(PROJ, name)).read()

def main():
    global HAKE
    if not os.path.exists(HAKE):
        print("missing hake binary:", HAKE); return 2
    fresh()
    # hake finds its agent beside its own binary: run a copy with the fake next to it
    bindir = os.path.join(WORK, "bin"); os.makedirs(bindir)
    shutil.copy2(HAKE, os.path.join(bindir, "hake"))
    shutil.copy2(os.path.join(HERE, "fakehako.py"), os.path.join(bindir, "hako"))
    HAKE = os.path.join(bindir, "hake")
    part = sys.argv[2] if len(sys.argv) > 2 else "123"
    if "1" in part: first()
    if "2" in part: second()
    if "3" in part: third()

    reports = [p for p in glob.glob(SANLOG + "*") if os.path.getsize(p)]
    for p in reports:
        print(open(p).read()[:3000])
    check(not reports, "no sanitizer reports")
    shutil.rmtree(WORK, ignore_errors=True)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

def first():
    f = os.path.join(PROJ, "a.txt")
    print("1  edit, save, undo")
    open(os.path.join(PROJ, "early.c"), "w").write("foo(bar, baz);\n")
    r = Run("early.c"); os.write(r.fd, b"f,dt;:wq\r")     # before it has drawn, or read, anything
    st = r.exit_status()
    check(st == 0 and read("early.c") == "foo(bar;\n", "keys typed while it starts are kept, Enter too: exit %s, %r" % (st, read("early.c")), r)
    r = Run("a.txt"); r.wait_for('"a.txt"', 10); r.pump(0.3)
    check(b"\x1b[2 q" in getattr(r, "raw", b""), "the cursor has its shape from the start, before any key (iSh drew none until i, esc)", r)
    r.keys("ihello world\x1b"); r.cmd("w")
    check(read("a.txt") == "hello world\n", "save writes the buffer", r)
    r.keys("ddu"); r.pump(0.3)
    check("hello world" in r.text(), "undo restores a deleted line", r)
    c0 = getattr(r, "clears", 0)                        # issue #17: the same size, a SIGWINCH all the same
    os.kill(r.pid, signal.SIGWINCH); r.pump(0.6)
    check(getattr(r, "clears", 0) > c0, "a SIGWINCH with the size unchanged repaints the whole screen (a palette change)", r)
    r.cmd("w")

    print("2  on-disk changes")
    open(f, "w").write("from the agent\n")            # same second as the save above
    check(r.wait_for("from the agent", 4), "a clean buffer reloads a same-second change on disk", r)
    r.keys("Aedited\x1b")                               # dirty now
    open(f, "w").write("agent again\n")
    r.pump(1.5); r.cmd("w")
    check(read("a.txt") == "agent again\n", ":w refuses to overwrite a file changed on disk", r)
    check("changed on disk" in r.text(), "and says why", r)
    r.cmd("w!")
    check(read("a.txt").startswith("from the agent"), ":w! overwrites deliberately", r)
    open(f, "w").write("third\n")
    r.keys("Ax\x1b"); r.cmd("e!")
    check(r.wait_for("third", 3), ":e! reloads and discards the buffer", r)

    print("3  resize storm")
    for c in (60, 140, 40, 120, 80, 33, 100):
        r.size(ROWS, c); r.pump(0.08)
    r.size(ROWS, COLS); r.pump(0.5)
    check("third" in r.text(), "the buffer survives ten resizes", r)

    print("4  the code pane reads events longer than 64 KB")
    r.cmd("code"); r.pump(1.5)
    check(r.wait_for("BIGLINE_OK", 6), "a 70 KB event from the agent arrives whole", r)
    r.keys("\x1b"); r.keys("\x17r"); r.pump(0.4)          # ctrl-w r: focus code
    # every agent event used to force a full-screen clear: the editor flashed several
    # times per reply. The grid diff repaints only what changed.
    r.clears = 0
    r.keys("iping\x1b"); r.keys("\r"); r.pump(0.2)
    check(r.wait_for("BIGREPLY_OK", 6), "a reply arrives in the code pane", r)
    check(r.clears == 0, "and the screen is not cleared for it (%d full clears)" % r.clears, r)
    check("AI NORMAL" in r.text() or "press 'i'" in r.text(), "ctrl-w r focuses code", r)
    r.keys(":help\r"); r.pump(0.5)
    check(r.wait_for("Help: commands & keys", 3), ":help with code focused opens the editor's help (it used to vanish)", r)
    r.keys("\x1b"); r.pump(0.3)
    # :login over the pane: hako asks with input_request. The pane had no answer, so
    # the key went into the transcript as a chat line and the login waited forever
    r.keys("i:login openai\r"); r.pump(0.5)
    check(r.wait_for("paste API key", 4), "hako's ask for a key shows in the pane", r)
    r.keys("sk-FAKE-rei"); r.pump(0.3)
    check("***********" in r.text() and "sk-FAKE-rei" not in r.text(), "the key is drawn as * while it is typed", r)
    r.keys("\r"); r.pump(0.3)
    check(r.wait_for("ANSWER_OK", 4), "enter sends it back as the answer", r)
    check("sk-FAKE-rei" not in r.text() and "(hidden)" in r.text(), "and the transcript never shows it", r)
    # typed while a turn runs: enter queues it (it was dropped, "Waiting for response..."),
    # ctrl-t puts a line into the turn, and the queue goes when the turn ends
    r.keys("iLONGTURN go\x1b"); r.keys("\r"); r.pump(0.3)
    r.keys("iQUEUED_LINE please\x1b"); r.keys("\r"); r.pump(0.3)
    check(r.wait_for("queued for", 3) and "EARLY" not in r.text(), "enter mid-turn queues the line, sends nothing yet", r)
    r.keys("isteer this way\x14"); r.pump(0.3)
    check(r.wait_for("LONG_DONE", 4) and "steer this way" in r.text(), "ctrl-t mid-turn steers the running turn", r)
    check(r.wait_for("QUEUED_SENT", 4), "and the queued line goes when the turn ends", r)
    # 11-23: the plan's fullest limit in the code pane's header, as code's bar has it with :usage bar
    r.keys("\x1b"); r.keys("iUSAGE_ON\x1b"); r.keys("\r"); r.pump(0.3)
    check(r.wait_for("USAGE_SENT_ON", 4) and "5h 31%" in r.text() and "code: fake" not in r.text(),
          "hako's limits put the plan's usage in the code pane's header, with no status flash", r)
    r.keys("iUSAGE_OFF\x1b"); r.keys("\r"); r.pump(0.3)
    check(r.wait_for("USAGE_SENT_OFF", 4) and "5h 31%" not in r.text(), "and take it away when hako's bar has it off", r)
    r.keys("\x1b"); r.pump(0.2)
    r.cmd("rei"); r.pump(0.3)                          # the old name still closes it

    print("5  quit")
    r.cmd("q")
    st = r.exit_status()
    check(st is not None and os.WIFEXITED(st) and os.WEXITSTATUS(st) == 0, ":q exits 0")

def second():
    print("6  auto_pairs (issue #18)")
    rc = os.path.join(HOME, ".hakorc")
    open(rc, "a").write("auto_pairs=1\nauto_indent=0\n")
    r = Run("p.txt"); r.wait_for('"p.txt"', 10); r.pump(0.3)
    r.keys('ifoo(bar\x1b'); r.keys('A "x" don\'t [\x7f a\x1b'); r.cmd("w")   # ( closed itself; esc, A goes past it
    check(read("p.txt") == 'foo(bar) "x" don\'t  a\n',
          "( and quotes close themselves, a typed closer steps over, don't stays, backspace takes an empty pair %r" % read("p.txt"), r)
    r.keys("o{\x1b"); r.keys("."); r.cmd("w")
    check(read("p.txt").splitlines()[1:] == ["{}", "{}"], ". repeats a paired insert the same way %r" % read("p.txt"), r)
    r.cmd("q")
    open(rc, "w").write("show_splash=0\n")
    r = Run("q.txt"); r.wait_for('"q.txt"', 10); r.pump(0.3)
    r.keys("i(x\x1b"); r.cmd("w")
    check(read("q.txt") == "(x\n", "off by default: ( is one character", r)
    r.cmd("q")

    # 12-13, the user: "distinguish everything a lot better". Your lines in the code pane sit
    # on a band, in bold: the theme's ink over its ground, or term_bg's for the terminal's colors
    print("7  your lines on a band in the code pane")
    def your_row(r, text):
        for y in range(ROWS):
            line = "".join(r.screen.buffer[y][x].data for x in range(COLS))
            i = line.find("› " + text)
            if i >= 0: return y, i
        return None, None
    for theme, extra, want in (("mithraeum", "", True), ("terminal", "", False), ("terminal", "term_bg=dark\n", True)):
        open(rc, "w").write("show_splash=0\ntheme=%s\n%s" % (theme, extra))
        r = Run("b.txt"); r.wait_for('"b.txt"', 10); r.pump(0.3)
        r.cmd("code"); r.pump(1.5); r.wait_for("BIGLINE_OK", 6)
        r.keys("\x1b"); r.keys("\x17r"); r.pump(0.4)
        r.keys("iband line\x1b"); r.keys("\r"); r.pump(0.3); r.wait_for("BIGREPLY_OK", 6)
        y, x = your_row(r, "band line")
        b = r.screen.buffer
        got = y is not None and b[y][x].bg == b[y][x + 20].bg and b[y][x].bg != b[y - 1][x].bg and b[y][x + 2].bold
        none = y is not None and b[y][x].bg == b[y - 1][x].bg
        check(got if want else none, "%s%s: %s" % (theme, " + " + extra.strip() if extra else "",
              "your line on a band across the pane, in bold" if want else "no band, its ground not known"), r)
        r.keys("\x1b"); r.cmd("q!"); r.exit_status()
    open(rc, "w").write("show_splash=0\n")

    print("8  a tool's result is one row that wraps once; a long chat goes on")
    globals().update(COLS=160, ROWS=44)
    open(rc, "w").write("show_splash=0\nexplorer_width=30\n")      # the pane's width too: 25 columns of text
    r = Run("t.txt"); r.wait_for('"t.txt"', 10); r.pump(0.3)
    r.cmd("code"); r.wait_for("BIGLINE_OK", 6); r.pump(0.3)
    x0 = r.screen.display[0].index("│") if "│" in r.screen.display[0] else r.screen.display[1].index("│")
    r.keys("\x17r"); r.cmd("clear"); r.keys("iTOOLROWS\x1b\r", 0.02)
    check(r.wait_for("ROWS_END", 4), "six tools report", r)
    rows = [l[x0 + 1:].rstrip() for l in r.screen.display]
    got = [l for l in rows[next(i for i, l in enumerate(rows) if "run_shell(true)" in l):] if l.strip()]
    got = got[:next(i for i, l in enumerate(got) if "ROWS_END" in l)]
    want = [" ├ $ run_shell(true)", " │   (no output)", " ├ $ run_shell(echo hi)", " │   hi", " ├ e edit_file(code.c)",
            " │   replaced 88 bytes with", " │ 1204 bytes in", " │ src/editor/panes/code.c", " │ (3 places, 117 lines)",
            " ├ $ run_shell(echo)", " │   1 bytes", " ├ $ run_shell(seq 101 130)"] + \
           [" │   %d" % i for i in range(101, 110)] + [" │   110 …", " ├ $ run_shell(cat big)", " │   one", " │   two …",
            " ├ $ run_shell(line)", " │   x" + "é" * 22] + [" │ " + "é" * 25] * 3 + [" │ " + "é" * 22 + " …",
            " │ a row that fits to an end", " │ and a rest"]
    check(got == want, "no size over the text, no … on its own row or on a whole result, cut only at the pane's edge", r)
    for a, b in zip(got + [""] * 40, want):
        if a != b: print("       got %r, want %r" % (a, b)); break
    ask = "iLONGCHAT\x1b\r"
    r.keys(ask, 0.02)
    check(r.wait_for("NEWEST_LINE", 4), "past a thousand lines the newest still shows", r)
    r.keys("g"); r.pump(0.3)
    check("old line 0 " not in r.text() + " " and "old line" in r.text(), "and the oldest are what went", r)
    r.keys("G"); r.keys(ask, 0.02); r.pump(1.0)
    check("NEWEST_LINE" in r.text(), "again and again", r)
    r.cmd("q!"); r.exit_status()
    globals().update(COLS=100, ROWS=30)
    open(rc, "w").write("show_splash=0\n")

def third():
    print("9  ctrl-c stops the running turn")
    def pane(*args):
        r = Run("s.txt", *args); r.wait_for('"s.txt"', 10); r.pump(0.3)
        r.keys("\x1d"); r.wait_for("BIGLINE_OK", 6); r.pump(0.3)      # ctrl-]: into code, in every key mode
        return r
    def ask(r, line): r.keys("\x1bi" + line + "\x1b\r", 0.02)
    def stop(r, key="\x03", secs=1.0):
        """the key, and how long until the pane says the turn is over"""
        t = time.time(); os.write(r.fd, key.encode())
        said = r.wait_for("stopped", secs)
        return said and "..." not in r.text(), time.time() - t
    r = pane()
    ask(r, "LONGTURN one")
    check("thinking..." in r.text(), "a turn runs", r)
    os.write(r.fd, b"\x03"); r.pump(0.15)
    check("stopping..." in r.text(), "ctrl-c says it is stopping", r)
    check(r.wait_for("stopped", 1) and "stopping" not in r.text() and "interrupted" not in r.text(), "and within a second that it stopped, once", r)
    r.keys("\x03")
    check(" code " in r.screen.display[0], "one ctrl-c too many does not close the pane", r)
    ask(r, "hello")
    check(r.wait_for("BIGREPLY_OK", 4), "the next prompt is answered", r)
    r.cmd("clear"); ask(r, "LONGTURN two"); r.keys("ihalf a line", 0.02)
    ok1, t = stop(r)
    check(ok1 and "half a line" in r.text(), "it works while typing too, and keeps the line (%.1fs)" % t, r)
    r.keys("\x15" + "\x7f" * 12, 0.01); r.cmd("clear"); ask(r, "TWOASKS")
    check(r.wait_for("ASKED_1", 3) and "allow?" in r.text(), "a tool waits for its yes", r)
    ok1, t = stop(r)
    check(ok1 and r.wait_for("ASKS stop=1 no=2", 1) and "ASKED_2" not in r.text(), "ctrl-c answers no to it and to the one after (%.1fs)" % t, r)
    r.pump(1.5); r.cmd("clear"); ask(r, "MCPASK")
    said = r.wait_for("allow?", 3) and " ".join(" ".join(l[l.rfind("│") + 1:] for l in r.screen.display).replace("·", " ").split())
    check(said and "[a] always run this tool" in said,
          "for an MCP server's tool, always means that tool, and says so", r)
    r.pump(0.6); r.keys("a")                                      # not in its first half second
    check(r.wait_for("MCPASK answer=a", 2), "and a answers it", r)
    r.cmd("clear"); ask(r, "PICKASK")
    check(r.wait_for("which one?", 3), "a question waits for a pick", r)
    ok1, t = stop(r)
    check(ok1 and r.wait_for("ASKS stop=1 no=1", 1) and "which one?" not in r.text(), "ctrl-c closes it and ends the turn (%.1fs)" % t, r)
    r.pump(1.5); r.cmd("clear"); r.keys("i:login openai\r", 0.02); r.wait_for("paste API key", 4); r.keys("sk-FAKE-half", 0.02)
    ok1, t = stop(r)
    check(ok1 and "sk-FAKE" not in r.text(), "a key half typed for :login goes with the stop, never shown (%.1fs)" % t, r)
    r.pump(1.5); r.cmd("clear"); ask(r, "LONGTURN three"); ask(r, "QUEUED_LINE")
    stop(r)
    check(r.wait_for("QUEUED_SENT", 2), "a line queued during the turn goes once it stopped", r)
    r.pump(2.2); r.keys("\x03")
    check(" code " not in r.screen.display[0], "with no turn running, ctrl-c closes the pane as before", r)
    r.cmd("q!"); r.exit_status()

    r = pane("--emacs")
    ask(r, "LONGTURN four")
    ok1, t = stop(r, "\x07")
    check(ok1, "with emacs's keys C-g stops it too (%.1fs)" % t, r)
    r.keys("\x18\x03"); r.exit_status()

    os.environ["FAKE_HAKO_VERSION"] = "0.4.8"               # a stop there ended every later turn as it began
    r = pane("--nano")
    ask(r, "LONGTURN five"); r.keys("\x03")
    check("EARLY" not in r.text() and "thinking..." in r.text() and ":update-agent" in r.text(),
          "a hako before 0.4.9 is not sent a stop, and the message line says what to do", r)
    del os.environ["FAKE_HAKO_VERSION"]
    r.kill()

if __name__ == "__main__":
    sys.exit(main())
