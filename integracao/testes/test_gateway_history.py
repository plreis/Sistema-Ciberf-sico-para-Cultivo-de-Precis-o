import csv

from integracao.gateway.history import (
    CSV_COLUMNS,
    connect_database,
    export_csv,
    insert_telemetry,
)


def test_history_inserts_and_exports_telemetry(tmp_path):
    database = tmp_path / "history.sqlite"
    csv_file = tmp_path / "history.csv"
    connection = connect_database(database)
    payload = {
        "ts": "2026-12-17T14:00:00Z",
        "boot_id": 123,
        "seq": 456,
        "estado": "READY",
    }

    insert_telemetry(connection, payload)
    assert export_csv(connection, csv_file) == 1

    with csv_file.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert tuple(rows[0]) == CSV_COLUMNS
    assert rows[0]["boot_id"] == "123"
    assert rows[0]["estado"] == "READY"
    connection.close()
