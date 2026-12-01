import os
import threading
from datetime import datetime, timezone
from collections import deque

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": "https://mdsaim0099uh.github.io"
        }
    },
    allow_headers=["Content-Type", "X-Control-Token"],
    methods=["GET", "POST", "OPTIONS"]
)

logs = deque(maxlen=100)
running = False
worker_stop = None
lock = threading.Lock()


def add_log(message):
    timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
    logs.append(f"[{timestamp}] {message}")


def demo_task(stop_event):
    global running, worker_stop

    add_log("Demo task started")

    while not stop_event.wait(10):
        add_log("Demo task is active")

    add_log("Demo task stopped")

    with lock:
        if worker_stop is stop_event:
            running = False
            worker_stop = None


def authorized():
    token = os.environ.get("CONTROL_TOKEN", "")
    return bool(token) and (
        request.headers.get("X-Control-Token") == token
    )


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
    global running, worker_stop

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        if running:
            return jsonify({"status": "Already running"})

        event = threading.Event()
        worker_stop = event
        running = True

    threading.Thread(
        target=demo_task,
        args=(event,),
        daemon=True
    ).start()

    add_log("Start requested")
    return jsonify({"status": "Started"})


@app.route("/api/stop", methods=["POST"])
def stop():
    global running, worker_stop

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        if worker_stop:
            worker_stop.set()
            worker_stop = None

        running = False

    add_log("Stop requested")
    return jsonify({"status": "Stopped"})


@app.route("/api/restart", methods=["POST"])
def restart():
    global running, worker_stop

    if not authorized():
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        if worker_stop:
            worker_stop.set()

        event = threading.Event()
        worker_stop = event
        running = True

    threading.Thread(
        target=demo_task,
        args=(event,),
        daemon=True
    ).start()

    add_log("Restart requested")
    return jsonify({"status": "Restarted"})


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
)
