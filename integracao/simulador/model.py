"""Pure SCCP v1 register model used by the Modbus simulator."""

from __future__ import annotations

import secrets
import threading
import time


ILLEGAL_ADDRESS = 2
ILLEGAL_VALUE = 3

_CONFIG_BLOCK = (0, 16)
_COMMAND_BLOCK = (32, 7)
_CALIBRATION_BLOCK = (48, 4)
_AI_BLOCK = (64, 4)
_HOLDING_BLOCKS = (_CONFIG_BLOCK, _COMMAND_BLOCK, _CALIBRATION_BLOCK, _AI_BLOCK)


class SccpSimulator:
    def __init__(
        self,
        boot_id: int | None = None,
        started_at: float | None = None,
    ) -> None:
        self.lock = threading.RLock()
        self.boot_id = secrets.randbits(32) if boot_id is None else boot_id & 0xFFFFFFFF
        self.started_at = time.monotonic() if started_at is None else started_at
        self._last_valid_soil_at = self.started_at
        self._last_command_sequence = 0
        self._last_command_content: tuple[int, ...] | None = None
        self._last_command_result = 0
        self._manual_deadlines: dict[int, float] = {}
        self._outputs = 0
        self._modes = {1: 0, 2: 0, 3: 0}
        self._pump_duty = 0
        self._led_dim = 0

        self.ir = [0] * 42
        self.hr = [0] * 68
        self.hr[0:16] = [
            350,
            550,
            8,
            1200,
            30,
            1000,
            2800,
            2600,
            800,
            700,
            360,
            1320,
            800,
            20,
            120,
            2,
        ]
        self.ir[0] = 100
        self.ir[1] = 2
        self.ir[6] = 2320
        self.ir[7] = 1870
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
        self.ir[25] = 1
        self.ir[39] = 1
        self._write_u32(self.ir, 32, self.boot_id)

    @staticmethod
    def _write_u32(registers: list[int], address: int, value: int) -> None:
        registers[address] = (value >> 16) & 0xFFFF
        registers[address + 1] = value & 0xFFFF

    @staticmethod
    def _valid_u16(values: list[int]) -> bool:
        return all(isinstance(value, int) and 0 <= value <= 0xFFFF for value in values)

    @staticmethod
    def _valid_config(values: list[int], current_revision: int) -> bool:
        dry, wet, dose, absorption, pump_max, pump_duty = values[:6]
        fan_on_temp, fan_off_temp, fan_on_rh, fan_off_rh = values[6:10]
        light_on, light_off, dim_max, ramp, daily_max, candidate_revision = values[
            10:16
        ]
        return (
            0 <= dry <= 1000
            and dry < wet <= 1000
            and 1 <= dose <= pump_max <= 120
            and 60 <= absorption <= 7200
            and 100 <= pump_duty <= 1000
            and 1500 <= fan_on_temp <= 4500
            and 1500 <= fan_off_temp < fan_on_temp
            and 300 <= fan_on_rh <= 1000
            and 300 <= fan_off_rh < fan_on_rh
            and 0 <= light_on <= 1439
            and 0 <= light_off <= 1439
            and 0 <= dim_max <= 1000
            and 0 <= ramp <= 120
            and 0 <= daily_max <= 1800
            and candidate_revision > current_revision
        )

    def _set_output(self, actuator: int, enabled: bool) -> None:
        bit = 1 << (actuator - 1)
        if enabled:
            self._outputs |= bit
        else:
            self._outputs &= ~bit
            self._manual_deadlines.pop(actuator, None)

    def _set_mode(self, actuator: int, mode: int) -> None:
        self._modes[actuator] = mode

    def _sync_status_registers(self) -> None:
        self.ir[3] = self._outputs
        self.ir[4] = self._modes[1] | (self._modes[2] << 2) | (self._modes[3] << 4)
        self.ir[5] = 1 if self._outputs & 1 else 0
        self.ir[20] = self._pump_duty if self._outputs & 1 else 0
        self.ir[21] = self._led_dim if self._outputs & 4 else 0

    def tick(
        self,
        scenario: str = "normal",
        *,
        monotonic_now: float | None = None,
        utc_now: float | None = None,
    ) -> list[int]:
        alarm_scenarios = {
            "normal",
            "solo-secando",
            "nivel-baixo",
            "sensor-falho",
            "timeout-bomba",
            "relogio-invalido",
            "luz-nao-confirmada",
            "temperatura-alta",
            "temperatura-baixa",
        }
        if scenario not in alarm_scenarios:
            raise ValueError(f"Cenário desconhecido: {scenario}")

        now = time.monotonic() if monotonic_now is None else monotonic_now
        utc = int(time.time() if utc_now is None else utc_now)
        elapsed = max(0, int(now - self.started_at))

        with self.lock:
            for actuator, deadline in list(self._manual_deadlines.items()):
                if now >= deadline:
                    self._set_output(actuator, False)

            alarms = 0
            self.ir[15] = 2290
            self.ir[18] = 1
            self.ir[25] = 1
            self.ir[19] = 2 if scenario == "nivel-baixo" else 1
            if self.ir[19] == 2:
                alarms |= 1 << 3
                self._set_output(1, False)

            if scenario == "solo-secando":
                self.ir[8] = max(0, 420 - elapsed // 2)
                self.ir[9] = 1
                self._last_valid_soil_at = now
            elif scenario == "sensor-falho":
                self.ir[9] = 2
                alarms |= 1 << 0
            else:
                self.ir[8] = 420
                self.ir[9] = 1
                self._last_valid_soil_at = now

            if scenario == "timeout-bomba":
                alarms |= 1 << 4
                self._set_output(1, False)
            elif scenario == "relogio-invalido":
                alarms |= 1 << 5
                self.ir[25] = 0
            elif scenario == "luz-nao-confirmada":
                alarms |= 1 << 7
                self.ir[18] = 2
            elif scenario == "temperatura-alta":
                alarms |= 1 << 8
                self.ir[15] = 4100
            elif scenario == "temperatura-baixa":
                alarms |= 1 << 9
                self.ir[15] = 500

            if self.ir[9] == 1:
                self.ir[7] = 2500 - round(self.ir[8] * 1.5)
                self.ir[6] = round(self.ir[7] * 4095 / 3300)

            self.ir[2] = alarms
            self.ir[22] = min(0xFFFF, int(now - self._last_valid_soil_at))
            self.ir[23] = 0
            self.ir[24] = 0
            self._write_u32(self.ir, 26, utc)
            self._write_u32(self.ir, 28, elapsed)
            self._write_u32(self.ir, 30, elapsed)
            self._write_u32(self.ir, 32, self.boot_id)
            self.ir[37] = 0
            self.ir[38] = 0
            self.ir[40] = self.hr[50]
            self.ir[41] = 0
            self._sync_status_registers()
            return self.ir.copy()

    def write_holding_block(
        self, address: int, values: list[int], now: float | None = None
    ) -> int:
        if not self._valid_u16(values):
            return ILLEGAL_VALUE
        if (address, len(values)) not in _HOLDING_BLOCKS:
            return ILLEGAL_ADDRESS

        with self.lock:
            if address == 0:
                if not self._valid_config(values, self.ir[39]):
                    return ILLEGAL_VALUE
                self.hr[0:16] = values
                self.ir[39] = values[15]
                return 0

            if address == 32:
                self.hr[32:39] = values
                self._handle_command(values, time.monotonic() if now is None else now)
                self._sync_status_registers()
                return 0

            if address == 48:
                if self.ir[1] != 4:
                    return ILLEGAL_VALUE
                dry_mv, wet_mv, calibration_id, light_threshold = values
                if (
                    dry_mv > 3300
                    or wet_mv > 3300
                    or dry_mv == wet_mv
                    or calibration_id == 0
                    or light_threshold > 4095
                ):
                    return ILLEGAL_VALUE
                self.hr[48:52] = values
                self.ir[40] = calibration_id
                return 0

            if values[2] > 1000 or values[3] > 0x0007:
                return ILLEGAL_VALUE
            self.hr[64:68] = values
            return 0

    def _handle_command(self, command: list[int], now: float) -> None:
        boot_id = (command[0] << 16) | command[1]
        sequence, actuator, operation, duration, argument = command[2:]
        content = tuple(command)

        if sequence == self._last_command_sequence:
            result = (
                self._last_command_result
                if content == self._last_command_content
                else 3
            )
        elif sequence < self._last_command_sequence:
            result = 3
        elif boot_id != self.boot_id:
            result = 7
        else:
            result = self._execute_command(actuator, operation, duration, argument, now)
            self._last_command_sequence = sequence
            self._last_command_content = content
            self._last_command_result = result

        self.ir[34] = sequence
        self.ir[35] = result
        self.ir[36] = 1

    def _execute_command(
        self,
        actuator: int,
        operation: int,
        duration: int,
        argument: int,
        now: float,
    ) -> int:
        if actuator not in {1, 2, 3, 4} or operation not in range(7):
            return 3

        targets = (1, 2, 3) if actuator == 4 else (actuator,)
        if operation == 0:
            for target in targets:
                self._set_output(target, False)
            return 1

        if operation == 1:
            duration_limit = self.hr[4] if actuator == 1 else 120
            if (
                actuator == 4
                or duration == 0
                or duration > duration_limit
                or argument > 1000
            ):
                return 3
            if actuator == 1 and self.ir[19] != 1:
                return 4
            self._set_mode(actuator, 1)
            self._set_output(actuator, True)
            self._manual_deadlines[actuator] = now + duration
            if actuator == 1:
                self._pump_duty = argument or self.hr[5]
            elif actuator == 3:
                self._led_dim = argument or self.hr[12]
            return 1

        if operation in {2, 3}:
            if actuator == 4:
                return 3
            mode = 2 if operation == 2 else 0
            self._set_mode(actuator, mode)
            self._set_output(actuator, False)
            return 1

        if operation == 4:
            self.ir[2] = 0
            return 1

        if operation == 5:
            if actuator != 4 or self._outputs != 0:
                return 4
            self.ir[1] = 4
            return 1

        if operation == 6:
            if actuator != 4:
                return 3
            self.ir[1] = 2
            return 1

        return 3
