#include "unity.h"
#include "sccp_core.h"

TEST_CASE("vpd_tetens_reference_values", "[sccp_core]")
{
    TEST_ASSERT_DOUBLE_WITHIN(0.01, 1.584, sccp_vpd_kpa(25.0, 50.0));
    TEST_ASSERT_DOUBLE_WITHIN(0.01, 0.468, sccp_vpd_kpa(20.0, 80.0));
    TEST_ASSERT_DOUBLE_WITHIN(0.01, 1.273, sccp_vpd_kpa(30.0, 70.0));
}

TEST_CASE("config_rejects_inverted_limits", "[sccp_core]")
{
    sccp_config_t config = {
        .soil_dry_threshold = 350,
        .soil_wet_target = 550,
        .dose_s = 8,
        .absorption_s = 1200,
        .pump_max_on_s = 30,
        .pump_duty_auto = 1000,
        .fan_on_temp = 2800,
        .fan_off_temp = 2600,
        .fan_on_rh = 800,
        .fan_off_rh = 700,
        .led_dim_max = 800,
        .light_on_min = 360,
        .light_off_min = 1320,
        .ramp_min = 20,
        .max_daily_pump_s = 120,
        .config_rev_candidate = 2,
    };
    TEST_ASSERT_TRUE(sccp_config_is_valid(&config, 1));
    config.fan_off_temp = 2800;
    TEST_ASSERT_FALSE(sccp_config_is_valid(&config, 1));
}

TEST_CASE("calibration_is_clamped", "[sccp_core]")
{
    sccp_calibration_t cal = {.dry_mv = 1000, .wet_mv = 2500, .cal_id = 7};
    TEST_ASSERT_EQUAL_INT16(0, sccp_index_mille_from_mv(1000, &cal));
    TEST_ASSERT_EQUAL_INT16(333, sccp_index_mille_from_mv(1500, &cal));
    TEST_ASSERT_EQUAL_INT16(1000, sccp_index_mille_from_mv(3000, &cal));
}
