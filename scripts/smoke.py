#!/usr/bin/env python3
"""Asks a built gentle-shell-server for its theme, as a phone's host does, and
checks that Blue Glitch comes with its scene. Isolated: its own empty folders.

    scripts/smoke.py <gentle-shell-server>
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

server = str(Path(sys.argv[1]).resolve())
# A short path: the server's socket lives under it.
with tempfile.TemporaryDirectory(dir="/tmp", prefix="ws") as folder:
    data, state = Path(folder, "app"), Path(folder, "srv")
    data.mkdir()
    state.mkdir()
    (data / "settings.json").write_text('{"theme": "Blue Glitch"}')
    env = {**os.environ, "GENTLE_SHELL_GPUI_DATA_DIR": str(data), "GENTLE_SHELL_SERVER_DIR": str(state)}
    bridge = subprocess.Popen([server, "stdio"], env=env, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    timer = threading.Timer(30, bridge.kill)
    timer.start()
    theme = None
    try:
        bridge.stdin.write('{"type":"hello","version":1}\n{"type":"theme","id":"t1"}\n')
        bridge.stdin.flush()
        for line in bridge.stdout:
            message = json.loads(line)
            if message.get("type") == "theme":
                theme = message["theme"]
                break
    finally:
        timer.cancel()
        bridge.kill()
        subprocess.run([server, "stop"], env=env, check=False)
if not theme or theme["name"] != "Blue Glitch" or theme.get("scene", {}).get("name") != "blue-glitch":
    sys.exit(f"Blue Glitch isn't animated on the phone: {theme}")
print("Blue Glitch reaches the phone with its scene:", json.dumps(theme["scene"]))
