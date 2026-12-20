#!/usr/bin/env python3
"""A stand-in for `hako --pipe`, for tools/smoke.py. Speaks just enough of the
protocol to put one event on the wire that is longer than 64 KB, which the code
pane's reader used to split in two (the first half parsed with its fields
missing). Answers every line it is sent with that event and a done."""
import sys, json
def emit(o):
    sys.stdout.write(json.dumps(o, separators=(",", ":")) + "\n"); sys.stdout.flush()
CMDS = [{"n": "theme", "p": ":", "c": "settings", "a": "[name]", "d": "pick a theme"},
        {"n": "model", "p": ":", "c": "model", "a": "[id]", "d": "pick a model"},
        {"n": "compact", "p": "/", "c": "session", "a": "", "d": "shrink the context"}]
emit({"type": "init", "session": "smoke", "resumed": 0, "turns": 0, "provider": "fake", "model": "fake",
      "protocol": 1, "session_name": "notes", "commands": CMDS})
emit({"type": "message", "role": "ai", "pad": "x" * 70000, "text": "BIGLINE_OK"})
# a line longer than the pane: it must wrap between words (tools/modes.py checks every word is whole)
emit({"type": "message", "role": "ai", "text": "WRAP alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima"})
# :login asks for the key with input_request, as hako does over --pipe; the line that
# comes back must be an answer carrying exactly what was typed (smoke.py types sk-FAKE-rei)
for line in iter(sys.stdin.readline, ""):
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
            emit({"type": "message", "role": "system", "text": "EARLY " + str(ev.get("type"))})
        emit({"type": "message", "role": "ai", "text": "LONG_DONE"})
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
    if "QUEUED_LINE" in line:
        emit({"type": "message", "role": "ai", "text": "QUEUED_SENT"})
        emit({"type": "done", "turn": 1})
        continue
    emit({"type": "message", "role": "ai", "pad": "y" * 70000, "text": "BIGREPLY_OK"})
    emit({"type": "done", "turn": 1})
