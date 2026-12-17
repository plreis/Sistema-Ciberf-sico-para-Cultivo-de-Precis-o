"""SCCP OPC UA server backed by the Modbus TCP data source."""

from __future__ import annotations

import asyncio
import os
import time

from asyncua import Server, ua
from asyncua.common.methods import uamethod
from asyncua.server.user_managers import User
from asyncua.crypto.permission_rules import UserRole
from pymodbus.client import ModbusTcpClient


MODBUS_HOST = os.getenv("SCCP_MODBUS_HOST", "modbus-simulator")
MODBUS_PORT = int(os.getenv("SCCP_MODBUS_PORT", "502"))
OPC_ENDPOINT = os.getenv(
    "SCCP_OPC_ENDPOINT", "opc.tcp://0.0.0.0:4840/sccp"
)
class PasswordUserManager:
    def get_user(self, iserver, username=None, password=None, certificate=None):
        operator_password = os.environ.get("SCCP_OPC_OPERATOR_PASSWORD")
        if username == "operador" and password == operator_password and operator_password:
            return User(role=UserRole.Admin, name=username)
        if username is None and password is None and certificate is None:
            return None
        return None


def u32(high: int, low: int) -> int:
    return ((high & 0xFFFF) << 16) | (low & 0xFFFF)


async def main() -> None:
    server = Server(user_manager=PasswordUserManager())
    await server.init()
    server.set_endpoint(OPC_ENDPOINT)
    cert_path = os.getenv("SCCP_OPC_CERT_PATH", "/tmp/opcua_cert.pem")
    key_path = os.getenv("SCCP_OPC_KEY_PATH", "/tmp/opcua_key.pem")
    if not (os.path.exists(cert_path) and os.path.exists(key_path)):
        import subprocess
        subprocess.run(
            [
                "openssl", "req", "-x509", "-newkey", "rsa:2048",
                "-keyout", key_path, "-out", cert_path,
                "-days", "365", "-nodes", "-subj", "/CN=sccp-opcua/O=UTFPR",
            ],
            check=False,
            capture_output=True,
        )
    if os.path.exists(cert_path) and os.path.exists(key_path):
        await server.load_certificate(cert_path)
        await server.load_private_key(key_path)
        server.set_security_policy([
            ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt,
            ua.SecurityPolicyType.NoSecurity,
        ])
    await server.register_namespace("urn:utfpr:sccp:v1")

    objects = server.nodes.objects
    idx = await server.get_namespace_index("urn:utfpr:sccp:v1")
    sccp = await objects.add_object(idx, "SCCP")
    zone = await sccp.add_object(idx, "Zona01")
    sistema = await sccp.add_object(idx, "Sistema")

    variables: dict[str, object] = {
        "Estado": await sistema.add_variable(idx, "Estado", 0),
        "Alarmes": await sistema.add_variable(idx, "Alarmes", 0),
        "BootId": await sistema.add_variable(idx, "BootId", 0),
        "RelogioValido": await sistema.add_variable(idx, "RelogioValido", False),
        "ComunicacaoOk": await sistema.add_variable(idx, "ComunicacaoOk", False),
        "IndiceSolo": await zone.add_variable(idx, "IndiceSolo", 0.0),
        "TemperaturaAr": await zone.add_variable(idx, "TemperaturaAr", 0.0),
        "UmidadeAr": await zone.add_variable(idx, "UmidadeAr", 0.0),
        "VPD": await zone.add_variable(idx, "VPD", 0.0),
        "TemperaturaSubstrato": await zone.add_variable(idx, "TemperaturaSubstrato", 0.0),
        "Nivel": await zone.add_variable(idx, "Nivel", 0),
    }
    for variable in variables.values():
        await variable.set_writable(False)

    modbus = ModbusTcpClient(MODBUS_HOST, port=MODBUS_PORT)

    async def poll_modbus() -> None:
        while True:
            if not modbus.connected:
                modbus.connect()
            response = modbus.read_input_registers(0, count=42, device_id=1)
            if response.isError():
                await variables["ComunicacaoOk"].write_value(False)
            else:
                registers = response.registers
                await variables["ComunicacaoOk"].write_value(True)
                await variables["Estado"].write_value(registers[1])
                await variables["Alarmes"].write_value(registers[2])
                await variables["BootId"].write_value(u32(registers[32], registers[33]))
                await variables["RelogioValido"].write_value(bool(registers[25]))
                await variables["IndiceSolo"].write_value(registers[8] * 0.1)
                await variables["TemperaturaAr"].write_value(registers[10] * 0.01)
                await variables["UmidadeAr"].write_value(registers[11] * 0.1)
                await variables["VPD"].write_value(registers[13] * 0.001)
                await variables["TemperaturaSubstrato"].write_value(registers[15] * 0.01)
                await variables["Nivel"].write_value(registers[19])
            await asyncio.sleep(1)

    @uamethod
    async def solicitar_irrigacao(parent, duration) -> int:
        if duration <= 0:
            return 3
        if not modbus.connected:
            modbus.connect()
        boot_response = modbus.read_input_registers(32, count=2, device_id=1)
        if boot_response.isError():
            return 3
        boot_id = u32(boot_response.registers[0], boot_response.registers[1])
        sequence = int(time.time_ns() & 0xFFFF)
        command = [boot_id >> 16, boot_id & 0xFFFF, sequence, 1, 1, duration, 500]
        response = modbus.write_registers(32, command, device_id=1)
        return 0 if not response.isError() else 3

    metodos = await sccp.add_object(idx, "Metodos")
    await metodos.add_method(
        idx,
        "SolicitarIrrigacao",
        solicitar_irrigacao,
        [ua.VariantType.UInt16],
        [ua.VariantType.Int32],
    )

    async with server:
        poll_task = asyncio.create_task(poll_modbus())
        try:
            await asyncio.Future()
        finally:
            poll_task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
