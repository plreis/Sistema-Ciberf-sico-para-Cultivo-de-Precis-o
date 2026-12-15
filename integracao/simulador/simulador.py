#!/usr/bin/env python3
"""SCCP Modbus TCP simulator based on mapa_modbus_v1.csv."""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path
from typing import Iterable

try:
    from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
    from pymodbus.server import StartTcpServer
except ImportError as exc:
    raise SystemExit("Instale as dependencias: pip install -r integracao/requirements.txt") from exc


MAP_CSV = Path(__file__).resolve().parents[2] / "docs" / "arquitetura" / "mapa_modbus_v1.csv"


def u16(value: int) -> int:
    return value & 0xFFFF


class SccpSimulator:
    def __init__(self) -> None:
        self.ir = [0] * 42
        self.hr = [0] * 128
        self.boot_id = int(time.time()) & 0xFFFFFFFF
        self.last_cmd_seq = 0
        self.last_cmd_result = 0
        self.started = time.monotonic()

        self.ir[0] = 100
        self.ir[1] = 2
        self.ir[3] = 0
        self.ir[4] = 0
        self.ir[5] = 0
        self.ir[6] = 2048
        self.ir[7] = 1650
        self.ir[8] = 420
        self.ir[9] = 1
        self.ir[10] = 2452
        self.ir[11] = 650
        self.ir[12] = 1
        self.ir[13] = 1075
        self.ir[14] = 1
        self.ir[15] = 2290
        self.ir[16] = 1
        self.ir[17] = 3120
        self.ir[18] = 1
        self.ir[19] = 1
        self.ir[22] = 0
        self.ir[23] = 1
        self.ir[24] = 1
        self.ir[25] = 1
        self.ir[32] = (self.boot_id >> 16) & 0xFFFF
        self.ir[33] = self.boot_id & 0xFFFF

        defaults = [350, 550, 8, 1200, 30, 1000, 2800, 2600, 800, 700,
                    360, 1320, 800, 20, 120, 1]
        self.hr[0:16] = defaults

    def tick(self, scenario: str) -> None:
        elapsed = int(time.monotonic() - self.started)
        seq = elapsed
        utc = int(time.time())

        soil_index = 420 - min(elapsed // 3, 250)
        soil_q = 1
        alarm = 0
        level = 1
        substrate_q = 1
        air_q = 1

        if scenario == "solo-secando":
            soil_index = 420 - min(elapsed // 2, 390)
        elif scenario == "nivel-baixo":
            level = 2
            alarm |= 1 << 3
        elif scenario == "sensor-falho":
            soil_q = 2
            soil_index = 0
            alarm |= 1 << 0

        self.ir[2] = alarm
        self.ir[8] = u16(soil_index)
        self.ir[9] = soil_q
        self.ir[19] = level
        self.ir[22] = 0 if elapsed < 5 else elapsed % 8
        self.ir[26] = (utc >> 16) & 0xFFFF
        self.ir[27] = utc & 0xFFFF
        uptime = elapsed
        self.ir[28] = (uptime >> 16) & 0xFFFF
        self.ir[29] = uptime & 0xFFFF
        self.ir[30] = (seq >> 16) & 0xFFFF
        self.ir[31] = seq & 0xFFFF
        self.ir[34] = self.last_cmd_seq
        self.ir[35] = self.last_cmd_result
        self.ir[39] = 1
        self.ir[40] = 1

    def apply_command(self) -> None:
        if len(self.hr) < 38:
            return
        cmd_seq = self.hr[34]
        if cmd_seq == 0:
            return
        cmd_boot_hi = self.hr[32]
        cmd_boot_lo = self.hr[33]
        if (cmd_boot_hi << 16 | cmd_boot_lo) != self.boot_id:
            self.last_cmd_result = 7
        elif cmd_seq == self.last_cmd_seq:
            return
        elif self.hr[36] == 0:
            self.last_cmd_result = 1
            self.ir[3] &= ~1
        elif self.hr[35] == 1 and self.ir[19] != 2:
            self.last_cmd_result = 1
            self.ir[3] |= 1
            self.ir[4] = (self.ir[4] & ~0b11) | 1
        else:
            self.last_cmd_result = 4
        self.last_cmd_seq = cmd_seq


def validate_map() -> None:
    required = {
        "map_version": 0,
        "global_state": 1,
        "soil_index": 8,
        "boot_id_hi": 32,
        "ai_flags": 67,
    }
    with MAP_CSV.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = {row["nome"]: int(row["offset"]) for row in rows}
    missing = {name: offset for name, offset in required.items() if names.get(name) != offset}
    if missing:
        raise RuntimeError(f"Mapa Modbus inconsistente: {missing}")


def run(host: str, port: int, scenario: str) -> None:
    validate_map()
    simulator = SccpSimulator()

    ir_block = ModbusSequentialDataBlock(0, simulator.ir)
    hr_block = ModbusSequentialDataBlock(0, [0] * 128)
    slave = ModbusSlaveContext(di=ModbusSequentialDataBlock(0, [0] * 128),
                               co=ModbusSequentialDataBlock(0, [0] * 128),
                               hr=hr_block, ir=ir_block)
    context = ModbusServerContext(slaves={1: slave}, single=False)

    def update() -> None:
        while True:
            simulator.tick(scenario)
            for address, value in enumerate(simulator.ir):
                ir_block.setValues(address, [u16(value)])
            for address in range(128):
                values = hr_block.getValues(address, 1)
                simulator.hr[address] = values[0]
            simulator.apply_command()
            for address, value in enumerate(simulator.hr):
                hr_block.setValues(address, [u16(value)])
            time.sleep(1)

    import threading
    threading.Thread(target=update, daemon=True).start()
    print(f"SCCP Modbus TCP: {host}:{port} unit=1 scenario={scenario}")
    StartTcpServer(context=context, address=(host, port))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--scenario", choices=["normal", "solo-secando", "nivel-baixo", "sensor-falho"],
                        default="normal")
    args = parser.parse_args()
    run(args.host, args.port, args.scenario)


if __name__ == "__main__":
    main()
