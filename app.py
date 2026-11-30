import os
import threading
import time
from datetime import datetime, timezone
from collections import deque

from flask import Flask, jsonify, request

app = Flask(__name__)

logs = deque(maxlen=100)
running = False
lock = threading.Lock()


def add_log(message):
    timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
    logs.append(f"[{timestamp}] {message}")


def demo_task():
    global running
    add_log("Demo task started")

    while True:
        with lock:
            if not running:
                break

        add_log("Demo task is active")
        time.sleep(10)

    add_log("Demo task stopped")


def authorized():
    token = os.environ.get("CONTROL_TOKEN", "")
    return bool(token) and request.headers.get("X-Control-Token") == token


@app.route("/")
def home():
    return jsonify({
        "name": "SAIM H4CKS",
        "status": "Online",
        "message": "Python Demo API is working"
    })


@app.route("/api/status")
def status():
    with lock:
        current = running

    return jsonify({
        "status": "running" if current else "stopped"
    })


@app.route("/api/logs")
def get_logs():
    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({"logs": list(logs)})


@app.route("/api/start", methods=["POST"])
def start():
    global running

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        if running:
            return jsonify({"status": "Already running"})

        running = True

    threading.Thread(target=demo_task, daemon=True).start()
    add_log("Start requested")

    return jsonify({"status": "Started"})


@app.route("/api/stop", methods=["POST"])
def stop():
    global running

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        running = False

    add_log("Stop requested")
    return jsonify({"status": "Stopped"})


@app.route("/api/restart", methods=["POST"])
def restart():
    global running

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        running = False

    time.sleep(0.3)

    with lock:
        running = True

    threading.Thread(target=demo_task, daemon=True).start()
    add_log("Restart requested")

    return jsonify({"status": "Restarted"})


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
)
