import csv
from pathlib import Path


MAP_CSV = (
    Path(__file__).resolve().parents[2] / "docs" / "arquitetura" / "mapa_modbus_v1.csv"
)


def load_modbus_map() -> list[dict[str, str]]:
    with MAP_CSV.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def block(table: str, first: int, length: int) -> list[dict[str, str]]:
    return [
        row
        for row in load_modbus_map()
        if row["tabela"] == table and first <= int(row["offset"]) < first + length
    ]


def validate_modbus_map() -> None:
    rows = load_modbus_map()
    offsets: set[tuple[str, int]] = set()
    names: dict[str, tuple[str, int]] = {}
    for row in rows:
        key = (row["tabela"], int(row["offset"]))
        if key in offsets:
            raise ValueError(f"Offset Modbus duplicado: {key}")
        if row["nome"] in names:
            raise ValueError(f"Nome Modbus duplicado: {row['nome']}")
        offsets.add(key)
        names[row["nome"]] = key

    required = {
        "map_version": ("IR", 0),
        "global_state": ("IR", 1),
        "soil_index": ("IR", 8),
        "boot_id_hi": ("IR", 32),
        "water_ml_today": ("IR", 41),
        "soil_dry_threshold": ("HR", 0),
        "config_rev_candidate": ("HR", 15),
        "cmd_boot_id_hi": ("HR", 32),
        "cmd_argument": ("HR", 38),
        "cal_soil_mv_dry": ("HR", 48),
        "cal_light_threshold": ("HR", 51),
        "ai_seq": ("HR", 64),
        "ai_flags": ("HR", 67),
    }
    missing = {
        name: expected
        for name, expected in required.items()
        if names.get(name) != expected
    }
    if missing:
        raise ValueError(f"Mapa Modbus incompleto ou divergente: {missing}")

    if {offset for table, offset in offsets if table == "IR"} != set(range(42)):
        raise ValueError(
            "O bloco de input registers deve cobrir exatamente os offsets 0–41"
        )
    expected_hr = (
        set(range(16)) | set(range(32, 39)) | set(range(48, 52)) | set(range(64, 68))
    )
    if {offset for table, offset in offsets if table == "HR"} != expected_hr:
        raise ValueError(
            "Holding registers não correspondem aos blocos v1 definidos no contrato"
        )
