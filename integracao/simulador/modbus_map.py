import csv
from pathlib import Path


MAP_CSV = Path(__file__).resolve().parents[2] / "docs" / "arquitetura" / "mapa_modbus_v1.csv"


def load_modbus_map() -> list[dict[str, str]]:
    with MAP_CSV.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def block(table: str, first: int, length: int) -> list[dict[str, str]]:
    return [
        row
        for row in load_modbus_map()
        if row["tabela"] == table and first <= int(row["offset"]) < first + length
    ]
