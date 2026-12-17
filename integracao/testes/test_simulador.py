from pymodbus.constants import ExcCodes

from integracao.simulador.model import ILLEGAL_ADDRESS, ILLEGAL_VALUE, SccpSimulator
from integracao.simulador.modbus_map import validate_modbus_map
from integracao.simulador.simulador import create_context, parse_args


def test_map_matches_v1_required_ranges():
    validate_modbus_map()


def test_scenario_defaults_to_environment_and_cli_can_override(monkeypatch):
    monkeypatch.setenv("SCCP_SIMULATOR_SCENARIO", "nivel-baixo")

    assert parse_args([]).scenario == "nivel-baixo"
    assert parse_args(["--scenario", "sensor-falho"]).scenario == "sensor-falho"


def test_pymodbus_context_exposes_zero_based_contract_offsets():
    model = SccpSimulator(boot_id=0x12345678, started_at=100.0)
    context, _ = create_context(model)
    device = context[1]

    assert device.getValues(4, 0, 1) == [100]
    assert device.getValues(4, 8, 2) == [420, 1]
    assert device.getValues(3, 0, 2) == [350, 550]
    assert device.getValues(3, 32, 1) == ExcCodes.ILLEGAL_ADDRESS

    candidate = [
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
    assert device.setValues(16, 0, candidate) is None
    assert device.getValues(3, 0, 1) == [350]
    assert device.setValues(16, 1, candidate[1:]) == ExcCodes.ILLEGAL_ADDRESS


def test_scenarios_report_quality_and_fail_safe_level():
    model = SccpSimulator(boot_id=0x12345678, started_at=100.0)

    normal = model.tick("normal", monotonic_now=100.0, utc_now=1_800_000_000)
    assert normal[1] == 2
    assert normal[8] == 420
    assert normal[9] == 1
    assert (normal[32] << 16 | normal[33]) == 0x12345678

    failed_sensor = model.tick(
        "sensor-falho", monotonic_now=101.0, utc_now=1_800_000_001
    )
    assert failed_sensor[8] == normal[8]
    assert failed_sensor[9] == 2
    assert failed_sensor[2] & 1

    low_level = model.tick("nivel-baixo", monotonic_now=102.0, utc_now=1_800_000_002)
    assert low_level[19] == 2
    assert low_level[2] & (1 << 3)


def test_drying_scenario_decreases_soil_index_over_time():
    model = SccpSimulator(boot_id=1, started_at=100.0)
    first = model.tick("solo-secando", monotonic_now=100.0)[8]
    later = model.tick("solo-secando", monotonic_now=140.0)[8]
    assert first == 420
    assert later < first


def test_alarm_scenarios_set_their_contract_bits_and_values():
    model = SccpSimulator(boot_id=1, started_at=100.0)

    pump_timeout = model.tick("timeout-bomba", monotonic_now=100.0)
    assert pump_timeout[2] & (1 << 4)

    invalid_clock = model.tick("relogio-invalido", monotonic_now=101.0)
    assert invalid_clock[25] == 0
    assert invalid_clock[2] & (1 << 5)

    invalid_light = model.tick("luz-nao-confirmada", monotonic_now=102.0)
    assert invalid_light[18] == 2
    assert invalid_light[2] & (1 << 7)

    high_temperature = model.tick("temperatura-alta", monotonic_now=103.0)
    assert high_temperature[15] == 4100
    assert high_temperature[2] & (1 << 8)

    low_temperature = model.tick("temperatura-baixa", monotonic_now=104.0)
    assert low_temperature[15] == 500
    assert low_temperature[2] & (1 << 9)


def test_configuration_requires_complete_valid_block_and_is_atomic():
    model = SccpSimulator(boot_id=1, started_at=0.0)
    valid = [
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
    assert model.write_holding_block(0, valid) == 0
    assert model.ir[39] == 2

    invalid = valid.copy()
    invalid[7] = invalid[6]
    assert model.write_holding_block(0, invalid) == ILLEGAL_VALUE
    assert model.hr[0:16] == valid
    assert model.write_holding_block(1, valid[1:]) == ILLEGAL_ADDRESS


def test_command_checks_boot_id_level_and_repeat_sequence():
    model = SccpSimulator(boot_id=0x12345678, started_at=0.0)
    command = [0x1234, 0x5678, 1, 1, 1, 10, 500]
    assert model.write_holding_block(32, command, now=0.0) == 0
    assert model.ir[35] == 1
    assert model.ir[3] & 1

    repeated = model.write_holding_block(32, command, now=5.0)
    assert repeated == 0
    assert model.ir[3] & 1

    conflict = command.copy()
    conflict[6] = 600
    model.write_holding_block(32, conflict, now=6.0)
    assert model.ir[35] == 3

    stale_boot = [0, 0, 2, 1, 1, 10, 500]
    model.write_holding_block(32, stale_boot, now=7.0)
    assert model.ir[35] == 7

    model.tick("nivel-baixo", monotonic_now=8.0)
    low_level_command = [0x1234, 0x5678, 3, 1, 1, 10, 500]
    model.write_holding_block(32, low_level_command, now=8.0)
    assert model.ir[35] == 4
    assert model.ir[3] & 1 == 0


def test_manual_command_expires_without_replay_renewing_duration():
    model = SccpSimulator(boot_id=0x12345678, started_at=0.0)
    command = [0x1234, 0x5678, 1, 1, 1, 10, 500]
    model.write_holding_block(32, command, now=0.0)
    model.write_holding_block(32, command, now=9.0)
    assert model.ir[3] & 1

    model.tick("normal", monotonic_now=10.0)
    assert model.ir[3] & 1 == 0
    assert model.ir[5] == 0


def test_calibration_block_requires_maintenance_state():
    model = SccpSimulator(boot_id=1, started_at=0.0)
    calibration = [2500, 1000, 7, 1800]
    assert model.write_holding_block(48, calibration) == ILLEGAL_VALUE

    enter_maintenance = [0, 1, 1, 4, 5, 0, 0]
    assert model.write_holding_block(32, enter_maintenance, now=0.0) == 0
    assert model.ir[1] == 4
    assert model.write_holding_block(48, calibration) == 0
    assert model.ir[40] == 7


def test_consultive_ai_block_does_not_change_outputs():
    model = SccpSimulator(boot_id=1, started_at=0.0)
    for sequence, actuator in enumerate((1, 2, 3), start=1):
        command = [0, 1, sequence, actuator, 1, 30, 500]
        assert model.write_holding_block(32, command, now=0.0) == 0

    assert model.write_holding_block(64, [1, 65535, 1000, 7]) == 0
    assert model.ir[3] == 0b111
    assert model.write_holding_block(65, [1, 2, 3]) == ILLEGAL_ADDRESS
