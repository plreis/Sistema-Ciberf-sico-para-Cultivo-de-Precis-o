import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "docs" / "arquitetura" / "mapa_modbus_v1.csv"
SCHEMA = ROOT / "docs" / "arquitetura" / "telemetria.schema.json"


def load_rows():
    with MAP.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_map_v1_ir_snapshot_and_key_blocks():
    rows = load_rows()
    by_name = {row["nome"]: (row["tabela"], int(row["offset"])) for row in rows}
    assert by_name["map_version"] == ("IR", 0)
    assert by_name["soil_index"] == ("IR", 8)
    assert by_name["boot_id_hi"] == ("IR", 32)
    assert by_name["water_ml_today"] == ("IR", 41)
    assert by_name["soil_dry_threshold"] == ("HR", 0)
    assert by_name["ai_flags"] == ("HR", 67)


def test_map_offsets_are_unique_per_table():
    rows = load_rows()
    seen = set()
    for row in rows:
        key = (row["tabela"], int(row["offset"]))
        assert key not in seen, f"offset duplicado: {key}"
        seen.add(key)


def test_telemetry_schema_accepts_valid_example():
    jsonschema = __import__("jsonschema")
    example = {
        "ts": "2026-11-18T14:05:10Z", "boot_id": 3141592, "seq": 18273,
        "estado": "READY",
        "solo": {"indice_pct": 42.1, "mv": 1645, "q": "VALIDA", "idade_s": 0},
        "ar": {"t_c": 24.52, "ur_pct": 65.0, "vpd_kpa": 1.075, "q": "VALIDA", "idade_s": 1},
        "substrato": {"t_c": 22.90, "q": "VALIDA"},
        "luz": {"ldr": 3120, "dimer_pct": 80.0, "q": "VALIDA"},
        "nivel": "OK",
        "saidas": {"bomba": False, "exaustor": True, "luz": True},
        "modos": {"bomba": "AUTO", "exaustor": "AUTO", "luz": "AUTO"},
        "bomba": {"estado": "ABSORPTION", "s_hoje": 48, "pulsos_hoje": 6},
        "alarmes": [],
    }
    jsonschema.validate(example, json.loads(SCHEMA.read_text(encoding="utf-8")))
