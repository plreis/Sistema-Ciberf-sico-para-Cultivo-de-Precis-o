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
    sccp_calibration_t cal = {.dry_mv = 2500, .wet_mv = 1000, .cal_id = 7};
    TEST_ASSERT_EQUAL_INT16(0, sccp_index_mille_from_mv(2500, &cal));
    TEST_ASSERT_EQUAL_INT16(500, sccp_index_mille_from_mv(1750, &cal));
    TEST_ASSERT_EQUAL_INT16(1000, sccp_index_mille_from_mv(1000, &cal));
    TEST_ASSERT_EQUAL_INT16(0, sccp_index_mille_from_mv(3000, &cal));
    TEST_ASSERT_EQUAL_INT16(1000, sccp_index_mille_from_mv(700, &cal));
}

TEST_CASE("soil_adc_averages_at_least_sixteen_valid_samples", "[sccp_core]")
{
    int samples[16];
    for (size_t i = 0; i < 16; ++i) {
        samples[i] = 2000 + (int)(i % 2);
    }
    int average = -1;
    TEST_ASSERT_TRUE(sccp_average_raw(samples, 16, &average));
    TEST_ASSERT_EQUAL_INT(2001, average);
}

TEST_CASE("soil_adc_rejects_failed_or_out_of_range_sample", "[sccp_core]")
{
    int samples[16] = {0};
    int average = 1234;
    TEST_ASSERT_FALSE(sccp_average_raw(samples, 15, &average));
    TEST_ASSERT_EQUAL_INT(1234, average);

    samples[7] = -1;
    TEST_ASSERT_FALSE(sccp_average_raw(samples, 16, &average));
    TEST_ASSERT_EQUAL_INT(1234, average);
}

TEST_CASE("missing_two_point_calibration_is_invalid", "[sccp_core]")
{
    sccp_calibration_t cal = {.dry_mv = 0, .wet_mv = 0, .cal_id = 0};
    TEST_ASSERT_FALSE(sccp_calibration_is_valid(&cal));
    TEST_ASSERT_EQUAL_INT16(-1, sccp_index_mille_from_mv(1800, &cal));
}
