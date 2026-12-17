import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from integracao.gateway.telemetry import build_telemetry


SCHEMA = json.loads(
    (Path(__file__).parents[2] / "docs" / "arquitetura" / "telemetria.schema.json").read_text(
        encoding="utf-8"
    )
)


def test_normal_snapshot_matches_telemetry_schema():
    registers = [0] * 42
    registers[1] = 2
    registers[3] = 0b101
    registers[4] = 0b100010
    registers[5] = 2
    registers[7] = 1645
    registers[8] = 421
    registers[9] = 1
    registers[10] = 2452
    registers[11] = 650
    registers[12] = 1
    registers[13] = 1075
    registers[15] = 2290
    registers[16] = 1
    registers[17] = 3120
    registers[18] = 1
    registers[19] = 1
    registers[21] = 800
    registers[22] = 0
    registers[23] = 1
    registers[25] = 1
    registers[26:28] = [0, 1_800_000_000]
    registers[30:32] = [0, 18273]
    registers[32:34] = [0, 3141592]
    registers[37] = 48
    registers[38] = 6

    payload = build_telemetry(
        registers, received_at=datetime(2026, 12, 17, tzinfo=timezone.utc)
    )

    Draft202012Validator(SCHEMA, format_checker=FormatChecker()).validate(payload)
    assert payload["solo"]["indice_pct"] == 42.1
    assert payload["seq"] == 18273
    assert payload["saidas"]["bomba"] is True
    assert payload["saidas"]["luz"] is True


def test_alarm_and_communication_flags_are_preserved():
    registers = [0] * 42
    registers[1] = 3
    registers[2] = (1 << 3) | (1 << 4)
    registers[9] = 1
    registers[12] = 1
    registers[16] = 1
    registers[18] = 1

    payload = build_telemetry(
        registers,
        received_at=datetime(2026, 12, 17, tzinfo=timezone.utc),
        communication_ok=False,
    )

    assert payload["alarmes"] == ["NIVEL_BAIXO", "TIMEOUT_BOMBA", "COMUNICACAO"]
