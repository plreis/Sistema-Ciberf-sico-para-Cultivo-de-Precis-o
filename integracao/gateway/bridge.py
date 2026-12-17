"""Modbus-to-MQTT bridge for the SCCP gateway."""

from __future__ import annotations

import os
import json
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from pymodbus.client import ModbusTcpClient

from integracao.gateway.telemetry import build_telemetry


MODBUS_HOST = os.getenv("SCCP_MODBUS_HOST", "modbus-simulator")
MODBUS_PORT = int(os.getenv("SCCP_MODBUS_PORT", "502"))
MQTT_HOST = os.getenv("SCCP_MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("SCCP_MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("SCCP_MQTT_USERNAME", "gateway")
MQTT_PASSWORD = os.environ["SCCP_MQTT_PASSWORD"]
ROOT_TOPIC = os.getenv(
    "SCCP_MQTT_ROOT", "sccp/v1/utfpr/zona01"
)
POLL_INTERVAL = float(os.getenv("SCCP_MODBUS_POLL_SECONDS", "1"))
TELEMETRY_INTERVAL = float(os.getenv("SCCP_TELEMETRY_SECONDS", "5"))


ALARM_NAMES = (
    "SOLO",
    "AR",
    "SUBSTRATO_T",
    "NIVEL_BAIXO",
    "TIMEOUT_BOMBA",
    "RELOGIO",
    "CONFIG",
    "LUZ_NAO_CONFIRMADA",
    "TEMP_ALTA",
    "TEMP_BAIXA",
    "COTA_DIARIA",
    "SAIDA",
)


def mqtt_client() -> mqtt.Client:
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="sccp-gateway",
        protocol=mqtt.MQTTv311,
    )
    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    client.loop_start()
    return client


def active_alarms(registers: list[int]) -> set[str]:
    alarm_word = registers[2]
    active = {
        name for bit, name in enumerate(ALARM_NAMES) if alarm_word & (1 << bit)
    }
    return active


def publish_state(client: mqtt.Client, payload: dict[str, object]) -> None:
    state = {
        "ts": payload["ts"],
        "boot_id": payload["boot_id"],
        "seq": payload["seq"],
        "estado": payload["estado"],
        "saidas": payload["saidas"],
        "modos": payload["modos"],
        "comunicacao": True,
    }
    client.publish(f"{ROOT_TOPIC}/estado", payload=json.dumps(state), qos=1, retain=True)


def run() -> None:
    modbus = ModbusTcpClient(MODBUS_HOST, port=MODBUS_PORT)
    mqtt_client_instance = mqtt_client()
    previous_alarms: set[str] = set()
    last_telemetry = 0.0
    last_state = 0.0

    print(
        f"Bridge started: Modbus {MODBUS_HOST}:{MODBUS_PORT}, MQTT {MQTT_HOST}:{MQTT_PORT}"
    )
    while True:
        loop_started = time.monotonic()
        if not modbus.connected:
            modbus.connect()
        response = modbus.read_input_registers(0, count=42, device_id=1)
        if response.isError():
            registers = [0] * 42
            communication_ok = False
        else:
            registers = response.registers
            communication_ok = True

        payload = build_telemetry(
            registers,
            received_at=datetime.now(timezone.utc),
            communication_ok=communication_ok,
        )
        now = time.monotonic()
        if now - last_telemetry >= TELEMETRY_INTERVAL:
            mqtt_client_instance.publish(
                f"{ROOT_TOPIC}/telemetria",
                payload=json.dumps(payload, ensure_ascii=False),
                qos=0,
                retain=False,
            )
            last_telemetry = now

        if now - last_state >= 60:
            publish_state(mqtt_client_instance, payload)
            last_state = now

        alarms = set(payload["alarmes"])

        for alarm in sorted(alarms - previous_alarms):
            mqtt_client_instance.publish(
                f"{ROOT_TOPIC}/alarmes",
                payload=json.dumps(
                    {
                        "ts": payload["ts"],
                        "alarme": alarm,
                        "ativo": True,
                        "origem": "gateway",
                    },
                    ensure_ascii=False,
                ),
                qos=1,
                retain=False,
            )
        for alarm in sorted(previous_alarms - alarms):
            mqtt_client_instance.publish(
                f"{ROOT_TOPIC}/alarmes",
                payload=json.dumps(
                    {
                        "ts": payload["ts"],
                        "alarme": alarm,
                        "ativo": False,
                        "origem": "gateway",
                    },
                    ensure_ascii=False,
                ),
                qos=1,
                retain=False,
            )
        previous_alarms = alarms

        elapsed = time.monotonic() - loop_started
        time.sleep(max(0, POLL_INTERVAL - elapsed))


if __name__ == "__main__":
    run()
