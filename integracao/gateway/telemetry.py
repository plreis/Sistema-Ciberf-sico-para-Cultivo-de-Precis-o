"""Translate SCCP Modbus snapshots into the MQTT telemetry contract."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable


QUALITY = ("AUSENTE", "VALIDA", "ERRO", "OBSOLETA", "SEM_CALIBRACAO")
AIR_QUALITY = ("AUSENTE", "VALIDA", "ERRO", "OBSOLETA")
STATES = ("BOOT", "SELF_TEST", "READY", "FAULT", "MAINTENANCE")
MODES = ("OFF", "MANUAL", "AUTO")
PUMP_STATES = ("IDLE", "DOSING", "ABSORPTION", "LOCKOUT")
LEVELS = ("DESCONHECIDO", "OK", "BAIXO")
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


def u32(high: int, low: int) -> int:
    return ((high & 0xFFFF) << 16) | (low & 0xFFFF)


def enum_name(values: Iterable[str], index: int) -> str:
    values = tuple(values)
    return values[index] if 0 <= index < len(values) else "AUSENTE"


def build_telemetry(
    registers: list[int],
    *,
    received_at: datetime | None = None,
    communication_ok: bool = True,
) -> dict[str, object]:
    """Build a contract payload from 42 zero-based Modbus IR registers."""
    if len(registers) < 42:
        raise ValueError("Expected at least 42 IR registers")

    received_at = received_at or datetime.now(timezone.utc)
    clock_valid = bool(registers[25])
    if clock_valid:
        ts = datetime.fromtimestamp(u32(registers[26], registers[27]), timezone.utc)
    else:
        ts = received_at.astimezone(timezone.utc)

    outputs = registers[3]
    modes = registers[4]
    soil_quality = enum_name(QUALITY, registers[9])
    air_quality = enum_name(AIR_QUALITY, registers[12])
    substrate_quality = enum_name(AIR_QUALITY, registers[16])
    light_quality = enum_name(AIR_QUALITY, registers[18])

    alarms: list[str] = []
    for bit, name in enumerate(ALARM_NAMES):
        if registers[2] & (1 << bit):
            alarms.append(name)
    if not communication_ok:
        alarms.append("COMUNICACAO")

    return {
        "ts": ts.isoformat().replace("+00:00", "Z"),
        "boot_id": u32(registers[32], registers[33]),
        "seq": u32(registers[30], registers[31]),
        "estado": enum_name(STATES, registers[1]),
        "solo": {
            "indice_pct": registers[8] * 0.1,
            "mv": registers[7],
            "q": soil_quality,
            "idade_s": registers[22],
        },
        "ar": {
            "t_c": registers[10] * 0.01,
            "ur_pct": registers[11] * 0.1,
            "vpd_kpa": registers[13] * 0.001,
            "q": air_quality,
            "idade_s": registers[23],
        },
        "substrato": {
            "t_c": registers[15] * 0.01,
            "q": substrate_quality,
        },
        "luz": {
            "ldr": registers[17],
            "dimer_pct": registers[21] * 0.1,
            "q": light_quality,
        },
        "nivel": enum_name(LEVELS, registers[19]),
        "saidas": {
            "bomba": bool(outputs & (1 << 0)),
            "exaustor": bool(outputs & (1 << 1)),
            "luz": bool(outputs & (1 << 2)),
        },
        "modos": {
            "bomba": enum_name(MODES, modes & 0b11),
            "exaustor": enum_name(MODES, (modes >> 2) & 0b11),
            "luz": enum_name(MODES, (modes >> 4) & 0b11),
        },
        "bomba": {
            "estado": enum_name(PUMP_STATES, registers[5]),
            "s_hoje": registers[37],
            "pulsos_hoje": registers[38],
        },
        "alarmes": alarms,
    }
