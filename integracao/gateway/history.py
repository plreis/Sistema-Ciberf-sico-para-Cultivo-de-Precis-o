"""Persist SCCP MQTT telemetry in SQLite and export CSV snapshots."""

from __future__ import annotations

import csv
import json
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import paho.mqtt.client as mqtt


MQTT_HOST = os.getenv("SCCP_MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("SCCP_MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("SCCP_MQTT_USERNAME", "gateway")
MQTT_TOPIC = os.getenv(
    "SCCP_MQTT_TELEMETRY_TOPIC", "sccp/v1/utfpr/zona01/telemetria"
)
DATA_DIR = Path(os.getenv("SCCP_HISTORY_DIR", "/data"))
DATABASE = DATA_DIR / "sccp_history.sqlite"
CSV_FILE = DATA_DIR / "sccp_history.csv"
EXPORT_INTERVAL = float(os.getenv("SCCP_HISTORY_EXPORT_SECONDS", "60"))


SCHEMA = """
CREATE TABLE IF NOT EXISTS telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    received_at TEXT NOT NULL,
    ts TEXT NOT NULL,
    boot_id INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    estado TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS telemetry_ts_idx ON telemetry(ts);
"""


def connect_database(path: Path = DATABASE) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA)
    return connection


def insert_telemetry(connection: sqlite3.Connection, payload: dict[str, object]) -> None:
    received_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    connection.execute(
        """
        INSERT INTO telemetry (received_at, ts, boot_id, seq, estado, payload)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            received_at,
            payload["ts"],
            payload["boot_id"],
            payload["seq"],
            payload["estado"],
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        ),
    )
    connection.commit()


CSV_COLUMNS = ("id", "received_at", "ts", "boot_id", "seq", "estado", "payload")


def export_csv(connection: sqlite3.Connection, path: Path = CSV_FILE) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = connection.execute(
        "SELECT id, received_at, ts, boot_id, seq, estado, payload "
        "FROM telemetry ORDER BY id"
    ).fetchall()
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)
    return len(rows)


def run() -> None:
    password = os.environ["SCCP_MQTT_PASSWORD"]
    connect_database().close()

    def on_connect(client, userdata, flags, reason_code, properties) -> None:
        if reason_code != 0:
            raise RuntimeError(f"MQTT connection refused: {reason_code}")
        client.subscribe(MQTT_TOPIC, qos=0)

    def on_message(client, userdata, message) -> None:
        try:
            payload = json.loads(message.payload.decode("utf-8"))
            with connect_database() as message_connection:
                insert_telemetry(message_connection, payload)
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError) as error:
            print(f"Discarded invalid telemetry: {error}")

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="sccp-history",
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(MQTT_USERNAME, password)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    client.loop_start()

    try:
        while True:
            with connect_database() as export_connection:
                export_csv(export_connection)
            time.sleep(EXPORT_INTERVAL)
    finally:
        client.disconnect()


if __name__ == "__main__":
    run()
