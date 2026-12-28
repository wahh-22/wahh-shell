#!/usr/bin/env python3
"""The Gentle Shell bot that keeps wahh-shell up to date, on this Mac.

    scripts/bot.py install   create it (or create it again, with what this file says)
    scripts/bot.py leave     close the session of the check it is doing now

A bot can't be edited, so `install` replaces it; its history goes with it.

It uses the model of the Gentle Shell profile pinned to this clone, in
.git/gentle-ai/profile-pin.json: `deepseek` here. So does any session opened
in this folder.
"""
import json
import subprocess
import sys
import threading
from pathlib import Path

NAME = "Actualizar wahh-shell"
FOLDER = str(Path(__file__).resolve().parent.parent)
SERVER = "/Applications/wahh-shell.app/Contents/MacOS/gentle-shell-server"
TIME = "09:00"
DAILY = "Revisión diaria: ejecuta `scripts/update.sh --quiet`."
INSTRUCTIONS = """Mantienes wahh-shell al día con las versiones oficiales de Gentle Shell desktop. Responde siempre en español, en pocas líneas.

1. Ejecuta `scripts/update.sh` en esta carpeta, sin escribir nada antes. En la revisión diaria añade `--quiet`: si no hay novedades, el script cierra esta sesión y no hay nada que decir.
2. La primera palabra de su última línea es el resultado:
   - CURRENT: di que wahh-shell está al día y con qué versión. Termina.
   - STARTED o RUNNING: ejecuta `scripts/update.sh --wait` en segundo plano con bash_background (tarda unos 25 minutos) y termina el turno sin decir nada más que "Compilando la versión X". Cuando acabe, informa: PUBLISHED significa que ya se puede actualizar con el botón Update de la app; FAILED, que hay que arreglarlo, con el enlace que da el script.
   - BLOCKED: di que esa versión ya falló antes y da el enlace.
3. Si el script falla por otra causa, copia el error y di qué haría falta.

Límites: no cambies archivos, no hagas commits, no instales ni cierres la app, no lances compilaciones por otra vía y no cierres issues. Si algo necesita arreglo, explícalo y espera a la persona."""


class Relay:
    def __init__(self):
        self.bridge = subprocess.Popen([SERVER, "stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.timer = threading.Timer(60, self.bridge.kill)
        self.timer.start()
        self.ask({"type": "hello", "version": 1}, "hello")

    def send(self, message):
        self.bridge.stdin.write(json.dumps(message) + "\n")
        self.bridge.stdin.flush()

    def ask(self, message, kind):
        self.send(message)
        for line in iter(self.bridge.stdout.readline, ""):
            if not line.strip():  # it keeps the connection alive with these
                continue
            reply = json.loads(line)
            if reply.get("type") == "error" and reply.get("id") == message.get("id"):
                sys.exit(f"{message['type']}: {reply.get('message')}")
            if reply.get("type") == kind and reply.get("id") == message.get("id"):
                return reply
        sys.exit(f"{message['type']}: the server didn't answer")

    def bots(self):
        return [b for b in self.ask({"type": "bot_list", "id": "list"}, "bots")["bots"] if b["name"] == NAME]

    def end(self):
        self.timer.cancel()
        self.bridge.stdin.close()
        self.bridge.wait(10)


def install(relay):
    for bot in relay.bots():
        relay.ask({"type": "bot_delete", "id": "delete", "botId": bot["id"]}, "bot_deleted")
    bot = relay.ask({"type": "bot_create", "id": "create",
                     "bot": {"name": NAME, "instructions": INSTRUCTIONS, "cwd": FOLDER}}, "bot_created")["bot"]
    relay.ask({"type": "bot_activation_daily_set", "id": "daily", "botId": bot["id"],
               "daily": {"workKey": "daily", "text": DAILY, "time": TIME}}, "bot_activation_daily")
    print(f"{NAME}: {bot['id']}, every day at {TIME}. Reopen the app to see it.")


def leave(relay):
    """Only the sessions this bot is working in right now, never another's."""
    for bot in relay.bots():
        runs = relay.ask({"type": "bot_assignment_list", "id": "runs", "botId": bot["id"]}, "bot_assignments").get("runs", {})
        for run in runs.values():
            if run.get("activity") == "working" and run.get("sessionId"):
                relay.send({"type": "close", "session": run["sessionId"]})


if len(sys.argv) != 2 or sys.argv[1] not in ("install", "leave"):
    sys.exit(__doc__)
connection = Relay()
{"install": install, "leave": leave}[sys.argv[1]](connection)
connection.end()
