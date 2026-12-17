#!/usr/bin/env python3
"""Serve the SCCP v1 Modbus register map for development without an ESP32."""

from __future__ import annotations

import argparse
import os
import threading
import time

try:
    from pymodbus.constants import ExcCodes
    from pymodbus.datastore import (
        ModbusDeviceContext,
        ModbusServerContext,
        ModbusSparseDataBlock,
    )
    from pymodbus.server import StartTcpServer
except ImportError as exc:
    raise SystemExit(
        "Instale as dependencias: pip install -r integracao/requirements.txt"
    ) from exc

try:
    from integracao.simulador.model import ILLEGAL_ADDRESS, ILLEGAL_VALUE, SccpSimulator
    from integracao.simulador.modbus_map import validate_modbus_map
except ModuleNotFoundError:
    from model import ILLEGAL_ADDRESS, ILLEGAL_VALUE, SccpSimulator
    from modbus_map import validate_modbus_map


class SccpDeviceContext(ModbusDeviceContext):
    def __init__(
        self,
        simulator: SccpSimulator,
        ir_block: ModbusSparseDataBlock,
        hr_block: ModbusSparseDataBlock,
    ) -> None:
        super().__init__(
            di=ModbusSparseDataBlock(),
            co=ModbusSparseDataBlock(),
            ir=ir_block,
            hr=hr_block,
        )
        self.simulator = simulator

    def getValues(self, func_code: int, address: int, count: int = 1):
        if func_code == 4:
            allowed = 0 <= address and address + count <= 42
        elif func_code == 3:
            allowed = (0 <= address and address + count <= 16) or (
                64 <= address and address + count <= 68
            )
        else:
            allowed = False
        if not allowed:
            return ExcCodes.ILLEGAL_ADDRESS
        with self.simulator.lock:
            return super().getValues(func_code, address, count)

    def setValues(self, func_code: int, address: int, values: list[int]):
        if func_code != 16:
            return ExcCodes.ILLEGAL_ADDRESS
        with self.simulator.lock:
            result = self.simulator.write_holding_block(address, list(values))
            if result == ILLEGAL_ADDRESS:
                return ExcCodes.ILLEGAL_ADDRESS
            if result == ILLEGAL_VALUE:
                return ExcCodes.ILLEGAL_VALUE
            return super().setValues(func_code, address, values)


def create_context(
    simulator: SccpSimulator,
) -> tuple[ModbusServerContext, ModbusSparseDataBlock]:
    # ModbusDeviceContext adds one to protocol offsets internally.
    ir_block = ModbusSparseDataBlock({1: simulator.ir.copy()})
    hr_block = ModbusSparseDataBlock(
        {
            1: simulator.hr[0:16],
            33: simulator.hr[32:39],
            49: simulator.hr[48:52],
            65: simulator.hr[64:68],
        }
    )
    device = SccpDeviceContext(simulator, ir_block, hr_block)
    return ModbusServerContext(devices={1: device}, single=False), ir_block


def run(host: str, port: int, scenario: str) -> None:
    validate_modbus_map()
    simulator = SccpSimulator()
    context, ir_block = create_context(simulator)

    def update_inputs() -> None:
        while True:
            registers = simulator.tick(scenario)
            with simulator.lock:
                ir_block.setValues(1, registers)
            time.sleep(1)

    threading.Thread(target=update_inputs, name="sccp-simulator", daemon=True).start()
    print(f"SCCP Modbus TCP listening at {host}:{port}, unit=1, scenario={scenario}")
    StartTcpServer(context=context, address=(host, port))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host", default="127.0.0.1", help="bind address (default: localhost only)"
    )
    parser.add_argument(
        "--port", type=int, default=502, help="Modbus TCP port (default: 502)"
    )
    parser.add_argument(
        "--scenario",
        choices=[
            "normal",
            "solo-secando",
            "nivel-baixo",
            "sensor-falho",
            "timeout-bomba",
            "relogio-invalido",
            "luz-nao-confirmada",
            "temperatura-alta",
            "temperatura-baixa",
        ],
        default=os.environ.get("SCCP_SIMULATOR_SCENARIO", "normal"),
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()
    run(args.host, args.port, args.scenario)


if __name__ == "__main__":
    main()
