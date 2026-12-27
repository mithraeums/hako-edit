#!/usr/bin/env python3
"""A stand-in for `hako --pipe`, for tools/smoke.py. Speaks just enough of the
protocol to put one event on the wire that is longer than 64 KB, which the code
pane's reader used to split in two (the first half parsed with its fields
missing). Answers every line it is sent with that event and a done."""
import sys, json, os, time, zlib
def emit(o):
    sys.stdout.write(json.dumps(o, separators=(",", ":")) + "\n"); sys.stdout.flush()
CMDS = [{"n": "theme", "p": ":", "c": "settings", "a": "[name]", "d": "pick a theme"},
        {"n": "model", "p": ":", "c": "model", "a": "[id]", "d": "pick a model"},
        {"n": "compact", "p": "/", "c": "session", "a": "", "d": "shrink the context"}]
emit({"type": "init", "session": "smoke", "resumed": 0, "turns": 0, "provider": "fake", "model": "fake",
      "protocol": 1, "session_name": "notes", "commands": CMDS, "version": os.environ.get("FAKE_HAKO_VERSION", "0.4.9")})
emit({"type": "message", "role": "ai", "pad": "x" * 70000, "text": "BIGLINE_OK"})
# a line longer than the pane: it must wrap between words (tools/modes.py checks every word is whole)
emit({"type": "message", "role": "ai", "text": "WRAP alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima"})
# :login asks for the key with input_request, as hako does over --pipe; the line that
# comes back must be an answer carrying exactly what was typed (smoke.py types sk-FAKE-rei)
for line in iter(sys.stdin.readline, ""):
    if "DIE_NOW" in line: sys.exit(0)
    # a step of a turn: it reads nothing until the test lets it, says more than a pipe holds, then takes a line
    if "DEAFTURN" in line:
        emit({"type": "tool_start", "display": "DEAF_NOW"})
        for i in range(200):
            if not os.path.exists("LISTEN"): time.sleep(0.05)
        for i in range(10): emit({"type": "tool_start", "display": "step %d" % i, "pad": "z" * 20000})
        ev = json.loads(sys.stdin.readline())
        text = ev.get("text", "")
        emit({"type": "message", "role": "ai", "text": "HEARD %s %d %08x" % (ev.get("type"), len(text), zlib.crc32(text.encode()))})
        emit({"type": "done", "turn": 1})
        continue
    if '"cmd":":login' in line:
        emit({"type": "input_request", "prompt": "paste API key (input hidden): ", "hidden": 1})
        try: ev = json.loads(sys.stdin.readline())
        except ValueError: ev = {}
        good = ev.get("type") == "answer" and ev.get("answer") == "sk-FAKE-rei"
        emit({"type": "message", "role": "system", "text": "ANSWER_OK" if good else "ANSWER_BAD " + str(ev.get("type"))})
        emit({"type": "done", "turn": 1})
        continue
    # a turn that runs until the pane steers it: said back as hako does (a user message
    # where the model read it), then the turn ends; what the pane queued comes after
    if "LONGTURN" in line:
        for more in iter(sys.stdin.readline, ""):
            try: ev = json.loads(more)
            except ValueError: continue
            if ev.get("type") == "steer":
                emit({"type": "message", "role": "user", "text": ev.get("text", "")})
                break
            if ev.get("type") == "stop" and os.environ.get("FAKE_HAKO_VERSION") is None:
                time.sleep(0.3)             # as the real one: 0.1 to 0.3 s, its own word for it, no reply
                emit({"type": "message", "role": "system", "text": "(interrupted \u2014 engine stopped)"})
                break
            emit({"type": "message", "role": "system", "text": "EARLY " + str(ev.get("type"))})
        if ev.get("type") != "stop": emit({"type": "message", "role": "ai", "text": "LONG_DONE"})
        emit({"type": "done", "turn": 1})
        continue
    # the plan's usage after a call: the code pane's header shows it when hako's bar does (bar 1),
    # with no "code:" status flash; OFF turns it back off
    if "USAGE_ON" in line or "USAGE_OFF" in line:
        on = "USAGE_ON" in line
        emit({"type": "limits", "limits": {"main": 0, "head": "5h 31%", "bar": 1 if on else 0, "note": "", "at": 0,
              "windows": [{"name": "5h", "pct": 31, "reset": 0}, {"name": "week", "pct": 5, "reset": 0}]}})
        emit({"type": "message", "role": "ai", "text": "USAGE_SENT_" + ("ON" if on else "OFF")})
        emit({"type": "done", "turn": 1})
        continue
    # code inside edit: ctrl-] brings the selection along with the next prompt, once
    if "ATTACH_CHECK" in line or "ATTACH_AGAIN" in line:
        try: text = json.loads(line).get("text", "")
        except ValueError: text = ""
        if "ATTACH_CHECK" in line:
            good = "(from k.c, line 1:)" in text and "```c\nint SELECTED_TEXT = 1;\n```" in text
            emit({"type": "message", "role": "ai", "text": "ATTACH_OK" if good else "ATTACH_MISSING"})
        else:
            emit({"type": "message", "role": "ai", "text": "ATTACH_STAYED" if "(from" in text else "ATTACH_GONE"})
        emit({"type": "done", "turn": 1})
        continue
    # results as hako 0.4.9 sends them: the size, then the text (2000 bytes of it at most, then a … line)
    if "TOOLROWS" in line:
        long = "replaced 88 bytes with 1204 bytes in src/editor/panes/code.c (3 places, 117 lines)"
        for call, end, text in (("$ run_shell(true)", "11 bytes", "(no output)"), ("$ run_shell(echo hi)", "3 bytes", "hi\n"),
                                ("e edit_file(code.c)", long, None), ("$ run_shell(echo)", "1 bytes", "\n"),
                                ("$ run_shell(seq 101 130)", "120 bytes", "".join("%d\n" % i for i in range(101, 131))),
                                ("$ run_shell(cat big)", "9000 bytes", "one\ntwo\n\u2026"),
                                ("$ run_shell(line)", "303 bytes", "x" + "é" * 150 + "\n")):
            emit({"type": "tool_start", "display": call})
            emit({"type": "tool_end", "display": end})
            if text: emit({"type": "tool_result", "text": text})
        emit({"type": "message", "role": "ai", "text": "a row that fits to an end and a rest\nROWS_END"})
        emit({"type": "done", "turn": 1})
        continue
    if "PASTECHECK" in line:                # a paste sent as a prompt: did all of it come, as it was
        text = json.loads(line).get("text", "")
        emit({"type": "message", "role": "ai", "text": "GOT %d %08x" % (len(text), zlib.crc32(text.encode()))})
        emit({"type": "done", "turn": 1})
        continue
    if "LONGCHAT" in line:                  # more lines than the pane keeps, then one more
        for i in range(1100): emit({"type": "message", "role": "ai", "text": "old line %d" % i})
        emit({"type": "message", "role": "ai", "text": "NEWEST_LINE"})
        emit({"type": "done", "turn": 1})
        continue
    if "MCPASK" in line:                    # an MCP server's tool: the kind is "tool" since hako 0.4.9
        emit({"type": "tool_request", "id": 3, "name": "search_notes", "kind": "tool", "subject": '{"q": "stop"}'})
        ev = json.loads(sys.stdin.readline())
        emit({"type": "message", "role": "ai", "text": "MCPASK answer=%s" % ev.get("answer")})
        emit({"type": "done", "turn": 1})
        continue
    # two tools in one reply, or a question, each waiting for its answer. A stop alone changes
    # nothing there (hako 0.4.9): the tool still waits, and after a no the next one is asked about
    if "TWOASKS" in line or "PICKASK" in line:
        stopped, noes, answers = 0, 0, []
        asks = [{"type": "tool_request", "id": i, "name": "run_shell", "kind": "shell", "subject": "ASKED_%d" % i} for i in (1, 2)]
        if "PICKASK" in line: asks = [{"type": "choice_request", "id": 7, "question": "which one?", "options": ["red", "blue"]}]
        for ask in asks:
            emit(ask)
            for more in iter(sys.stdin.readline, ""):
                try: ev = json.loads(more)
                except ValueError: continue
                stopped += ev.get("type") == "stop"
                if ev.get("type") in ("approve", "choice") and ev.get("id") == ask["id"]:
                    noes += ev.get("answer") in ("n", "")
                    answers.append(ev.get("answer") or "-")
                    break
        emit({"type": "message", "role": "ai", "text": "ASKS stop=%d no=%d: %s" % (stopped, noes, " ".join(answers))})
        emit({"type": "done", "turn": 1})
        continue
    if "QUEUED_LINE" in line:
        emit({"type": "message", "role": "ai", "text": "QUEUED_SENT"})
        emit({"type": "done", "turn": 1})
        continue
    emit({"type": "message", "role": "ai", "pad": "y" * 70000, "text": "BIGREPLY_OK"})
    emit({"type": "done", "turn": 1})
